// Run in a reviewed Friday checkout with its TypeScript loader and a fresh test directory.
import assert from 'node:assert/strict'
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,join} from 'node:path'
import {spawnSync} from 'node:child_process'
process.umask(0o077)
const home=mkdtempSync(join(tmpdir(),'planeo-friday-'))
process.env.HOME=home
process.env.FRIDAY_STATE_DIR=join(home,'state')
const {projectMcp,decideMcp,mcpForAgent}=await import(pathToFileURL(resolve('src/runner/mcp-servers.ts')))
const kit=fileURLToPath(new URL('../evidence/labs/',import.meta.url))
const py=process.env.PLANEO_PY
assert(py?.startsWith('/'),'Set PLANEO_PY to the receipt environment interpreter')
const run=(args,input='')=>{
 const p=spawnSync(py,args,{input,cwd:home,encoding:'utf8',timeout:90000,env:{HOME:home,PATH:process.env.PATH}})
 assert.equal(p.status,0,p.stderr)
 return p.stdout
}
const rpc=(id,method,params={})=>({jsonrpc:'2.0',id,method,params})
for(const [crew,ticket,foreign,count] of [['demo-website','VOTE-18','SHOP-42',8],['demo-presentation','SHOP-42','VOTE-18',5]]){
 const folder=join(home,crew), state=join(home,crew+'-runs'), pins=join(home,crew+'-trust')
 mkdirSync(folder)
 const servers={}
 for(const tool of ['search','github','kubernetes'])
  servers[tool]={command:py,args:['-I',join(kit,'planeo/platform/fixture_mcp.py'),crew,tool]}
 servers.principal={command:py,args:['-B','-E','-s',join(kit,'planeo/methods/remote.py'),'--crew',crew,'--state',state,'--trust-dir',pins,'--transport','stub','--friday',join(kit,'friday-input')]}
 servers.gateway={type:'http',url:'https://fixture.invalid/mcp'}
 const write=()=>writeFileSync(join(folder,'.mcp.json'),JSON.stringify({mcpServers:servers}))
 write()
 const pending=await projectMcp(folder)
 assert.equal(pending.pending.length,5)
 assert.equal(pending.servers.length,0)
 // Only the generated fixture in this private scratch folder receives a decision.
 await decideMcp(folder,pending.pending.map(e=>e.hash),true)
 const allowed=await projectMcp(folder)
 assert.equal(mcpForAgent(allowed.servers,{mcpCapabilities:{http:true}}).length,5)
 const local=mcpForAgent(allowed.servers,{})
 assert.equal(local.length,4)
 for(const s of local){
  assert.equal(s.command,py)
  const principal=s.name==='principal'
  const name=principal?'review_ticket':s.name+'_evidence'
  const call=(id,ticket)=>rpc(id,'tools/call',{name,arguments:principal?{ticket,method:'auto'}:{ticket}})
  const input=[rpc(1,'initialize',{protocolVersion:'2025-11-25',clientInfo:{name:'lab',version:'1'},capabilities:{}}),rpc(undefined,'notifications/initialized'),rpc(2,'tools/list'),call(3,foreign),call(4,ticket)]
  const responses=run(s.args,input.map(v=>JSON.stringify(v)).join('\n')+'\n').trim().split('\n').map(line=>JSON.parse(line))
  assert.equal(responses.length,4)
  assert.equal(responses[1].result.tools[0].name,name)
  assert(responses[2].error)
  assert(responses[3].result.content[0].text.includes(ticket))
  if(!principal) continue
  const handoff=responses[3].result.structuredContent
  assert(handoff.signed && handoff.status==='awaiting_human' && handoff.transport==='stub')
  assert.match(handoff.run,/^[0-9a-f]{32}$/)
  const out=join(state,handoff.run)
  assert.equal(JSON.parse(readFileSync(join(out,'result.json'),'utf8')).events,count)
  run(['-I',join(kit,'planeo/receipts/receipt.py'),'verify','--bundle',join(out,'receipts'),'--trust',join(pins,handoff.run+'.json'),'--events',join(out,'events.jsonl')])
 }
 servers.github.args.push('--changed')
 write()
 const changed=await projectMcp(folder)
 assert.deepEqual(changed.pending.map(e=>e.name),['github'])
 assert(!changed.servers.some(s=>s.name==='github'))
 console.log(crew,ticket,'PASS | 5 pending | 4 stdio | HTTP capability filtered | 4 foreign calls rejected | changed arguments re-prompt | signed events verified',count)
}
console.log('Synthetic fixture. Friday project MCP gate and ACP filtering invoked directly. No chat model, gateway connection, merge or deployment.')
