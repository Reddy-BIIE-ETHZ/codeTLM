# The Lock (gate 14): heads, checkpoint, temperature, layer, thresholds and metric definitions

Made on 28 November 2026 at 11:21 UTC (12:21 CET), on the expert's word, after the closure of audit A2 (tag `audit-A2-closed`, commit `5c827f0`). This record is committed with its hash list `LOCK_SHA256.txt` and tagged `lock-v1`. From this moment problems that are posted after the lock accumulate as the prospective test; nothing below is tuned on them (rule 8 of the specification). Cost: none (CPU, on the Mac).

## What is frozen

| Item | Value | Where |
|---|---|---|
| Encoder | Qwen2.5-Coder-7B, frozen, bf16, at most 1,024 tokens, programs encoded alone, layer 18, mean pooling without the first token; per-dimension standardisation with the statistics of the training problems and programs, stored as buffers in each head file | `recipe.json` |
| Heads | 3584 to 768 to 512, GELU, dropout 0.1, one head per side, 3,147,008 parameters each, score is the cosine of the two normalised 512-vectors with a learned temperature | `recipe.json`, `metric_definitions.md` |
| Training | Symmetric InfoNCE with a set of positives, up to 16 failing programs of the same problem and in-batch negatives, hidden-positive mask of gate 7; 128 problems from 128 clusters per batch; AdamW, learning rate 5e-4, weight decay 0.01, cosine schedule over 10 epochs with 5% warm-up; seeds 0, 1 and 2; the split never depends on the seed | `recipe.json` |
| Selection | Layer 18, learning rate 5e-4 and epoch 3 by the rule of gate 9b; gate 9c with the corrected mask moved the nominal winner within a plateau and the expert kept the recipe (P2 decision 21); epochs 5 and 10 are the sensitivity curve and were never used to choose | `P2_PACKAGE.md` decisions 14 to 21 |
| Checkpoint for downstream use | The full model of P3: arm full of gate 13b, epoch 3, seeds 0, 1 and 2. Learned temperatures 0.06671, 0.06671 and 0.06669 | `data/lock_v1/heads_p3_full/` |
| Retrieval heads of Figure 3 | Heads of gate 10 at epoch 3, seeds 0, 1 and 2. Learned temperatures 0.06679, 0.06682 and 0.06677 | `data/lock_v1/heads_p2_gate10/` |
| Split | Split v2, 1,861 held-out problems, sha256 `2f15ecc7…ee96`; statement cosine 0.70 and word 3-gram Jaccard 0.3 link problems | A1 closure |
| Thresholds and constants | Binder (passes every test), clonotype Jaccard 0.80, leakage limit 10%, independent encoder thresholds, pools of 512 with 5 repeats and the 20 nearest problems, novelty bins, calls (8 candidates, 200 draws), level 3 matching, level 4 in two statistics, the specification test and its strata, intervals over problems (1,000 resamples) | `recipe.json` |
| Metric definitions | Verbatim copy of the definitions of P3 (step 2, decisions 11 and 12) and of the decisions of P2 | `metric_definitions.md` |
| Scripts, documents, tables | sha256 of the scripts of gates 8 to 13c and of the audit, of the packages, the specification and the reports, and of the tables that carry the split and the verdicts | `LOCK_SHA256.txt` |

The six head files are 25 MB each and are not in the repository. The copies in `data/lock_v1/` were fetched from ALPS on 28 November 2026 and each equals the sha256 recorded in the audit bundle of A2 (`HASHES_ALPS.txt`), which audit A2 checked. The originals stay on the scratch file system of ALPS (`gate9/final/` and `gate13/main4/p0/`); a durable copy on Hugging Face is made at the release.

## What is not frozen, and must be fixed before the first posted problem is scored

1. The protocol of the prospective scoring: where the posted problems come from and their posting dates, the writers and the number of draws, the source of the tests, and the fixed background against which percentiles are reported (rule 4). It is written and hashed by the expert, as a record beside this one, before any posted problem is scored. The platforms' rules and the expert's sign-in are needed first (open decision 3 of the outline).
2. Which seed, or the mean of the three seeds, a downstream package (P4 to P7) uses. Each package states it before it runs.

## What a change means

A change to any hash in `LOCK_SHA256.txt` after this commit is a deviation, logged as a deviation, and reopens the closure of audit A2 and of every audit that inherits the file (`FIGURE_PLAN.md`). A new checkpoint or a new definition is a new lock (`lock-v2`) that leaves this one in place.
