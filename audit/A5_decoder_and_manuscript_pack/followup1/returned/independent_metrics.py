"""Independent implementation from items_followup1 Terms; no study scripts imported.

Authored before reading p8_fig9_numbers.py or p8_frontier_compare.py.
Uses integer binomial coefficients, rather than the committed product estimator.
"""
import csv, json, math, statistics
from pathlib import Path
from collections import Counter
from functools import lru_cache
import numpy as np

BASE = Path('<WORKSPACE>/audit_workspace_A5_followup1')
B, R = BASE/'bundle', BASE/'repo'
OUT = Path(__file__).resolve().parent
STRATA = ['easy','medium','hard','unsolved']
E = json.loads((R/'results/gate31/scaling/E_strata.json').read_text())
def stratum(c):
    return 'easy' if c>40 else 'medium' if c>=14 else 'hard' if c>=1 else 'unsolved'
problems = list(csv.DictReader((B/'tables/problems.csv').open()))
held = [p for p in problems if p['role_v2']=='heldout']
counts = Counter(stratum(int(p['n_passing_programs'])) for p in held)
weights = {s: counts[s]/len(held) for s in STRATA}
pmap = {p['uid']:p for p in held}
assert len(set(sum([E[s] for s in STRATA], [])))==460
assert all(stratum(int(pmap[u]['n_passing_programs']))==s for s in STRATA for u in E[s])
rng = np.random.default_rng(0)
draws = {s:[] for s in STRATA}
for _ in range(1000):
    for s in STRATA:
        draws[s].append(rng.integers(0,len(E[s]),len(E[s])))
draws = {s:np.asarray(v) for s,v in draws.items()}

@lru_cache(None)
def pk(n,c,k):
    assert 0<=c<=n and 1<=k<=n
    return 1.0 if n-c<k else 1-math.comb(n-c,k)/math.comb(n,k)

def read_verdicts(path):
    rows=[json.loads(x) for x in path.open()]
    assert len(rows)==460 and len({x['uid'] for x in rows})==460
    assert {x['uid'] for x in rows}==set(sum([E[s] for s in STRATA],[]))
    return {x['uid']:x['cls'] for x in rows}

def metrics(path,ks,bootstrap=True):
    cls=read_verdicts(path)
    ns={len(c) for c in cls.values()}; assert len(ns)==1
    out={'n_samples':next(iter(ns)), 'problems_with_hit':sum(3 in c for c in cls.values()),
         'hit_samples':sum(c.count(3) for c in cls.values())}
    for k in ks:
        a={s:np.array([pk(len(cls[u]),cls[u].count(3),k) for u in E[s]]) for s in STRATA}
        means={s:float(a[s].mean()) for s in STRATA}
        out[f'pass@{k}_by_stratum']=means
        for label,w in [('population',weights),('equal',{s:0.25 for s in STRATA})]:
            cell={'value':sum(w[s]*means[s] for s in STRATA)}
            if bootstrap:
                samples=sum(w[s]*a[s][draws[s]].mean(axis=1) for s in STRATA)
                cell.update(zip(['lo','hi'], map(float,np.percentile(samples,[2.5,97.5]))))
            out[f'pass@{k}_{label}']=cell
    return out

arms={
 'sonnet-5.5': metrics(B/'fu1/frontier/verdicts/sonnet/verdicts_s0.jsonl',[1,4,16]),
 'opus-5.5': metrics(B/'fu1/frontier/verdicts/opus/verdicts_s0.jsonl',[1,4,16]),
 'qwen2.5-coder-7b-matched': metrics(B/'fu1/qwen_match/verdicts_qwen7b_s0.jsonl',[1,4,16,100]),
}
decoder={str(i):metrics(B/f'p8scaling/verdicts/r0/verdicts_s{i}.jsonl',[1,4,16,100,1000]) for i in range(3)}
arms['decoder-A-27.6M-r0']={'seeds':decoder,'mean':{f'pass@{k}_{w}':statistics.mean(d[f'pass@{k}_{w}']['value'] for d in decoder.values()) for k in [1,4,16,100,1000] for w in ['population','equal']}}
scaling=[]
for d in sorted((B/'p8scaling/verdicts').iterdir()):
    seeds=[metrics(d/f'verdicts_s{i}.jsonl',[100],False)['pass@100_equal']['value'] for i in range(3)]
    scaling.append({'arm':d.name,'seeds':seeds,'mean':statistics.mean(seeds),'sd':statistics.stdev(seeds)})

expected=json.loads((R/'results/gate31/scaling/fig9_numbers.json').read_text())
diffs=[]
def compare(a,b,path):
    if isinstance(a,dict):
        for k,v in a.items():
            if k not in b:
                if k!='mean':diffs.append({'path':path+'/'+k,'missing':True})
            else:compare(v,b[k],path+'/'+k)
    elif isinstance(a,(int,float)):
        diffs.append({'path':path,'independent':a,'committed':b,'abs_delta':abs(a-b)})
compare(arms,expected['arms'],'arms')
grid=json.loads((R/'results/gate31/scaling/partB_size_axis.json').read_text())
grid=grid['cells'] if isinstance(grid,dict) else grid
scaling_diffs=[]
byarm={x['arm']:x for x in scaling}
for row in grid:
    m=byarm[row['dir']]
    for k,v in [('pass@100',m['mean']),('pass@100_sd',m['sd'])]:
        scaling_diffs.append({'arm':row['dir'],'field':k,'independent':v,'committed':row[k],'abs_delta':abs(v-row[k])})
token_grid=json.loads((R/'results/gate31/scaling/partB_decoder_scaling.json').read_text())['rows']
for row in token_grid:
    arm='r0' if row['arm']=='f1' else 'rscale_'+row['arm']
    for k,v in [('pass@100',byarm[arm]['mean']),('pass@100_sd',byarm[arm]['sd'])]:
        scaling_diffs.append({'arm':arm,'file':'partB_decoder_scaling.json','field':k,'independent':v,'committed':row[k],'abs_delta':abs(v-row[k])})
result={'heldout_n':len(held),'heldout_counts':dict(counts),'weights':weights,'E_counts':{s:len(E[s]) for s in STRATA},'arms':arms,'scaling':scaling,'figure_comparisons':diffs,'scaling_comparisons':scaling_diffs}
(OUT/'independent_metrics.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'heldout_n':len(held),'heldout_counts':dict(counts),'weights':weights,'max_figure_delta':max(x.get('abs_delta',0) for x in diffs),'missing_figure_paths':[x for x in diffs if x.get('missing')],'max_scaling_delta':max(x['abs_delta'] for x in scaling_diffs),'scaling':scaling,'decoder_mean':arms['decoder-A-27.6M-r0']['mean']},indent=2))
