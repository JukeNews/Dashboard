"""Archived optional Tracker Moon CLI compiler compatibility only."""
import hashlib,json,os,platform,struct,sys,zipfile,importlib.util
from pathlib import Path
from stage030 import stage,sha,need,run
ROOT=Path(__file__).resolve().parents[3]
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
 archive,tc,scratch=map(Path,sys.argv[1:4]);profile=json.loads(Path(__file__).with_name('full-census.json').read_text());stage(archive,tc,profile)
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
 compiler=tc/'bin/blood.exe';work=source_root/m['source'];digest=sha(compiler);need(run([compiler,'--version'],env,work).strip()==profile['expected_upstream_banner'],'compiler banner')
 run([compiler,'check','--offline'],env,work);run([compiler,'--frozen','check','--offline'],env,work)
 for eng,mode in (('vm','--dev'),('native','--dev'),('native','--release')):
  t=run([compiler,'--frozen','test','--engine',eng,mode,'--offline'],env,work);need('picked=14 executed=14 passed=14 failed=0 skipped=0 refused=0' in t,'suite census')
 exe=work/'moon-core.exe';run([compiler,'--frozen','build','moon_phase.main','--target','x86_64-pc-windows-msvc','--release','--offline','-o',exe],env,work);eh=sha(exe);pe.classify(0x8664,0,pe.inspect(exe),0x8664)
 pack=scratch/'private.zip';members={'moon_phase.exe':exe.read_bytes(),'LICENSE':license.read_bytes(),'SOURCE-MANIFEST.json':canonical({'source_sha256':m['pins'],'archive_source_sha256':SOURCE,'compiler_sha256':digest,'exe_sha256':eh})}
 with zipfile.ZipFile(pack,'x',zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 dest=scratch/'extracted';dest.mkdir()
 with zipfile.ZipFile(pack) as z:
  need(z.testzip() is None and sorted(z.namelist())==sorted(members),'package census')
  for n,b in members.items():need(z.read(n)==b,'package bytes');(dest/n).write_bytes(b)
 app=dest/'moon_phase.exe';pin(app,eh);fixtures=json.loads((source_root/'blood/qa/moon_core/known-cli.json').read_bytes());counts={0:0,2:0};agg=hashlib.sha256();ledger=hashlib.sha256();raw=hashlib.sha256();n=0
 for i,row in enumerate(fixtures):
  args,rc,out,err=row['args'],row['rc'],row['stdout'].encode(),row['stderr'].encode();need(type(rc) is int and rc in counts and type(args) is list and all(type(q) is str and '\0' not in q for q in args),'fixture tuple')
  o,so,se=observe(app,args,scratch/'cases',env,0x8664,0x8664,timeout=30);proof=oracle.observed_result(o,so,se,(args,None,rc,out,err),0x8664,eh);need(proof['normalized_output_exact'] is True,'fixture mismatch');raw.update(canonical({'index':i,**proof})+b'\n');so,se=oracle.normalize(so),oracle.normalize(se);counts[o['rc']]+=1;n+=1;agg.update(str(o['rc']).encode()+so+se);ledger.update(canonical(dict(index=i,args=args,rc=o['rc'],stdout_bytes=len(so),stdout_sha256=h(so),stderr_bytes=len(se),stderr_sha256=h(se)))+b'\n')
 need((n,counts,agg.hexdigest(),ledger.hexdigest())==(462,{0:401,2:61},AGG,LEDGER),'historical fixture mismatch');need(sha(app)==sha(exe)==eh and sha(compiler)==digest and not any((scratch/'cases').iterdir()),'runtime drift');pin(source,SOURCE)
 for n,d in paths.items():pin(source_root/n,d)
 print(json.dumps(dict(scope='archived optional Tracker Moon CLI compiler compatibility only; current live Tracker source and app deployment unchanged',original_archive=SOURCE,main_web_blob='178842dc03e8fbacf794095b80789b988a3f8a20',known_current_js_label_mismatches=3,compiler=profile['expected_upstream_banner'],store=profile['store'],suite_each=14,suite_runs=3,observed_calls=462,accepted=401,rejected=61,normalized_aggregate=AGG,normalized_ledger=LEDGER,raw_ledger=raw.hexdigest(),exe_sha256=eh,temporary_zip_sha256=sha(pack),release=False),sort_keys=True))
if __name__=='__main__':main()
