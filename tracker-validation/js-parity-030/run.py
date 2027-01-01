"""Archived optional Tracker Moon CLI compiler compatibility only."""
import hashlib,json,os,platform,struct,sys,zipfile,importlib.util,math,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CORRECTION=Path(__file__).resolve().parent
SHARED=ROOT/"blood/qa/windows030"
for name,want in {"stage030.py":"1581123bd8979431bf09cb4ed2fde2509e44b07f7ee3064360d49a3b06aeceb1","census_blood030_windows.py":"1f75f9dc8a6b1c34f81da356ae96b5483f7158a42275c1d6753bd4cf32ddf971","full-census.json":"2590a0effa88feff6625a0fe128ef76fc9e83fe338c4de91a28a262a47e0c634"}.items():
 if hashlib.sha256((SHARED/name).read_bytes()).hexdigest()!=want:raise RuntimeError("shared stage pin: "+name)
sys.path.insert(0,str(SHARED))
from stage030 import stage,sha,need,run
PATCH="8f9a39663bd515e31beeb9d950cd651dfbe4ea5984d3be5bc64d3183771adc60"
SEMANTIC="2c7c628a52d95a7c2d1996a43b3f6df5711f5726f2ec374b89ab2150eff70882"
SOURCE='3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968'
MANIFEST='2172d0f7f8605deb27afed93b13ceb95795ffa62fe49c19b1d7eb61a04d82ce5'
LICENSE='9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a'
AGG='3e3c85bd57fb70e9ff984b9ca388387c827c024e91d17f615a5901607179a02c'
LEDGER='6e4ab7b0e62c8dc8f5d316ad9c251026be7045b960271cdb3b71c5bcedb93408'
HELPERS={'tools/blood/windows/pe_probe.py':'d7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953','tools/blood/windows/win_observe.py':'6fae5cfa6be645d4a861e4e8e0f5facfab04aa3e162d0222633b0d3d3ce28bbc','tools/blood/web/project_windows_smoke.py':'929cbd30575c4f614d1603ffd8a77634663ef89547fc7d7e92a8e58cb55031d5'}
def h(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def pin(p,d):need(p.is_file() and not p.is_symlink() and sha(p)==d,'pinned file '+p.name)
def load(n,p,d):
 pin(p,d);s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def main():
 need(os.name=='nt' and platform.machine().lower() in ('amd64','x86_64') and struct.calcsize('P')==8 and not sys.flags.optimize,'native Windows x64 required')
 archive,tc,scratch=map(Path,sys.argv[1:4]);profile=json.loads((SHARED/'full-census.json').read_text());stage(archive,tc,profile)
 source=ROOT/'tracker-validation/source.json';license=ROOT/'tracker-validation/Tracker-LICENSE.txt';pin(source,SOURCE);pin(license,LICENSE)
 bundle=json.loads(source.read_bytes());need(len(bundle)==34,'exact archived source census');manifest='blood/qa/moon_core/manifest.json';need(h(bundle[manifest].encode())==MANIFEST,'manifest pin');m=json.loads(bundle[manifest]);need(len(m['pins'])==12 and m['tests']==14 and m['native_case_count']==462,'historical test census')
 for n,d in {**m['pins'],**HELPERS}.items():need(h(bundle[n].encode())==d,'exact archive member '+n)
 source_root=scratch/'archive-source';source_root.mkdir();paths={**m['pins'],**HELPERS,manifest:MANIFEST}
 for n,d in paths.items():
  p=source_root/n;need(p.resolve().is_relative_to(source_root.resolve()),'unsafe archive path');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bundle[n].encode());pin(p,d)
 pe=load('pe_probe',source_root/'tools/blood/windows/pe_probe.py',HELPERS['tools/blood/windows/pe_probe.py']);observe=load('tracker_observer',source_root/'tools/blood/windows/win_observe.py',HELPERS['tools/blood/windows/win_observe.py']).run_observed;oracle=load('tracker_oracle',source_root/'tools/blood/web/project_windows_smoke.py',HELPERS['tools/blood/web/project_windows_smoke.py'])
 who=pe.query_process();need(who['host_machine']==0x8664 and who['reported_process_machine']==0,'native AMD64 host/caller')
 pe.classify(0x8664,0,pe.inspect(who['image_path']),0x8664)
 for n in profile['profile']['exe']:
  script=scratch/'trust.ps1';script.write_text("param([string]$p) $s=Get-AuthenticodeSignature -LiteralPath $p; if ($s.Status -ne 'Valid' -or !$s.TimeStamperCertificate -or $s.SignerCertificate.Subject -notmatch 'Anomaly Innovations') { exit 1 }; Write-Output 'Official signed compiler trust PASS'",encoding='utf-8');run(['pwsh','-NoProfile','-File',script,tc/n],os.environ.copy(),scratch)
 allowed={'PATH','SYSTEMROOT','WINDIR','COMSPEC','PATHEXT','INCLUDE','LIB','LIBPATH','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMW6432','SYSTEMDRIVE','VSINSTALLDIR','VCINSTALLDIR','VCTOOLSINSTALLDIR','WINDOWSSDKDIR','WINDOWSSDKVERSION','UNIVERSALCRTSDKDIR','UCRTVERSION'}
 env={n.upper():v for n,v in os.environ.items() if n.upper() in allowed}
 for n in ('home','tmp','cache','cases'):(scratch/n).mkdir()
 env.update(HOME=str(scratch/'home'),USERPROFILE=str(scratch/'home'),LOCALAPPDATA=str(scratch/'home'),APPDATA=str(scratch/'home'),TEMP=str(scratch/'tmp'),TMP=str(scratch/'tmp'),BLOOD_PKG_CACHE=str(scratch/'cache'),BLOOD_TOOLCHAIN='local',BLOOD_STD_STORE=str(tc/'share/blood/std-store'),BLOOD_CC=os.environ['BLOOD_CC'],BLOOD_NO_VERDICT_CACHE='1')
 patch=CORRECTION/'lib.blood';semantic=CORRECTION/'semantic.json';pin(patch,PATCH);pin(semantic,SEMANTIC)
 need(patch.stat().st_size==8127 and semantic.stat().st_size==98310,'overlay census')
 work=scratch/'corrected-source';shutil.copytree(source_root/m['source'],work)
 effective={n[len(m['source'])+1:]:h for n,h in m['pins'].items() if n.startswith(m['source']+'/')}
 need(len(effective)==5 and effective['lib.blood']=='76f9fd2ebecfe66a80bb55adf52054e56d700e4d1bbfb8fdcd0c245b1854551c','original source identity')
 shutil.copyfile(patch,work/'lib.blood');effective['lib.blood']=PATCH
 for n,hv in effective.items():pin(work/n,hv)
 compiler=tc/'bin/blood.exe';digest=sha(compiler);need(run([compiler,'--version'],env,work).strip()==profile['expected_upstream_banner'],'compiler banner')
 run([compiler,'check','--offline'],env,work);run([compiler,'--frozen','check','--offline'],env,work)
 for eng,mode in (('vm','--dev'),('native','--dev'),('native','--release')):
  t=run([compiler,'--frozen','test','--engine',eng,mode,'--offline'],env,work);need('picked=18 executed=18 passed=18 failed=0 skipped=0 refused=0' in t,'suite census')
 exe=work/'moon-core.exe';run([compiler,'--frozen','build','moon_phase.main','--target','x86_64-pc-windows-msvc','--release','--offline','-o',exe],env,work);eh=sha(exe);pe.classify(0x8664,0,pe.inspect(exe),0x8664)
 pack=scratch/'private.zip';members={'moon_phase.exe':exe.read_bytes(),'LICENSE':license.read_bytes(),'SOURCE-MANIFEST.json':canonical({'historical_archive_sha256':SOURCE,'semantic_oracle_sha256':SEMANTIC,'effective_source_sha256':effective,'archive_source_sha256':SOURCE,'compiler_sha256':digest,'exe_sha256':eh})}
 with zipfile.ZipFile(pack,'x',zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 dest=scratch/'extracted';dest.mkdir()
 with zipfile.ZipFile(pack) as z:
  need(z.testzip() is None and sorted(z.namelist())==sorted(members),'package census')
  for n,b in members.items():need(z.read(n)==b,'package bytes');(dest/n).write_bytes(b)
 app=dest/'moon_phase.exe';pin(app,eh)
 def unique(pairs):
  out={}
  for k,v in pairs:need(k not in out,'duplicate JSON key');out[k]=v
  return out
 def reject_const(v):raise ValueError('nonfinite JSON '+v)
 def signed_int(s):return -0.0 if s=='-0' else int(s)
 def num(x):return type(x) in (int,float) and math.isfinite(x)
 def bits(x):
  need(num(x),'non-number phase field');return struct.pack('>d',float(x)).hex()
 fixtures=json.loads(semantic.read_bytes(),object_pairs_hook=unique,parse_constant=reject_const)
 need(type(fixtures) is list and len(fixtures)==474 and h(canonical(fixtures))==SEMANTIC,'semantic manifest canonical identity')
 counts={0:0,2:0};results=[];raw=hashlib.sha256()
 for i,row in enumerate(fixtures):
  args,rc=row['args'],row['rc'];need(type(args) is list and all(type(q) is str and '\0' not in q for q in args) and type(rc) is int and rc in counts,'fixture type')
  o,so,se=observe(app,args,scratch/'cases',env,0x8664,0x8664,timeout=30);oracle.x64_observation(o,0x8664,eh);need(type(o['rc']) is int and o['rc']==rc,'actual process exit differs')
  raw.update(canonical({'index':i,'rc':o['rc'],'stdout_sha256':h(so),'stderr_sha256':h(se)})+b'\n');so,se=oracle.normalize(so),oracle.normalize(se)
  if rc==2:
   need(set(row)=={'args','rc','stdout','stderr'} and row['stdout']=='' and (so,se)==(row['stdout'].encode(),row['stderr'].encode()),'exact invalid diagnostic changed')
   got={'args':args,'rc':o['rc'],'stdout':so.decode('utf-8'),'stderr':se.decode('utf-8')}
  else:
   need(set(row)=={'args','rc','expected'} and not se and so.endswith(b'\n') and so.count(b'\n')==1,'one JSON result line required')
   v=json.loads(so.decode('utf-8'),object_pairs_hook=unique,parse_constant=reject_const,parse_int=signed_int);want=row['expected']
   need(type(v) is dict and set(v)=={'unix_ms','age_days','fraction','label','illumination_pct','night_fallback'},'actual field schema')
   need(type(v['unix_ms']) is int and type(v['label']) is str and type(v['night_fallback']) is bool and num(v['illumination_pct']),'actual field types')
   need(type(want['illumination_tenths']) is int and v['illumination_pct']==want['illumination_tenths']/10.0,'exact one-decimal illumination mismatch')
   got={'args':args,'rc':o['rc'],'expected':{'unix_ms':v['unix_ms'],'age_bits':bits(v['age_days']),'fraction_bits':bits(v['fraction']),'label':v['label'],'illumination_tenths':int(round(v['illumination_pct']*10)),'night_fallback':v['night_fallback']}}
  if canonical(got)!=canonical(row):raise RuntimeError('semantic JS fixture mismatch at index '+str(i)+': '+json.dumps({'got':got,'want':row},sort_keys=True))
  results.append(got);counts[o['rc']]+=1
 need(len(results)==474 and counts=={0:413,2:61} and h(canonical(results))==SEMANTIC,'actual semantic output ledger mismatch')
 need(sha(app)==sha(exe)==eh and sha(compiler)==digest and not any((scratch/'cases').iterdir()),'runtime drift')
 pin(source,SOURCE);pin(patch,PATCH);pin(semantic,SEMANTIC)
 for n,hv in paths.items():pin(source_root/n,hv)
 for n,hv in effective.items():pin(work/n,hv)
 for name,size,hashval,ticks in profile['store_rows']:
  p=tc/'share/blood/std-store'/name;need(p.stat().st_size==size and sha(p)==hashval and (ticks is None or p.stat().st_mtime_ns==int(ticks)),'compiler store or proof timestamp drift')
 print(json.dumps(dict(scope='detached corrected Tracker Moon CLI, pure JS parity only',original_archive=SOURCE,corrected_lib=PATCH,reference_js='4572222c9d06ea2e736be6cd59db5a46064c6b2a76a9c8ded3486d8e0cac436a',compiler=profile['expected_upstream_banner'],store=profile['store'],suite_each=18,suite_runs=3,observed_calls=474,accepted=413,rejected=61,semantic_oracle=SEMANTIC,actual_semantic_ledger=h(canonical(results)),raw_io_ledger=raw.hexdigest(),exe_sha256=eh,temporary_zip_sha256=sha(pack),release=False),sort_keys=True))
if __name__=='__main__':main()
