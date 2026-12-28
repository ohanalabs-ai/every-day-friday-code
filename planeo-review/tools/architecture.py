"""Generate the evidence inputs for the native Archify renderer from the reviewed pilot artifacts."""
from pathlib import Path
import json, sys, hashlib, subprocess, os, argparse
base=Path(__file__).resolve().parents[1]
intel=base/'intelligence'
ev=base/'evidence'
pin='4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87'
index=[]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def make(key,title,subtitle,files,data):
    data['schema_version']=1
    data['meta']={'title':title,'output':key+'.html','visual_preset':'signal-flow'}
    if data['diagram_type']=='sequence':data['meta']['viewBox']=[1120,660]
    f=intel/'src'/(key+'.json')
    f.write_text(json.dumps(data,indent=2)+'\n')
    index.append(dict(id=key,title=title,note=subtitle,kind=data['diagram_type'],source=sha(f),
                      evidence=[{'file':str(x.relative_to(base)),'sha256':sha(x)} for x in files]))
def component(key,kind,name,sub,x,y,change=None):
    a=dict(id=key,type=kind,label=name,sublabel=sub,pos=[x,y],size=[166,70])
    if change:a['change']=change
    return a
def edge(a,b,n,label='',**kwargs):
    r={'from':a,'to':b,'id':f'link-{n}',**kwargs}
    if label:r['label']=label
    return r
def chart(nodes,edges):return dict(diagram_type='architecture',components=nodes,connections=edges)
def sequence(names,messages):
    return dict(diagram_type='sequence',participants=[dict(id=i,label=t,type=k) for i,t,k in names],
                messages=[dict({'from':a,'to':b,'y':178+64*n,'label':l,'variant':v}) for n,(a,b,l,v) in enumerate(messages)])
def inputs():
    patch=ev/'alma/native.patch'
    text=patch.read_text()
    files={line.split(' b/')[-1].split('/')[-1] for line in text.splitlines() if line.startswith('diff --git a/desktop-native/')}
    required={'main.go','lg_page.go','planeo_state.go','planeo_brief.go','planeo_pages.go','planeo_view.go','planeo_desktop_test.go'}
    if files!=required or 'PlaneoLaunch' not in text or 'plLegionButton' not in text:raise ValueError('review the new PR before drawing it')
    make('desk','Planeo  /  Desktop architecture',
         'Alma owns the view. The private pilot record holds the roster and decisions. Herdr owns terminal lifetime. The Principal runs the local review kit. This is a curated code map, not an observed network trace.',
         [patch,ev/'alma/verified/native.txt'],chart([
         component('person','external','Engineer','Human decision',48,239),
         component('alma','frontend','Alma Legion','Native Go desk',314,239),
         component('store','database','Local state','Roster and notes',600,56),
         component('hc','backend','Herdr Core','Named sessions',600,239),
         component('methods','backend','Principal','Scoped review',600,422),
         component('roles','external','Role shells','11 seats · 16 trees',886,239),
         component('proof','security','Receipts','Independent verify',886,422)],
         [edge('person','alma',1,'review'),edge('alma','store',2,'save',fromSide='top',toSide='left'),edge('alma','hc',3,'check seat'),edge('alma','methods',4,'fixture',fromSide='bottom',toSide='left'),edge('hc','roles',5,'attach'),edge('methods','proof',6,'sign')]))
    make('pr','Alma PR 1  /  Native changes',
         'At 2741853 two existing entry points reach a new pilot. Five Go files were added. The desktop slice adds 1,611 lines. Tests exercise the view and the two ticket paths. This review excludes the bundled kit and screenshots.',
         [patch],chart([
         component('entry','external','main.go','CLI flag',48,78,'modified'),
         component('legion','external','lg_page.go','Legion button',48,320,'modified'),
         component('state','backend','Pilot state','planeo_state.go',318,198,'added'),
         component('view','frontend','Workspace','planeo_view.go',604,198,'added'),
         component('brief','frontend','Briefing','planeo_brief.go',886,78,'added'),
         component('panels','frontend','Panels','planeo_pages.go',886,320,'added'),
         component('tests','security','Native tests','Desktop test file',605,440,'added')],
         [edge('entry','state',1,fromSide='right',toSide='top'),edge('legion','state',2,fromSide='right',toSide='bottom'),edge('state','view',3,'render'),edge('view','brief',4,fromSide='top',toSide='left'),edge('view','panels',5,fromSide='right',toSide='left'),edge('tests','view',6,'exercise',variant='dashed')]))
    impact=ev/'labs/evidence/migration/impact.json'
    sample=json.loads(impact.read_text())
    if sample['caller_to_dependency']!=sample['comparison']['graphify']['calls'] or len(sample['affected'])!=3:raise ValueError('impact evidence changed')
    paths=sample['changed']+[item['path'] for item in sample['affected']]
    make('impact','Change impact  /  Invoice signature',
         'The static import graph and the recorded Graphify paths agree on three incoming dependencies. Follow the arrows from the test toward the changed signer. Recheck generated code, runtime dispatch and non-Python callers separately.',
         [impact],chart([component('file'+str(i),kind,paths[i],sub,70+245*(3-i),162,'modified' if i==0 else None) for i,(kind,sub) in enumerate([('security','Changed file'),('backend','Direct caller'),('backend','Two hops'),('external','Test · three hops')])],
         [edge('file'+str(paths.index(a)),'file'+str(paths.index(b)),i,'imports') for i,(a,b) in enumerate(sample['caller_to_dependency'])]))
    issue=ev/'labs/planeo/FINDINGS.md'
    if 'window manager client unauthorized' not in issue.read_text():raise ValueError('requires observed symptom')
    make('bug','Bug  /  Terminal access across profiles',
         'Observed symptom from the Compozy run. A Boutique terminal opened from the aggregate view failed while Vote was active. Selecting the owning profile worked. The underlying cause still requires diagnosis.',
         [issue,ev/'labs/screenshots/11-cross-profile-error.png'],sequence([
         ('operator','Operator','external'),('all','Aggregate view','frontend'),('vote','Vote profile','backend'),('shop','Boutique profile','backend')],
         [('operator','all','Open Boutique shell','emphasis'),('all','vote','Vote still active','default'),('vote','all','Unauthorized','return'),('all','operator','Show error','return'),('operator','shop','Select owning profile','emphasis'),('operator','shop','Open terminal again','default'),('shop','operator','Terminal available','return')]))
    log=ev/'labs/evidence/vote/events.jsonl'
    rows=[json.loads(s) for s in log.read_text().splitlines()]
    if len(rows)!=8 or any(r['ticket']!='VOTE-18' for r in rows) or rows[-1]['tool']!='handoff':raise ValueError('trace mismatch')
    staff=[(i,r['actor'].split('/')[-1],r['tool']) for i,r in enumerate(rows,1) if r['tool'].startswith('review-')]
    messages=[('human','principal','Review VOTE-18','emphasis')]
    for i,role,tool in staff:messages.append(('principal',role,str(i)+' · '+tool,'default'))
    messages.extend([('principal','human','7 · Join the evidence','return'),('principal','human','8 · Hold for human review','emphasis')])
    make('handoff','VOTE-18  /  Specialist review',
         'Condensed from eight archived events. The two checkpoints are omitted, and the operator is shown for context. A synthetic workload signal cannot establish release identity. Review the digest and build provenance before any release.',
         [log],sequence([('human','Reviewer','external'),('principal','Principal','backend'),('k8s','Kubernetes','cloud'),('docker','Docker','backend'),('github','GitHub','external')],messages))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo',type=Path)
    args=p.parse_args()
    repo=args.repo.resolve()
    if subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'],text=True).strip()!=pin or subprocess.check_output(['git','-C',repo,'status','--porcelain']).strip():sys.exit('Use a clean, pinned Archify checkout')
    inputs()
    for r in index:
        inp=intel/'src'/(r['id']+'.json')
        path=intel/'views'/(r['id']+'.html')
        for action in ('validate','render'):
            cmd=['node',repo/'archify/bin/archify.mjs',action,r['kind'],inp]
            if action=='render':cmd.append(path)
            subprocess.run(cmd,check=True,cwd=intel,env={'PATH':os.environ['PATH'],'HOME':os.environ['HOME']})
        r['html']=sha(path)
    (intel/'index.json').write_text(json.dumps(index,indent=2)+'\n')
    (intel/'index.js').write_text('window.diagrams='+json.dumps(index)+';\n')
if __name__=='__main__':main()
