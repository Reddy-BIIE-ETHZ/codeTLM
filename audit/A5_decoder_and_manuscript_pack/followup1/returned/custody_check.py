"""Read-only verification of the two supplied hash manifests and frozen exports."""
import hashlib,json,subprocess
from pathlib import Path
BASE=Path('<WORKSPACE>/audit_workspace_A5_followup1')
OUT=Path(__file__).resolve().parent
rows=[]
for name,root in [('HASHES.txt',BASE/'bundle'),('HASHES_SCRIPTS.txt',BASE/'repo')]:
    for line_no,line in enumerate((BASE/'bundle'/name).read_text().splitlines(),1):
        expected,rel=line.split(None,1);rel=rel.lstrip('*');p=root/rel
        assert not {'pilot','withheld'}.intersection(p.parts)
        h=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
        rows.append(dict(manifest=name,line=line_no,path=rel,expected=expected,found=h.hexdigest(),match=expected==h.hexdigest()))
(OUT/'custody_hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
verification=subprocess.run(['git','-C',str(OUT/'history.git'),'bundle','verify',str(BASE/'repo.bundle')],capture_output=True,text=True)
(OUT/'bundle_verify.log').write_text(verification.stdout+verification.stderr)
print(json.dumps({name:{'entries':sum(r['manifest']==name for r in rows),'mismatches':sum(r['manifest']==name and not r['match'] for r in rows)} for name in ['HASHES.txt','HASHES_SCRIPTS.txt']}))
assert all(r['match'] for r in rows) and verification.returncode==0
