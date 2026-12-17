# Gate 13 of package P3: the arms of the component ablation

Run on ALPS on 27 November 2026 under the rules of the unattended run of `P3_PACKAGE.md`. Script `codeTLM/scripts/gate13/gate13_arms.py` and `gate13.sbatch` (jobs 4054733 and 4054734, 18 minutes each on one node, and 4054827 for one reference); tables from `gate13_analyse.py`; per-problem results, per-run summaries and logs in `codeTLM/results/gate13/`, the complete tables in `codeTLM/results/gate13/gate13_tables.md`. Tier 1 comparisons only; the evaluation was run once per arm, seed and epoch, at the epochs fixed in the package (3 primary, 5 and 10 as the sensitivity curve), and nothing of the held-out problems was used to choose a setting.

## What was run

Every arm uses the frozen features of the full model of P2 (Qwen2.5-Coder-7B, layer 18, mean pooling), the same 5,808 training problems with 10% of their programs withheld, the same batches (128 problems from distinct clusters; the batch partition depends on the seed only), the same optimiser (AdamW, learning rate 5e-4, weight decay 0.01, cosine schedule over 10 epochs with 5% warm-up) and therefore the same number of optimiser steps: 129 at epoch 3, 215 at epoch 5 and 430 at epoch 10 (43 batches per epoch). Three seeds (0, 1, 2) for every trained arm. The arms differ only in what the package says they differ in.

| Arm | What differs from the full model | Parameters |
|---|---|---|
| full | Heads 3584 to 768 to 512 on each side, cosine score with a learned temperature, symmetric InfoNCE with a set of up to 4 passing programs and up to 4 surviving variants as positives, up to 16 failing programs and up to 16 killed variants of the same problem as extra negatives, in-batch negatives, hidden-positive mask of gate 7 | 6,294,016 |
| minus5_pointwise_pair | Pointwise binary cross-entropy with a learned scale and bias over the same pairs, class-balanced, no normalisation over competitors | 6,294,016 |
| minus6_no_competitors | No failing programs and no killed variants as negatives (in-batch negatives only) | 6,294,016 |
| minus7_one_direction | Problem-to-program direction only | 6,294,016 |
| minus8_fixed_temperature | Temperature fixed at 0.07 | 6,294,016 |
| minus9_no_basin | One positive program per problem, no surviving variants as positives | 6,294,016 |
| minus10_no_verifier | Positives are random programs of the problem whatever their verdict; the verdicts of the variants are shuffled within the parent; verified failing programs remain negatives | 6,294,016 |
| minus11_uncertified_pool | Negatives are random programs and random variants of the problem whatever their verdict | 6,294,016 |
| minus_variants | No variants at all (neither positives nor negatives) | 6,294,016 |
| clip_like | Components 1, 2, 3, 5, 7 and 8: random programs as positives, in-batch negatives only, symmetric, learned temperature, no basin, no variants | 6,294,016 |
| clm_like | clip_like plus 16 uncertified same-problem negatives | 6,294,016 |
| ebt_like | One joint energy over the pair (a network on the problem features, the program features and their product), balanced cross-entropy on random programs as positives, 8 in-batch and 16 uncertified same-problem negatives | 8,259,073 |
| jepa_like | A predictor from the problem features to the standardised program features, cosine regression on random programs as positives, scored by cosine, no negatives | 5,509,376 |
| program_only | A classifier of the program features alone (no problem), balanced cross-entropy on the passing programs and surviving variants against the failing programs and killed variants of the full model | 2,754,049 |
| ref_frozen | No training: cosine of the standardised frozen features of the problem and of the program | 0 |
| ref_ar_cond, ref_ar_llr, ref_ar_pertoken | No training: the code model's log-likelihood of the program given the statement (gate 12), the likelihood ratio, and the likelihood per token | 0 |

EBT-like and JEPA-like are our implementations of the stated component subsets on frozen features, with the optimiser of the full model and no tuning; they are not reproductions of the published architectures.

## Results at the primary epoch

Mean over three seeds; 95% bootstrap interval over the 1,150 held-out problems (1,000 resamples of the seed-averaged per-problem values). Level 3 is the share of (passing, wrong-answer failing) pairs, matched on writer and temperature, in which the passing program scores higher (chance 0.5); solved at the first call and calls to the first correct program are from 200 draws of 8 candidates per problem, identical for every arm; level 4 is the same pairwise accuracy for surviving against killed variants of held-out parents, matched by parent and by stratum; the retrieval columns are the diagnostics of P2. The shuffled level is the matched level 3 with the problem replaced by another held-out problem. The oracle solves the first call in 0.693 of the draws (some draws hold no passing program) and needs 1.000 calls; a random order needs 3.274 calls and solves 0.258 at the first call.

{{PRIMARY}}

Difference to the full model, paired bootstrap over held-out problems (positive: the arm is higher than the full model; for calls to the first correct program lower is better):

{{DIFF}}

## Reading, component by component

The reading follows the diagnoses of the package, with both directions of every outcome reported in the same words.

- The interaction term and the program alone. The classifier of the program alone matches the full pair model on the practical metrics and exceeds it on edit tolerance: level 3 0.666 against 0.653 (paired difference +0.013, interval 0.003 to 0.023), solved at the first call 0.512 against 0.511, calls 1.692 against 1.698, level 4 on single-token variants 0.913 against 0.897 and on library variants 0.694 against 0.665. Under the shuffled control the full model gives 0.596 on level 3, 0.057 below its unshuffled value, so that part of its score needs the problem; the program-only classifier reaches a higher level than the full model without any problem. By the diagnosis of the package, the gain of training on these metrics is a property of the program and not of the pairing. The pair score is needed where the question names the problem among others, and there the program-only classifier cannot work (retrieval of a problem for a program, R@1: 0.000 by construction, against 0.868 for the full model and 0.751 for the frozen features).
- The one-body reference. The code model's own likelihood, with no training, is far behind the full model on picking the correct program among 8: solved at the first call 0.246 for the summed conditional log-likelihood (below the random order, 0.258; the sum of log-probabilities favours short programs, and the programs of the 8-candidate pools differ in length across writers, which was not investigated further), 0.360 for the likelihood ratio, against 0.511 for the full model (paired differences +0.265 and +0.151). On level 3 (matched on writer) the summed likelihood reaches 0.617 against 0.653. The likelihood per token (the length-normalised form) gives level 3 0.612, solved at the first call 0.279 and 3.072 calls, close to the random order (0.258 and 3.274 calls).
- The frozen features alone. With no training, the cosine of the frozen features gives level 3 0.568, solved at the first call 0.313 and level 4 0.610 and 0.537; training with competitors and verdicts raises these to 0.653, 0.511, 0.897 and 0.665.
- Negatives that state which alternatives compete (component 6). Removing the failing programs and killed variants costs 0.079 on level 3, 0.151 on solved at the first call (0.360, close to the frozen features) and 0.358 on single-token edit tolerance (0.539, against 0.897). The competitors carry the discrimination.
- The external verifier that defines the positives (component 10). Replacing the verified positives by random programs and shuffling the verdicts of the variants costs 0.068 on level 3, 0.128 on solved at the first call and 0.309 on single-token edit tolerance. The verdict is what is learned.
- The certified pool (component 11). Uncertified negatives (random programs, whatever their verdict) cost 0.013 on level 3, 0.013 on solved at the first call and 0.042 and 0.026 on edit tolerance: a small, measurable effect of label noise in the negatives.
- The normalised exponential (component 5). A pointwise loss over the same pairs costs 0.016 on level 3 and 0.039 on solved at the first call, with 1.868 calls against 1.698, and is level with the full model on edit tolerance (0.884 against 0.897 single-token, 0.671 against 0.665 library). The loss form is a small effect here, not none.
- Both directions (component 7) and the learned temperature (component 8). Removing either leaves level 3 and the calls unchanged (differences at most 0.004 on level 3 and 0.001 on solved at the first call), and edit tolerance changes by at most 0.014. The fixed temperature gives results equal to the full model to three decimals. The problem-to-program direction alone lowers the retrieval of a problem for a program (R@1 0.803 against 0.868). Neither component is detectable on these metrics, on this corpus and head.
- The basin (component 9): a set of passing programs and surviving variants as positives. One positive per problem leaves level 3 unchanged (+0.002) and costs 0.015 on solved at the first call and 0.043 and 0.057 on edit tolerance, so the set matters for the variants (it contains them) and little for the programs.
- The scan-derived variants. Without them level 3 and the calls are unchanged (-0.002; solved at the first call +0.005) and edit tolerance falls by 0.108 on single-token and 0.075 on library variants. The scan teaches tolerance of edits, which the problem-level pairs do not.
- The four named architectures. CLIP-like (0.550), CLM-like (0.542), EBT-like (0.514) and JEPA-like (0.531) on level 3 are 0.10 to 0.14 below the full model, and on solved at the first call (0.279, 0.269, 0.260 and 0.237 against 0.511) they are at or below the frozen features with no training (0.313). The retrieval diagnostic orders them the other way: problem to program R@10 is 0.989 for CLIP-like and 0.941 for the full model. A retrieval benchmark alone would have ranked the architectures opposite to the practical uses.
- Equal steps and epochs. The ordering of the arms is the same at epochs 5 and 10 as at epoch 3 (the full model rises from 0.653 to 0.669 on level 3, the arms without competitors or verifier stay 0.05 to 0.10 below it, the program-only classifier stays level with it), so the choice of the epoch does not change the map.

## Sensitivity to the epoch

{{SENS}}

## Null and unfavourable results, in the order of the package

- The program-only classifier is level with or above the full pair model on level 3, calls to the first correct program and both edit-tolerance metrics (it has 2.75 million parameters against 6.29 million).
- The pair score of the full model adds 0.057 above its shuffled value on level 3, and that is less than the program alone reaches.
- Both directions, the learned temperature and the form of the loss (pointwise against normalised) show no effect or a small one on the practical metrics.
- The four named architectures, as implemented on frozen features without tuning, are at or below the frozen features with no training on solved at the first call.
- The basin and the scan-derived variants do not improve level 3 or the calls.

## What was assumed, and what is not known

- All arms use the learning rate, the head width and the schedule that gate 9b chose for the full model. The gap of an arm to the full model is an upper bound on what tuning of that arm could close, in particular for the named architectures.
- The program-only classifier has fewer parameters than the full model and was not matched in capacity; a capacity-matched control is not part of this gate.
- Killed variants include variants that no longer compile or run, which the program alone can show; the edit-tolerance metric of the program-only classifier benefits from it. The same pairs are used for every arm.
- The matched level 3 is restricted to wrong-answer failures; the unmatched accuracy and the crash and timeout failures are in the per-problem files.
- Three seeds change the level 3 of the full model by at most 0.003 (0.651 to 0.654) and that of the program-only classifier by at most 0.008; the intervals of the tables are over problems and do not contain the variation of the training.
- The training set of each arm contains no held-out problem, no held-out program and no held-out parent (variants of held-out parents are used only for the edit-tolerance evaluation); this is part of the audit items.

::: mol
Which steps of a campaign matter. Training without the assay verdicts, or without the panel of confirmed non-binders (the competitors), costs the most: picking the better binder among variants of one antibody falls close to the level of the frozen language model alone, and telling a tolerated edit from a destroying one falls from 0.90 to 0.54 to 0.59. The map of tolerated residues (the scan) matters for edits and not for the choice among full antibodies. A classifier of the antibody alone does as well as the paired model on both tests: on these tests the antigen is not what is learned, and the paired model is needed only when the question is which antigen an antibody belongs to among many.
:::

## Cost

Smoke tests of the arms script (three, 1.88 GPU-hours), the two main jobs (2.48 GPU-hours: 18 min 53 s and 18 min 21 s on one node) and the job of the length-normalised reference (1.01 GPU-hours), 5.37 in all: see `ledger/spend_ledger.csv`. Estimate before the gate: 10 to 15.
