'use strict'
const $=id=>document.getElementById(id), esc=x=>String(x??'').replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]))
const people=['Marcello','Santosh'], names=['Overview','Feature matrix','Screenshots','Herdr gallery','Interview','Decision','Layouts','Archify']
const levels=['Open','Proposed','Partial','Tested'],importance=['Skip','Useful','Important','Required']
const key='planeo-lab-v1',blank=()=>({votes:tests.map(()=>({w:null,r:[null,null,null],note:''})),pins:[]})
let ballots=[blank(),blank()],who=0,view=0,step=0,query='',type='',tag='',p=0,filter='',scope='',term='',mode='',side=[0,shots.findIndex(x=>x.path.endsWith('/execution.png')&&x.label!=='Offline replay')],active=0
const ids=new Set(gallery.map(g=>g.id))
function clean(b){
 if(b?.votes?.length!==tests.length || !Array.isArray(b.pins) || !b.pins.every(i=>ids.has(i))) throw Error()
 return {votes:b.votes.map(v=>{
 if(![null,0,1,2,3].includes(v.w)||!Array.isArray(v.r)||v.r.length!==3||!v.r.every(x=>[null,-1,0,1,2,3].includes(x))||typeof v.note!=='string'||v.note.length>1200)throw Error()
 return {w:v.w,r:[...v.r],note:v.note}
 }),pins:[...new Set(b.pins)]}
}
const warn=()=>$('persistence').textContent='Storage unavailable · Export before closing'
try{let s=JSON.parse(localStorage.getItem(key));if(s?.length===2)ballots=s.map(clean)}catch{warn()}
function save(){try{localStorage.setItem(key,JSON.stringify(ballots))}catch{warn()}}
let timer
function notify(t){$('notice').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('notice').textContent='',3800)}
const btn=(action,label,cls='',attrs='')=>`<button type="button" data-act="${action}" class="${cls}" ${attrs}>${label}</button>`
const tagHtml=(s,c='tag')=>`<span class="${c}">${esc(s)}</span>`
const grade=x=>tagHtml(levels[x],x===3?'pill':x===2?'pill warn':'tag')
const intro=(name,desc,actions='')=>`<div class="bar intro"><div><span class="eyebrow">Planeo &nbsp; / &nbsp; January pilot</span><h1>${name}</h1><p>${desc}</p></div>${actions}</div>`
const meter=n=>`<div class="meter"><i style="width:${n}%"></i></div>`
const complete=v=>v.w===0||v.w!==null&&v.r.every(x=>x!==null)
const count=b=>b.votes.filter(complete).length
const score=i=>Math.round(100*tests.reduce((a,t)=>a+t[1]*t[2][i],0)/(3*tests.reduce((a,t)=>a+t[1],0)))
const source=i=>window.embedded?.[i]||shots[i].path
const shot=i=>`<button class="shot" data-act="zoom:${i}" aria-label="Enlarge ${esc(shots[i].title)}"><img loading="lazy" alt="${esc(shots[i].product+' · '+shots[i].title)}" src="${source(i)}"></button>`
const pick=(i,t)=>shots.findIndex(s=>s.product===products[i]&&s.path.includes(t)&&!s.path.includes('offline')&&!s.path.includes('extras'))
const heroes=[0,pick(1,'execution.png'),pick(2,'01-both')]
const actions=()=>`<div class="row">${btn('export','Export ballot')}${btn('import','Import ballot')}${btn('go:5','See decision →','dark')}</div>`
function overview(){
 let reviews=ballots.map(b=>count(b))
 return `<div class="hero"><svg viewBox="0 0 480 520" aria-hidden="true">${Array.from({length:17},(_,i)=>`<rect x="${i*10-70}" y="${i*10+60}" width="285" height="285" rx="56" transform="rotate(32 260 240)" fill="none" stroke="#8fd2a6" stroke-width="1.2"/>`).join('')}</svg>
 <span class="eyebrow">January design partners &nbsp; / &nbsp; Desktop selection</span><h1>Which cockpit should we demo?</h1>
 <p>Follow one release decision from the crew board to a specialist’s terminal. Compare what each desktop can show, then score the experience independently.</p>
 <div class="row">${btn('resume',reviews[who]?'Continue interview →':'Start interview →')}${btn('go:2','Browse '+shots.length+' screenshots')}</div></div>
 <div class="bar"><h2>Three desktop trials</h2>${btn('go:1','Compare '+tests.length+' features →','plain')}</div>
 <div class="grid">${products.map((n,i)=>`<article class="card"><div class="capture">${shot(heroes[i])}</div><div class="pad"><div class="bar"><h2>${n}</h2>${tagHtml(['Native pilot','Workflow lab','Native baseline'][i],'pill')}</div><p>${['Rehearse the crew story in one window. The board, human shell, evidence and briefing stay together.','Explain how a Principal delegates work. Show workflow joins, provider overlays and the reviewer checkpoint.','Start with the original session view. Inspect a worktree, read the specialist replies and use its native terminal.'][i]}</p></div><div class="foot bar"><div><span class="score">${score(i)}</span><span class="muted"> / 100 evidence</span></div>${btn('show:'+i,shots.filter(s=>s.product===n).length+' screens →','plain mini')}</div></article>`).join('')}</div>
 <div class="grid two"><div class="panel" style="margin:0"><span class="eyebrow">Rehearsal recommendation</span><h2>Start with Alma. Keep Compozy ready.</h2><p>Show a software team resolving missing release evidence. Use Friday to explain branching work. Keep live voice, Tavus and mobile off the promised feature list until the device and account tests pass.</p><p>Scores reflect the recorded research and stated priorities. No reviewer votes are prefilled.</p></div>
 <div class="panel" style="margin:0"><div class="bar"><h3>Reviewer progress</h3>${btn('go:5','Decision →','plain')}</div>${people.map((n,i)=>`<div style="margin-top:16px"><div class="bar"><strong>${n}</strong><span class="muted">${reviews[i]} of ${tests.length}</span></div>${meter(100*reviews[i]/tests.length)}</div>`).join('')}</div></div>
 <div class="panel bar"><div><h3>Herdr extension shortlist</h3><p>Explore ${gallery.length.toLocaleString('en-US')} listings and 45 pinned recipe digests. Review permissions before installation.</p></div>${btn('go:6','Layout interview')}${btn('go:7','Archify →','dark')}</div>`
}
function matrix(){
 return intro('Feature matrix','Each grade describes the demonstrated slice. A partial grade can mean a fixture, a workaround or an untested step.',btn('resume','Score these features →','dark'))+`<div class="row">${levels.map((l,i)=>grade(i)+' '+i).join(' · ')}</div>
 <div class="desc">Research score = sum of grade × weight divided by the maximum weighted grade, scaled to 100. Weights run from 1 to 5. A grade of 3 requires a local test within the boundary described. A zero means no evidence in this trial. Votes use your own weights and scores.</div>
 <div class="tablewrap"><table><thead><tr><th>Feature · weight</th>${products.map((n,i)=>`<th>${n} · ${score(i)}</th>`).join('')}<th>Evidence and limits</th></tr></thead><tbody>${tests.map(([name,w,g,,text],i)=>`<tr><td><strong>${name} · ${w}</strong>${btn('question:'+i,'Rate →','plain mini')}</td>${g.map((x,j)=>`<td>${grade(x)}<br>${btn('zoom:'+pick(j,tests[i][j+5]),'Context →','plain mini')}</td>`).join('')}<td><p>${text}</p></td></tr>`).join('')}</tbody></table></div>`
}
const select=(id,opts,current,placeholder)=>`<select id="${id}" aria-label="${placeholder}">${placeholder?`<option value="">${placeholder}</option>`:''}${opts.map(o=>`<option value="${esc(o)}" ${o===current?'selected':''}>${esc(o)}</option>`).join('')}</select>`
function screens(){
 return intro('Screenshot library','Pick any two views to compare. Click an image to inspect the original. Exact duplicate captures are grouped.',btn('compare',mode?'Hide comparison':'Compare side by side','dark'))+
 (mode?`<div class="grid two">${side.map((id,k)=>`<div class="card"><div class="pad"><select aria-label="Comparison ${k+1}" id="side${k}">${shots.map((s,i)=>`<option value="${i}" ${i===id?'selected':''}>${s.product} · ${esc(s.title)} / ${s.label}</option>`).join('')}</select></div>${shot(id)}<div class="pad muted">${shots[id].caption}</div></div>`).join('')}</div>`:'')+
 `<div class="row">${select('filter',products,filter,'All desktops')}${select('scope',[...new Set(shots.map(s=>s.label))],scope,'All captures')}<input class="grow" id="term" type="search" value="${esc(term)}" aria-label="Search screenshots" placeholder="Find a terminal, board, graph or provider…"></div><div id="pictures"></div>`
}
function pictures(){
 const rows=shots.map((s,i)=>({...s,i})).filter(s=>(!filter||s.product===filter)&&(!scope||s.label===scope)&&[s.product,s.title,s.path,s.caption,s.label].join(' ').toLowerCase().includes(term.toLowerCase()))
 $('pictures').innerHTML=`<p>${rows.length} of ${shots.length} unique screenshots</p><div class="grid">${rows.map(s=>`<article class="card">${shot(s.i)}<div class="pad"><div class="bar"><span class="eyebrow">${s.product}</span>${tagHtml(s.label)}</div><h3>${esc(s.title)}</h3><p>${s.caption}</p></div><div class="foot row">${btn('left:'+s.i,'Set left','mini')}${btn('right:'+s.i,'Set right','mini')}${btn('zoom:'+s.i,'Enlarge →','plain mini')}</div></article>`).join('')}</div>`
}
function zoom(i){
 active=(i+shots.length)%shots.length
 const s=shots[active]
 $('zoom').innerHTML=`<div class="bar"><h3>${s.product} / ${esc(s.title)} &nbsp; ${tagHtml(s.label)}</h3><div class="row">${btn('previmg','←','mini')}${btn('nextimg','→','mini')}${btn('size','Actual size','mini')}${btn('close','Close ×','dark mini')}</div></div><p>${s.caption}</p><div class="wide"><img alt="${esc(s.title)}" src="${source(active)}"></div>`
 if(!$('zoom').open)$('zoom').showModal()
}
let sub=''
function catalog(){
 return intro('Herdr gallery','1,941 mods and 966 layouts from the published indexes. Scores rank candidates for evaluation. Every install still needs review.',btn('pins','Saved by '+people[who]+' ('+ballots[who].pins.length+')',sub==='Saved'?'dark':''))+
 `<details class="desc"><summary>How the enterprise shortlist works</summary><p>Up to 30 for relevant categories, 10 for a control-related keyword, 10 for recent activity, 8 for repository stars, 4 for preview availability, 4 for a conventional pinned revision, 9 for a retrieved recipe digest and 25 for editorial fit. Risk labels are keyword hints. Always inspect host permissions, updates, external access, install scripts and licenses. Five nonstandard revisions link to the default branch. No listing is automatically installed.</p></details>
 <div class="row"><input class="grow" type="search" id="query" value="${esc(query)}" placeholder="Search name, repository, tag or description…" aria-label="Search Herdr">${select('type',['mod','layout'],type,'All types')}${select('tag',[...new Set(gallery.flatMap(g=>g.tags))].sort(),tag,'All capabilities')}${select('sub',['Integration notes','Fetched recipes','Saved'],sub,'All entries')}${btn('clear','Clear','plain')}</div><div id="results"></div>`
}
function results(){
 const chosen=ballots[who].pins
 const rows=gallery.filter(g=>(!type||g.type===type)&&(!tag||g.tags.includes(tag))&&(!sub||(sub==='Integration notes'?g.note:sub==='Saved'?chosen.includes(g.id):g.review))&&query.toLowerCase().split(/\s+/).every(w=>[g.name,g.blurb,g.repo,...g.tags,g.note].join(' ').toLowerCase().includes(w)))
 const pages=Math.max(1,Math.ceil(rows.length/18));p=Math.max(0,Math.min(p,pages-1))
 const nav=`<div class="bar pagination"><strong class="count">${rows.length.toLocaleString('en-US')} entries</strong><div class="row">${btn('pg:-1','←','mini',!p?'disabled':'')}Page ${p+1} of ${pages}${btn('pg:1','→','mini',p===pages-1?'disabled':'')}</div></div>`
 $('results').innerHTML=nav+`<div class="grid">${rows.slice(p*18,p*18+18).map(g=>`<article class="card entry"><div class="pad">
 <div class="bar"><div class="row">${tagHtml(g.type)}${g.review?tagHtml('Recipe fetched','pill'):''}</div><span class="score">${g.score}<small> / 100</small></span></div>
 <h3 style="margin-top:16px"><a href="${esc(g.url)}" target="_blank" rel="noopener noreferrer">${esc(g.name)} →</a></h3><p>${esc(g.repo)} · ★ ${g.stars}</p>
 <p>${esc(g.blurb)}</p>${g.note?`<div class="desc">${esc(g.note)}</div>`:''}
 <div class="row" style="margin-top:12px">${g.tags.map(x=>tagHtml(x)).join('')}</div>
 <details><summary>Score and permission hints</summary>In rubric order · ${g.points.join(' + ')}<br>Check · ${esc(g.flags.join(', ')||'No keyword match. Verify manually.')}<br>Repository push · ${g.date}<br>${g.review?('Recipe SHA-256 · '+g.review):'Metadata only'}</details></div>
 <div class="foot bar">${g.preview?`<a href="${esc(g.preview)}" target="_blank" rel="noreferrer">Preview →</a>`:''}<span class="muted">${g.type==='layout'?btn('nominate:'+g.id,fit.nominee===g.id?'Nominated ✓':'Nominate','mini'):g.note?'Integration note':'Screening only'}</span>${btn('pin:'+g.id,chosen.includes(g.id)?'★ Saved':'☆ Save',chosen.includes(g.id)?'sel mini':'mini')}</div></article>`).join('')}</div>`+(rows.length>18?nav:'')
}
