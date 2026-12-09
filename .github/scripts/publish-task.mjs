import {createHash} from 'node:crypto'

const {GH_TOKEN,GITHUB_REPOSITORY,PR,DESK_URL,ACTIONS_ID_TOKEN_REQUEST_URL,ACTIONS_ID_TOKEN_REQUEST_TOKEN}=process.env
const number=Number(PR)
if(!Number.isSafeInteger(number)||number<1)throw Error('Expected a positive pull request number')
const endpoint=new URL('/api/import',DESK_URL)
const prefix='https://api.github.com/repos/'+GITHUB_REPOSITORY
const entries={}

// The repository token stays on the runner and is used only for GitHub API reads.
async function read(path){
  const r=await fetch(prefix+path,{headers:{Accept:'application/vnd.github+json',Authorization:'Bearer '+GH_TOKEN},redirect:'error'})
  if(!r.ok)throw Error('GitHub API '+r.status+' for '+path)
  return r.json()
}
const project=await read('')
entries['']={default_branch:project.default_branch}
const pullPath='/pulls/'+number
const p=await read(pullPath)
if(!p.merged_at||p.base.ref!==project.default_branch||p.base.repo.full_name!==GITHUB_REPOSITORY||p.changed_files!==1)throw Error('Expected a merged, single-card PR into the default branch')
entries[pullPath]={merged_at:p.merged_at,merge_commit_sha:p.merge_commit_sha,changed_files:p.changed_files,
  user:{login:p.user.login},head:{sha:p.head.sha},base:{ref:p.base.ref,repo:{full_name:p.base.repo.full_name}}}
const filesPath=pullPath+'/files?per_page=100'
const files=await read(filesPath)
if(files.length!==1||!['added','modified'].includes(files[0].status)||!/^tasks\/[a-z0-9][a-z0-9-]{0,63}\.md$/.test(files[0].filename))throw Error('Expected one task card')
entries[filesPath]=files.map(({filename,status})=>({filename,status}))
for(const ref of new Set([p.merge_commit_sha,p.head.sha,project.default_branch])){
  const path='/contents/'+files[0].filename+'?ref='+encodeURIComponent(ref)
  const {size,encoding,sha,content}=await read(path)
  if(size>32768||encoding!=='base64')throw Error('Invalid task card')
  entries[path]={sha,size,encoding,content}
}
for(let page=1;page<=10;page++){
  const path=pullPath+'/reviews?per_page=100&page='+page
  const reviews=await read(path)
  entries[path]=reviews.map(r=>({state:r.state,commit_id:r.commit_id,user:{login:r.user.login}}))
  if(reviews.length<100)break
  if(page===10)throw Error('Review limit exceeded')
}
const evidence=JSON.stringify(entries)
const audience=endpoint.href+'#'+number+'.'+createHash('sha256').update(evidence).digest('hex')
const tokenURL=new URL(ACTIONS_ID_TOKEN_REQUEST_URL)
tokenURL.searchParams.set('audience',audience)
const auth=await fetch(tokenURL,{headers:{Authorization:'Bearer '+ACTIONS_ID_TOKEN_REQUEST_TOKEN},redirect:'error'})
if(!auth.ok)throw Error('GitHub OIDC returned '+auth.status)
const {value:proof}=await auth.json()
const r=await fetch(endpoint,{method:'POST',redirect:'error',headers:{'Content-Type':'application/json'},body:JSON.stringify({pr:number,evidence,proof})})
const result=await r.json()
if(!r.ok)throw Error('Import failed ('+r.status+'): '+String(result.error||'unknown error'))
console.log('Published '+result.id+' v'+result.version)
