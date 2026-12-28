const options=(arr,action,value)=>`<div class="opts">${arr.map(([n,l])=>btn(action+':'+n,l,value===n?'sel':'','aria-pressed="'+(value===n)+'"')).join('')}</div>`
const toggle=()=>options(people.map((x,i)=>[i,x]),'who',who)
function interview(){
 const b=ballots[who],v=b.votes[step],t=tests[step]
 return intro('Reviewer interview',people[who]+' · '+count(b)+' of '+tests.length+' answered. Switch reviewer for an independent ballot.',toggle())+
 meter(100*count(b)/tests.length)+`<div class="step"><aside>${tests.map((t,i)=>btn('question:'+i,`${i+1}. ${t[0]} <span>${complete(b.votes[i])?'✓':'·'}</span>`,'plain '+(step===i?'sel':''))).join('')}</aside>
 <div class="panel"><span class="eyebrow">Question ${step+1} of ${tests.length}</span><h2>${t[0]}</h2><p>${t[3]}</p>
 <div class="thin"><label>How important is this to the partner demo?</label>${options(importance.map((x,i)=>[i,x]),'weight',v.w)}</div>
 <p class="muted">Required features need a score of 2 or 3 from any reviewer who requires them. Untested counts as zero. Skip excludes this feature from your score.</p>
 ${v.w===0?'':`<div class="desc">${t[4]}</div><strong>Rate each desktop for this task</strong><p class="muted">0 = missing · 1 = cumbersome · 2 = workable · 3 = ready · ? = untested</p>
 <div class="grid">${products.map((name,i)=>`<div class="card">${shot(pick(i,t[5+i]))}<div class="pad"><label>${name}</label>${options([[0,0],[1,1],[2,2],[3,3],[-1,'?']],'rating:'+i,v.r[i])}</div></div>`).join('')}</div>`}
 <label for="note">What would you change or verify?</label><textarea id="note" maxlength="1200" placeholder="Optional · Use synthetic examples only">${esc(v.note)}</textarea>
 <div class="bar thin">${btn('back','← Back','plain',step?'':'disabled')}${complete(v)?tagHtml('Answered','pill'):tagHtml('Incomplete','pill warn')}${btn('next',step===tests.length-1?'Review results →':'Next →','dark')}</div></div></div>${actions()}`
}
function tally(b,i){
 let num=0,den=0,fail=[],unknown=[]
 b.votes.forEach((v,j)=>{
 if(!v.w||v.r[i]===null)return
 const n=v.r[i];den+=v.w*3;num+=Math.max(0,n)*v.w
 if(n===-1)unknown.push(tests[j][0])
 if(v.w===3&&n<2)fail.push(tests[j][0])
 })
 return {score:den?100*num/den:null,fail,unknown}
}
function verdict(){
 const both=ballots.every(b=>count(b)===tests.length)
 const total=products.map((n,i)=>{
  const vals=ballots.map(b=>tally(b,i))
  const open=tests.filter((t,j)=>ballots.some(b=>b.votes[j].w===3)&&t[2][i]<3).map(t=>t[0]);return {n,vals,open,score:vals.some(v=>v.score===null)?null:vals.reduce((a,x)=>a+x.score,0)/2,fail:[...new Set(vals.flatMap(v=>v.fail))]}
 })
 const ready=both&&total.every(r=>r.score!==null)
 const valid=total.filter(r=>!r.fail.length&&r.score!==null).sort((a,b)=>b.score-a.score)
 const winner=!ready?'Waiting for two complete ballots':valid.length===0?'No candidate cleared every required feature':Math.round(valid[0].score)===Math.round(valid[1]?.score)?'Tie · repeat the hardest scenario':valid[0].n+' leads the reviewer vote'
 const pins=gallery.filter(g=>ballots.some(b=>b.pins.includes(g.id)))
 return intro('Joint decision',people.map((n,i)=>n+' · '+count(ballots[i])+'/'+tests.length).join('     /     '),toggle())+
 `<div class="panel highlight"><span class="eyebrow">Reviewer result</span><h2>${winner}</h2><p>Each reviewer has an equal vote. A rating is weighted by priority from 1 to 3 and divided by the maximum possible score for the items rated. Untested is zero. Skipped items are excluded. Each ballot needs at least one weighted answer. Scores remain provisional until both interviews are complete.</p><p>Required items block a desktop when the person requiring it rates it below 2. Ties use displayed whole points. Scores do not authorize release.</p></div>
 <div class="grid">${total.map((r,i)=>`<div class="card pad result"><div class="bar"><h2>${r.n}</h2>${tagHtml(r.fail.length?'Blocked':!ready?'Provisional':'Eligible',r.fail.length?'pill warn':'pill')}</div><span class="score">${r.score===null?'—':Math.round(r.score)}<small> / 100</small></span>${meter(r.score||0)}${r.vals.map((v,j)=>`<p>${people[j]} · ${v.score===null?'—':Math.round(v.score)} · ${v.unknown.length} untested</p>`).join('')}<p>${r.fail.length?'Required gaps · '+r.fail.join(', '):'No recorded veto'}</p>${r.open.length?`<p><strong>Required but incompletely tested</strong> ${r.open.join(', ')}</p>`:''}</div>`).join('')}</div>
 <div class="bar">${btn('resume','Continue as '+people[who],'dark')}<div class="row">${btn('export','Export '+people[who]+' ballot')}${btn('import','Import ballot')}${btn('report','Save joint report')}</div></div>
 <div class="desc">For separate computers, each reviewer exports their own JSON. Import the second file on the first computer. Imports replace only the named reviewer after confirmation. Ballots are local and unsigned. Do not commit them to a fork.</div>
 <h2>Feature votes</h2><p>Ratings appear in the order Alma / Friday / Compozy. Select a feature to revisit it as ${people[who]}.</p>
 <div class="tablewrap"><table><thead><tr><th>Feature</th><th>Marcello</th><th>Santosh</th></tr></thead><tbody>${tests.map((t,i)=>`<tr><td>${btn('question:'+i,t[0],'plain')}</td>${ballots.map(b=>{const v=b.votes[i];return `<td>${tagHtml(importance[v.w]||'Unanswered')} ${v.w===0?'':v.r.map(n=>n===null?'–':n<0?'?':n).join(' / ')}<p>${esc(v.note)}</p></td>`}).join('')}</tr>`).join('')}</tbody></table></div>
 <h2>Saved extensions · ${pins.length}</h2>${pins.map(g=>`<div class="panel bar"><a href="${esc(g.url)}" target="_blank" rel="noreferrer">${esc(g.name+' · '+g.repo)}</a>${people.filter((n,i)=>ballots[i].pins.includes(g.id)).join(' + ')}</div>`).join('')||'<p>Save candidates in the Herdr gallery during the interview.</p>'}
 <div class="panel"><h3>Before a customer sees a live run</h3><p>Require a clean workstation rehearsal, permission review, per-crew isolation and a tested fallback. Prove account routing, call consent, transcript access and meeting identity on the intended devices. Keep production credentials and private repositories out of this exercise.</p></div>`
}
function draw(top=false){
 $('nav').innerHTML=names.map((n,i)=>btn('go:'+i,n,view===i?'sel':'',view===i?'aria-current="page"':'')).join('')
 $('voter').innerHTML='<span class="avatar">'+people[who][0]+'</span>'+people[who]+' ⇄'
 $('main').innerHTML=[overview,matrix,screens,catalog,interview,verdict,studio,architecture][view]()
 if(view===7)mountDiagram()
 if(view===2)pictures()
 if(view===3)results()
 if(top)window.scrollTo(0,0)
}
function download(name,data){
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
 link.download=name+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
}
const schema=tests.map(t=>t[0]).join('|')
function bundle(i){return {schema,reviewer:people[i],ballot:ballots[i]}}
$('file').onchange=async e=>{
 const f=e.target.files[0];if(!f)return
 try{
 if(f.size>500000)throw Error()
 const b=JSON.parse(await f.text()),i=people.indexOf(b.reviewer)
 if(b.schema!==schema||i<0)throw Error()
 const result=clean(b.ballot)
 if(!confirm('Replace the local ballot and saved extensions for '+people[i]+'?'))return
 ballots[i]=result;save();draw();notify('Imported '+people[i]+' ballot')
 }catch{notify('Import rejected. Select one exported reviewer ballot.')}finally{e.target.value=''}
}
document.addEventListener('input',e=>{
 const s=e.target.value
 switch(e.target.id){
 case 'note':ballots[who].votes[step].note=s;save();break
 case 'term':term=s;pictures();break
 case 'query':query=s;p=0;results();break
 }
})
document.addEventListener('change',e=>{
 const v=e.target.value
 switch(e.target.id){
 case 'type':type=v;break
 case 'tag':tag=v;break
 case 'sub':sub=v;break
 case 'filter':filter=v;pictures();return
 case 'scope':scope=v;pictures();return
 case 'side0':case 'side1':side[Number(e.target.id.at(-1))]=Number(v);draw();return
 default:return
 }p=0;results()
})
document.addEventListener('click',e=>{
 const a=e.target.closest('[data-act]')?.dataset.act
 if(!a)return
 if(studioClick(a))return
 const [action,x,y]=a.split(':'),n=Number(x),b=ballots[who],v=b.votes[step]
 let top=false
 switch(action){
 case 'go':view=n;try{history.replaceState(null,'',location.href.split('#')[0]+(n===7?'#architecture':n===6?'#layouts':''))}catch{}top=true;break
 case 'switch':who=1-who;notify('Reviewing as '+people[who]);break
 case 'who':who=n;break
 case 'resume':step=b.votes.findIndex(v=>!complete(v));if(step===-1)step=0;view=4;top=true;break
 case 'show':filter=products[n];scope=term=mode='';view=2;top=true;break
 case 'zoom':zoom(n);return
 case 'nextimg':zoom(active+1);return
 case 'previmg':zoom(active-1);return
 case 'size':$('zoom').querySelector('img').classList.toggle('full');return
 case 'close':$('zoom').close();return
 case 'compare':mode=!mode;break
 case 'left':case 'right':side[action==='left'?0:1]=n;mode=true;top=true;break
 case 'pg':p+=n;results();$('results').scrollIntoView();return
 case 'clear':query=type=tag=sub='';p=0;break
 case 'pins':sub=sub==='Saved'?'':'Saved';query=type=tag='';p=0;break
 case 'pin':if(b.pins.includes(x))b.pins=b.pins.filter(i=>i!==x);else b.pins.push(x);save();break
 case 'question':step=n;view=4;top=true;break
 case 'back':step=Math.max(step-1,0);top=true;break
 case 'next':if(step<tests.length-1)step++;else view=5;top=true;break
 case 'weight':v.w=n;save();break
 case 'rating':v.r[n]=Number(y);save();break
 case 'export':download('Planeo-'+people[who],bundle(who));return
 case 'import':$('file').click();return
 case 'report':download('Planeo-decision',{result:$('main').querySelector('.highlight h2').textContent,summary:[...document.querySelectorAll('.result')].map(e=>e.innerText),order:products,layoutPreference:layoutReport(),interviews:[bundle(0),bundle(1)],extensions:gallery.filter(g=>ballots.some(b=>b.pins.includes(g.id))).map(g=>[g.name,g.repo,g.url])});return
 default:return
 }
 draw(top)
 if(view===4&&innerWidth<1021)document.querySelector('aside .sel')?.scrollIntoView({inline:'center',block:'nearest'})
})
document.addEventListener('keydown',e=>{if($('zoom').open&&view!==6&&['ArrowRight','ArrowLeft'].includes(e.key))zoom(active+(e.key==='ArrowRight'?1:-1))})
view=location.hash==='#architecture'?7:location.hash==='#layouts'?6:0
window.addEventListener('hashchange',()=>{view=location.hash==='#architecture'?7:location.hash==='#layouts'?6:0;draw(true)})
draw()
