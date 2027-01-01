"""Real native Windows x64 optional Dashboard structural CSV checker; synthetic cases only."""
import ctypes,hashlib,json,os,platform,runpy,shutil,struct,sys,zipfile,importlib.util
from pathlib import Path
from stage030 import stage,sha,need,run
ROOT=Path(__file__).resolve().parents[3]
PINS={"blood/qa/dashboard_csv/manifest.json":"e479c54054f2bab1c716a2ad1fc7eb68a88b286b18a1af19c4ba39ce4d1d6caa","tools/blood/windows/pe_probe.py":"d7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953","tools/blood/web/win_observe-stdin-proposed.py":"1db0544d525df2062f84e1e84fe0b580588a1b22720738af5395be6ca3149aae","tools/blood/web/project_windows_smoke.py":"929cbd30575c4f614d1603ffd8a77634663ef89547fc7d7e92a8e58cb55031d5"}
VENDOR={"count.blood":"c61b7b6b90af036cb340322d3640fd6b468176498479d905b77656220df43ee2","csv.blood":"1ee558c214e76411cfba634e786ef58afe7d1bca78e8024fc63fb76e8ade45a3","escape.blood":"73780446444dc234650189bcb3d5d9cbe0b23efbdc9721158fa06ce04b628ab9","grammar.blood":"12f7fc71aa37750bc423f0b835170167bdff0ee95011d2d91db63079ef96d3d6","mode.blood":"37c9c28a158c4ec453c9654cb14be1a99afeecb86869626013c4a633d0550ed4","package.blood":"9c00ba950e370a67c54778a5f411f8c1cc107ce1d358e62156cdbb5165f2dd0a","simd.blood":"68f63cd12bd6495c5e216f6d94e3d400be988fd5dee7e3078dbd8e7dfd446c92","stream.blood":"f519e7db754ba578a96fc08a783233e3d170de0bb1b7326c394b1759c842fcd7"}
AGG="74e7efa5c5c413fdd83ac5b1626d775ad7864cc820bd33cf9fbbc0ea10768904"
LEDGER="e97ca35e43aae4d0bd035974b8777c83e243f039c54d110a7b9f34dfb0f53ba2"
def h(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def pin(p,d):need(p.is_file() and not p.is_symlink() and sha(p)==d,"exact source pin: "+p.name)
def load(n,p):
 pin(ROOT/p,PINS[p]);s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def check(pins):
 for n,d in pins.items():pin(ROOT/n,d)
def main():
 need(os.name=="nt" and platform.machine().lower() in ("amd64","x86_64") and struct.calcsize("P")==8 and not sys.flags.optimize,"native Windows x64")
 a,b=ctypes.c_ushort(),ctypes.c_ushort();k=ctypes.WinDLL("kernel32",use_last_error=True);k.GetCurrentProcess.restype=ctypes.c_void_p;k.IsWow64Process2.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_ushort),ctypes.POINTER(ctypes.c_ushort)]
 need(k.IsWow64Process2(k.GetCurrentProcess(),ctypes.byref(a),ctypes.byref(b)) and a.value==0 and b.value==0x8664,"not native AMD64")
 archive,tc,scratch,vendor=map(Path,sys.argv[1:5]);profile=json.loads(Path(__file__).with_name("full-census.json").read_text());stage(archive,tc,profile)
 for n in profile["profile"]["exe"]:
  script=scratch/"trust.ps1";script.write_text("param([string]$p) $s=Get-AuthenticodeSignature -LiteralPath $p; if ($s.Status -ne 'Valid' -or !$s.TimeStamperCertificate -or $s.SignerCertificate.Subject -notmatch 'Anomaly Innovations') { exit 1 }; Write-Output 'Official signed compiler trust PASS'",encoding="utf-8")
  run(["pwsh","-NoProfile","-File",script,tc/n],os.environ.copy(),scratch)
 check(PINS);qa=ROOT/"blood/qa/dashboard_csv";m=json.loads((qa/"manifest.json").read_text());need(len(m["pins"])==22 and m["tests"]==3 and m["native_case_count"]==690,"historical manifest contract")
 check(m["pins"]);source=ROOT/m["source"];work=scratch/"source";work.mkdir()
 originals={n:d for n,d in m["pins"].items() if n.startswith(m["source"]+"/")};need(len(originals)==14 and {p.relative_to(ROOT).as_posix() for p in source.rglob("*") if p.is_file()}==set(originals),"historical source census")
 effective={}
 for n,d in originals.items():
  rel=Path(n).relative_to(m["source"]);p=work/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/n,p);effective[rel.as_posix()]=d
 for n,d in VENDOR.items():
  pin(vendor/n,d);shutil.copyfile(vendor/n,work/"vendor/csv"/n);effective["vendor/csv/"+n]=d
 rows=[]
 for n,d in sorted(effective.items()):
  p=work/n;pin(p,d);raw=p.read_bytes();rows.append(dict(path=n,bytes=len(raw),sha256=d,blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
 need(len(rows)==14 and sum(x["bytes"] for x in rows)==206105 and h(canonical(rows))=="5a8861bbacea04825dd4399aab6f5f4e931ea435a63ee92cff7cf79938dde93a","exact .30 staged source digest")
 pe=load("pe_probe","tools/blood/windows/pe_probe.py");obs=load("dash_observer","tools/blood/web/win_observe-stdin-proposed.py");oracle=load("dash_oracle","tools/blood/web/project_windows_smoke.py")
 allowed={"PATH","SYSTEMROOT","WINDIR","COMSPEC","PATHEXT","INCLUDE","LIB","LIBPATH","PROGRAMFILES","PROGRAMFILES(X86)","PROGRAMW6432","SYSTEMDRIVE","VSINSTALLDIR","VCINSTALLDIR","VCTOOLSINSTALLDIR","WINDOWSSDKDIR","WINDOWSSDKVERSION","UNIVERSALCRTSDKDIR","UCRTVERSION"}
 env={n.upper():v for n,v in os.environ.items() if n.upper() in allowed}
 for n in ("home","tmp","cache","cases"):(scratch/n).mkdir()
 env.update(HOME=str(scratch/"home"),USERPROFILE=str(scratch/"home"),LOCALAPPDATA=str(scratch/"home"),APPDATA=str(scratch/"home"),TEMP=str(scratch/"tmp"),TMP=str(scratch/"tmp"),BLOOD_PKG_CACHE=str(scratch/"cache"),BLOOD_TOOLCHAIN="local",BLOOD_STD_STORE=str(tc/"share/blood/std-store"),BLOOD_CC=os.environ["BLOOD_CC"],BLOOD_NO_VERDICT_CACHE="1")
 compiler=tc/"bin/blood.exe";need(run([compiler,"--version"],env,work).strip()==profile["expected_upstream_banner"],"compiler banner")
 run([compiler,"check","--offline"],env,work);run([compiler,"--frozen","check","--offline"],env,work)
 for eng,mode in (("vm","--dev"),("native","--dev"),("native","--release")):
  t=run([compiler,"--frozen","test","--engine",eng,mode,"--offline"],env,work);need("picked=3 executed=3 passed=3 failed=0 skipped=0 refused=0" in t,"suite census")
 exe=work/"checker.exe";run([compiler,"--frozen","build","dashboard_csv.main","--target","x86_64-pc-windows-msvc","--release","--offline","-o",exe],env,work);digest=sha(exe);need(pe.inspect(exe)["machine"]==0x8664,"PE architecture")
 packet=scratch/"temporary-candidate.zip";files={"dashboard_csv.exe":exe.read_bytes(),"LICENSE":(work/"vendor/csv/LICENSE").read_bytes(),"SOURCE-MANIFEST.json":canonical(rows)}
 with zipfile.ZipFile(packet,"x",zipfile.ZIP_DEFLATED) as z:
  for n,v in sorted(files.items()):z.writestr(n,v)
 dest=scratch/"extracted";dest.mkdir()
 with zipfile.ZipFile(packet) as z:
  need(z.testzip() is None and sorted(z.namelist())==sorted(files),"package census")
  for n,v in files.items():
   need(z.read(n)==v,"package data differs");(dest/n).write_bytes(v)
 app=dest/"dashboard_csv.exe";pin(app,digest);need(pe.inspect(app)["machine"]==0x8664,"extracted architecture")
 cases=runpy.run_path(str(qa/"cases.py"))["dashboard_cases"];counts={0:0,2:0};agg=hashlib.sha256();ledger=hashlib.sha256();raw=hashlib.sha256();n=0
 for i,t in enumerate(cases(qa)):
  args,data,rc,out,err=t;need(type(rc) is int and rc in (0,2) and type(data) is bytes and len(data)<=8*1024*1024+1,"fixture contract")
  o,so,se=obs.run_observed(app,args,scratch/"cases",env,0x8664,0x8664,timeout=30,stdin_data=data);row=oracle.observed_result(o,so,se,t,0x8664,digest)
  need(row["normalized_output_exact"] is True and b"PRIVATE_SYNTHETIC_TOKEN" not in so+se,"unexpected fixture output");raw.update(canonical({"index":i,**row})+b"\n")
  so,se=oracle.normalize(so),oracle.normalize(se);counts[o["rc"]]+=1;n+=1;agg.update(str(o["rc"]).encode()+so+se)
  ledger.update(canonical(dict(index=i,args=args,input_bytes=len(data),input_sha256=h(data),rc=o["rc"],stdout_bytes=len(so),stdout_sha256=h(so),stderr_bytes=len(se),stderr_sha256=h(se)))+b"\n")
 need((n,counts,agg.hexdigest(),ledger.hexdigest())==(690,{0:229,2:461},AGG,LEDGER),"historical exact oracle mismatch")
 need(sha(app)==sha(exe)==digest and not any((scratch/"cases").iterdir()),"executable or case dir drift");check(PINS);check(m["pins"])
 for n,d in effective.items():pin(work/n,d)
 print(json.dumps(dict(scope="native Windows x64 optional Dashboard CSV structural CLI and temporary package only; no Pandas/Streamlit/app or release",compiler=profile["expected_upstream_banner"],store=profile["store"],host="0x8664",suite_each=3,suite_runs=3,accepted=229,rejected=461,observed_calls=690,normalized_aggregate=AGG,normalized_ledger=LEDGER,raw_ledger=raw.hexdigest(),exe_sha256=digest,temporary_zip_sha256=sha(packet),release=False),sort_keys=True))
if __name__=="__main__":main()
