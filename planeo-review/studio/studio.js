// No account details. The optional layout interview is independent of the two desktop ballots.
const goals=['Finish a ticket','Watch a crew','Find a workspace','Brief a partner']
const motion=['Quiet','Some motion','Expressive']
const density=['Visual','Balanced','Dense']
const fitKey='planeo-layout-v1'
let fit={goal:1,motion:1,density:1,limit:true,choice:'',variant:'',answers:0}, diagram=0
try{
 const old=JSON.parse(localStorage.getItem(fitKey))
 if(old&&goals[old.goal]&&motion[old.motion]&&density[old.density]&&typeof old.limit==='boolean'&&(!old.choice||presets.some(x=>x.id===old.choice&&x.files.some(f=>f.name===old.variant))))fit=old
}catch{}
function ordered(){
 return presets.map(r=>{
 const [task,oversight,worktrees,story,quiet,focus,effort]=r.scores
 const affinity=5-Math.abs(quiet-[5,3,1][fit.motion])
 const content=5-Math.abs(focus-[1,3,5][fit.density])
 const workload=fit.limit?6-effort:5
 const total=10*r.scores[fit.goal]+4*affinity+4*content+2*workload
 return {...r,points:total,why:[r.scores[fit.goal]*10,affinity*4,content*4,workload*2]}
 }).sort((a,b)=>b.points-a.points||a.name.localeCompare(b.name))
}
const nominee=()=>gallery.find(g=>g.type==='layout'&&g.id===fit.nominee)
function layoutReport(){
 const other=nominee()
 const selected=presets.find(g=>g.id===fit.choice)
 const current=selected?.files.find(f=>f.name===fit.variant)
 return {purpose:'Layout preference only. No installation, permissions, terminal access or deployment.',goal:goals[fit.goal],movement:motion[fit.motion],detail:density[fit.density],preferFewerHelpers:fit.limit,
 chosen:selected?{repo:selected.repo,revision:selected.commit,layout:current.name,sha256:current.sha}:null,
 galleryNomination:other?{id:other.id,name:other.name,repo:other.repo,recipe:other.url,recipeSha256:other.review||null,requiresReview:true}:null,
 ranked:ordered().map(g=>({name:g.name,score:g.points,review:g.question})),intelligence:['desk','pr','impact','bug','handoff']}
}
const layoutImage=g=>window.presetImages?.[g.id]||g.preview
const upstream=g=>'https://github.com/'+g.repo+'/tree/'+g.commit+(g.path?'/'+g.path:'')
const nativeLabels={planeo:'Planeo activity · Vote',boutique:'Planeo activity · Boutique',main:'Herdr default',terminals:'Terminals', 'office-full':'Officetime',orrery:'Orrery',darkroom:'Darkroom'}
const nativeShot=id=>window.nativeExamples?.[id]||'herdr/screens/'+id+'.png'
function studio(){
 const list=ordered(),other=nominee()
 const current=list.find(g=>g.id===fit.choice)||list[0]
 const file=current.files.find(f=>f.name===fit.variant)||current.files[0]
 const choices=(a,arr,v)=>options(arr.map((x,i)=>[i,x]),'fit:'+a,v)
 return intro('Choose a workspace','Ask the customer three questions. The shortlist adapts to their answers. All ten visual candidates refer to Herdr App. Your choice is a preference, never an installation.',btn('allLayouts','Browse all 966 layouts →'))+
 `<div class="panel fit"><div><label>What comes first?</label>${choices('goal',goals,fit.goal)}</div><div><label>Preferred movement</label>${choices('motion',motion,fit.motion)}</div><div><label>How much detail?</label>${choices('density',density,fit.density)}</div>
 <div class="bar wide"><label class="row"><input id="minimal" type="checkbox" ${fit.limit?'checked':''}> Favor fewer additional helpers</label><div class="row">${btn('clearFit','New interview','plain')}${btn('saveFit','Export preference','dark')}</div></div></div>
 ${other?`<div class="panel bar"><div><span class="eyebrow">Extra gallery nomination · pending review</span><h3>${esc(other.name)}</h3><a href="${esc(other.url)}" target="_blank" rel="noreferrer">${esc(other.repo)} →</a><p>Included separately in your export. Check source, permissions and licensing before a trial.</p></div>${btn('unnominate','Remove nomination','mini')}</div>`:''}
 <div class="panel spot"><div class="feature-art">${current.preview?`<button class="shot" data-act="largeLayout:${current.id}"><img src="${layoutImage(current)}" alt="${esc(current.name)} upstream preview"></button>`:`<a href="${esc(current.url)}" target="_blank" rel="noreferrer">Open Nostromo’s original preview →</a>`}</div>
 <div><div class="bar"><span class="eyebrow">${fit.choice?'Your selection':'Suggested starting point'}</span>${tagHtml(current.points+' / 100 fit','pill')}</div>
 <h2>${esc(current.name)}</h2><p>${esc(current.desc)}</p><div class="desc">${esc(current.question)}</div>
 <div class="row">${current.files.map(f=>btn('selectLayout:'+current.id+':'+f.name,esc(f.name),fit.variant===f.name?'mini sel':'mini')).join('')}</div>
 <p class="muted">After installation and review, select by name in Herdr App</p>
 <code class="cli">herdr-app do layout.switch --name ${esc(file.name)}</code>
 <div class="row">${btn('selectLayout:'+current.id+':'+file.name,fit.choice===current.id?'Selected ✓':'Choose this layout','dark mini')}${btn('go:7','Archify evidence →','plain mini')}</div></div></div>
 <h2>From the Herdr test session</h2><p>Six layouts, two crew spaces, eight terminal IDs retained. These are captures of Herdr App 0.1.21 with real shells and simulated agent activity. In Darkroom the Pull control sends Enter. Disable it before a supervised trial.</p>
 <div class="grid">${Object.entries(nativeLabels).map(([key,name])=>`<div class="card"><button class="shot" data-act="native:${key}"><img loading="lazy" src="${nativeShot(key)}" alt="${esc(name)}"></button><div class="pad"><strong>${esc(name)}</strong></div></div>`).join('')}</div>
 <div class="bar"><h2>Ten customer trials</h2><a href="https://herdr.dev/gallery/" target="_blank" rel="noreferrer">Original gallery →</a></div>
 <p>Author previews show design intent. Fit gives 50 points for the primary job, 20 each for motion and density, and 10 for setup effort. The starting answers are examples. Choose a card to pin it or change any answer to rerank.</p>
 <div class="grid">${list.map(g=>`<article class="card">${g.preview?`<button class="shot" data-act="largeLayout:${g.id}"><img loading="lazy" src="${layoutImage(g)}" alt="${esc(g.name)} preview"></button>`:`<div class="outside"><a target="_blank" rel="noreferrer" href="${esc(g.url)}">Nostromo · external preview →</a></div>`}
 <div class="pad"><div class="bar"><span class="eyebrow">${esc(g.title)}</span>${tagHtml(g.points+' / 100','pill')}</div><h3>${esc(g.name)}</h3><p>${esc(g.desc)}</p>
 <details><summary>Fit and implementation check</summary><p>${g.why.join(' + ')} points · ${esc(g.question)}</p><p>Declared mod references · ${esc([...new Set(g.files.flatMap(f=>f.mods))].join(', '))}</p></details>
 </div><div class="foot bar"><a href="${esc(upstream(g))}" target="_blank" rel="noreferrer">Source →</a>${btn('selectLayout:'+g.id+':'+g.files[0].name,fit.choice===g.id?'Selected':'Try this view','mini')}</div></article>`).join('')}</div>
 <div class="panel"><h3>What stays the same</h3><p>Every layout should retain the active crew, worktree, approval state, transcript and evidence. Herdr’s layout command changes the window. The Planeo browser interview only previews choices. A trusted operator installs and enables a reviewed version. Keep the animated header tied to task status, with reduced motion and no audio capture by default.</p></div>`
}
function storeFit(){try{localStorage.setItem(fitKey,JSON.stringify(fit))}catch{warn()}}
document.addEventListener('change',e=>{if(e.target.id==='minimal'){fit.limit=e.target.checked;fit.choice=fit.variant='';storeFit();draw()}})
function studioClick(a){
 const [code,x,y]=a.split(':')
 if(code==='nominate'){
   if(!gallery.some(g=>g.type==='layout'&&g.id===x))return true
   fit.nominee=x;storeFit();document.querySelector('[data-act="go:6"]').click();return true
 }else if(code==='unnominate'){
   delete fit.nominee
 }else if(code==='fit'){
   fit[x]=+y;fit.choice=fit.variant='';fit.answers|=1<<['goal','motion','density'].indexOf(x)
 }else if(code==='selectLayout'){
   fit.choice=x;fit.variant=y
 }else if(code==='saveFit'){
   download('Planeo-layout',layoutReport());return true
 }else if(code==='clearFit'){
   fit={goal:1,motion:1,density:1,limit:true,choice:'',variant:'',answers:0}
 }else if(code==='allLayouts'){
   view=3;type='layout';sub=tag=query='';p=0;draw(true);return true
 }else if(code==='native'){
   $('zoom').innerHTML=`<div class="bar"><h3>${esc(nativeLabels[x])} · native test</h3>${btn('close','Close ×','dark mini')}</div><img src="${nativeShot(x)}" alt="${esc(nativeLabels[x])}">`
   $('zoom').showModal();return true
 }else if(code==='largeLayout'){
   const row=presets.find(r=>r.id===x)
   $('zoom').innerHTML=`<div class="bar"><h3>${esc(row.name)} · author preview</h3>${btn('close','Close ×','dark mini')}</div><img src="${layoutImage(row)}" alt="${esc(row.name)}">`
   $('zoom').showModal();return true
 }else if(code==='diagram'){
   diagram=+x;draw();return true
 }else if(code==='openDiagram'){
   const d=diagrams[diagram],raw=window.docs?.[d.id]
   if(raw){
    const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([raw],{type:'text/html'}));link.download='Planeo-'+d.id+'.html';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000)
   }else window.open('intelligence/views/'+d.id+'.html','_blank','noopener,noreferrer')
   return true
 }else return false
 storeFit();draw(code==='selectLayout');return true
}
function architecture(){
 const d=diagrams[diagram]
 return intro('Architecture evidence','Five interactive Archify diagrams explain the desktop, a real pull request, a change, a bug and a crew handoff. The same evidence travels with every layout.',btn('go:6','Choose layout →'))+
 `<div class="opts">${diagrams.map((d,i)=>btn('diagram:'+i,['System','Alma PR 1','Change impact','Bug report','VOTE-18'][i],diagram===i?'sel':'')).join('')}</div>
 <div class="panel"><div class="bar"><h2>${esc(d.title)}</h2>${btn('openDiagram',window.docs?'Download diagram':'Open diagram →','dark mini')}</div><p>${esc(d.note)}</p>
 <iframe title="Archify interactive diagram" id="diagramFrame" sandbox="allow-scripts allow-downloads" referrerpolicy="no-referrer"></iframe>
 <details><summary>Evidence and integrity · ${d.evidence.length} sources</summary><p>Archify 3.5.0 · SHA-256 digests. These identify the files included in the operator kit. A diagram is an interpretation of the sources.</p>
 ${d.evidence.map(a=>`<div class="thin"><strong>${esc(a.file)}</strong><code class="cli">${esc(a.sha256)}</code></div>`).join('')}<strong>Rendered view</strong><code class="cli">${d.html}</code></details></div>`
}
function mountDiagram(){
 const f=$('diagramFrame'),d=diagrams[diagram]
 if(window.docs)f.srcdoc=window.docs[d.id]
 else f.src='intelligence/views/'+d.id+'.html'
}
