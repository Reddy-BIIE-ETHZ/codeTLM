# Audit bundle for A4 (packages P5, P6 and P7): manifest

Status: assembled on 29 November 2026 on the Mac with `scripts/audit/assemble_bundle_A4.sh` from the repository at the frozen commit, the A3 follow-up bundle, the A2 bundle and the parts that the audit preparation built on ALPS (`MANIFEST_ALPS_PARTS.md` inside the bundle lists every ALPS file with its path, size, sha256, source on ALPS, the items it serves, and the files that were not shipped with the consequence for each item).

Why a bundle: the heads, the decoders, the frozen features (tens of gigabytes), the 2.26 million generated programs of seed 0 and the verdict files of the scan stay on the scratch file system of ALPS. The committed results and the files below are what the numbers of the reports are computed from. The trained artifacts are in the bundle with their hashes; the features and programs are shipped as samples.

## Content

| Path in the bundle | Content | Where it comes from |
|---|---|---|
| `split/`, `statements/`, `tables/programs.csv.gz`, `tables/problems.csv`, `tables/passing_programs.jsonl.gz`, `tokenizer/` | Split v1 and v2, the 11,065 statements, the audited table, the tokenizer of the encoder (inherited, hashes of the A3 follow-up bundle) | A3 follow-up bundle (from A2, from A1) |
| `tables/gate7_pairs.csv` and the other tables of the A2 bundle | The neighbour-problem pairs (hash on line 11 of `lock/LOCK_SHA256.txt`), runs and neighbours of gate 7, the gate 4 and gate 5 tables | A2 bundle |
| `gate12/scores.jsonl.gz` | The one-body scores of the correct and wrong-answer programs of gate 12 | A2 bundle |
| `refs/` | The papers named by the molecular-mirror items: the drug-target paper, the generation paper, the two papers of the table, and the 22 arXiv papers cited in the literature notes of P5 and P6 (`arXiv_<id>.pdf`; the venue papers without an arXiv version are not in the bundle, and items that need them are graded NOT AVAILABLE) | project folder, A2 bundle, arxiv.org (downloaded 29 November 2026, titles checked) |
| `heads/lock_gate19/`, `heads/gate27/`, `heads/decoderA/` | The three Lock heads, the three per-test heads of gate 27 with `out_scores.npz`, the three decoders of gate 29 with their hash files | ALPS, hashes checked against the repository |
| `p5/`, `p6/`, `p7/` | Samples and inputs of each package: the tests, the code and the features of the re-score samples, the Leg 0 samples, the gate 19 candidate files, the gate 7 verdicts, the scan subset, the variants and their code, the preparation outputs and logs of the decoder, the reranking inputs of 28 problems | ALPS |
| `jobs/` | Slurm accounting of the jobs of P5, P6 and P7 and of the preparation of this bundle, and the modification times of the decoder files | ALPS |
| `hashes_alps.txt`, `prep_logs/`, `prep_scripts/`, `prov/` | The sha256 of the ALPS-only files, the logs and the scripts of the preparation, and the provenance records of the samples | ALPS, Mac |
| `HASHES.txt`, `HASHES_SCRIPTS.txt` | sha256 of every file of the bundle; sha256 of every script of the repository at the frozen commit (blob contents of `git show`) | freeze procedure |
| `repo.bundle` (beside the bundle) | The git history up to the frozen commit, verifiable with `git bundle verify` | freeze procedure |

## What is not in the bundle, and why

- The frozen features of the 7B encoder (67 GB for the table), the per-token statement features of the decoder (about 33 GB), the features of the 356,622 held-out variants (2.6 GB) and of the 347,011 tests (2.5 GB): samples are shipped for the items that re-score with a head.
- The 2.26 million generated programs of seed 0 and the programs of seeds 1 and 2: the verdict files are committed, a sample of 400 programs with their tests is shipped for Leg 0.
- The full verdict files of the scan (78 million variants): the subset for the 605,733 variants of the sample is shipped.
- The invoice or usage export of the API account: the cost figures are graded by recomputation from the committed token counts.
- The venue papers cited in `literature_selection.md` of P5 and P6 that have no arXiv version (Leong et al. 2019, Mehta et al. 2021, Memon et al. 2017, Hora 2024, Zhang et al. 2016, Ekstazi, FAST, Peng et al. 2020, Bertolino et al. 2020, Rothermel et al. 2001, RTPTorrent).
- The trained heads of P8, which is outside this audit.

## Author's checks before the freeze (not audit evidence)

Leg 0 of P5 (70 programs under `bwrap`, every 10th): letters and hashes identical. On the whole sample of 700 programs the preparation found 698 identical letters and 699 identical hash vectors, with the two differences involving a timeout letter. Leg 0 of P7: the staged class equals the recorded class for 300 of 300 programs of classes 1 to 3; the sanity set accepts 7, 1 and 15 known passing programs and rejects every wrong-answer and broken program. The commands of the sections 'Regeneration commands' of the three item files were run on the committed inputs before the freeze (the results are in `audit/A4/FREEZE.md`).
