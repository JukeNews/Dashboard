"""Standalone Tracker and Dashboard native Windows ARM64 component proof, isolated branch only."""
from __future__ import annotations
import hashlib,json,os,re,shutil,struct,subprocess,sys,tempfile,urllib.request,zipfile,time,runpy,importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
PARENT="1ac854c09a865ba7d7eb0917dd4cbaf24651ff8c"
PARENT_TREE="74231ded2728cc70a36599ec63a77bf4af16a788"
DASH_BASE="5797e535ee7a8f6a3acfa8c0b03af598e28faf72"
TRACK_CTRL="2775bf39160fa601a8a16380cbf2722260adc686"
TRACK_CTRL_TREE="87f0140212115af6af36be2accb5e7d235f4b688"
TRACK_BASE="98cf6bfbe95a84f498a2b1899a4fb39255fb8b31"
TRACK_TREE="05afd40148809081af75a2a7d4edc94be1f06ee3"
TRACK_BUNDLE_SHA="3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968"
TRACK_LICENSE_SHA="9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a"
DASH_LICENSE_SHA="78fefd8c43863fbf2f9e37f40c163fe71b9c03beea7d7868e9b54700f6e1a3e4"
DASH_MANIFEST="blood/qa/dashboard_csv/manifest.json"
DASH_MANIFEST_SHA="e479c54054f2bab1c716a2ad1fc7eb68a88b286b18a1af19c4ba39ce4d1d6caa"
BRANCH="verify/web-native-arm64-028"
WORKFLOW=".github/workflows/blood-web-native-arm64-proof.yml"
SCRIPT="tools/blood/web/native_arm64_web_proof.py"
TARGET="aarch64-pc-windows-msvc"
ARM=0xAA64
X64=0x8664
ARCHIVE_SHA="096ab95093b94792736121437f43f5eed7a240d14030196c126db79dd1f6aa0b"
ARCHIVE_SIZE=129425723
COMPILER_SHA="e2a1d678905cff4d0b4b49f8431a51142958643cea372db82a0faef96617b911"
COMPILER_BANNER="blood 0.0.28 (#905363dd, store vintage #b6a0044a)"
URL="https://github.com/anomalyco/blood/releases/download/v0.0.28/blood-0.0.28-windows-x86_64.zip"
CASES_SHA="83b8c5b9bcb1dfe30a0c556a29629499a4a9d6218c91d95285bee8186c63df15"
TRACK_PINS={
"blood/moon_core/package.blood":"48effac47698cdc24e010adf81891aefade115710177a7c8f684009b3e3187d9",
"blood/moon_core/main.blood":"bdbbebef489fb9c0e890b7ad022bc7669d7042d68d406f8a66040756e14ce2b3",
"blood/moon_core/lib.blood":"76f9fd2ebecfe66a80bb55adf52054e56d700e4d1bbfb8fdcd0c245b1854551c",
"blood/qa/moon_core/known-cli.json":"ae0c89dabf533f6bb43d3078527eb763839551049d924205602015d234e00586",
"blood/qa/moon_core/cases.py":CASES_SHA}
DASH_DELTA="blood/qa/dashboard_csv/vendor_028.py"
DASH_DELTA_SHA="0ab1ddee9d5119a21da0884e43d946668beb93edb6fbf384b5b4c790a4b68162"
DASH_CSV_SHA="4cc51388521f514b7ba10694750cab2a44a7cea05170c004cb41e370481eaf45"
VENDOR_028={
"vendor/csv/count.blood":"1e90ec907baf73c643b199f378d49ae553faf3adba0d4fc184f458f550499d59",
"vendor/csv/csv.blood":"e6fa7f2b8646549ef9536dcc525e3a9b92afcb6811deaff2ed29766b31fc1a09",
"vendor/csv/escape.blood":"952e4b9af1cb7a898d8f0115958c4c589eedf1df013a9ccca9ebf4445682aedb",
"vendor/csv/grammar.blood":"1bdadeedc52fcc6bbd09125786e09d056ab1543ff86013a21f76566edc13c126",
"vendor/csv/mode.blood":"37c9c28a158c4ec453c9654cb14be1a99afeecb86869626013c4a633d0550ed4",
"vendor/csv/package.blood":"9c00ba950e370a67c54778a5f411f8c1cc107ce1d358e62156cdbb5165f2dd0a",
"vendor/csv/simd.blood":"68f63cd12bd6495c5e216f6d94e3d400be988fd5dee7e3078dbd8e7dfd446c92",
"vendor/csv/stream.blood":"21e3e28bc5312d95df0ef891f59ec9feb82fed5b1103b19b04b74c5bce84e62d"}
HELPERS={
"tools/blood/windows/pe_probe.py":"d7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953",
"tools/blood/windows/stage_archive.py":"c75ba1f6cd11c2289af0c4dcf1ba6ad1ebe89a56c54ee340159e3ee6c7c69533",
"tools/blood/windows/pins-windows.json":"92de6c5c085ee6d875c32c394ed316d280b8a92028a27cf6490e831b6343a79c",
"tools/blood/windows/win_observe.py":"6fae5cfa6be645d4a861e4e8e0f5facfab04aa3e162d0222633b0d3d3ce28bbc",
"tools/blood/web/win_observe-stdin-proposed.py":"1db0544d525df2062f84e1e84fe0b580588a1b22720738af5395be6ca3149aae"}
EXPECTED={
"tracker":{"name":"Tracker Moon CLI","entry":"moon_phase.main","file":"moon_phase-windows-arm64.exe","archive":"Tracker-Moon-CLI-Blood-0.0.28-Windows-native-ARM64-RC.zip","vm":14,"cases":462,"good":401,"bad":61,"oracle":"c691a46b9585890f9d9b96a8816782040d13a8f3815f06e035970d7270a1ce40"},
"dashboard":{"name":"Dashboard CSV structural preflight","entry":"dashboard_csv.main","file":"dashboard_csv-windows-arm64.exe","archive":"Dashboard-CSV-Blood-0.0.28-Windows-native-ARM64-RC.zip","vm":3,"cases":690,"good":229,"bad":461,"oracle":"46dc418ff8b7e71c33220f887ee1e3947b3a0334e17fe27c5ab4d5d9cfe8cb73"}}
NOTICES={
"LICENSE":"b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021",
"THIRD-PARTY-NOTICES.md":"64e61d840d0c7d7ed629eccf392f2845a9e1ab32f03d3ea94bc3eb0575fc179d",
"UNICODE-LICENSE.txt":"e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96"}
PURE={"load-config-absent","load-config-older-than-CHPE-field","no-CHPE-pointer-in-declared-load-config"}
RUNTIME={"kernel32.dll","ntdll.dll","vcruntime140.dll","vcruntime140_1.dll","ucrtbase.dll",
"api-ms-win-core-synch-l1-2-0.dll","api-ms-win-crt-environment-l1-1-0.dll","api-ms-win-crt-heap-l1-1-0.dll",
"api-ms-win-crt-locale-l1-1-0.dll","api-ms-win-crt-math-l1-1-0.dll","api-ms-win-crt-runtime-l1-1-0.dll",
"api-ms-win-crt-stdio-l1-1-0.dll","api-ms-win-crt-string-l1-1-0.dll","api-ms-win-crt-convert-l1-1-0.dll"}
ALLOWED={"PATH","PATHEXT","SystemRoot","WINDIR","SystemDrive","ComSpec","ProgramFiles","ProgramFiles(x86)","ProgramW6432","INCLUDE","LIB","LIBPATH","VSINSTALLDIR","VCINSTALLDIR","VCToolsInstallDir","WindowsSdkDir","WindowsSDKVersion","UniversalCRTSdkDir","UCRTVersion","VSCMD_ARG_TGT_ARCH","VSCMD_ARG_HOST_ARCH"}
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def hashfile(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def canonical(obj):return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
def aggregate(rows):return sha(json.dumps([[x["rc"],x["stdout_sha256"],x["stderr_sha256"]] for x in rows],separators=(",",":")).encode("ascii"))
def native_int(v,n):return type(v) is int and v==n
def pure(im,digest):
    need(native_int(im["machine"],ARM) and im["format"]=="PE32+" and im["dll"] is False,"not an ARM64 EXE")
    need(im["hybrid_evidence"] in PURE and im["dynamic_reloc_table_present"] is False,"hybrid or dynamic relocation evidence")
    need(im["sha256"]==digest,"PE digest mismatch")
def observed_record(res,digest,out,err):
    im=res["image"];a=res["architecture"];pure(im,digest)
    need(res["actual_image_matches"] is True and res["process_executed"] is True,"actual child not executed/pinned")
    need(native_int(a["artifact_machine"],ARM) and native_int(a["host_machine"],ARM) and native_int(a["reported_process_machine"],0),"actual child/host not native ARM64")
    need(a["route"]=="windows-arm64-abi-observation-held" and a["native_arm64_qualified"] is False and a["execution_verified"] is False,"unexpected base observer scope")
    rc=res["rc"];need(type(rc) is int and 0<=rc<=0xffffffff,"invalid child status")
    return {"rc":rc,"stdout_sha256":sha(out),"stderr_sha256":sha(err),"image_sha256":digest,
            "artifact_machine":im["machine"],"host_machine":a["host_machine"],"process_machine":a["reported_process_machine"],"actual_image_matches":True,"process_executed":True}
def direct_imports(path):
    b=path.read_bytes()
    def u(o,n):
        need(0<=o and o+n<=len(b),"truncated PE field");return int.from_bytes(b[o:o+n],"little")
    pe=u(0x3c,4);need(b[pe:pe+4]==b"PE\0\0","invalid PE")
    n=u(pe+6,2);sz=u(pe+20,2);o=pe+24
    need(u(o,2)==0x20b and sz>=112,"not PE32+")
    dirs=u(o+108,4);need(dirs*8<=sz-112,"PE directories out of range")
    t=o+sz;sec=[(u(t+40*i+12,4),u(t+40*i+20,4),u(t+40*i+16,4)) for i in range(n)]
    def at(rva,size):
        matches=[raw+rva-va for va,raw,count in sec if va<=rva and rva-va+size<=count]
        need(len(matches)==1,"unmapped/ambiguous PE RVA");x=matches[0];u(x,size) if size<=8 else need(x+size<=len(b),"truncated PE extent")
        return x
    def directory(i):return (u(o+112+8*i,4),u(o+116+8*i,4)) if i<dirs else (0,0)
    need(directory(13)==(0,0) and directory(14)==(0,0) and directory(4)==(0,0),"delay imports, CLR or signature outside this artifact gate")
    rva,size=directory(1);need(rva>0 and size>=20 and size<=65536,"unexpected import directory")
    pos=at(rva,size);names=[];ended=False
    for off in range(pos,pos+size-19,20):
        if b[off:off+20]==b"\0"*20:ended=True;break
        name_rva=u(off+12,4);name_pos=at(name_rva,1);end=b.find(b"\0",name_pos,name_pos+256)
        need(end>name_pos,"bad PE import DLL name")
        name=b[name_pos:end].decode("ascii").lower();need(re.fullmatch(r"[a-z0-9_.-]+\.dll",name) is not None,"invalid DLL name")
        need(at(name_rva,end-name_pos+1)==name_pos,"unbacked import name")
        names.append(name)
    need(ended and names and len(set(names))==len(names),"unterminated or duplicate import entries")
    unexpected=[n for n in names if n not in RUNTIME and re.fullmatch(r"api-ms-win-crt-[a-z0-9-]+\.dll",n) is None]
    need(not unexpected and "kernel32.dll" in names,"unexpected direct DLL imports: "+repr(unexpected))
    return sorted(names)

def llvm_printed_tokens(line):
    """LLVM22 Command::Print / sys::printArg: quoted args escape backslash, quote and dollar."""
    tokens=[];i=0
    while i<len(line):
        if line[i].isspace():i+=1;continue
        if line[i]=='"':
            i+=1;buf=[]
            while i<len(line) and line[i]!='"':
                if line[i]=='\\':
                    i+=1;need(i<len(line) and line[i] in ('"','\\','$'),"unexpected LLVM quoted escape")
                buf.append(line[i]);i+=1
            need(i<len(line) and line[i]=='"',"unterminated LLVM argument");i+=1
            need(i==len(line) or line[i].isspace(),"ambiguous LLVM token boundary")
            tokens.append("".join(buf));continue
        j=i
        while i<len(line) and not line[i].isspace(): i+=1
        tokens.append(line[j:i])
    return tokens
def dry_plan(raw,clang,lld):
    """Check actual executable and target switches, not incidental arm64 path spellings."""
    import ntpath
    need(len(raw)<=64*1024,"unexpectedly large Clang dry plan")
    def path(s):return ntpath.normcase(ntpath.normpath(str(s)))
    commands=[llvm_printed_tokens(line.strip()) for line in raw.decode("utf-8","strict").splitlines() if line.lstrip().startswith('"')]
    need(len(commands)==2 and all(commands),"expected exactly one cc1 and one link command")
    cc,link=commands
    need(ntpath.isabs(cc[0]) and path(cc[0])==path(clang) and cc.count("-cc1")==1,"wrong Clang cc1 executable")
    need(cc.count("-triple")==1 and cc.index("-triple")+1<len(cc),"missing/duplicate cc1 target")
    triple=cc[cc.index("-triple")+1]
    need(re.fullmatch(r"aarch64-pc-windows-msvc(?:[0-9]+(?:\.[0-9]+)*)?",triple,re.I) is not None,"cc1 target is not plain Windows AArch64 MSVC")
    # LLVM22 on Windows actually prints the absolute sibling without ".exe".
    # Admit exactly that spelling, never a PATH lookup or another executable.
    shown=link[0];want=str(lld)
    need(ntpath.isabs(shown) and ntpath.isabs(want) and ntpath.basename(want).lower()=="lld-link.exe","wrong lld-link absolute path")
    suffix=ntpath.splitext(shown)[1].lower()
    need(suffix in ("",".exe"),"wrong lld-link executable suffix")
    candidate=shown+".exe" if not suffix else shown
    need(path(candidate)==path(want),"wrong lld-link executable")
    if sys.platform=="win32":
        # The extensionless spelling is only accepted if it cannot denote a
        # different existing file. Check the actual known sibling on disk.
        need(bool(suffix) or not Path(shown).exists(),"ambiguous extensionless linker file")
        expected=Path(want).resolve(strict=True);resolved=Path(candidate).resolve(strict=True)
        need(expected.is_file() and resolved.is_file() and resolved.samefile(expected),"wrong resolved pinned linker file")
    machines=[s.lower() for s in link[1:] if re.match(r"^[-/]machine:",s,re.I)]
    need(len(machines)==1 and machines[0] in ("/machine:arm64","-machine:arm64"),"missing/ambiguous/non-native linker machine switch")
    return {"cc1_triple":triple,"linker_machine":"ARM64","linker_printed_token":shown,"resolved_lld_candidate":candidate,"actual_dry_plan_sha256":sha(raw),"commands":len(commands)}

def selftest():
    from copy import deepcopy
    im={"machine":ARM,"format":"PE32+","dll":False,"hybrid_evidence":"load-config-absent","dynamic_reloc_table_present":False,"sha256":"a"*64}
    x={"image":im,"architecture":{"artifact_machine":ARM,"host_machine":ARM,"reported_process_machine":0,"route":"windows-arm64-abi-observation-held","native_arm64_qualified":False,"execution_verified":False},"actual_image_matches":True,"process_executed":True,"rc":0}
    need(native_int(observed_record(x,"a"*64,b"",b"")["rc"],0),"valid modeled tuple rejected")
    mutations=[("image","machine",X64),("image","machine",0xA641),("image","machine",0xA64E),("image","hybrid_evidence","CHPE-metadata-present"),("image","dynamic_reloc_table_present",True),("image","sha256","b"*64),("image","dll",True),("architecture","host_machine",X64),("architecture","reported_process_machine",X64),("architecture","reported_process_machine",False),("architecture","native_arm64_qualified",True),("architecture","execution_verified",True),("architecture","artifact_machine",X64),(None,"process_executed",False),(None,"actual_image_matches",False),(None,"rc",False)]
    for key,field,value in mutations:
        y=deepcopy(x);(y if key is None else y[key])[field]=value
        try:observed_record(y,"a"*64,b"",b"")
        except RuntimeError:continue
        raise RuntimeError("invalid modeled receipt accepted: "+field)
    print("PASS modeled tuple admission only: 1 valid, "+str(len(mutations))+" rejected; no Windows execution",flush=True)

def run(args,cwd,env,timeout=180):
    return subprocess.run([str(x) for x in args],cwd=cwd,env=env,capture_output=True,timeout=budget(timeout))
def checked(args,cwd,env,label,timeout=180):
    r=run(args,cwd,env,timeout)
    if r.returncode!=0:
        print("FAIL",label,"exit",r.returncode,(r.stdout+r.stderr)[-12000:].decode("utf-8","replace"),flush=True)
        raise RuntimeError(label+" exit "+str(r.returncode))
    return r
def fresh_env(tmp):
    allowed={s.upper() for s in ALLOWED}
    env={k:v for k,v in os.environ.items() if k.upper() in allowed}
    home=tmp/"home";cache=tmp/"cache";scratch=tmp/"tmp"
    for p in (home,home/"local",home/"roaming",cache,scratch):p.mkdir()
    env.update(HOME=str(home),USERPROFILE=str(home),LOCALAPPDATA=str(home/"local"),APPDATA=str(home/"roaming"),TEMP=str(scratch),TMP=str(scratch),TMPDIR=str(scratch),BLOOD_CACHE_DIR=str(cache),BLOOD_OFFLINE="1",BLOOD_NO_VERDICT_CACHE="1",BLOOD_CPU="generic",BLOOD_JOBS="2")
    return env
def env_value(env,name,default=""):
    matches=[v for k,v in env.items() if k.upper()==name.upper()]
    need(len(matches)<=1,"duplicate case-insensitive environment key")
    return matches[0] if matches else default
def product_env(env):
    allowed={s.upper() for s in ("SystemRoot","WINDIR","SystemDrive","ComSpec","ProgramFiles","ProgramFiles(x86)","ProgramW6432","PATHEXT","TEMP","TMP")}
    e={k:v for k,v in env.items() if k.upper() in allowed}
    root=env_value(env,"SystemRoot");need(bool(root),"SystemRoot unavailable")
    e["PATH"]=str(Path(root)/"System32")+os.pathsep+root
    return e
def obtain_seed(path):
    class HTTPSOnly(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            need(newurl.startswith("https://"),"non-HTTPS seed redirect")
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    req=urllib.request.Request(URL,headers={"User-Agent":"Xeno-isolated-Blood-native-target-proof"})
    h=hashlib.sha256();count=0
    with urllib.request.build_opener(HTTPSOnly).open(req,timeout=90) as r,path.open("xb") as f:
        while True:
            b=r.read(1024*1024)
            if not b:break
            count+=len(b);need(count<=ARCHIVE_SIZE,"archive exceeds pinned byte count");h.update(b);f.write(b)
    need(count==ARCHIVE_SIZE and h.hexdigest()==ARCHIVE_SHA,"official archive identity differs")

DEADLINE=None
def budget(max_seconds):
    if DEADLINE is None:return max_seconds
    remaining=DEADLINE-time.monotonic()
    need(remaining>=1,"global proof deadline exhausted")
    return max(1,min(max_seconds,int(remaining)))
def no_link_file(p):
    need(p.is_file() and not p.is_symlink() and p.resolve(strict=True)==p.absolute(),"unexpected linked or missing input: "+p.name)
def read_exact(p,pin):
    no_link_file(p);b=p.read_bytes();need(sha(b)==pin,"input SHA mismatch: "+p.name);return b
def git_at(root,*args):
    r=subprocess.run(["git","-C",str(root),*args],capture_output=True,check=True,timeout=budget(30))
    return r.stdout.decode("ascii").strip()
def git(*args):return git_at(ROOT,*args)
def write_bytes(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(data)
def checked_tree(root,manifest):
    for n,h in sorted(manifest.items()):read_exact(root/n,h)
def verify_checkout(control):
    head=git("rev-parse","HEAD")
    need(head==os.environ["GITHUB_SHA"] and git("rev-parse","HEAD^")==PARENT and git("rev-parse",PARENT+"^{tree}")==PARENT_TREE,"unexpected proof branch parent/head")
    need(set(git("diff","--name-only",PARENT,head).splitlines())=={WORKFLOW,SCRIPT},"unexpected proof branch change")
    need(git_at(control,"rev-parse","HEAD")==TRACK_CTRL and git_at(control,"rev-parse","HEAD^{tree}")==TRACK_CTRL_TREE,"Tracker control checkout mismatch")
    checked_tree(ROOT,HELPERS)
    read_exact(ROOT/"LICENSE",DASH_LICENSE_SHA)
    read_exact(control/"tracker-validation/Tracker-LICENSE.txt",TRACK_LICENSE_SHA)
    bundle=read_exact(control/"tracker-validation/source.json",TRACK_BUNDLE_SHA)
    need(len(bundle)==296923,"Tracker control source bundle size changed")
    overlay=json.loads(bundle);need(type(overlay) is dict and len(overlay)==34,"Tracker overlay census differs")
    for n,h in TRACK_PINS.items():
        need(type(overlay.get(n)) is str and sha(overlay[n].encode("utf-8"))==h,"Tracker selected source pin mismatch: "+n)
    raw=read_exact(ROOT/DASH_MANIFEST,DASH_MANIFEST_SHA);p=json.loads(raw)
    need(p["kind"]=="dashboard" and p["source"]=="blood/dashboard_csv" and p["entry"]=="dashboard_csv.main" and p["tests"]==3 and p["native_case_count"]==690,"Dashboard manifest profile differs")
    need(type(p["pins"]) is dict and p["pins"]["blood/qa/dashboard_csv/cases.py"]==CASES_SHA and p["pins"]["blood/qa/dashboard_csv/csv_fixtures.json"]==DASH_CSV_SHA and p["pins"][DASH_DELTA]==DASH_DELTA_SHA,"Dashboard exact fixture/delta identity differs")
    need(all(n.startswith(("blood/dashboard_csv/","blood/qa/dashboard_csv/")) and ".." not in n.split("/") and "\\" not in n and ":" not in n for n in p["pins"]),"unexpected Dashboard pin path")
    checked_tree(ROOT,p["pins"])
    return head,overlay,p
def source_stage(kind,root,control,overlay,manifest):
    pkg=root/"source";pkg.mkdir();fixture_root=root/"fixtures";fixture_root.mkdir()
    if kind=="tracker":
        sources={}
        for name,h in TRACK_PINS.items():
            b=overlay[name].encode("utf-8");need(sha(b)==h,"Tracker overlay changed")
            if name.startswith("blood/moon_core/"):
                n=name.removeprefix("blood/moon_core/");sources[n]=sha(b);write_bytes(pkg/n,b)
            else:write_bytes(fixture_root/Path(name).name,b)
        license_b=read_exact(control/"tracker-validation/Tracker-LICENSE.txt",TRACK_LICENSE_SHA)
        lineage={"prior_component_control":TRACK_CTRL,"prior_control_tree":TRACK_CTRL_TREE,"prior_product_base":TRACK_BASE,"prior_product_full_tree":TRACK_TREE,"tracker_overlay_sha256":TRACK_BUNDLE_SHA,"scope":"Exact selected component subset of previously full-tree-verified immutable public control, no Tracker checkout."}
    else:
        sources={}
        for name,h in manifest["pins"].items():
            if not name.startswith("blood/dashboard_csv/"):continue
            b=read_exact(ROOT/name,h);n=name.removeprefix("blood/dashboard_csv/");sources[n]=sha(b);write_bytes(pkg/n,b)
        for n,h in (("cases.py",CASES_SHA),("csv_fixtures.json",DASH_CSV_SHA)):
            write_bytes(fixture_root/n,read_exact(ROOT/"blood/qa/dashboard_csv"/n,h))
        raw=read_exact(ROOT/DASH_DELTA,DASH_DELTA_SHA)
        fn=runpy.run_path(str(ROOT/DASH_DELTA))["apply_to_build_copy"]
        upgraded=fn(pkg)
        need(set(upgraded)==set(VENDOR_028) and all(sha(b)==VENDOR_028[n] for n,b in upgraded.items()),"effective .28 vendor bytes mismatch")
        sources.update(VENDOR_028)
        license_b=read_exact(ROOT/"LICENSE",DASH_LICENSE_SHA)
        lineage={"prior_component_control":PARENT,"prior_control_tree":PARENT_TREE,"production_base":DASH_BASE,"manifest_sha256":DASH_MANIFEST_SHA,"vendor_delta_sha256":DASH_DELTA_SHA,"effective_vendor_sha256":VENDOR_028,"scope":"Exact current-base source and disposable .28 vendor upgrade only, not the Dashboard application."}
    verify_source(pkg,sources)
    return pkg,fixture_root,sources,license_b,lineage
def verify_source(pkg,sources):
    need({p.relative_to(pkg).as_posix() for p in pkg.rglob("*.blood") if p.is_file()}=={n for n in sources if n.endswith(".blood")},"staged Blood source membership differs")
    for n,h in sources.items():read_exact(pkg/n,h)
def normalize(b):
    need(b"\r" not in b.replace(b"\r\n",b""),"bare CR in output")
    return b.replace(b"\r\n",b"\n")
def expected_rows(kind,fixture_root):
    casefile=fixture_root/"cases.py"
    read_exact(casefile,CASES_SHA)
    fixture=fixture_root/("known-cli.json" if kind=="tracker" else "csv_fixtures.json")
    read_exact(fixture,TRACK_PINS["blood/qa/moon_core/known-cli.json"] if kind=="tracker" else DASH_CSV_SHA)
    cases=list(runpy.run_path(str(casefile))["cases"](fixture_root,kind))
    cfg=EXPECTED[kind];need(len(cases)==cfg["cases"],"fixture census differs")
    rows=[]
    for args,data,rc,out,err in cases:
        need(type(args) is list and all(type(a) is str for a in args) and type(rc) is int and rc in (0,2),"fixture status or argv type differs")
        need((kind=="tracker" and data is None) or (kind=="dashboard" and type(data) is bytes and len(data)<=8388609),"fixture input differs")
        need(type(out) is bytes and type(err) is bytes and (rc==0 and bool(out) and not err or rc==2 and not out and bool(err)),"fixture output contract differs")
        rows.append([rc,sha(out),sha(err)])
    need(sum(x[0]==0 for x in rows)==cfg["good"] and sum(x[0]==2 for x in rows)==cfg["bad"],"fixture exit census differs")
    need(sha(json.dumps(rows,separators=(",",":")).encode("ascii"))==cfg["oracle"],"independent expected output tuple digest differs")
    return cases
def fixture_run(kind,product,observer,inspect,cases,env,cwd):
    psha=hashfile(product);pure(inspect(product),psha);rows=[]
    for i,(args,data,rc,out,err) in enumerate(cases):
        kw={"stdin_data":data} if kind=="dashboard" else {}
        r,so,se=observer(product,args,cwd,env,ARM,ARM,timeout=budget(30),**kw)
        row=observed_record(r,psha,so,se);nso=normalize(so);nse=normalize(se)
        need((row["rc"],nso,nse)==(rc,out,err),"native "+kind+" fixture differs at "+str(i))
        need(b"PRIVATE_SYNTHETIC_TOKEN" not in so and b"PRIVATE_SYNTHETIC_TOKEN" not in se,"unexpected fixture data echo")
        row.update(index=i,argv_sha256=sha(canonical(args)),stdin_bytes=len(data) if data is not None else None,stdin_sha256=sha(data) if data is not None else None,normalized_stdout_sha256=sha(nso),normalized_stderr_sha256=sha(nse))
        rows.append(row)
    cfg=EXPECTED[kind];need(len(rows)==cfg["cases"] and hashfile(product)==psha,"actual process census or product bytes differ")
    norm=sha(json.dumps([[x["rc"],x["normalized_stdout_sha256"],x["normalized_stderr_sha256"]] for x in rows],separators=(",",":")).encode("ascii"))
    need(norm==cfg["oracle"],"actual normalized ordered output digest differs")
    print("NATIVE_ARM64_WEB_ACTUAL",kind,len(rows),psha,norm,aggregate(rows),flush=True)
    return rows,norm,aggregate(rows)
def package_zip(packet,files):
    need(len(files)==len(set(files)) and all(n and "/" not in n and "\\" not in n and ":" not in n for n in files),"unsafe component package membership")
    entries=dict(files)
    entries["SHA256SUMS.txt"]="".join(sha(b)+"  "+n+"\n" for n,b in sorted(entries.items())).encode("ascii")
    with zipfile.ZipFile(packet,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(entries.items()):
            zi=zipfile.ZipInfo(n,date_time=(2026,12,30,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16
            z.writestr(zi,b)
    return entries
def web_selftest():
    selftest()
    need(normalize(b"a\r\nb\n")==b"a\nb\n","CRLF normalization mismatch")
    for raw in (b"a\rb",b"a\r\r\n",b"\r"):
        try:normalize(raw)
        except RuntimeError:continue
        raise RuntimeError("bare CR accepted")
    print("PASS existing CRLF normalization + 3 bare-CR rejection controls",flush=True)
def status_save(status):
    if sys.platform=="win32" and "RUNNER_TEMP" in os.environ:
        p=Path(os.environ["RUNNER_TEMP"])/"native-arm64-web-diagnostic.json";p.write_bytes(canonical(status))

def store_snapshot(root):
    need(root.is_dir() and not root.is_symlink(),"standard store missing")
    rows=[];proofs=0;total=0
    for p in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
        need(not p.is_symlink() and p.resolve(strict=True)==p.absolute(),"nonordinary standard store member")
        if p.is_dir():continue
        need(p.is_file(),"unexpected standard store item")
        name=p.relative_to(root).as_posix()
        isproof=re.match(r"^k2-std/[0-9a-fA-F]+/proofs/",name) is not None
        before=p.stat();h=hashfile(p);after=p.stat()
        need(before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns,"standard store changed during snapshot")
        rows.append([name,before.st_size,h,str(before.st_mtime_ns) if isproof else None])
        proofs+=int(isproof);total+=before.st_size
    need(proofs==22 and len(rows)>22 and total>0,"official standard store proof/file census differs")
    return {"files":len(rows),"bytes":total,"proof_files":proofs,"sha256":sha(canonical(rows))}

def component(kind,work,rt,blood,clang,lld,tool,compiler_observation,cpre,cpre_imports,stage_info,control,head,overlay,manifest,inspect,observer,status,archive,store_pin):
    cfg=EXPECTED[kind];root=work/kind;root.mkdir()
    status["components"][kind]={"stage":"exact-source-staging","verified":False};st=status["components"][kind];status_save(status)
    need(store_snapshot(rt/"share/blood/std-store")==store_pin,"shared standard store changed before component")
    pkg,fixture_root,sources,license_b,lineage=source_stage(kind,root,control,overlay,manifest)
    cases=expected_rows(kind,fixture_root)
    env=fresh_env(root);env["PATH"]=str(clang.parent)+os.pathsep+env["PATH"];env["BLOOD_CC"]=str(clang);env["BLOOD_STD_STORE"]=str(rt/"share/blood/std-store")
    pe=product_env(env);st["stage"]="compiler-check-and-vm";status_save(status)
    commands=[(["check","--offline"],"ok: check"),(["--frozen","check","--offline"],"ok: check"),(["--frozen","test","--engine","vm","--dev","--offline"],f"ok listed=0 picked={cfg['vm']} executed={cfg['vm']} passed={cfg['vm']} failed=0 skipped=0 refused=0")]
    gates=[]
    for args,want in commands:
        rc=checked([blood,*args],pkg,env," ".join(args),timeout=budget(180))
        need((rc.stdout+rc.stderr).decode().strip()==want,"compiler gate summary mismatch: "+kind)
        gates.append({"args":args,"summary":want})
    st["stage"]="native-arm64-link";status_save(status)
    product=root/cfg["file"]
    checked([blood,"--frozen","build",cfg["entry"],"--target",TARGET,"--release","--offline","-o",product],pkg,env,"ARM64 component build "+kind,timeout=budget(300))
    image=inspect(product);psha=hashfile(product);pure(image,psha);imports=direct_imports(product)
    st["stage"]="actual-arm64-fixtures";status_save(status)
    rows,norm,raw=fixture_run(kind,product,observer,inspect,cases,pe,root)
    verify_source(pkg,sources);need(expected_rows(kind,fixture_root)==cases,"fixture changed during proof")
    verify_checkout(control)
    need(store_snapshot(rt/"share/blood/std-store")==store_pin,"shared standard store changed after component build")
    need(hashfile(blood)==COMPILER_SHA and hashfile(archive)==ARCHIVE_SHA and hashfile(clang)==tool["clang_sha256"] and hashfile(lld)==tool["lld_sha256"],"shared pinned tool bytes changed")
    files={cfg["file"]:product.read_bytes(),"LICENSE-Project.txt":license_b}
    for n,h in NOTICES.items():files["BLOOD-"+("LICENSE.txt" if n=="LICENSE" else n)]=read_exact(rt/n,h)
    if kind=="dashboard":
        need(cases[0][1]==b"price,odometer,type\n0,0,sedan\n" and cases[0][2]==0,"sample fixture changed")
        files["sample.csv"]=cases[0][1]
    usage=("PowerShell: .\\"+cfg["file"]+" 0 es 12\nExpected: JSON with Cuarto menguante.\n" if kind=="tracker" else "Command Prompt: "+cfg["file"]+" < sample.csv\nExpected JSON structure_only true, rows 1, pandas_validation_still_required true.\nThe checker does NOT replace Pandas validation.\n")
    files["README.txt"]=(cfg["name"]+" | experimental standalone Windows native ARM64, Blood 0.0.28.\n"+usage+
      "Native ARM64 Windows 11 tested on hosted runner; not x64 compatibility, ARM64EC, native compiler distribution, or full app. Unsigned; compatible Microsoft VC++ v14 ARM64 runtime and UCRT may be necessary. No installer or compiler included. Preserve licenses/notices. Do not bypass Windows security warnings.\n"+
      ("Source is the exact component subset from the prior immutable Tracker control; no Tracker source ref or deployment was created.\n" if kind=="tracker" else "Exact current-base optional Dashboard source and isolated .28 vendor copy; not Dashboard/Streamlit/Pandas application.\n")+
      "Source/proof: https://github.com/JukeNews/Dashboard/commit/"+head+"\nCI: https://github.com/JukeNews/Dashboard/actions/runs/"+os.environ["GITHUB_RUN_ID"]+"\n").encode("utf-8")
    receipt={"scope":"Standalone native Windows ARM64 component only, no app or native compiler claim","component":kind,"head":head,"source":lineage,"source_sha256":sources,"fixture_pins":TRACK_PINS if kind=="tracker" else {"csv_fixtures.json":DASH_CSV_SHA,"cases.py":CASES_SHA},"target":TARGET,"run_id":os.environ["GITHUB_RUN_ID"],"official_archive_sha256":ARCHIVE_SHA,"seed_banner":COMPILER_BANNER,"seed_sha256":COMPILER_SHA,"seed_architecture":compiler_observation,"restored_std_proofs":stage_info["proof_files_restored"],"standard_store_invariant":store_pin,"native_c_preflight":cpre,"native_c_preflight_imports":cpre_imports,"toolchain":tool,"compiler_gates":gates,"image":image,"direct_import_dlls":imports,"delay_imports":False,"native_arm64_execution_verified_for_component":True,"actual_native_processes":len(rows),"actual_process_receipts":rows,"normalized_ordered_output_digest":norm,"raw_ordered_output_digest":raw,"file_sha256":{n:sha(b) for n,b in sorted(files.items())}}
    files["build-receipt.json"]=canonical(receipt)
    st["stage"]="exact-extracted-zip-native-rerun";status_save(status)
    packet=root/cfg["archive"];entries=package_zip(packet,files)
    repack=root/"extracted";repack.mkdir()
    with zipfile.ZipFile(packet) as z:
        need(z.testzip() is None and len(z.namelist())==len(entries) and set(z.namelist())==set(entries),"package membership or CRC mismatch")
        for n,b in entries.items():need(z.read(n)==b,"packaged member changed");write_bytes(repack/n,b)
    rex=repack/product.name;need(hashfile(rex)==psha,"extracted executable identity differs")
    second,norm2,raw2=fixture_run(kind,rex,observer,inspect,cases,pe,repack)
    need(second==rows and norm2==norm and raw2==raw and hashfile(rex)==psha,"extracted actual native results differ")
    need(store_snapshot(rt/"share/blood/std-store")==store_pin,"shared standard store changed before qualification")
    ext={"scope":receipt["scope"],"component":kind,"head":head,"run_id":os.environ["GITHUB_RUN_ID"],"archive":packet.name,"archive_bytes":packet.stat().st_size,"archive_sha256":hashfile(packet),"product_sha256":psha,"members":{n:sha(b) for n,b in sorted(entries.items())},"extracted_actual_processes":len(second),"normalized_ordered_output_digest":norm2,"raw_ordered_output_digest":raw2,"actual_process_receipts":second,"native_arm64_execution_verified_for_component":True}
    pending=root/"finished-artifact";pending.mkdir()
    shutil.copy2(packet,pending/packet.name);write_bytes(pending/"extracted-proof.json",canonical(ext))
    need(hashfile(pending/packet.name)==ext["archive_sha256"],"final archive identity differs")
    final=Path(os.environ["RUNNER_TEMP"])/("native-arm64-web-"+kind+"-qualified");need(not final.exists(),"final output already exists")
    # Same-volume rename only after all proof and exact copied output are present.
    os.replace(pending,final)
    st.update(stage="complete",verified=True,actual_processes=2*len(rows),product_sha256=psha,archive_sha256=ext["archive_sha256"],normalized_ordered_output_digest=norm,raw_ordered_output_digest=raw);status_save(status)
    print("QUALIFIED_NATIVE_ARM64_WEB_COMPONENT",kind,json.dumps(st,sort_keys=True),flush=True)
STATUS={"stage":"entry","components":{}}
def main():
    global DEADLINE
    DEADLINE=time.monotonic()+20*60
    need(sys.platform=="win32" and struct.calcsize("P")==8 and sys.version_info>=(3,12) and sys.flags.optimize==0,"requires Windows Python 3.12+ 64-bit unoptimized")
    need(os.environ.get("GITHUB_REPOSITORY")=="JukeNews/Dashboard" and os.environ.get("GITHUB_REF")=="refs/heads/"+BRANCH and os.environ.get("RUNNER_OS")=="Windows" and os.environ.get("RUNNER_ARCH")=="ARM64","wrong exact standard Windows ARM proof route")
    workspace=Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    need(ROOT==(workspace/"dashboard-primary").resolve(strict=True),"wrong Dashboard checkout path")
    control=(workspace/"tracker-control").resolve(strict=True)
    head,overlay,manifest=verify_checkout(control)
    sys.path.insert(0,str(ROOT/"tools/blood/windows"))
    from pe_probe import inspect,query_process
    from win_observe import run_observed
    from stage_archive import stage
    obs_path=ROOT/"tools/blood/web/win_observe-stdin-proposed.py"
    read_exact(obs_path,HELPERS["tools/blood/web/win_observe-stdin-proposed.py"])
    spec=importlib.util.spec_from_file_location("web_native_stdin_observer",obs_path);obsmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(obsmod)
    web_selftest()
    pre=query_process();need(native_int(pre["host_machine"],ARM),"runner actual host is not ARM64")
    temp=Path(os.environ["RUNNER_TEMP"]);need(shutil.disk_usage(temp).free>=2*1024**3,"insufficient free storage")
    import ctypes
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_=[("length",ctypes.c_uint32),("load",ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in ("totalPhys","availPhys","totalPageFile","availPageFile","totalVirtual","availVirtual","availExtendedVirtual")]
    ms=MEMORYSTATUSEX();ms.length=ctypes.sizeof(ms);f=ctypes.WinDLL("kernel32.dll",use_last_error=True).GlobalMemoryStatusEx;f.argtypes=[ctypes.POINTER(MEMORYSTATUSEX)];f.restype=ctypes.c_int
    need(f(ctypes.byref(ms)) and ms.availPhys>=4*1024**3,"insufficient actual free physical memory")
    need(os.environ.get("VSCMD_ARG_TGT_ARCH","").lower()=="arm64" and os.environ.get("VSCMD_ARG_HOST_ARCH","").lower()=="arm64","ARM64 developer environment unavailable")
    libs=("msvcrt.lib","ucrt.lib","vcruntime.lib","legacy_stdio_definitions.lib","kernel32.lib","synchronization.lib","bcrypt.lib","ws2_32.lib")
    vc_value=env_value(os.environ,"VCToolsInstallDir");sdk_value=env_value(os.environ,"WindowsSdkDir");sdk_ver=env_value(os.environ,"WindowsSDKVersion")
    need(bool(vc_value and sdk_value and sdk_ver),"ARM64 MSVC/Windows SDK paths/version missing")
    vc_root=Path(vc_value).resolve(strict=True);sdk_root=Path(sdk_value).resolve(strict=True)
    need(vc_root.is_dir() and sdk_root.is_dir(),"MSVC/SDK roots unavailable")
    lib_dirs=[Path(x.strip('"')).resolve() for x in os.environ.get("LIB","").split(os.pathsep) if x.strip('"')]
    for n in libs:
        need(any(p.name.lower()=="arm64" and (p.is_relative_to(vc_root) or p.is_relative_to(sdk_root)) and (p/n).is_file() for p in lib_dirs),"missing matching ARM64 SDK/CRT library: "+n)
    clang_s=shutil.which("clang.exe");need(bool(clang_s),"preinstalled Clang unavailable")
    clang=Path(clang_s).resolve();lld=clang.with_name("lld-link.exe");need(lld.is_file(),"matching sibling lld-link absent")
    with tempfile.TemporaryDirectory(prefix="web arm native ",dir=temp) as td:
        tmp=Path(td);env=fresh_env(tmp);env["PATH"]=str(clang.parent)+os.pathsep+env["PATH"];env["BLOOD_CC"]=str(clang)
        c=checked([clang,"--version"],tmp,env,"Clang version");l=checked([lld,"--version"],tmp,env,"lld-link version")
        ver=(c.stdout+c.stderr).decode("utf-8","replace");lver=(l.stdout+l.stderr).decode("utf-8","replace")
        need(re.search(r"clang version (?:1[6-9]|[2-9][0-9])\.",ver,re.I) is not None,"Clang below 16")
        tool={"clang_sha256":hashfile(clang),"clang_version":ver.strip(),"lld_sha256":hashfile(lld),"lld_version":lver.strip(),"vs_target":"arm64","sdk_version":env_value(env,"WindowsSDKVersion"),"msvc_version":Path(env_value(env,"VCToolsInstallDir")).name}
        print("PREINSTALLED_TOOLCHAIN",json.dumps(tool,sort_keys=True),flush=True)
        STATUS["stage"]="native-toolchain-preflight";status_save(STATUS)
        source=tmp/"preflight.c";source.write_bytes(b"int main(void){return 0;}\n");cbin=tmp/"preflight.exe"
        flags=[clang,"--target="+TARGET,"-fuse-ld=lld","-fms-runtime-lib=dll","-Wl,/machine:ARM64","-Wl,/NODEFAULTLIB:libcmt",source,"-o",cbin]
        dry=checked([*flags,"-###"],tmp,env,"Clang native target plan");raw=dry.stdout+dry.stderr
        print("CLANG_DRY_PLAN",raw[:65536].decode("utf-8","replace"),flush=True)
        plan=dry_plan(raw,clang,lld);need(hashfile(lld)==tool["lld_sha256"],"pinned linker bytes changed after dry plan");tool["dry_plan"]=plan
        checked(flags,tmp,env,"C ARM64 compile/link")
        ps=hashfile(cbin);pure(inspect(cbin),ps);ci=direct_imports(cbin)
        pe=product_env(env)
        r,out,err=run_observed(cbin,[],tmp,pe,ARM,ARM,timeout=10);cr=observed_record(r,ps,out,err)
        need(cr["rc"]==0 and not out and not err,"actual native C preflight failed")
        STATUS.update(stage="official-x64-seed",native_c_preflight=cr);status_save(STATUS)
        archive=tmp/"blood-0.0.28-windows-x86_64.zip";obtain_seed(archive)
        rt=tmp/"official";stage_info=stage(archive,rt,"0.0.28")
        need(stage_info["proof_files_restored"]==22,"official standard store proof timestamp count differs")
        store_pin=store_snapshot(rt/"share/blood/std-store")
        blood=rt/"bin/blood.exe";need(hashfile(blood)==COMPILER_SHA and inspect(blood)["machine"]==X64,"official emulated seed mismatch")
        env["BLOOD_STD_STORE"]=str(rt/"share/blood/std-store")
        sr,so,se=run_observed(blood,["--version"],tmp,env,ARM,X64,timeout=10)
        a=sr["architecture"];need(sr["actual_image_matches"] is True and sr["process_executed"] is True and sr["image"]["sha256"]==COMPILER_SHA and native_int(a["artifact_machine"],X64) and native_int(a["host_machine"],ARM) and a["route"]=="windows-x64-on-arm64-compatibility" and native_int(sr["rc"],0) and not se and so.decode().strip()==COMPILER_BANNER,"actual x64 compiler seed identity differs")
        STATUS.update(stage="component-compiler-gates",seed_architecture=a,seed_sha256=COMPILER_SHA);status_save(STATUS)

        STATUS["stage"]="independent-component-proofs";status_save(STATUS)
        for kind,observer in (("tracker",run_observed),("dashboard",obsmod.run_observed)):
            try:component(kind,tmp,rt,blood,clang,lld,tool,a,cr,ci,stage_info,control,head,overlay,manifest,inspect,observer,STATUS,archive,store_pin)
            except Exception as e:
                st=STATUS["components"].setdefault(kind,{"stage":"entry","verified":False})
                st.update(verified=False,error_type=type(e).__name__,error=str(e)[:2000])
                status_save(STATUS);print("NATIVE_ARM64_COMPONENT_HOLD",kind,st["stage"],st["error_type"],st["error"],flush=True)
        STATUS["stage"]="done";status_save(STATUS)
        need(all(STATUS["components"].get(k,{}).get("verified") is True for k in EXPECTED),"one or more native ARM64 components remained HOLD")
if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]:web_selftest()
    else:
        try:main()
        except Exception as e:
            STATUS.update(error_type=type(e).__name__,error=str(e)[:2000])
            status_save(STATUS);raise
