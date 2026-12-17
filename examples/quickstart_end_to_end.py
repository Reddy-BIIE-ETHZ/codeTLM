#!/usr/bin/env python3
"""End-to-end codeTLM demo: rank candidate programs, score edits, localise failing tests, generate programs and run them in the sandbox.

    python examples/quickstart_end_to_end.py                    # GPU, frozen Qwen/Qwen2.5-Coder-7B (about 15 GB download the first time)
    python examples/quickstart_end_to_end.py --device cpu       # works, slowly
    python examples/quickstart_end_to_end.py --fixture          # no Qwen: uses the stored layer-18 features of tests/fixtures/verify_fixture.npz (heads and decoder only)

Steps (each prints what it did):
  1. rank three candidate programs for one problem with the pair head (cosine of problem and program); the correct one should come first
  2. read the same score zero-shot as a mutational survival score for two edits of the correct program
  3. per-test head: which test does a wrong edit most likely fail?
  4. decoder: sample programs for the problem and run them against the tests in the sandbox (Linux with bubblewrap; skipped elsewhere)
"""
import argparse, os, shutil, sys

import torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if os.path.isdir(os.path.join(ROOT, "src", "codetlm")):
    sys.path.insert(0, os.path.join(ROOT, "src"))
import numpy as np
from codetlm import CrossAttentionDecoder, GlobalPairHead, PerTestHead, format_test

ap = argparse.ArgumentParser()
ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
ap.add_argument("--fixture", action="store_true")
ap.add_argument("--model-repo", default="SFM-BIIE-ETHZ/codeTLM-v1")
args = ap.parse_args()
tok = os.environ.get("HF_TOKEN") or None

PROBLEM = "Read an integer n and print the sum of the integers from 1 to n."
TESTS = [{"i": "1\n", "o": "1\n"}, {"i": "4\n", "o": "10\n"}, {"i": "100\n", "o": "5050\n"}]
GOOD = "n = int(input())\nprint(n * (n + 1) // 2)\n"
CANDIDATES = [GOOD, "n = int(input())\nprint(sum(range(n)))\n", "n = int(input())\nprint(n * n)\n"]
EDITS = {"harmless edit (rename)": "m = int(input())\nprint(m * (m + 1) // 2)\n", "breaking edit (off by one)": "n = int(input())\nprint(n * (n - 1) // 2)\n"}

head = GlobalPairHead.from_pretrained(args.model_repo, seed=0, token=tok, device=args.device)
pt = PerTestHead.from_pretrained(args.model_repo, seed=0, token=tok, device=args.device)
dec = CrossAttentionDecoder.from_pretrained(args.model_repo, subfolder="decoder_27.6M_split_v3", seed=0, size="27.6M", token=tok, device=args.device)
bpe = CrossAttentionDecoder.load_tokenizer(args.model_repo, subfolder="decoder_27.6M_split_v3", token=tok)

if args.fixture:
    fx = np.load(os.path.join(ROOT, "tests", "fixtures", "verify_fixture.npz"))
    q = torch.tensor(fx["problem_feats"][:1]).to(args.device)
    own, lab = fx["program_problem_index"], fx["program_label"]
    P = torch.tensor(fx["program_feats"][own == 0]).to(args.device)
    print("fixture mode: features of held-out problem 0 and its %d programs (%d passing); no Qwen model is loaded" % (len(P), int(lab[own == 0].sum())))
    order = head.score(q, P)[0].argsort(descending=True)
    print("1. ranking by the pair head (passing programs are True):", [bool(lab[own == 0][i]) for i in order.tolist()])
    mem = torch.tensor(fx["decoder_memory"])[None].to(args.device)
    seqs = dec.sample(mem, torch.tensor([mem.shape[1]], device=args.device), 2, temperature=0.8, top_p=0.95, bos=bpe.token_to_id("<bos>"), eos=bpe.token_to_id("<eos>"), gen=torch.Generator(device=args.device).manual_seed(0))
    print("4. decoder sampled %d programs of %s tokens (memory of the fixture; text not shown)" % (len(seqs), [len(s) for s in seqs]))
    print("done (fixture mode)")
    sys.exit(0)

from codetlm.encoder import FrozenEncoder

enc = FrozenEncoder(device=args.device, token=tok)
q = enc.encode([PROBLEM]).to(args.device)
scores = head.score(q, enc.encode(CANDIDATES).to(args.device))[0]
print("1. candidate ranking (cosine, higher = more likely to pass every test):")
for i in scores.argsort(descending=True).tolist():
    print("   %.3f  %s" % (scores[i], CANDIDATES[i].strip().replace("\n", " ; ")))
print("2. zero-shot survival score of edits of the correct program (compare within one parent):")
base = head.score(q, enc.encode([GOOD]).to(args.device))[0, 0]
for name, code in EDITS.items():
    s = head.score(q, enc.encode([code]).to(args.device))[0, 0]
    print("   %-28s score %.3f (parent %.3f, difference %+.3f)" % (name, s, base, s - base))
T = enc.encode([format_test(t["i"], t["o"]) for t in TESTS]).to(args.device)[None]
logits = pt.logits(enc.encode([EDITS["breaking edit (off by one)"]]).to(args.device), T)[0]
print("3. per-test logits of the breaking edit (low = likely to fail that test):", [round(float(x), 2) for x in logits], "-> most likely to fail test", int(logits.argmin()))
programs = dec.generate(enc, bpe, PROBLEM, n=8, temperature=0.8, top_p=0.95, seed=0)
print("4. decoder: %d programs sampled" % len(programs))
if sys.platform.startswith("linux") and shutil.which("bwrap"):
    from codetlm.sandbox import Sandbox

    with Sandbox() as box:
        ok = [all(v == "pass" for v in box.run(p, TESTS, time_limit=4.0)) for p in programs]
    print("   passing every test: %d of %d (the 27.6M decoder solves few problems; see the paper for the coverage and the cost per hit)" % (sum(ok), len(ok)))
else:
    print("   sandbox skipped (needs Linux and bubblewrap); never run generated programs outside an isolated environment")
print("done")
