#!/usr/bin/env python3
"""Proposed branch-scoped second-stage Windows web CLI proof. No publication.
Uses exact recovered R3 web I/O and verified shared R5 fixture/log binding.
Actual Windows execution is unrun; static contract tests only on Linux.
"""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
X64=0x8664;ARM64=0xAA64
HOSTS={'windows-2025':X64,'windows-11-arm':ARM64}
GENERIC={'0.0.23':('tagged-023-baseline','xeno-r1-023'),'0.0.24':('new-024-candidate','genome-oracle-024'),'0.0.28':('migration-028',None)}
PROFILES_SHA='9c406c27ece6ff9fa870bad79730cd8a2d791616b9588339b830f789b09a6afe'
R3_SHA='929cbd30575c4f614d1603ffd8a77634663ef89547fc7d7e92a8e58cb55031d5'
STDIN_SHA='1db0544d525df2062f84e1e84fe0b580588a1b22720738af5395be6ca3149aae'
R5_PINS={'run_windows_component.py':'787b15ec6c5ade58165b4570c18db1a1eeb9600f25176a1c5d94ab0cf3a15dca','windows_component_gate.py':'30ac7cd875f71f25acf3abab19710df4920975d9c47a381c7bf12fc9d8dbc3d9','windows_component_hooks.py':'f77fd8a60ffec95d46b12069e6adf142b1f194fdff3ffc9bf5b91ee842475bad','pack_source.py':'e6f3c17dfd8d899b8ae87784994bb8a56481e91931d238a3a263628f1548854a','source_profiles.json':'0bd97c0b6c9a8c257ff907039a2ea5fa23527b3ce0b8638ac89678a5cd9f73b7'}
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def file_sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def linked(p):return p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction())
def pin(p,h):
    need(p.is_file() and not linked(p) and file_sha(p)==h,'sealed file pin differs')
def load_helpers(shared,kit,kind):
    need(not linked(shared) and not linked(kit),'linked shared/foundation root')
    pin(HERE/'web_source_profiles.json',PROFILES_SHA);pin(HERE/'project_windows_smoke.py',R3_SHA)
    for n,h in R5_PINS.items():pin(shared/n,h)
    sys.path.insert(0,str(shared))
    import run_windows_component as r5
    import project_windows_smoke as r3
    need(Path(r5.__file__).resolve()==shared/'run_windows_component.py' and Path(r3.__file__).resolve()==HERE/'project_windows_smoke.py','unexpected imported helper')
    for name,h in r3.FOUNDATION_SOURCE_PINS.items():pin(kit/name,h)
    pin(kit/'pins-windows.json',r3.PINS['windows_pins_sha256'])
    if kind=='dashboard':pin(HERE/'win_observe-stdin-proposed.py',STDIN_SHA)
    return r5,r3
def profile_for(kind,version,regression):
    raw=(HERE/'web_source_profiles.json').read_bytes();need(sha(raw)==PROFILES_SHA,'web profile pin differs');source=json.loads(raw)
    p=source[kind]
    need(version in p['versions'] and regression is (version=='0.0.28' or kind=='tracker' and version=='0.0.24'),'compiler profile mismatch')
    return p
def tracked_file(root,rel,digest):
    a=PurePosixPath(rel)
    need(not a.is_absolute() and not any(x in ('','.','..') for x in rel.split('/')) and '\\' not in rel,'unsafe source selector')
    f=root
    for part in a.parts:
        f=f/part;need(not linked(f),'linked source selector')
    need(f.resolve(strict=True).is_relative_to(root) and f.is_file() and f.stat().st_size<=2_000_000,'source missing or outside bound')
    data=f.read_bytes();need(sha(data)==digest,'branch source or fixture pin mismatch')
    return data
def snapshot(root,p):
    source=root/p['source']
    need(source.is_dir() and not linked(source),'missing source root')
    all_members=list(source.rglob('*'))
    need(not any(linked(x) for x in all_members),'linked source member')
    # Do not copy unknown sources/scripts or any new runtime binary.
    actual={x.relative_to(root).as_posix() for x in all_members if x.is_file()}
    expected={n for n in p['source_fixture_sha256'] if n.startswith(p['source']+'/')}
    need(actual==expected,'unexpected or missing exact product source member')
    return {n:tracked_file(root,n,h) for n,h in p['source_fixture_sha256'].items()}
def ci_identity(root,p):
    expected='refs/heads/'+p['branch']
    need(os.environ.get('GITHUB_REF')==expected and os.environ.get('GITHUB_EVENT_NAME')=='push','wrong CI branch/event')
    need(os.environ.get('GITHUB_REPOSITORY','').lower()==p['repo'].lower(),'wrong CI repository')
    need(Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True)==root,'CI checkout identity mismatch')
    wanted=os.environ.get('GITHUB_SHA','');need(re.fullmatch(r'[0-9a-f]{40}',wanted) is not None,'missing CI commit identity')
    git=shutil.which('git.exe');need(git,'git absent')
    env={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','COMSPEC','PATH','TEMP','TMP'}}
    env.update(GIT_TERMINAL_PROMPT='0',GIT_NO_LAZY_FETCH='1',GIT_NO_REPLACE_OBJECTS='1',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='protocol.allow',GIT_CONFIG_VALUE_0='never')
    q=subprocess.run([git,'--no-replace-objects','-C',str(root),'rev-parse','HEAD'],env=env,capture_output=True,timeout=20)
    need(q.returncode==0 and q.stderr==b'' and q.stdout.decode('ascii').strip()==wanted,'checked out commit differs from CI event')
    return {'repo':p['repo'],'branch':p['branch'],'commit':wanted,'event':'push'}
def create_project(dst,p,sources):
    dst.mkdir()
    prefix=p['source']+'/'
    product={n.removeprefix(prefix):data for n,data in sources.items() if n.startswith(prefix) and n.endswith('.blood')}
    need(bool(product),'missing native source')
    for rel,data in product.items():
        f=dst/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
    return product
def verify_project(dst,product):
    need({f.relative_to(dst).as_posix() for f in dst.rglob('*.blood') if f.is_file()}==set(product),'compiled source membership differs')
    need(all(not linked(dst/n) and (dst/n).read_bytes()==raw for n,raw in product.items()),'compiled source changed')
def stage_fixture(dst,p,sources,kind):
    rel='tracker/proof/known-cli.json' if kind=='tracker' else 'dashboard/proof/csv_fixtures.json'
    path=dst/rel;path.parent.mkdir(parents=True);path.write_bytes(sources[p['fixture']])
    need(file_sha(path)==p['source_fixture_sha256'][p['fixture']],'staged fixture mismatch')
    return path
def stage_product(built,out,profile,source_hash,compiler_hash,probe,require_x64):
    image=probe.inspect(built);require_x64(image,False);digest=file_sha(built)
    need(image['sha256']==digest,'actual built image digest mismatch')
    raw=built.read_bytes()
    manifest={'profile':profile,'source_sha256':source_hash,'compiler_sha256':compiler_hash,'artifact_sha256':digest}
    output=out/'web-product.zip';expected={'app.exe':raw,'ARTIFACT-MANIFEST.json':canonical(manifest)}
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,data in expected.items():
            item=zipfile.ZipInfo(name,(1980,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16;z.writestr(item,data)
    artifact=extract_product(output,out/'extracted',manifest,probe,require_x64)
    need(probe.inspect(artifact)==image,'extracted PE differs from actual built image')
    return artifact,image,output,manifest
def extract_product(archive,dst,expected,probe,require_x64):
    need(not dst.exists(),'fresh artifact extraction required')
    with zipfile.ZipFile(archive) as z:
        names=z.namelist();need(sorted(names)==['ARTIFACT-MANIFEST.json','app.exe'] and len(set(names))==2,'unexpected product archive')
        for f in z.infolist():
            need(((f.external_attr>>16)&0o170000) in (0,0o100000) and f.file_size<=(2_000_000 if f.filename.endswith('.json') else 100_000_000),'nonordinary or oversized product member')
        need(z.testzip() is None,'corrupt product archive')
        manifest=z.read('ARTIFACT-MANIFEST.json');raw=z.read('app.exe')
    need(manifest==canonical(expected) and sha(raw)==expected['artifact_sha256'],'product archive byte identity differs')
    dst.mkdir();app=dst/'app.exe';app.write_bytes(raw);(dst/'ARTIFACT-MANIFEST.json').write_bytes(manifest)
    info=probe.inspect(app);require_x64(info,False)
    need(info['sha256']==expected['artifact_sha256']==file_sha(app),'actual extracted artifact mismatch')
    return app
def case_input(case):
    args,data,rc,out,err=case
    need(type(args) is list and all(type(a) is str for a in args) and (data is None or type(data) is bytes) and type(rc) is int and type(out) is bytes and type(err) is bytes,'invalid pinned fixture shape')
    need(data is None or len(data)<=8388609,'fixture stdin too large')
    return {'argv_sha256':sha(canonical(args)),'stdin_sha256':None if data is None else sha(data),'stdin_bytes':None if data is None else len(data)}
def verify_case(r3,gate,probe,app,image,host,case,obs,so,se,index):
    need(image==probe.inspect(app) and file_sha(app)==image['sha256'],'actual packaged image changed')
    need(canonical(obs['image'])==canonical(image),'observed PE metadata differs from packaged image')
    expected=probe.classify(host,obs['architecture']['reported_process_machine'],image,expected_machine=X64)
    need(canonical(obs['architecture'])==canonical(expected),'actual process architecture differs from parsed packaged artifact')
    rc=gate.check_observed(obs,image['sha256'],host)
    need(type(rc) is int and rc==case[2],'actual process effect differs')
    raw=r3.observed_result(obs,so,se,case,host,image['sha256'])
    return {'index':index,'input':case_input(case),'observation':obs,'output':raw}
def product_cases(r3,gate,probe,observe,app,image,fixture_root,kind,host,cwd,env,logs,expected_count):
    logs.mkdir();rows=[]
    for i,case in enumerate(r3.cases(fixture_root,kind)):
        args,data=case[:2]
        need((kind=='tracker' and data is None) or (kind=='dashboard' and type(data) is bytes),'wrong stdin route')
        kw={'stdin_data':data} if data is not None else {}
        obs,so,se=observe(app,args,cwd,env,host,X64,timeout=30,**kw)
        row=verify_case(r3,gate,probe,app,image,host,case,obs,so,se,i)
        (logs/(str(i)+'.stdout')).write_bytes(so);(logs/(str(i)+'.stderr')).write_bytes(se)
        rows.append(row)
    need(type(expected_count) is int and len(rows)==expected_count and expected_count>0,'native fixture census differs')
    return rows
def verify_product_logs(r3,gate,probe,app,image,fixture_root,kind,host,logs,rows,expected_count):
    need(type(expected_count) is int and expected_count>0 and len(rows)==expected_count,'receipt census mismatch')
    n=0;hashes=hashlib.sha256()
    for i,case in enumerate(r3.cases(fixture_root,kind)):
        need(i<len(rows),'missing product receipt')
        row=rows[i];so=(logs/(str(i)+'.stdout')).read_bytes();se=(logs/(str(i)+'.stderr')).read_bytes()
        expected=verify_case(r3,gate,probe,app,image,host,case,row['observation'],so,se,i)
        need(canonical(row)==canonical(expected),'actual bound product IO receipt mismatch')
        hashes.update(canonical(expected));n+=1
    need(n==expected_count and {f.name for f in logs.iterdir()}=={str(i)+ext for i in range(n) for ext in ('.stdout','.stderr')},'unexpected product log census')
    return {'actual_cases':n,'actual_io_receipt_aggregate_sha256':hashes.hexdigest(),'output_exact':True}
def compile_stage(r5,gate,probe,observe,compiler,csha,host,cwd,env,name,args,kind,count,logs):
    obs,so,se=observe(compiler,args,cwd,env,host,X64,timeout=180)
    rc=gate.check_observed(obs,csha,host)
    need(canonical(obs['image'])==canonical(probe.inspect(compiler)) and file_sha(compiler)==csha,'actual compiler image differs')
    need(rc==0 and r5.compiler_output(so,se,kind,count),'actual successful compiler stage log absent')
    (logs/(name+'.stdout')).write_bytes(so);(logs/(name+'.stderr')).write_bytes(se)
    return {'stage':name,'rc':rc,'observation':obs,'compiler_sha256':csha,'stdout_sha256':sha(so),'stderr_sha256':sha(se)}
def verify_compiler_logs(r5,gate,probe,compiler,csha,host,logs,rows,expected,count):
    need([r['stage'] for r in rows]==[name for name,kind in expected],'compiler receipt census mismatch')
    image=probe.inspect(compiler);pin(compiler,csha)
    for row,(name,kind) in zip(rows,expected):
        so=(logs/(name+'.stdout')).read_bytes();se=(logs/(name+'.stderr')).read_bytes()
        obs=row['observation'];rc=gate.check_observed(obs,csha,host)
        need(type(row['rc']) is int and row['rc']==rc==0 and row['compiler_sha256']==csha and canonical(obs['image'])==canonical(image),'compiler actual image/exit binding failed')
        need(row['stdout_sha256']==sha(so) and row['stderr_sha256']==sha(se) and r5.compiler_output(so,se,kind,count),'bound compiler log lacks exact success')
    return True
def run(a,report,save):
    root=a.checkout.resolve(strict=True);out=a.out.resolve();kit=a.foundation.resolve(strict=True);shared=a.shared.resolve(strict=True);generic=a.generic_proof.resolve(strict=True)
    p=profile_for(a.kind,a.version,a.regression_only);host=HOSTS[a.host]
    r5,r3=load_helpers(shared,kit,a.kind);gate=r5.gate
    need(r3.expected_profile(a.kind,a.version,a.regression_only)==GENERIC[a.version][0],'wrong generic profile')
    report['checkout']=ci_identity(root,p);sources=snapshot(root,p);report['source_fixture_sha256']={n:sha(b) for n,b in sources.items()}
    probe=r5.load_verified_probe(kit/'pe_probe.py',r5.FOUNDATION_PE_SHA);sys.modules['pe_probe']=probe
    current=probe.query_process();caller=probe.inspect(current['image_path']);r5.require_x64_pe(caller,False)
    need(type(current['host_machine']) is int and current['host_machine']==host,'actual Windows host differs')
    report['controller']={'sha256':caller['sha256'],'architecture':probe.classify(host,current['reported_process_machine'],caller)}
    observe=gate.verified_module(kit/'win_observe.py',gate.FOUNDATION_OBSERVER_SHA,'web_compiler_observed').run_observed
    product_observe=gate.verified_module(HERE/'win_observe-stdin-proposed.py',STDIN_SHA,'web_stdin_observed').run_observed if a.kind=='dashboard' else observe
    stage=gate.verified_module(kit/'stage_archive.py',r5.STAGE_SHA,'web_stage')
    lock=json.loads((kit/'pins-windows.json').read_bytes())['versions'][a.version]
    csha=lock['exe']['bin/blood.exe']['sha256'];fixture_raw=(generic/'receipt.json').read_bytes();fixture=json.loads(fixture_raw)
    if a.version=='0.0.28':
        r5.check_fixture_locked(fixture,a.version,GENERIC[a.version][0],host,a.host,lock)
        need(fixture['cases'][2]['reported_version']=='blood 0.0.28 (#905363dd, store vintage #b6a0044a)','wrong observed Windows .28 compiler/store vintage')
        print('Windows migration: '+fixture['cases'][2]['reported_version'],flush=True)
    else:
        r5.check_fixture(fixture,GENERIC[a.version][1],a.host,lock)
    cc=os.environ.get('BLOOD_CC') or shutil.which('clang.exe');lld=shutil.which('lld-link.exe')
    need(os.environ.get('VSCMD_ARG_TGT_ARCH')=='x64' and cc and lld,'reviewed x64 SDK/Clang/LLD absent')
    fixture_hashes={n:file_sha(generic/('pair-'+n.removeprefix('execute-')+'.exe')) for n in ('execute-dev','execute-release-opt0','execute-release')}
    tools={name:probe.inspect(Path(exe)) for name,exe in [('clang-version',cc),('lld-version',lld)]}
    r3.foundation_receipt(fixture,GENERIC[a.version][0],a.version,a.host,host,csha,fixture_hashes,tools)
    need(r5.verify_fixture_files(fixture,generic,kit,probe,cc,lld,host),'generic actual file/log binding failed')
    # Restage exact original archive, never execute a supplied earlier canary.
    report['generic_receipt_sha256']=sha(fixture_raw)
    rt=out/'runtime';report['restaged_exact_archive']=stage.stage(a.archive,rt,a.version);compiler=rt/'bin/blood.exe';pin(compiler,csha)
    w=out/'witness';wf={n:(kit/'source'/n).read_bytes() for n in r5.FIXTURE_SOURCE_PINS};r5.create_package(w,wf)
    we=r5.build_env(rt,out/'witness-profile',Path(cc).resolve());wb=w/'pair.exe';wlogs=out/'witness-logs';wlogs.mkdir();report['witness_compiler']=[]
    for name,args,kind in [('check',['check'],'check'),('frozen',['--frozen','check'],'check'),('build',['--frozen','build','pair_gate.main','--target','x86_64-pc-windows-msvc','--release','-o',str(wb)],'build')]:
        report['witness_compiler'].append(compile_stage(r5,gate,probe,observe,compiler,csha,host,w,we,name,args,kind,5,wlogs))
    need(verify_compiler_logs(r5,gate,probe,compiler,csha,host,wlogs,report['witness_compiler'],[('check','check'),('frozen','check'),('build','build')],5),'witness log binding failed')
    r5.verify_package(w,wf);wi=probe.inspect(wb);r5.require_x64_pe(wi,False)
    obs,so,se=observe(wb,[],w,we,host,X64,timeout=180)
    need(gate.check_observed(obs,wi['sha256'],host)==0 and r5.sha(r5.normalize(so))==r5.GENERIC_ORACLE and not r5.normalize(se),'fresh actual witness failed')
    (wlogs/'execute.stdout').write_bytes(so);(wlogs/'execute.stderr').write_bytes(se)
    report['fresh_witness']={'actual_image_matches':True,'process_executed':True,'architecture':obs['architecture'],'image_sha256':wi['sha256'],'normalized_stdout_sha256':sha(r5.normalize(so))}
    project=out/'project';product=create_project(project,p,sources);env=r5.build_env(rt,out/'product-profile',Path(cc).resolve())
    if a.kind=='dashboard' and a.version=='0.0.28':
        import runpy
        rel='blood/qa/dashboard_csv/vendor_028.py'
        need(file_sha(root/rel)==p['source_fixture_sha256'][rel] and (root/rel).read_bytes()==sources[rel],'migration source pin differs')
        upgraded=runpy.run_path(str(root/rel))['apply_to_build_copy'](project)
        need(len(upgraded)==8 and set(upgraded).issubset(product),'unrecognized .28 vendor members')
        product.update(upgraded)
        report['effective_vendor_source_sha256']={n:sha(b) for n,b in sorted(upgraded.items())}
        print('Dashboard .28 vendor: all eight upstream Git blobs verified in private build copy',flush=True)
    fixture_root=out/'fixture';fixture_path=stage_fixture(fixture_root,p,sources,a.kind)
    logs=out/'compiler-logs';logs.mkdir();built=project/'build-product.exe';report['compiler_cases']=[];save()
    stages=[('check',['check'],'check'),('frozen',['--frozen','check'],'check')]
    stages.extend((engine+mode,['--frozen','test','--engine',engine,mode],'test') for engine,mode in [('vm','--dev'),('native','--dev'),('native','--release')])
    stages.append(('release',['--frozen','build',p['entry'],'--target','x86_64-pc-windows-msvc','--release','-o',str(built)],'build'))
    for name,args,kind in stages:
        report['compiler_cases'].append(compile_stage(r5,gate,probe,observe,compiler,csha,host,project,env,name,args,kind,p['tests'],logs));save()
    need(verify_compiler_logs(r5,gate,probe,compiler,csha,host,logs,report['compiler_cases'],[(n,k) for n,args,k in stages],p['tests']),'project compiler log binding failed')
    verify_project(project,product)
    artifact,image,archive,pkg_manifest=stage_product(built,out,a.kind+'-'+a.version,report['source_fixture_sha256'],csha,probe,r5.require_x64_pe)
    report['package']={'zip_sha256':file_sha(archive),'extracted_artifact_sha256':file_sha(artifact),'manifest_sha256':sha(canonical(pkg_manifest)),'image':image}
    # Product effects must come from a fresh extracted PE and exact staged synthetic inputs.
    actual_logs=out/'private-product-logs'
    rows=product_cases(r3,gate,probe,product_observe,artifact,image,fixture_root,a.kind,host,project,env,actual_logs,p['process_cases'])
    receipts=out/'private-product-receipts.json';receipts.write_bytes(canonical(rows))
    report['component']=verify_product_logs(r3,gate,probe,artifact,image,fixture_root,a.kind,host,actual_logs,json.loads(receipts.read_bytes()),p['process_cases'])
    need(file_sha(fixture_path)==p['source_fixture_sha256'][p['fixture']],'fixture changed')
    pin(compiler,csha);pin(artifact,image['sha256']);pin(archive,report['package']['zip_sha256'])
    verify_project(project,product);need(snapshot(root,p)==sources and ci_identity(root,p)==report['checkout'],'original branch source/commit changed')
    need(len(report['compiler_cases'])==6 and type(report['component']['actual_cases']) is int and report['component']['actual_cases']==p['process_cases'],'invalid actual stage census')
    report['qualification']='experimental-web-cli-'+gate.route_for(host)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind',required=True,choices=('tracker','dashboard'));p.add_argument('--version',required=True,choices=tuple(GENERIC))
    p.add_argument('--regression-only',action='store_true');p.add_argument('--host',required=True,choices=tuple(HOSTS))
    for name in ('checkout','foundation','shared','generic-proof','archive','out'):p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    need(os.name=='nt','actual Windows CI runtime unavailable on this host; no claim')
    need(not any(linked(x) for x in (a.checkout,a.foundation,a.shared,a.generic_proof,a.archive)),'linked input root')
    root=a.checkout.resolve(strict=True);out=a.out.resolve();generic=a.generic_proof.resolve(strict=True)
    need(not out.exists() and not out.is_relative_to(root) and not out.is_relative_to(generic),'fresh private output outside source/generic proof required')
    out.mkdir(parents=True);report={'scope':'experimental native CLI only, not full app/native ARM64/release','qualification':'HOLD','native_arm64_qualified':False}
    def save():(out/'receipt.json').write_bytes(canonical(report))
    save()
    try:run(a,report,save)
    except Exception as e:
        report['error_type']=type(e).__name__;save();print('HOLD: web CLI proof failed ('+type(e).__name__+')',file=sys.stderr);return 2
    save();print(report['qualification']);return 0
if __name__=='__main__':raise SystemExit(main())
