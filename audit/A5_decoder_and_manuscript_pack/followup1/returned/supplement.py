"""Independent costs, coverage curves, comparison arithmetic and rerun diffs."""
from decimal import Decimal
from pathlib import Path
import json,statistics
O=Path(__file__).resolve().parent
BASE=Path('<WORKSPACE>/audit_workspace_A5_followup1')
B,R=BASE/'bundle',BASE/'repo'
m=json.loads((O/'independent_metrics.json').read_text())
done=[json.loads(p.read_text()) for p in sorted((B/'fu1/qwen_match/done').glob('*.json'))]
gpu=sum((Decimal(str(d['gpu_seconds'])) for d in done),Decimal(0));n=sum(d['samples'] for d in done)
qcost=gpu/n;dcost=Decimal('0.00437')
dp=m['arms']['decoder-A-27.6M-r0']['mean']
qa=m['arms']['qwen2.5-coder-7b-matched']
qpk=lambda k:qa[f'pass@{k}_population']['value']
dpk=lambda k:dp[f'pass@{k}_population']
curves=[]
for arm,ks,cost in [('qwen',[1,4,16,100],qcost),('decoder',[1,4,16,100,1000],dcost)]:
    for k in ks:curves.append({'arm':arm,'k':k,'gpu_seconds':str(cost*k),'pass_population':qpk(k) if arm=='qwen' else dpk(k)})
table=json.loads((O/'frontier/results.json').read_text())['table']
out={'qwen_busy_seconds':str(gpu),'qwen_cost_per_sample':str(qcost),'decoder_log_cost_unrounded':str(Decimal(502)/115000),'decoder_cost_adopted':str(dcost),
'decoder_cost_per_hit':float(dcost)/dpk(1),'qwen_cost_per_hit':float(qcost)/qpk(1),
'matched_per_hit_ratio':(float(qcost)/qpk(1))/(float(dcost)/dpk(1)),
'table_qwen_cost_per_hit':table['qwen7b']['gpu_s_per_sample']/table['qwen7b']['pass@1'],
'table_qwen_per_hit_ratio':(table['qwen7b']['gpu_s_per_sample']/table['qwen7b']['pass@1'])/(float(dcost)/dpk(1)),
'curves':curves,'coverage_ratio_q4_d1000':qpk(4)/dpk(1000),
'matched_vs_table_pass1_abs_difference':abs(qpk(1)-table['qwen7b']['pass@1']),
'matched_vs_table_pass16_abs_difference':abs(qpk(16)-table['qwen7b']['pass@16']),
'matched_sample_cost_ratio':float(qcost)/float(dcost),'table_sample_cost_ratio':table['qwen7b']['gpu_s_per_sample']/float(dcost),
'weighting_ratios':{'decoder_pass100_equal_over_population':dp['pass@100_equal']/dp['pass@100_population'],'qwen_pass1_equal_over_population':qa['pass@1_equal']['value']/qa['pass@1_population']['value']},
'reruns':{'fig9_exact_json_equal':json.loads((O/'rerun_fig9.json').read_text())==json.loads((R/'results/gate31/scaling/fig9_numbers.json').read_text()),'llm_exact_json_equal':json.loads((O/'rerun_llm.json').read_text())==json.loads((R/'results/gate31/scaling/llm_comparison.json').read_text())}}
fc=json.loads((O/'rerun_frontier.json').read_text());ref=json.loads((R/'results/gate31/scaling/frontier_comparison.json').read_text())
out['reruns']['frontier_committed_arms_exact_json_equal']=fc['share']==ref['share'] and all(fc['arms'][k]==v for k,v in ref['arms'].items())
(O/'supplement.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
