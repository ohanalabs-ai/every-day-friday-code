"""Build the static customer trial metadata from pinned upstream Herdr files. No mods execute."""
import argparse,json,re,hashlib,shutil,subprocess
from pathlib import Path
base=Path(__file__).resolve().parents[1]
out=base/'studio'
# task, oversight, worktrees, visual briefing, low motion, density, review effort
notes={
'agent-hq':([4,5,4,3,4,5,3],'Lead a crew','Departments, projects and role-aware terminals share a stage with a dependency map.','Trace a blocked child to its lead. Verify project data and quota sources stay scoped.'),
'corral':([5,4,5,2,5,4,3],'Deliver a ticket','Task cards connect Claude and Codex activity to a worktree, PR and Jira links.','Move a task and resume its terminal. Confirm a move never approves a PR or triggers a merge.'),
'control-tower':([2,5,3,3,2,4,2],'Triage interruptions','Four status lanes make blocked agents distinct from working, completed and idle agents.','Identify the oldest blocker with motion reduced. Compare against a flat attention list.'),
'main-mine':([3,4,5,1,5,5,3],'Operate multiple nodes','Groups projects by machine with resource, branch and port context. A waiting child can surface its parent.','Find the correct worktree on a second node. Minimize disclosure of machine names, paths and ports.'),
'office':([3,4,3,5,2,3,3],'Present a crew','A 3D office shows working agents and opens their terminals. The HUD includes GitHub and quota context.','Time desk-to-terminal navigation. Verify read-only repository grants and accessibility away from the animation.'),
'office-full':([2,3,2,5,1,2,2],'Walk through a team','Each space has its own desk group. A dog named Waffles already lives in the pixel office.','Check hand-raise visibility, keyboard navigation and the distinction between local and remote sessions.'),
'afterhours':([2,3,4,4,1,4,5],'Try an animated header','The horizontal spectrum, smart folders, tabs, file changes and status bar are independent design ideas.','Test a status-driven version without audio. Review the separate system-audio helper and permissions before enabling it.'),
'orrery':([1,4,2,5,1,2,2],'Show urgency','Blocked work moves inward. Selecting a planet displays its tab’s terminals beside the system.','Measure time to the correct agent at 5 and 25 seats. Provide a text alternative for motion and color.'),
'darkroom':([1,4,2,4,2,2,2],'See review state','Developing, waiting and finished agents use distinct work areas. Select a print to inspect its terminal.','Can an operator recover a finished session and spot a blocked one without relying on color?'),
'nostromo':([2,3,3,5,1,3,4],'Map cross-space activity','Spaces, agents and signals occupy the navigation view while terminals remain visible.','Review reuse terms, visual density, inspector access and network permissions. Preview linked at source only.')}
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('cache',type=Path,help='directory for pinned recipes and layouts')
a.add_argument('--fetch',action='store_true',help='retrieve missing source documents and previews over HTTPS')
args=a.parse_args()
entries=json.loads((base/'catalog/layouts.json').read_text())['layouts']
ids={'rocalto/herdr-office','lcalmsky/herdr-control-tower','dogancanyildiz/herdr-agent-hq','Skaanning/officetime','iampedii/afterhours','no-complect/herdr-nostromo','martinkozle/herdr-corral','jwu/herdr-sidebar-mods'}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records=[]
for item in entries:
    repo,rev,path=item['fullName'],item['headCommit'],item['path']
    if repo not in ids and not(repo=='isaacin42/herdr-layouts' and path in ['orrery','darkroom']):continue
    slug=Path(item['layoutFiles'][0]).stem
    name='afterhours' if slug=='afterhours-folders' else slug
    values,title,desc,question=notes[name]
    folder=args.cache/slug
    folder.mkdir(exist_ok=True,parents=True)
    def source(file):
        assert '..' not in file and not file.startswith('/')
        local=folder/Path(file).name
        if not local.exists() and args.fetch:
            url=item['previewUrl'] if file=='preview.png' else f'https://raw.githubusercontent.com/{repo}/{rev}/{file}'
            assert url.startswith(('https://assets.herdr.dev/','https://raw.githubusercontent.com/'))
            subprocess.run(['curl','-fsS','--max-time','30',url,'-o',local],check=True)
        return local
    recipe=source((path+'/' if path else '')+'RECIPE.md')
    docs=[]
    for file in item['layoutFiles']:
        f=source(file)
        obj=json.loads(f.read_text())
        if obj['type'] not in ('row','column') or not obj.get('children'):raise RuntimeError('review layout format')
        mods=sorted(set(re.findall(r'"mod":\s*"([^"]+)"',f.read_text())))
        docs.append(dict(name=f.stem,sha=digest(f),mods=mods,file=file))
    shot=source('preview.png')
    img=''
    if name!='nostromo':
        license=source('LICENSE')
        if not any(s in license.read_text()[:100] for s in ('Apache License','MIT License')):raise RuntimeError('review license')
        img='studio/'+name+'.png'
        shutil.copyfile(shot,base/img)
        shutil.copyfile(license,out/(name+'-LICENSE.txt'))
    records.append(dict(id=name,name=item['name'],repo=repo,commit=rev,path=path,files=docs,preview=img,url=item['previewUrl'],digest=digest(shot),recipe=digest(recipe),scores=values,title=title,desc=desc,question=question))
assert len(records)==10 and sum(len(r['files']) for r in records)==12
records.sort(key=lambda r:list(notes).index(r['id']))
(out/'layouts.js').write_text('window.presets='+json.dumps(records,ensure_ascii=False).replace('<','\\u003c')+';\n')
print('PASS | 10 layout recipes | 12 parsed layout files | 9 attributed local previews | 1 external preview')
for r in records:print(r['repo'],','.join(f['name'] for f in r['files']),r['commit'])
