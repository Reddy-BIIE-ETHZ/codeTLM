# External references and guardrails

Cautions that came out of the audits and that every use of the numbers should respect.

## 1. Earlier audit work on other models

Earlier work on specificity foundation models for molecules (Reddy, *Vibe Coding SFMs*, 2026) reported that its audit found degenerate validation splits and leakage at nominal similarity thresholds in some of the models. This repository states that qualitatively only. The counts of affected models in that work are not used here, because the supporting audit files were not re-checked for this release.

## 2. Costs

The cost of frontier-model calls (774.83 USD in total, and the per-program calibration estimates) was reconstructed from logged token counts and prices; no invoice was checked. Treat every dollar figure as an estimate.

## 3. FLOPs and "random initialisation"

The training FLOPs of Qwen2.5-Coder 1.5B, 7B and 32B in the scaling figure are 6ND with D = 5.5 trillion tokens, an external input from the Qwen2.5-Coder technical report; the arithmetic was audited, the token count was not. The codeTLM decoder is trained from random initialisation on verified passing programs (27.6M parameters; 7.5M and 92M in the size study). It is conditioned on representations of the frozen Qwen2.5-Coder-7B, so "random initialisation" refers to the decoder weights, not to the representation it reads.

## 4. Two splits, two corpora

- **Split v2:** 5,808 trainable training problems (after withholding 10% of programs); 1,861 held-out problems, 1,150 of them with at least one binder. Used for the ranker and everything evaluated on held-out problems in Figures 3 to 8.
- **Split v3:** 6,222 verified decoder training problems of at most 512 BPE tokens, in nested whole-cluster rungs of 378, 1,163, 1,930, 3,387 and 6,222 problems; evaluated on 460 held-out problems (100 easy, 120 medium, 120 hard, 120 unsolved). Used in Figure 9b to 9d and Figure S8.
- Never interchange the two numbers. Report **pass@k** as population-weighted (weights 0.1107, 0.1972, 0.3100, 0.3821) or equal-weighted (0.25 each), and say which.
