#!/usr/bin/env python3
"""Verify the public codeTLM release in about 30 seconds on a CPU, without downloading the 15 GB Qwen model.

    python scripts/verify_public_release.py                  # uses the public Hugging Face repositories
    python scripts/verify_public_release.py --deep           # also rebuilds the code of one variant from the dataset
    HF_TOKEN=... python scripts/verify_public_release.py     # a token is only needed while a repository is private

What it checks
  1. every checkpoint of the model repository: the SHA-256 recorded in checkpoint_manifest.json equals the SHA-256 that Hugging Face stores for the file, and the number of trainable
     parameters read from the safetensors header equals the number the paper states (6,294,017 pair head; 6,294,018 per-test head; 7,514,368, 27,631,104 and 91,836,672 decoders)
  2. the three split files of the dataset repository against their published SHA-256 (split v2, split v3, the evaluation set E)
  3. the row count of every configuration of the dataset repository (read from the Parquet footers, nothing is downloaded)
  4. forward-pass parity on the CPU: the pair head (3 seeds), the per-test head (3 seeds) and the 27.6M decoder (seed 0), loaded from the Hub with `from_pretrained`, reproduce the scores and
     logits that the research checkpoints gave on the fixture `tests/fixtures/verify_fixture.npz` (features of 3 held-out problems, 18 programs, fixed random inputs and one decoder prefix)
Exit status 0 if every check passes.
"""
import argparse, hashlib, json, math, os, sys, time

import torch  # first: on some macOS installs a second OpenMP runtime (pyarrow) breaks torch if it is loaded earlier

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if os.path.isdir(os.path.join(ROOT, "src", "codetlm")):
    sys.path.insert(0, os.path.join(ROOT, "src"))

EXPECTED_PARAMS = {"global_pair_head": 6294017, "global_pair_head_retrieval_diag": 6294017, "per_test_head": 6294018, "decoder_27.6M": 27631104, "decoder_7.5M": 7514368, "decoder_92M": 91836672}
SPLITS = {"split_v2.json": "2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96",
          "split_v3.json": "505aa77accdf72b700be5ad89d354f4119d09b92bb4db7240a6f28f25dcd3737",
          "E.json": "03282579b8b626a1ad98ebb656223e93f155930219782a142e0a9d43ddcf6cfb"}
ROWS = {"problems": 11065, "repertoire": 1239280, "dms_positions": 4969097, "dms_variants": 78184337, "combinatorial_library": 12923568, "adjudication": 54904, "neighbour_runs": 1211760,
        "cross_passing_pairs": 2089, "neighbours": 221300, "eval_single_token_heldout": 98136, "eval_combinatorial_heldout": 228556, "eval_per_test_heldout": 6539, "per_test_history_half": 6590,
        "eval_neighbours_heldout": 196280}
# a variant rebuilt from the dataset (--deep): parent, token position, alternative rank and the SHA-256 of its code
DEEP = {"parent_uid": "code_contests:test:00000:113|yicoder9b|9", "token_pos": 4, "alt_rank": 5, "sha256": "38b66021e3d8dcdf8234dec8b7edd46413748b431348f5f4d9ad66159d494f62"}

ap = argparse.ArgumentParser()
ap.add_argument("--model-repo", default="SFM-BIIE-ETHZ/codeTLM-v1")
ap.add_argument("--dataset-repo", default="SFM-BIIE-ETHZ/codeTLM-binding-table-v1")
ap.add_argument("--fixture", default=os.path.join(ROOT, "tests", "fixtures", "verify_fixture.npz"))
ap.add_argument("--deep", action="store_true")
ap.add_argument("--skip-dataset", action="store_true")
args = ap.parse_args()
tok = os.environ.get("HF_TOKEN") or None
fails, t0 = [], time.time()


def check(name, ok, detail=""):
    print("%-4s %s%s" % ("PASS" if ok else "FAIL", name, ("  " + detail) if detail else ""), flush=True)
    if not ok:
        fails.append(name)


from huggingface_hub import HfApi, hf_hub_download

api = HfApi(token=tok)
print("codeTLM public release check: model %s, dataset %s" % (args.model_repo, args.dataset_repo))
info = api.model_info(args.model_repo)
print("model repository %s at commit %s; dataset repository at commit %s" % (args.model_repo, info.sha, api.dataset_info(args.dataset_repo).sha))

# ------------------------------------------------------------------ 1. checkpoints
man = json.load(open(hf_hub_download(args.model_repo, "checkpoint_manifest.json", token=tok)))
paths = {p.path: p for p in api.get_paths_info(args.model_repo, [m["file"] for m in man])}
n_ok_sha = n_ok_cnt = 0
for m in man:
    lfs = getattr(paths[m["file"]], "lfs", None)
    n_ok_sha += bool(lfs and lfs.sha256 == m["sha256"])
    meta = api.parse_safetensors_file_metadata(args.model_repo, m["file"])
    n = sum(math.prod(t.shape) for k, t in meta.tensors.items() if k.split(".")[-1] not in ("mu", "sd"))
    fam = m["file"].split("/")[0]
    fam = {"decoder_27.6M_split_v2": "decoder_27.6M", "decoder_27.6M_split_v3": "decoder_27.6M", "decoder_7.5M_split_v3": "decoder_7.5M", "decoder_92M_split_v3": "decoder_92M"}.get(fam, fam)
    n_ok_cnt += n == EXPECTED_PARAMS[fam] == m["trainable_parameters"]
check("checkpoint SHA-256 equals the hash in checkpoint_manifest.json", n_ok_sha == len(man), "%d of %d files" % (n_ok_sha, len(man)))
check("trainable parameter counts equal the paper's (6,294,017 / 6,294,018 / 7,514,368 / 27,631,104 / 91,836,672)", n_ok_cnt == len(man), "%d of %d files" % (n_ok_cnt, len(man)))

# ------------------------------------------------------------------ 2. splits and 3. row counts
if not args.skip_dataset:
    for name, want in SPLITS.items():
        p = hf_hub_download(args.dataset_repo, "splits_and_source_data/" + name, repo_type="dataset", token=tok)
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        check("%s SHA-256" % name, got == want, got[:8] + "..." + got[-4:])
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem(token=tok)
    for cfg, want in ROWS.items():
        n = 0
        for f in sorted(x for x in fs.ls("datasets/%s/%s" % (args.dataset_repo, cfg), detail=False) if x.endswith(".parquet")):
            with fs.open(f, "rb") as fh:
                n += pq.ParquetFile(fh).metadata.num_rows
        check("rows of config %s" % cfg, n == want, "{:,}".format(n))

# ------------------------------------------------------------------ 4. forward-pass parity
import numpy as np
from codetlm import CrossAttentionDecoder, GlobalPairHead, PerTestHead

fx = np.load(args.fixture)
Q, P = torch.tensor(fx["problem_feats"]), torch.tensor(fx["program_feats"])
for s in (0, 1, 2):
    head = GlobalPairHead.from_pretrained(args.model_repo, seed=s, token=tok)
    S = head.score(Q, P).numpy()
    ref = fx["pair_scores_s%d" % s]
    same_rank = all((np.argsort(-S[j]) == np.argsort(-ref[j])).all() for j in range(S.shape[0]))
    check("pair head seed %d: scores of 3 problems x 18 programs" % s, np.abs(S - ref).max() < 1e-4 and same_rank, "max abs difference %.2e, ranking identical: %s" % (np.abs(S - ref).max(), same_rank))
for s in (0, 1, 2):
    head = PerTestHead.from_pretrained(args.model_repo, seed=s, token=tok)
    with torch.no_grad():
        L = head.logits(torch.tensor(fx["pertest_program"]), torch.tensor(fx["pertest_tests"])).numpy()
    ref = fx["pertest_logits_s%d" % s]
    check("per-test head seed %d: logits of 2 programs x 5 tests" % s, np.abs(L - ref).max() < 1e-3, "max abs difference %.2e" % np.abs(L - ref).max())
dec = CrossAttentionDecoder.from_pretrained(args.model_repo, subfolder="decoder_27.6M_split_v3", seed=0, size="27.6M", token=tok)
ids, mem = torch.tensor(fx["decoder_ids"])[None].long(), torch.tensor(fx["decoder_memory"])[None]
with torch.no_grad():
    lg = dec(ids, mem, torch.tensor([mem.shape[1]]))[0].float()
am, mx, lse = lg.argmax(-1).numpy(), lg.max(-1).values.numpy(), torch.logsumexp(lg, -1).numpy()
check("decoder 27.6M (split v3, seed 0): next-token argmax at 16 positions", (am == fx["decoder_argmax"]).all(), "%d of 16 equal" % int((am == fx["decoder_argmax"]).sum()))
check("decoder 27.6M: max logit and log-sum-exp", np.abs(mx - fx["decoder_max_logit"]).max() < 1e-2 and np.abs(lse - fx["decoder_logsumexp"]).max() < 1e-2,
      "max abs differences %.2e and %.2e" % (np.abs(mx - fx["decoder_max_logit"]).max(), np.abs(lse - fx["decoder_logsumexp"]).max()))

# ------------------------------------------------------------------ deep: rebuild a variant from the dataset
if args.deep and DEEP["parent_uid"]:
    from codetlm.variants import load_parent_context
    ctx = load_parent_context(DEEP["parent_uid"], args.dataset_repo, token=tok)
    code = ctx.single_token(DEEP["token_pos"], DEEP["alt_rank"])
    check("variant rebuilt from repertoire, dms_positions and dms_variants", hashlib.sha256(code.encode()).hexdigest() == DEEP["sha256"])

print("%d checks failed in %.0f s" % (len(fails), time.time() - t0) if fails else "all checks passed in %.0f s" % (time.time() - t0))
sys.exit(1 if fails else 0)
