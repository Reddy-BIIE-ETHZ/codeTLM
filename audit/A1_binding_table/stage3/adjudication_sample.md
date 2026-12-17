# Gate 5: false-pass rate of the verifier by edit-distance stratum

Passing variants of arm A (levels in edits; full = the whole interface), passing variants of arm D, and the parent against itself (control). Passing variants seen: 24 120414, full 42280.

| stratum | sampled | adjudicated | not equivalent | share not equivalent (95% interval) | no fresh input |
|---|---|---|---|---|---|
| 24 | 3000 | 2745 | 713 | 0.260 (0.244 to 0.276) | 255 |
| full | 3000 | 2527 | 400 | 0.158 (0.145 to 0.173) | 473 |
| control | 500 | 419 | 1 | 0.002 (0.000 to 0.013) | 81 |
| A, Jaccard below 0.8 | 5899 | 5177 | 1090 | 0.211 (0.200 to 0.222) | 722 |
| A, Jaccard from 0.8 | 101 | 95 | 23 | 0.242 (0.167 to 0.337) | 6 |
| A, tests: generated | 1140 | 743 | 205 | 0.276 (0.245 to 0.309) | 397 |
| A, tests: generated+strengthened | 2548 | 2542 | 490 | 0.193 (0.178 to 0.209) | 6 |
| A, tests: public | 20 | 14 | 8 | 0.571 (0.326 to 0.786) | 6 |
| A, tests: public+private | 105 | 17 | 7 | 0.412 (0.216 to 0.640) | 88 |
| A, tests: public+private+strengthened | 430 | 430 | 57 | 0.133 (0.104 to 0.168) | 0 |
| A, tests: unlabelled | 376 | 146 | 88 | 0.603 (0.522 to 0.679) | 230 |
| A, tests: unlabelled+strengthened | 1381 | 1380 | 258 | 0.187 (0.167 to 0.208) | 1 |
