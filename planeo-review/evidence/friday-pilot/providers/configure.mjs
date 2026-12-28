// This helper runs only for a new pilot or a read-only metadata check.
import {resolve,join,isAbsolute} from 'node:path'
import {mkdirSync,writeFileSync,readFileSync,lstatSync,statSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [action,root,file,sha]=process.argv.slice(2)
const state=join(root,'runner')
process.env.FRIDAY_STATE_DIR=state
const {pickClaudeSettings,readClaudeSettings,claudeSettings}=await import(pathToFileURL(resolve('src/runner/claude-settings.ts')).href)
const init=action==='--empty'||action==='--prepare'
if(init){
  if(file!=='none'){
    if(!isAbsolute(file)) throw Error('Use an absolute path or the word none')
    const s=statSync(file)
    if(!s.isFile() || s.mode & 0o022) throw Error('Use a trusted regular settings file without group or world write permission.')
    if(s.mode & 0o077) console.warn('File is accessible to other local users. Review ownership and permissions. Prefer 0600 for personal files.')
    await readClaudeSettings(file)
    if(readFileSync(file,'utf8').includes('REPLACE_WITH_')) throw Error('Fill in the template first.')
  }
  if(action==='--empty') {
    mkdirSync(root,{mode:0o700})
    mkdirSync(join(root,'friday-data'),{mode:0o700})
    writeFileSync(join(root,'planeo-friday-version'),sha+'\n',{mode:0o600,flag:'wx'})
  }
  mkdirSync(state,{recursive:true,mode:0o700})
  await pickClaudeSettings(file==='none'?'':file)
  writeFileSync(join(root,'planeo-ready'),action+'\n',{mode:0o600,flag:'wx'})
}
for(const path of [root,state,join(root,'friday-data')]){
  const info=lstatSync(path)
  if(!info.isDirectory() || info.uid!==process.getuid() || info.mode & 0o077) throw Error('Expected an owner-only pilot directory, not a symlink.')
}
const setting=await claudeSettings('default')
console.log('Main settings:', setting?.provider ?? (setting?'custom file':'None / native Claude configuration'))
console.log('Added Claude logins use their own sign-ins. This check does not prove provider authentication.')

