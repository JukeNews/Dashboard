#!/usr/bin/env python3
"""Materialize only the reviewed added files. Read public Tracker Git metadata, not its application/user files."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path,PurePosixPath
BASE='98cf6bfbe95a84f498a2b1899a4fb39255fb8b31'
BASE_TREE='81a4b067afc2d074c48d6b58eee4063559c6a09c'
EXPECTED='05afd40148809081af75a2a7d4edc94be1f06ee3'
BUNDLE='3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968'
CONTROL_REPO='jukenews/dashboard'
CONTROL_BRANCH='refs/heads/verify/tracker-moon-windows'
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(where,*args,data=None):
 env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','COMSPEC','TEMP','TMP','LANG','LC_ALL','SSL_CERT_FILE'}}
 env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0',GIT_NO_REPLACE_OBJECTS='1')
 result=subprocess.run(['git','--no-replace-objects',*args],cwd=where,env=env,input=data,capture_output=True,timeout=120)
 if result.returncode:raise ValueError('Git stage failed on '+args[0]+': '+result.stderr.decode(errors='replace')[:250])
 return result.stdout.decode('utf-8').strip()
def main():
 control=Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True);work=Path(os.environ['RUNNER_TEMP']).resolve(strict=True)/'blood-tracker-source'
 need(os.environ.get('GITHUB_REPOSITORY','').lower()==CONTROL_REPO and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('GITHUB_REF')==CONTROL_BRANCH,'Unexpected control repository, event or ref')
 need(re.fullmatch('[0-9a-f]{40}',os.environ.get('GITHUB_SHA','')) and git(control,'rev-parse','HEAD')==os.environ['GITHUB_SHA'],'Control checkout differs from real push')
 need(not work.exists() and not work.is_relative_to(control),'Need fresh isolated staging outside checkout')
 raw=(control/'tracker-validation'/'source.json').read_bytes();need(sha(raw)==BUNDLE,'Overlay bundle digest mismatch')
 files=json.loads(raw);need(len(files)==34,'Wrong source inventory');work.mkdir()
 git(work,'init','-q','--initial-branch=not-a-published-ref')
 git(work,'-c','protocol.version=2','fetch','--depth=1','--no-tags','--filter=blob:none','https://github.com/JukeNews/Personal-Tracker.git',BASE)
 need(git(work,'rev-parse','FETCH_HEAD')==BASE and git(work,'rev-parse',BASE+'^{tree}')==BASE_TREE,'Original public Tracker base has drifted')
 git(work,'update-ref','--no-deref','HEAD',BASE);git(work,'read-tree',BASE)
 tree=git(work,'ls-tree','-r','--name-only',BASE).splitlines()
 need(len(tree)==198,'Incomplete public Tracker tree inventory')
 for n,data in files.items():
  rel=PurePosixPath(n);need(str(rel)==n and not rel.is_absolute() and all(p not in ('.','..','.git') for p in n.split('/')) and '\\' not in n and ':' not in n and n not in tree and n.startswith(('blood/','tools/blood/','.github/workflows/blood-')),'Invalid or colliding published source selector')
  b=data.encode('utf-8');need(0<len(b)<2_000_000 and b'\0' not in b,'Non-source overlay payload')
  local=work.joinpath(*rel.parts);local.parent.mkdir(parents=True,exist_ok=True);local.write_bytes(b)
  blob=hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()
  need(git(work,'hash-object','-w','--stdin',data=b)==blob,'Git content identity differs')
  git(work,'update-index','--add','--cacheinfo','100644,'+blob+','+n)
 need(git(work,'write-tree')==EXPECTED,'Full candidate tree differs')
 print('Tracker original commit='+BASE+'; reviewed experiment tree='+EXPECTED+'; actual Dashboard CI control='+os.environ['GITHUB_SHA'],flush=True)
if __name__=='__main__':main()

