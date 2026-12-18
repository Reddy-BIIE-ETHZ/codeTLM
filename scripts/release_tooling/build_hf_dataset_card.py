#!/usr/bin/env python3
"""Write README.md (with the `configs:` front matter) of the Hugging Face dataset repository from the Parquet shards in the staging folder.

    python3 build_hf_dataset_card.py HF_DATASET_STAGING_DIR
"""
import glob, os, sys

import pyarrow.parquet as pq

D = sys.argv[1]
CONF = [  # (config, folder, one-line description)
    ("problems", "problems", "one row per problem: problem text, original and strengthened tests, source, licence, cluster and the roles in split v2 and split v3"),
    ("repertoire", "repertoire", "one row per generated program (7 open-weight models, temperatures 0.6 and 1.0, 16 draws): code, per-test verdict string, outcome class, clonotype labels"),
    ("dms_positions", "dms_positions", "one row per scanned position of a verified parent program: counts of alternatives that compile, pass every test or some tests, and the site class"),
    ("dms_variants", "dms_variants", "one row per single-token variant (20 ranked alternatives per position): outcome class, tests passed, run-length-encoded verdicts; sharded by problem cluster"),
    ("combinatorial_library", "combinatorial_library", "one row per combinatorial variant of the four arms A to D: edited positions, verdict string, outcome class"),
    ("adjudication", "adjudication", "fresh-input adjudication of variants that pass every test: parent and variant outputs on fresh inputs (operator and combinatorial variants)"),
    ("neighbour_runs", "neighbour_runs", "30,294 parent programs run on the tests of 20 nearest and 20 random other problems (1,211,760 runs)"),
    ("cross_passing_pairs", "cross_passing_pairs", "the ordered pairs of a program's problem and a different problem that the program passes"),
    ("neighbours", "neighbours", "the 20 nearest problems of each problem by cosine of the problem vectors, with the 3-gram word overlap"),
    ("eval_single_token_heldout", "eval_single_token_heldout", "evaluation slice: the 98,136 single-token variants of the 4,907 held-out parents (10 surviving and 10 killed per parent at most); verdict string and original variant key"),
    ("eval_combinatorial_heldout", "eval_combinatorial_heldout", "evaluation slice: the 228,556 combinatorial variants of 3,900 held-out parents (30 surviving and 30 killed per parent at most)"),
    ("eval_per_test_heldout", "eval_per_test_heldout", "evaluation slice: the 6,539 partial-binder variants of the evaluation half (969 problems), with the verdict of every test"),
    ("per_test_history_half", "per_test_history_half", "the other 6,590 partial-binder variants (the failure history of each test, used by the history baseline)"),
    ("eval_neighbours_heldout", "eval_neighbours_heldout", "evaluation slice: the 196,280 cross-binding verdicts of the 4,907 held-out parents against 20 nearest and 20 random other problems"),
]
rows, front, cols = [], ["configs:"], []
for name, folder, desc in CONF:
    fs = sorted(glob.glob(os.path.join(D, folder, "*.parquet")))
    n = sum(pq.ParquetFile(f).metadata.num_rows for f in fs)
    gb = sum(os.path.getsize(f) for f in fs) / 1e9
    sch = pq.ParquetFile(fs[0]).schema_arrow
    rows.append("| `%s` | {:,} | %d | %.2f | %s |".replace("{:,}", "{:,}".format(n)) % (name, len(fs), gb, desc))
    front += ["  - config_name: %s" % name, "    data_files:", "      - split: train", "        path: %s/*.parquet" % folder]
    cols.append("**`%s`** (%d columns): %s" % (name, len(sch), ", ".join("`%s` (%s)" % (f.name, str(f.type).replace("list<element: ", "list<").replace("int8", "int").replace("int16", "int").replace("int32", "int"))
                                                                             for f in sch)))
card = "---\nlicense: mit\ntags:\n  - code\n  - verification\n  - thermodynamic-language-model\n" + "\n".join(front) + """
---

# codeTLM binding table v1

**Sai T. Reddy, Evangelos Stamkopoulos, Th\u00e9o Schifferli, Thomas Bikias** (ETH Zurich and Botnar Institute of Immune Engineering, 2026). Paper: *Training Thermodynamic Language Models for Code by Semantic Mutational Learning* ([arXiv:2612.29391](https://arxiv.org/abs/2612.29391)). Companion theory paper: Reddy, *Boltzmann Is All You Need* ([arXiv:2612.22072](https://arxiv.org/abs/2612.22072)). Weights: [SFM-BIIE-ETHZ/codeTLM-v1](https://huggingface.co/SFM-BIIE-ETHZ/codeTLM-v1). Code: [Reddy-BIIE-ETHZ/codeTLM](https://github.com/Reddy-BIIE-ETHZ/codeTLM).

**New data, not online before.** The 91.1 million minimal-pair code variants in this repository (78,184,337 single-token variants and 12,923,568 multi-token variants) and their per-test execution verdicts were generated and executed in this study; they did not exist online, so no model can have seen them in pretraining. They make a benchmark of semantic sensitivity and partial-credit verification that is free of pretraining contamination: which single edits to a program keep every test passing, which break which tests.

The table of verified outcomes that codeTLM is trained on. A **problem** is a programming task with its tests; a **program** is a candidate solution; every program was run on every test of its problem in an isolated sandbox. Outcome classes: **binder** (passes every test), **partial binder** (passes at least one test and fails at least one) and **non-binder** (fails every test). Pair rankers and binary edit-survival labels group partial binders and non-binders together as non-passing programs.

## Configurations

Load any table independently:

```python
from datasets import load_dataset
ds = load_dataset("SFM-BIIE-ETHZ/codeTLM-binding-table-v1", "problems", split="train")
rep = load_dataset("SFM-BIIE-ETHZ/codeTLM-binding-table-v1", "dms_variants", split="train", streaming=True)
```

| Config | Rows | Shards | Compressed GB | Contents |
|:---|---:|---:|---:|:---|
""" + "\n".join(rows) + """

Also in the repository: `splits_and_source_data/` (`split_v2.json`, `split_v3.json`, `E.json`, and `source_data/` with the 40 source-data CSVs behind Figures 2 to 9 and S1 to S8; Figure 1 is a schematic with a README only), `manifests/` (schema and reconciliation checks of every table), `MANIFEST.json` and `SHA256SUMS.txt` (SHA-256 of every file). `split_v2.json` has SHA-256 `2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96`, `split_v3.json` `505aa77accdf72b700be5ad89d354f4119d09b92bb4db7240a6f28f25dcd3737` and `E.json` (the 460 evaluation problems of split v3) `03282579b8b626a1ad98ebb656223e93f155930219782a142e0a9d43ddcf6cfb`.

Row counts equal the audited totals exactly: 11,065 problems, 1,239,280 programs, 4,969,097 positions, 78,184,337 single-token variants, 12,923,568 library variants, 1,211,760 neighbour runs, 2,089 cross-passing pairs, and 54,904 adjudicated pairs (operator variants 23,277, combinatorial variants 25,916 from the first two stages and 5,711 from the third; among the 3,658 adjudicated variants of the generated test-suite stratum, 425 are not equivalent to their parent).

### Evaluation slices: load the held-out sets without the 78 million training variants

The five `eval_*` and history configs are a few megabytes each and are exactly the sets that the paper evaluates on. They are rebuilt from the full tables and `split_v2.json` by `scripts/export_binding_table/export_06_eval_slices.py` of the code repository, using the selection rules of the original build, and were checked against the stored sample of the original build: the same variants, the same ladder steps and the same class counts (details in `manifests/eval_slices.json`). Each variant carries `variant_key`, the key under which the original evaluation files refer to it, so that stored scores can be joined.

```python
from datasets import load_dataset
scan = load_dataset("SFM-BIIE-ETHZ/codeTLM-binding-table-v1", "eval_single_token_heldout", split="train")      # 98,136 rows
lib  = load_dataset("SFM-BIIE-ETHZ/codeTLM-binding-table-v1", "eval_combinatorial_heldout", split="train")    # 228,556 rows
```

| Slice | Rows | Parents | Problems | Rule |
|:---|---:|---:|---:|:---|
| `eval_single_token_heldout` | 98,136 | 4,907 | 1,150 with a binder | per parent and class, the 10 variants with the smallest hash |
| `eval_combinatorial_heldout` | 228,556 | 3,900 | 1,098 | per parent and class, the 30 variants with the smallest hash; parents with survivors only (1,002 parents, 29,930 variants) are left out |
| `eval_per_test_heldout` | 6,539 | | 969 | partial binders of the single-token sample, evaluation half |
| `per_test_history_half` | 6,590 | | | the other half of the 13,129 partial binders |
| `eval_neighbours_heldout` | 196,280 | 4,907 | | `neighbour_runs` rows of held-out parents; `target_role_split_v2` says whether the other problem is held out or in training |

The tables store a variant as an edit of its parent, not as a second copy of the program. `codetlm.variants.load_parent_context(parent_uid)` of the code repository rebuilds the code of any single-token or combinatorial variant from `repertoire`, `dms_positions` and `dms_variants`; it reproduced the original code of 4,197 of 4,197 variants that we compared.

### Columns

""" + "\n\n".join(cols) + """

## Provenance notes: read before use

- **Splits.** `split_v2_role` is `train` (9,204 problems) or `heldout` (1,861 problems; 1,150 have at least one binder). It is the split of the ranker (Figures 3 to 8) and is copied from `split_v2.json`, not recomputed. `split_v3_role` is `eval` for the 460 problems of the evaluation set E (`eval_E_stratum`: 100 easy, 120 medium, 120 hard, 120 unsolved, defined by the number of binders among the 112 programs of the open-model pool) and `train` for the others; the decoder of split v3 trained on the 6,222 of the training problems that have verified passing programs of at most 512 tokens outside its validation clusters. Never interchange the two.
- **Strengthened tests.** `strengthened_tests` holds 122,148 tests made by perturbing existing inputs and keeping an input only when every passing reference gives the same output: 113,409 for 5,817 of the 6,961 certified problems and 8,739 for 455 of the 549 recovered problems (9,469 of them rest on a single reference). `test_source_stratum` says where each suite came from.
- **Derived columns.** `certified_by` is derived from the stored `certified` and `recovered` flags (`reference_programs`, `recovered_reference_programs`, `generated_program`, `none`). The clonotype columns of `repertoire` were recomputed with the original greedy-leader code; the recomputed counts equal the stored counts on all 11,065 problems at every level. `wt_token_id` was reconstructed by re-tokenising the parent with the Qwen tokenizer and accepted only where the character spans equal the stored spans (30,294 of 30,294 parents).
- **Token identity of an alternative.** The original ranked token id of an alternative was not stored, only its character span and replacement text. `alt_text` is exact; `alt_token_id_derived` is the Qwen id of that text, or -1 when it is not a single token (785,370 of the 78.2M variants, about 1%). `token_pos` is the index in the parent's position list that the pipeline used; `char_start` and `char_end` are given in `dms_positions`.
- **Library keys.** `variant_uid` of the library is a hash of the arm and the edits; no variant id was stored. `m_passing_some` counts alternatives that pass at least one test but not all.
- **Not exported.** 703,923 typed-operator variants verified in the same files are not part of the 78,184,337 single-token variants and are not in this table.
- **Verifier error.** The suites are the labels, so the verifier's own error bounds them: among adjudicated variants that pass every test the false-pass error is 7.9% to 10.0% for the strengthened suites (estimated suite error 0.70% to 0.93%); 0 of 8,635 token-shuffled references pass every test.

## Licences and personal data

Problems come from three public corpora and carry the licence recorded in `source_license`: CodeContests (Google DeepMind; 7,748 problems, CC-BY-4.0), TACO (BAAI; 3,312, Apache-2.0) and APPS (Hendrycks et al.; 5, MIT). Please credit the upstream corpora when you reuse their problem text or tests. `source_name`, `source_url` and `source_commit` identify each record. The corpora aggregate material from competitive-programming sites; check the terms of those sites before redistributing problem text or tests outside research use. Generated programs are outputs of seven open-weight models whose own licences may attach conditions; review them before commercial use. The MIT licence of this repository covers the annotations, labels and tooling we added (outcome classes, verdicts, splits, scan and library variants); it does not relicense third-party problem text, tests or model outputs, which keep the licence recorded per row. Some texts contain e-mail addresses that were already in the public sources or were reproduced by the models (a regular-expression scan found 3 problem texts, 442 programs, 4 problems with a match in the tests and 1 adjudication pair); they were left unaltered; write to the maintainers to ask for the removal of a record.

## Computational disclosures

All code, figures, and data analyses for this manuscript were written with LLM assistance using Claude Sonnet 5.5 (Anthropic), followed by orthogonal auditing with ChatGPT 6.1 (OpenAI). Manuscript text was written using LLM assistance as one-body proposal generators with Gemini Carbon (Google), with human verification at every step. Microsoft Word was used for final manuscript formatting and compilation.
"""
assert "statement" not in card.lower() and "—" not in card
open(os.path.join(D, "README.md"), "w", encoding="utf-8").write(card)
print("wrote README.md", len(card))
