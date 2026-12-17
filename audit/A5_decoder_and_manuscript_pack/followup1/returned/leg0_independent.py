"""Independently classify saved full-suite letters; never executes a program."""
import csv,json
from collections import Counter
from pathlib import Path
O=Path(__file__).resolve().parent
rows=[r for r in csv.DictReader((O/'qwen/isolation/out/leg0.csv').open()) if r['row']=='program']
def classify(r):
    letters=r['letters_full_run']
    if not letters:return 0
    if any(x!='p' for x in letters[:3]):return 1
    if any(x!='p' for x in letters):return 2
    return 3
diffs=[r for r in rows if int(r['recorded'])!=int(r['staged_class'])]
letter_diffs=[dict(r,independent_class=classify(r)) for r in rows if int(r['recorded'])!=classify(r)]
out={'compared':len(rows),'same':len(rows)-len(diffs),'class_differences':diffs,'differences_with_timeout':sum('t' in r['letters_full_run'] for r in diffs),'differences_without_timeout':sum('t' not in r['letters_full_run'] for r in diffs),'programs_with_timeout_letter':sum('t' in r['letters_full_run'] for r in rows),'letter_counts':dict(Counter(x for r in rows for x in r['letters_full_run'])),'full_vs_recorded_independent_differences':letter_diffs,'per_class':{str(c):{'compared':sum(int(r['recorded'])==c for r in rows),'same':sum(int(r['recorded'])==c and int(r['staged_class'])==c for r in rows)} for c in range(4)},'class0_kinds':dict(Counter(r['fresh_class0_kind'] for r in rows if int(r['recorded'])==0)),'historical_letters_supplied':sum(bool(r['alps_letters']) for r in rows)}
(O/'leg0_independent.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
