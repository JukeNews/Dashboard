"""Real native Linux ARM64 Blood 0.0.30 optional Dashboard structural CSV CLI.
Only public, pinned source and exact synthetic oracle; no application/data/deploy/release.
"""
import hashlib,json,os,platform,re,runpy,shutil,struct,sys,tarfile,subprocess
from pathlib import Path
# Reuse the already-qualified immutable shared official archive census helper.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"macos030"))
from census_arm import census,native_header
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
PINS={
    "blood/qa/dashboard_csv/manifest.json":"e479c54054f2bab1c716a2ad1fc7eb68a88b286b18a1af19c4ba39ce4d1d6caa",
    "blood/qa/macos030/census_arm.py":"60fb933453a9d5e0dddef6c6349734ef1daa0e4cd1d1b2b02d1ecc499ffe72b6",
    "blood/qa/linuxarm030/linux-profile.json":"65088aa6a9e1a1806522bcd65673791bda1c25504b71d2edb6b4c20a531bb598",
    "LICENSE":"78fefd8c43863fbf2f9e37f40c163fe71b9c03beea7d7868e9b54700f6e1a3e4",
}
VENDOR={"count.blood":"c61b7b6b90af036cb340322d3640fd6b468176498479d905b77656220df43ee2","csv.blood":"1ee558c214e76411cfba634e786ef58afe7d1bca78e8024fc63fb76e8ade45a3","escape.blood":"73780446444dc234650189bcb3d5d9cbe0b23efbdc9721158fa06ce04b628ab9","grammar.blood":"12f7fc71aa37750bc423f0b835170167bdff0ee95011d2d91db63079ef96d3d6","mode.blood":"37c9c28a158c4ec453c9654cb14be1a99afeecb86869626013c4a633d0550ed4","package.blood":"9c00ba950e370a67c54778a5f411f8c1cc107ce1d358e62156cdbb5165f2dd0a","simd.blood":"68f63cd12bd6495c5e216f6d94e3d400be988fd5dee7e3078dbd8e7dfd446c92","stream.blood":"f519e7db754ba578a96fc08a783233e3d170de0bb1b7326c394b1759c842fcd7"}
AGG="74e7efa5c5c413fdd83ac5b1626d775ad7864cc820bd33cf9fbbc0ea10768904"
LEDGER="e97ca35e43aae4d0bd035974b8777c83e243f039c54d110a7b9f34dfb0f53ba2"
SOURCE_DIGEST="5a8861bbacea04825dd4399aab6f5f4e931ea435a63ee92cff7cf79938dde93a"
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):
    with Path(p).open("rb") as s:return hashlib.file_digest(s,"sha256").hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def pin(p,d):need(p.is_file() and not p.is_symlink() and sha(p)==d,"exact source pin: "+p.name)
def check(pins):
    for n,d in pins.items():pin(ROOT/n,d)
def run(args,env,cwd,timeout=300):
    q=subprocess.run([str(x) for x in args],cwd=cwd,env=env,capture_output=True,timeout=timeout)
    print((q.stdout+q.stderr).decode("utf-8","replace"),end="",flush=True)
    need(q.returncode==0,"command failed: "+str(args[0]))
    return q.stdout.decode("utf-8","strict")
def arm(p,env,cwd):
    with p.open("rb") as f:
        header=native_header(f.read(64),"linux-arm64")
    need(header["format"]=="ELF64" and header["machine"]==183,"expected native AArch64 ELF")
    return header
def system_dependencies(p,env,cwd):
    dynamic=run(["/usr/bin/readelf","-dW",p],env,cwd)
    names=re.findall(r"\(NEEDED\).*?Shared library: \[([^\]]+)\]",dynamic)
    allowed={"libc.so.6","libm.so.6","libgcc_s.so.1","libdl.so.2","libpthread.so.0","librt.so.1","libatomic.so.1"}
    need("libc.so.6" in names and set(names)<=allowed and "(RPATH)" not in dynamic and "(RUNPATH)" not in dynamic,"unexpected non-system dynamic dependency")
    program=run(["/usr/bin/readelf","-lW",p],env,cwd)
    interpreter=re.findall(r"Requesting program interpreter: ([^\]]+)\]",program)
    need(len(interpreter)==1 and interpreter[0] in ("/lib/ld-linux-aarch64.so.1","/lib64/ld-linux-aarch64.so.1","/lib/aarch64-linux-gnu/ld-linux-aarch64.so.1"),"unexpected non-AArch64 interpreter")
    return names
def suite(compiler,source,count,env,entry):
    need(run([compiler,"check","--offline"],env,source).strip()=="ok: check","source check")
    need(run([compiler,"--frozen","check","--offline"],env,source).strip()=="ok: check","frozen check")
    for eng,mode in (("vm","--dev"),("native","--dev"),("native","--release")):
        t=run([compiler,"--frozen","test","--engine",eng,mode,"--offline"],env,source)
        need(f"picked={count} executed={count} passed={count} failed=0 skipped=0 refused=0" in t,"suite census")
    exe=source/"native-component"
    run([compiler,"--frozen","build",entry,"--release","--offline","-o",exe],env,source)
    arm(exe,env,source)
    system_dependencies(exe,env,source)
    return exe
def make_env(work,tc,cc):
    for n in ("home","tmp","cache"):(work/n).mkdir()
    return {"HOME":str(work/"home"),"TMPDIR":str(work/"tmp"),"PATH":str(cc.parent)+":/usr/bin:/bin","BLOOD_TOOLCHAIN":"local",
            "BLOOD_STD_STORE":str(tc/"std-store"),"BLOOD_CC":str(cc),"BLOOD_PKG_CACHE":str(work/"cache"),
            "BLOOD_OFFLINE":"1","BLOOD_NO_VERDICT_CACHE":"1","SOURCE_DATE_EPOCH":"0"}
def package(binpath,work,source,tc,rows):
    packet=work/"temporary-component.tar.gz";meta=work/"SOURCE-MANIFEST.json";meta.write_bytes(canonical(rows))
    members={"dashboard_csv":binpath,"LICENSE":ROOT/"LICENSE","CSV-UPSTREAM-MIT.txt":source/"vendor/csv/LICENSE",
             "BLOOD-LICENSE":tc/"LICENSE","THIRD-PARTY-NOTICES.md":tc/"THIRD-PARTY-NOTICES.md",
             "UNICODE-LICENSE.txt":tc/"UNICODE-LICENSE.txt","SOURCE-MANIFEST.json":meta}
    with tarfile.open(packet,"x:gz") as tf:
        for n,p in sorted(members.items()):tf.add(p,arcname=n,recursive=False)
    dest=work/"extracted component with spaces";dest.mkdir()
    with tarfile.open(packet,"r:gz") as tf:
        entries=tf.getmembers()
        need(len(entries)==len(members) and {m.name for m in entries}==set(members) and all(m.isfile() for m in entries),"package census")
        for m in entries:
            p=dest/m.name
            with tf.extractfile(m) as src,p.open("xb") as f:shutil.copyfileobj(src,f)
            os.chmod(p,m.mode&0o777);pin(p,sha(members[m.name]))
    need(os.access(dest/"dashboard_csv",os.X_OK),"extracted executable mode")
    return dest/"dashboard_csv",packet,{n:sha(p) for n,p in members.items()}
def exact_cases(exe,qa,cwd,env):
    counts={0:0,2:0};agg=hashlib.sha256();ledger=hashlib.sha256();n=0
    digest=sha(exe)
    oracle=runpy.run_path(str(qa/"cases.py"))["dashboard_cases"]
    for i,(args,data,rc,out,err) in enumerate(oracle(qa)):
        need(type(rc) is int and rc in (0,2) and type(data) is bytes and len(data)<=8*1024*1024+1,"fixture contract")
        q=subprocess.run([str(exe),*args],input=data,cwd=cwd,env=env,capture_output=True,timeout=30)
        need((q.returncode,q.stdout,q.stderr)==(rc,out,err),"native known-answer mismatch (fixture index "+str(i)+")")
        need(b"PRIVATE_SYNTHETIC_TOKEN" not in q.stdout+q.stderr,"synthetic token leaked")
        counts[q.returncode]+=1;n+=1;agg.update(str(q.returncode).encode()+q.stdout+q.stderr)
        ledger.update(canonical(dict(index=i,args=args,input_bytes=len(data),input_sha256=h(data),rc=q.returncode,
                  stdout_bytes=len(q.stdout),stdout_sha256=h(q.stdout),stderr_bytes=len(q.stderr),stderr_sha256=h(q.stderr)))+b"\n")
    need((n,counts,agg.hexdigest(),ledger.hexdigest())==(690,{0:229,2:461},AGG,LEDGER),"historical exact oracle mismatch")
    need(sha(exe)==digest and not any(cwd.iterdir()),"native executable or empty execution directory drift")
    return {"cases":n,"accepted":counts[0],"rejected":counts[2],"output_aggregate":agg.hexdigest(),"ledger":ledger.hexdigest(),"no_stdout_normalization":True}
def main():
    need(platform.system()=="Linux" and platform.machine()=="aarch64" and os.environ.get("RUNNER_ARCH")=="ARM64" and struct.calcsize("P")==8 and not sys.flags.optimize,"requires native Linux ARM64")
    # Validate actual running Python image, not just uname or a guest label.
    arm(Path("/proc/self/exe"),{},Path.cwd())
    archive,work,vendor=map(lambda x:Path(x).resolve(),sys.argv[1:4])
    check(PINS)
    profile=json.loads((HERE/"linux-profile.json").read_text())
    tc=work/"toolchain";census(archive,"linux-arm64",tc,profile)
    cc=Path(os.environ["BLOOD_CC"]);need(cc.is_file() and cc.is_absolute(),"host toolchain missing")
    env=make_env(work,tc,cc)
    for n in ("blood","blood-dev"):
        p=tc/n;arm(p,env,work)
    need(run([cc,"-dumpmachine"],env,work).strip().startswith("aarch64"),"Clang is not native ARM64")
    compiler=tc/"blood";need(run([compiler,"--version"],env,work).strip()==profile["banner"],"compiler banner changed")
    qa=ROOT/"blood/qa/dashboard_csv";m=json.loads((qa/"manifest.json").read_text())
    need(len(m["pins"])==22 and m["native_case_count"]==690 and m["tests"]==3,"historical manifest")
    check(m["pins"])
    source=ROOT/m["source"]
    originals={n:d for n,d in m["pins"].items() if n.startswith(m["source"]+"/")}
    need(len(originals)==14 and {p.relative_to(ROOT).as_posix() for p in source.rglob("*") if p.is_file()}==set(originals),"historical source census")
    staged=work/"source";staged.mkdir();effective={}
    for n,d in originals.items():
        rel=Path(n).relative_to(m["source"]);p=staged/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/n,p);effective[rel.as_posix()]=d
    for n,d in VENDOR.items():
        pin(vendor/n,d);shutil.copyfile(vendor/n,staged/"vendor/csv"/n);effective["vendor/csv/"+n]=d
    rows=[]
    for n,d in sorted(effective.items()):
        p=staged/n;pin(p,d);raw=p.read_bytes();rows.append(dict(path=n,bytes=len(raw),sha256=d,blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
    need(len(rows)==14 and sum(x["bytes"] for x in rows)==206105 and h(canonical(rows))==SOURCE_DIGEST,"exact .30 candidate differs from Windows proof")
    # Actual independent compiler known-answer gate before the CSV component.
    canary=work/"compiler-canary";canary.mkdir()
    for p in (qa/"compiler-canary").glob("*.blood"):shutil.copyfile(p,canary/p.name)
    canary_exe=suite(compiler,canary,5,env,"pair_gate.main")
    known=subprocess.run([str(canary_exe)],cwd=canary,env=env,capture_output=True,timeout=30)
    expect=(qa/"compiler-canary/expected.txt").read_bytes()
    need((known.returncode,known.stdout,known.stderr)==(0,expect,b"") and h(known.stdout)=="f79a30c211c71bdc07923e1d9babe6317f1b8ccd5d7057eba7458ab783b805e0","actual compiler known-answer mismatch")
    exe=suite(compiler,staged,3,env,m["entry"]);digest=sha(exe)
    app,packet,package_hashes=package(exe,work,staged,tc,rows)
    pin(app,digest);arm(app,env,app.parent);dependencies=system_dependencies(app,env,app.parent)
    # Use a clean environment without compiler/store paths for the extracted runtime.
    case_dir=work/"empty execution directory";case_dir.mkdir()
    runtime_env={"HOME":str(work/"home"),"TMPDIR":str(work/"tmp"),"PATH":"/usr/bin:/bin","LANG":"C"}
    cases=exact_cases(app,qa,case_dir,runtime_env)
    check(PINS);check(m["pins"])
    for n,d in effective.items():pin(staged/n,d)
    need(sha(app)==sha(exe)==digest,"packaged binary drift")
    print(json.dumps({"scope":"native Linux ARM64 optional Dashboard CSV structural component, synthetic data and temporary extracted executable only; not Streamlit/Pandas application or release",
                      "host":"Linux aarch64 (native ELF Python, compiler and component)","system_dependencies":dependencies,"compiler":profile["banner"],"compiler_sha256":profile["members"]["blood"]["sha256"],
                      "store_sha256":profile["store_sha256"],"store_files":profile["store_files"],"archive_sha256":profile["archive_sha256"],
                      "source_files":len(rows),"source_bytes":sum(r["bytes"] for r in rows),"source_manifest_sha256":SOURCE_DIGEST,
                      "compiler_canary":{"suite_runs":3,"tests_each":5,"oracle_sha256":h(known.stdout)},"component_suite":{"suite_runs":3,"tests_each":3},
                      "actual_extracted_native_cases":cases,"native_exe_sha256":digest,"temporary_package_sha256":sha(packet),
                      "temporary_package_members":package_hashes,"release":False,"uploaded_binary":False},sort_keys=True))
if __name__=="__main__":main()
