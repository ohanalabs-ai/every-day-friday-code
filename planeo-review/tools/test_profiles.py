import json
from pathlib import Path
import sys,os,tomllib,subprocess,tempfile
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/'pilot'
    subprocess.run([sys.executable,Path(__file__).with_name('profiles.py'),out],check=True)
    for d,ticket,other in [('demo-website','VOTE-18','SHOP-42'),('demo-presentation','SHOP-42','VOTE-18')]:
        cwd=out/d
        servers=json.loads((cwd/'.mcp.json').read_text())['mcpServers']
        assert servers==tomllib.loads((cwd/'codex.toml').read_text())['mcp_servers']
        assert set(servers)=={'search','github','kubernetes','principal'}
        for name,s in servers.items():
            def rpc(i,t):
                params={'name':'review_ticket' if name=='principal' else name+'_evidence','arguments':{'ticket':t}}
                if name=='principal':params['arguments']['method']='auto'
                return json.dumps(dict(jsonrpc='2.0',id=i,method='tools/call',params=params))
            body=rpc(1,ticket)+'\n'+rpc(2,other)+'\n'
            p=subprocess.run([s['command'],*s['args']],cwd=cwd,input=body,capture_output=True,text=True,check=True,
                             env={'HOME':tmp,'PATH':os.environ['PATH']},timeout=60)
            ok,bad=map(json.loads,p.stdout.splitlines())
            assert ticket in ok['result']['content'][0]['text'] and 'error' in bad
        print(d,'PASS | Claude/Friday JSON matches Codex TOML | four fixture calls | four cross-crew denials')
