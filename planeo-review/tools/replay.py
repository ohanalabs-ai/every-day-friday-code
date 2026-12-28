"""Exercise the same program and two tickets included in each candidate review."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import sys

kit=Path(__file__).resolve().parents[1]/"evidence/labs"
methods=kit/"planeo/methods"
python=os.environ.get("PLANEO_PY",sys.executable)
os.umask(0o077)
def run(*args, expected=0):
    p=subprocess.run([python,"-B","-E","-s",*args],cwd=kit,capture_output=True,text=True,timeout=120)
    if p.returncode!=expected:
        sys.exit((p.stderr+p.stdout)[-600:])
    return p

for suite in ["methods/test_methods.py","security/test_review.py"] + (["receipts/test_receipts.py"] if "PLANEO_PY" in os.environ else []):
    test=run(kit/"planeo"/suite)
    print(suite, [s.split(' in ')[0] for s in test.stderr.splitlines() if s.startswith('Ran ')], "PASS")
with tempfile.TemporaryDirectory() as temp:
    for case,ticket in [('vote','VOTE-18'),('shop','SHOP-42')]:
        for method in ('auto','single','fixed','parallel','sequence','handoff','supervisor','network','debate','critique','approval','router'):
            dest=Path(temp)/(case+method)
            args=[methods/'run.py','--job',methods/'cases'/(case+'.json'),'--method',method,'--transport','stub','--friday',kit/'friday-input','--out',dest]
            if method=='approval':
                p=run(*args,expected=1)
                if 'acknowledgement required' not in p.stderr: raise RuntimeError("consent check failed")
                args.append('--confirm')
            result=json.loads(run(*args).stdout)
            events=[json.loads(line) for line in (dest/'events.jsonl').read_text().splitlines()]
            if result['status']!='awaiting_human' or len(events)!=result['events'] or not all(v['ticket']==ticket for v in events):
                sys.exit('unexpected scope or outcome')
            print(ticket,method, result['events'],'events | human pending')
    run(methods/'run.py','--job',methods/'cases/gap.json',expected=2)
    print('PASS | 24 local A2A stub runs | 2 consent controls | missing role blocked | no live model or cluster')
