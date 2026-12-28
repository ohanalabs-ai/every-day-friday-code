"""Rebuild the searchable catalog from the two frozen public Herdr gallery snapshots."""
from pathlib import Path
from urllib.parse import quote
from datetime import datetime
import csv, json, math, re, hashlib
base=Path(__file__).resolve().parents[1]/'catalog'
patterns={
'Crew & tasks':r'kanban|board|orchestrat|crew|swarm|delegat|workflow|task graph|agents as cards|team of|multi.agent|software factory',
'Code review':r'pull request|\bPRs?\b|code review|github|merge request|gitlab|CI run|worktrees?',
'Voice & mobile':r'voice|microphone|dictation|speech|audio|video|phone|tablet|webrtc|meeting|mobile|tavus',
'Tools & skills':r'\bMCP\b|skillshare|skills?|tool servers?|plugin manager|harness',
'Security':r'\bCVE|vulnerab|approval|permission|policy|audit|redact|receipt|attest|provenance|security|guardrail|read.only',
'Nodes & clusters':r'kubernetes|kubectl|\bk8s\b|sandbox|tailscale|remote machine|kagent|gvisor|microvm|\bSSH\b|devcontainer|docker',
'Memory & context':r'knowledge|memor(y|ies)|notes|graphify|hindsight|neo4j|knowledge graph|rekorda|\bOKF\b|transcript|runbook',
'Desktop':r'terminal|browser|dashboard|inbox|workspace|tab group|cockpit|command cent(er|re)|status array|preview|pane layout',
'Model operations':r'cost|quota|usage|provider|token|bedrock|vertex|azure|rate limit|observability|telemetry'}
leads={
'cba8c2ef26b767e8':(5,'Start with the Cockpit layout to align each agent with ticket, PR and CI. Check what the companion CLI reads. Reuse the information design in Alma.'),
'81d314a94b7e8224':(5,'Board links an agent card to a live terminal. Use this to test blocked work against the ticket board. Agent status and ticket status differ.'),
'6b428f1f7f37277c':(5,'Mission is a useful cross-crew triage pattern. Restrict the CTO view to approved aggregates.'),
'ef881f60c8c5c140':(5,'Skillshare inventories project and global MCP, skills and hooks. Test with a throwaway home, pin revisions and disable global sync.'),
'39d0c2d627e4a649':(5,'Sheepdog is the voice handoff to test first. Start CLI-off, obtain consent and isolate each crew daemon. No paid call was tested.'),
'7afa84d1b320a1d8':(5,'Orchestration has Claude lanes and seat skill choices. Inspect transcript reads, broad write access and automatic permissions. Test Codex separately.'),
'd05fa380fedbc713':(5,'Use the PR inbox split for waiting on me versus waiting on others. Restrict GitHub access to read-only pilot repos.'),
'768047da3129a13c':(5,'Review Tailscale machine discovery as a node picker. Allow only approved devices and require short-lived pairing. Disable LAN enumeration.'),
'f4017c6f57fbf09d':(3,'Related Tailscale machine picker. Compare this repository to the other Umupa entry before choosing one.'),
'b845765ae168ca30':(4,'Borrow the manual Codex approval interaction only. Block timers and automated responses. Bind each decision to the exact request.'),
'0fac47ee3f6be2a7':(4,'Sheepdog factory decomposes a goal and describes automatic merges. Keep human signoff authoritative and disable automatic merging.'),
'83e28f157374a9d9':(4,'Wide Kubernetes browser. Restrict to namespace-scoped read permissions, hide secrets and redact logs.'),
'f62d29f367d09042':(4,'Narrower Kubernetes browser for logs and workloads. Test with a disposable kind context, no production kubeconfig.'),
'eeb3e54386179036':(4,'Consider the existing-results view for defensive evidence. Keep execution disabled and review report provenance.'),
'884138110a8d45c5':(3,'Compare per-agent microVM isolation with the intended gVisor pod contract. Verify mount and egress policy.'),
'781a82ae89bd543b':(3,'Call is a visual analogy for agent attention. It provides no evidence of actual media or Tavus.'),
'9d404bd4f3e31625':(3,'Study thumb targets and terminal legibility. A phone layout alone does not establish mobile app delivery.'),
'c55bc6c80b9ddc6c':(3,'Inspect risk-grouped diffs and architecture context. Check source egress and evidence links before sharing any code.'),
'a8a0be2b01924dbc':(4,'Evaluate focused review beside a live terminal. Require a clean checkout and explicit human approval.'),
'a89a263196ac6736':(4,'Browser view candidate. Check per-workspace cookie isolation, navigation restrictions and localhost origins.')}
fetched={r['src']:r for r in json.loads((base/'reviewed.json').read_text())}
studio=json.loads((base.parent/'studio/layouts.js').read_text().removeprefix('window.presets=').rstrip(';\n'))
for item in studio:
    rel=(item['path']+'/' if item['path'] else '')+'RECIPE.md'
    key=f"https://raw.githubusercontent.com/{item['repo']}/{item['commit']}/{rel}"
    fetched[key]=dict(digest=item['recipe'],file='layout-'+item['id'])
rows=[]
for kind in ('mods','layouts'):
    d=json.loads((base/(kind+'.json')).read_text())
    now=datetime.fromisoformat(d['generatedAt'])
    for a in d[kind]:
        name,repo,sha,path=a['name'],a['fullName'],a['headCommit'],a['path'].strip('/')
        assert re.fullmatch(r'[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+',repo) and re.fullmatch('[a-f0-9]{40}(?:[a-f0-9]{24})?',sha)
        rel=(path+'/' if path else '')+'RECIPE.md'
        rid=hashlib.sha256((kind+repo+'/'+rel).encode()).hexdigest()[:14]
        record=fetched.get(f'https://raw.githubusercontent.com/{repo}/{sha}/{rel}',{})
        priority,note=leads.get(record.get('file'),(0,''))
        desc=a.get('blurb') or ''
        text=name+' '+desc
        tags=[k for k,v in patterns.items() if re.search(v,text,re.I)]
        age=max(0,(now-datetime.fromisoformat(a['pushedAt'])).days)
        flags=[]
        for key,pat in [('Execution',r'\b(run|exec|launch|install|shell|command|script)\w*\b'),('Writes',r'\b(merge|delete|deploy|edit|sync|write|approve|push)\w*\b'),('Credentials',r'login|token|credential|ssh|api key|secret'),('Network',r'cloud|remote|server|network|webhook|tailscale')]:
            if re.search(pat,text,re.I):flags.append(key)
        points=[min(30,10*len(tags)),10*int('Security' in tags),10 if age<=30 else 6 if age<=90 else 2 if age<=180 else 0,
                min(8,int(2*math.log2(1+a['stars']))),int(a['hasPreview'])*4,4*int(len(sha)==40),int(bool(record))*9,priority*5]
        rows.append(dict(id=rid,type=kind[:-1],name=name,repo=repo,blurb=desc,stars=a['stars'],date=a['pushedAt'][:10],
              url='https://github.com/'+repo+'/blob/'+(sha if len(sha)==40 else quote(a['defaultBranch']))+'/'+quote(rel,safe='/'),tags=tags,flags=flags,
              preview=a.get('previewUrl','') if re.fullmatch(r'https://assets\.herdr\.dev/previews/[a-f0-9]+\.png',a.get('previewUrl') or '') else '',score=sum(points),points=points,note=note,priority=priority,review=record.get('digest','')))
assert len(set(x['id'] for x in rows))==len(rows)
assert sum(bool(x['review']) for x in rows)==len(fetched)
rows.sort(key=lambda a:(-a['score'],-a['priority'],a['repo'],a['name']))
(base/'gallery.js').write_text('window.gallery='+json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
def export(path,kind=''):
  with (base/path).open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n',quoting=csv.QUOTE_ALL)
    fields='score type name repo tags flags date stars priority note url review preview blurb'.split()
    w.writerow(fields)
    for r in rows:
        if kind and kind!=r["type"]:continue
        def safe(k):
            s=', '.join(r[k]) if isinstance(r[k],list) else str(r[k])
            return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s
        w.writerow([safe(k) for k in fields])
export('ranking.csv')
export('all-layouts.csv','layout')
export('all-mods.csv','mod')
print(len(rows),'entries',len(fetched),'recipe digests',len(leads),'recommendations')
for r in rows[:8]:print(r['score'],r['name'])
