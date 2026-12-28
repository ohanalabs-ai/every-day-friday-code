from pathlib import Path
import hashlib, json
base=Path(__file__).resolve().parents[1]
root=base/'evidence'
rows={}
subjects=['Boards','Ownership','Confirmation','Shell','Legion','Work plan','Human review','Workspaces','Memory','OKF','Graph','Security','Migration','Impact','Receipts','Tools','Routes','Voice','Video','CTO','Boutique','Boutique plan','Watcher','Scripted approval','Codex sign-in','Claude connection error']
for p in sorted(root.rglob('*.png'),key=lambda p:('extras' in p.parts,str(p))):
    path=p.relative_to(base).as_posix()
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if digest in rows:
        rows[digest]['aliases'].append(path)
        continue
    product='Alma' if 'alma' in p.parts else 'Compozy' if 'compozy' in p.parts or 'labs' in p.parts else 'Friday'
    title=p.stem.removeprefix('planeo-tools-').removeprefix('friday-').replace('-',' ').title()
    if 'extras' in p.parts:
        label='Exploration'
        caption='Earlier setup or navigation capture. May show a failed or incomplete run.'
    elif product=='Alma':
        k=int(p.name[:2])
        title=subjects[k-1]
        label='Native pilot'
        caption='Native MyGo test using synthetic release evidence and a real Herdr shell.'
        if k in [6,22]:caption='Scoped Principal review via local A2A stub. The combined signatures were checked.'
        if k in [10,11,12,13,14,15,16,17]:caption='Local evidence perspective. Includes samples and projections. No live enterprise connection.'
        if k in [18,19]:caption='Handoff UI. The test did not call a voice model or join a video meeting.'
        if k==23:label='Watcher';caption='Sheepdog loopback watcher detected a stopped Codex child. No live voice.'
        if k==24:label='Simulation';caption='Sheepdog scripted approval demo on a separate listener.'
        if k>=25:label='CLI startup';caption='Real unauthenticated agent terminal. Codex reached sign-in. Claude ended on a provider connection error.'
    elif product=='Compozy':
        title=title[3:]
        label='Native baseline'
        caption='Compozy desktop in browser mode. Real local sessions with scripted ACP replies.'
    elif 'screens-offline' in p.parts:
        label='Offline replay';caption='Friday fixture replay with external services disabled.'
    elif p.stem.startswith(('terminal','activity','a2a','human-terminal')):
        label='Local pilot';caption='Friday local harness experiment. Provider markers describe routing. No paid account was used.'
    else:
        label='Workflow replay';caption='Friday planning or evidence UI using sample workflow data. No PR was sent.'
    rows[digest]=dict(product=product,path=path,title=title,label=label,caption=caption,aliases=[],sha=digest)
items=list(rows.values())
(base/'screens.js').write_text('window.shots='+json.dumps(items,ensure_ascii=False).replace('<','\\u003c')+';\n')
lines=['# Screenshot index','','See the [decision guide](../README.md) for launch instructions and the limits of the evidence. Each unique image is listed once. Exact duplicates are also kept at the alternate paths.']
for key in ['Alma','Friday','Compozy']:
    group=[x for x in items if x['product']==key]
    lines+=['',f'## {key} · {len(group)} unique screenshots','']
    for r in group:
        line='- ['+r['title']+']('+r['path'][9:]+') · '+r['label']
        for alt in r['aliases']:line+=' · [duplicate]('+alt[9:]+')'
        lines.append(line)
(root/'README.md').write_text('\n'.join(lines)+'\n')
print({n:sum(x['product']==n for x in items) for n in ['Alma','Friday','Compozy']})
