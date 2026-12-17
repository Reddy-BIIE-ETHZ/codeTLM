#!/usr/bin/env python3
"""Gate 26, the one-body merge (written on 29 November 2026 during the preparation of audit A4, after the fact).
The scoring job of gate 26 (`gate26_score.py`) wrote `variants_held_scores.npz` with the one-body columns `cond`, `unc` and `ntok` empty (NaN), because its filter `'"|v'` matched no line of the one-body score files.
`gate26_onebody.py` then wrote `onebody.npz`, in the row order of `variants_held_scores.npz`, and the three columns were copied in on the login node by an interactive step that was not saved as a script.
This script is that step. Its result is the committed `results/gate26/variants_held_scores.npz` up to compression: the array values are equal, the files are not byte-identical.
    python3 gate26_merge_onebody.py SCORES_NAN.npz ONEBODY.npz OUT.npz [COMMITTED.npz]
With COMMITTED.npz it also checks that every array of the merged file equals the committed one and prints the result."""
import sys, numpy as np
src, ob, out = sys.argv[1:4]
Z = dict(np.load(src)); O = np.load(ob)
for k in ("cond", "unc", "ntok"): Z[k] = O[k]
np.savez_compressed(out, **Z)
if len(sys.argv) > 4:
    C = np.load(sys.argv[4]); assert set(C.files) == set(Z), (sorted(C.files), sorted(Z))
    eq = lambda a, b: np.array_equal(a, b, equal_nan=True) if a.dtype.kind == "f" else np.array_equal(a, b)
    bad = [k for k in C.files if not eq(C[k], Z[k])]
    print("arrays", len(C.files), "different", bad if bad else "none")
