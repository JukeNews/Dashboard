#!/usr/bin/env python3
"""Detached, manual Tracker and Dashboard Windows smoke adapter.
Static mode reads official archives and exact source pins; NEVER executes PE.
Runtime mode must be explicitly selected on separately authorized Windows CI.
Use the project candidate package and the foundation kit unchanged, except the
foundation's independently reviewed optional synthetic stdin support.
"""
import argparse,hashlib,inspect as pyinspect,json,os,random,re,shutil,subprocess,sys,zipfile
from pathlib import Path
FOUNDATION_SOURCE_PINS={'pe_probe.py': 'd7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953', 'stage_archive.py': 'c75ba1f6cd11c2289af0c4dcf1ba6ad1ebe89a56c54ee340159e3ee6c7c69533', 'windows_gate.py': 'b37590d0563714ea515fad3a7afd0d536c5955e5c53495d6a89dc787becbec76', 'win_observe.py': '6fae5cfa6be645d4a861e4e8e0f5facfab04aa3e162d0222633b0d3d3ce28bbc', 'oracle.py': '83ac24ca5707c01b046f84c32e767373f2335b7502d0935263a324185456e89e', 'source/main.blood': '31df6f196d6970a090e615985ad39e8c14d481df32aef06b387fc89d091929c6', 'source/package.blood': '13046fdb93d1eeb4d29a362445b2c40aae987d219a5d427c0caad7f15fddf4e2'}
STDIN_EXTENSION_SHA256='1db0544d525df2062f84e1e84fe0b580588a1b22720738af5395be6ca3149aae'
PINS={
    "manifest_sha256":"c652f08d6f07485ad6c4a3f380eacbaf4c54e6521dbdb1437f5e387b9d510237",
    "windows_pins_sha256":"92de6c5c085ee6d875c32c394ed316d280b8a92028a27cf6490e831b6343a79c",
    "project_zip_sha256":"9a4b5bb6b3188d737ce769f27429d90fb8e5fde97c8b03c7a93efc22f96cab9a",
}
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha_file(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail_if(condition,message):
    if condition:raise ValueError(message)
def normalize(b):
    fail_if(b'\r' in b.replace(b'\r\n',b''),'bare CR in output')
    return b.replace(b'\r\n',b'\n')
def expected_profile(kind,version,regression=False):
    fail_if(kind not in ('tracker','dashboard'),'unsupported project')
    if version=='0.0.28':
        fail_if(not regression,'Explicit .28 migration selector required')
        return 'migration-028'
    if kind=='dashboard':
        fail_if(version!='0.0.24' or regression,'Dashboard candidate requires .24')
        return 'new-024-candidate'
    if version=='0.0.23':
        fail_if(regression,'.23 is Tracker baseline, not the regression selector')
        return 'tagged-023-baseline'
    fail_if(version!='0.0.24' or not regression,'Tracker .24 requires explicit regression-only selection')
    return 'new-024-candidate'
def pinned_manifest(candidate,foundation,kind,allow_stdin_extension=False):
    path=candidate/'manifest.json'
    fail_if(sha_file(path)!=PINS['manifest_sha256'],'project candidate manifest digest differs')
    manifest=json.loads(path.read_text(encoding='utf-8'))
    fail_if(sha_file(foundation/'pins-windows.json')!=PINS['windows_pins_sha256'],'foundation pin lock differs')
    for rel,digest in FOUNDATION_SOURCE_PINS.items():
        actual=sha_file(foundation/rel)
        if rel=='win_observe.py' and allow_stdin_extension and kind=='dashboard':
            fail_if(actual!=STDIN_EXTENSION_SHA256,'reviewed synthetic stdin extension mismatch')
        else:
            fail_if(actual!=digest,'foundation source pin mismatch')
    spec=manifest['repo'][kind]
    for rel,digest in {**manifest['common_file_sha256'],**spec['file_sha256']}.items():
        p=candidate/rel
        fail_if(not p.is_file() or sha_file(p)!=digest,'candidate source/proof file mismatch')
    planned=set(spec['file_sha256'])
    root=candidate/spec['source_path']
    actual={p.relative_to(candidate).as_posix() for p in root.rglob('*') if p.is_file()}
    fail_if(actual!={x for x in planned if x.startswith(spec['source_path']+'/')},'unexpected source tree member')
    return manifest,spec
def tracker_cases(candidate):
    for f in json.loads((candidate/'tracker/proof/known-cli.json').read_text(encoding='utf-8')):
        yield (f['args'],None,f['rc'],f['stdout'].encode(),f['stderr'].encode())
def dashboard_cases(candidate):
    def success(rows):
        return ('{"structure_only":true,"rows":'+str(rows)+',"pandas_validation_still_required":true}\n').encode()
    def error(text):
        return ('error: '+text+'; use the existing Pandas loader for authoritative validation\n').encode()
    reason={1:'unsupported or malformed CSV dialect',2:'missing required exact header',3:'no nonblank data records',4:'ragged row or duplicate required header',5:'input exceeded size bound'}
    for f in json.loads((candidate/'dashboard/proof/csv_fixtures.json').read_text(encoding='utf-8')):
        status=f['expected_status'];data=f['data'].encode()
        if status==0:yield ([],data,0,success(f['expected_rows']),b'')
        else:yield ([],data,2,b'',error(reason[status]))
    h=b'price,odometer,type\n'
    yield ([],h+b'100,200,sedan\n'*320000,0,success(320000),b'')
    yield ([],b'x'*(8*1024*1024+1),2,b'',error('stdin could not be read within the 8 MiB bound'))
    yield ([],h+b'1,2,'+b'x'*65537+b'\n',2,b'',error(reason[1]))
    yield ([],h+b'1,2,"PRIVATE_SYNTHETIC_TOKEN\n',2,b'',error(reason[1]))
    yield ([],b'',2,b'',error(reason[3]))
    yield (['--unexpected','PRIVATE_SYNTHETIC_TOKEN'],h+b'1,2,sedan\n',2,b'',error('this checker accepts CSV bytes through stdin and no arguments'))
    msg=error('input must be UTF-8 text without embedded NUL bytes')
    # Same seeded encoding regression as the exact R2 proof, no private data.
    rng=random.Random(240623)
    texts=[b'\xff',b'\x80',b'\xbf',b'\xc0\x80',b'\xc1\xbf',b'\xc2',b'\xe0\x80\x80',b'\xed\xa0\x80',b'\xf0\x80\x80\x80',b'\xf4\x90\x80\x80',b'\xf5\x80\x80\x80',b'\xfe',b'\xe2\x82',b'\xf0\x9f\x92',b'\0',b'abc\0def',b'PRIVATE_SYNTHETIC_TOKEN\0']
    texts += [bytes(rng.randrange(0,256) for _ in range(rng.randrange(1,9))) for _ in range(500)]
    for b in texts:
        try:b.decode('utf-8');valid=b'\0' not in b
        except UnicodeDecodeError:valid=False
        if not valid:yield ([],h+b'1,2,"'+b.replace(b'"',b'""')+b'"\n',2,b'',msg)
    valid=[x.encode() for x in ['é','Ñandú','中文','🙂','ș','e\u0301','¡Hola!','\u007f','\u0080','\u07ff','\u0800','\ud7ff','\ue000','\uffff','\U0010ffff','\U00010000']]
    for b in valid:yield ([],h+b'1,2,"'+b+b'"\n',0,success(1),b'')
    limit=8*1024*1024; row=b'1,2,'+b'x'*32768+b'\n'
    n,remain=divmod(limit-len(h),len(row));assert remain>=5
    data=h+row*n+b'1,2,'+b'x'*(remain-5)+b'\n'
    assert len(data)==limit
    yield ([],data,0,success(n+1),b'')
    yield ([],data+b'x',2,b'',error('stdin could not be read within the 8 MiB bound'))
def cases(candidate,kind):
    return tracker_cases(candidate) if kind=='tracker' else dashboard_cases(candidate)
def static_archive(archive,version,foundation):
    sys.path.insert(0,str(foundation))
    from pe_probe import parse_bytes,X64
    lock=json.loads((foundation/'pins-windows.json').read_text(encoding='utf-8'))['versions'][version]
    fail_if(archive.stat().st_size!=lock['archive_bytes'] or sha_file(archive)!=lock['archive_sha256'],'official Windows archive mismatch')
    result={'archive_sha256':lock['archive_sha256'],'archive_bytes':lock['archive_bytes'],'compiler_PE':{},'notices':{}}
    with zipfile.ZipFile(archive) as z:
        for name,pin in lock['exe'].items():
            info=parse_bytes(z.read(name))
            fail_if(any(info[k]!=pin[k] for k in ('sha256','bytes','machine')) or info['dll'] or info['machine']!=X64,'official compiler PE pin mismatch')
            result['compiler_PE'][name]=info
        for name,digest in lock['notices'].items():
            fail_if(sha_bytes(z.read(name))!=digest,'official notice pin mismatch')
            result['notices'][name]=digest
        result['proof_timestamp_metadata_bytes']=len(z.read('.blood-proof-mtimes'))
        fail_if(result['proof_timestamp_metadata_bytes']!=({'0.0.23':168,'0.0.24':176}[version]),'unexpected proof timestamp metadata size')
    return result
def tool_observation(obs,expected_host,expected_hash,expected_machine):
    fail_if(type(expected_host) is not int or expected_host not in (0x8664,0xAA64),'unsupported observed host')
    fail_if(type(expected_machine) is not int or expected_machine not in (0x8664,0xAA64),'unsupported executable machine')
    fail_if(not isinstance(expected_hash,str) or re.fullmatch(r'[0-9a-f]{64}',expected_hash) is None,'expected artifact digest absent')
    fail_if(obs.get('actual_image_matches') is not True or obs.get('process_executed') is not True,'unobserved actual execution')
    image=obs.get('image',{});route=obs.get('architecture',{})
    fail_if(image.get('sha256')!=expected_hash or type(image.get('machine')) is not int or image.get('machine')!=expected_machine or image.get('dll') is not False or image.get('format')!='PE32+','observed exact executable image mismatch')
    fail_if(image.get('hybrid_evidence') not in ('load-config-absent','no-CHPE-pointer-in-declared-load-config','load-config-older-than-CHPE-field'),'unknown/hybrid evidence outside this gate')
    if expected_machine==0xAA64:
        fail_if(expected_host!=0xAA64,'native ARM64 tool cannot execute on x64 host')
        want_route='windows-arm64-abi-observation-held';want_process=(0,)
    else:
        want_route='windows-x64-native-host' if expected_host==0x8664 else 'windows-x64-on-arm64-compatibility'
        want_process=(0,) if expected_host==0x8664 else (0,0x8664)
    fail_if(type(route.get('host_machine')) is not int or route.get('host_machine')!=expected_host or type(route.get('artifact_machine')) is not int or route.get('artifact_machine')!=expected_machine or route.get('route')!=want_route or type(route.get('reported_process_machine')) is not int or route.get('reported_process_machine') not in want_process or route.get('native_arm64_qualified') is not False or route.get('execution_verified') is not False,'architecture or receipt role mismatch')
    fail_if(type(obs.get('rc')) is not int,'process exit status not an integer')

def x64_observation(obs,expected_host,expected_hash):
    tool_observation(obs,expected_host,expected_hash,0x8664)

def observed_result(obs,stdout,stderr,expected,expected_host,expected_hash):
    args,data,rc,out,err=expected
    x64_observation(obs,expected_host,expected_hash)
    fail_if((obs['rc'],normalize(stdout),normalize(stderr))!=(rc,out,err),'project smoke known answer mismatch')
    return {'rc':obs['rc'],'raw_stdout_sha256':sha_bytes(stdout),'raw_stderr_sha256':sha_bytes(stderr),'normalized_output_exact':True}

def foundation_receipt(general,profile,version,host_label,host,compiler_hash,fixture_binary_hashes,preflight_pins):
    qualification='experimental-windows-x64-fixture-on-x64-host' if host==0x8664 else 'experimental-windows-x64-fixture-on-arm64-compatibility'
    fail_if(general.get('profile')!=profile or general.get('pinned_version')!=version or general.get('requested_runner')!=host_label or general.get('qualification')!=qualification or general.get('native_arm64_qualified') is not False,'generic qualification mismatch')
    fail_if(general.get('oracle_sha256')!='f79a30c211c71bdc07923e1d9babe6317f1b8ccd5d7057eba7458ab783b805e0','generic known-answer oracle mismatch')
    source_expected={Path(k).name:v for k,v in FOUNDATION_SOURCE_PINS.items() if k.startswith('source/')}
    fail_if(general.get('source_sha256')!=source_expected,'generic source receipt mismatch')
    expected=['clang-version','lld-version','blood-version','check','frozen-check','test-vm-dev','test-native-dev','test-native-release','build-dev','execute-dev','build-release-opt0','execute-release-opt0','build-release','execute-release']
    rows=general.get('cases',[])
    fail_if([r.get('name') for r in rows]!=expected,'generic case set/order mismatch')
    for row in rows:
        fail_if(row.get('pass') is not True or type(row.get('rc')) is not int or row['rc']!=0 or row.get('actual_image_matches') is not True or row.get('process_executed') is not True,'generic process did not pass')
        if row['name'] in ('clang-version','lld-version'):
            pin=preflight_pins[row['name']];tool_observation(row,host,pin['sha256'],pin['machine']);continue
        if row['name'].startswith('execute-'):
            x64_observation(row,host,fixture_binary_hashes[row['name']])
            fail_if(row.get('exact_oracle_match') is not True or row.get('normalized_stdout_sha256')!=general['oracle_sha256'],'generic executable known answer not exact')
        else:x64_observation(row,host,compiler_hash)
    fail_if(not isinstance(rows[2].get('reported_version'),str) or re.fullmatch(r'blood '+re.escape(version)+r'(?: \((?:#[0-9a-f]+, )?store vintage #[0-9a-f]+\))?',rows[2]['reported_version']) is None,'actual generic Blood version mismatch')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate',required=True,type=Path)
    p.add_argument('--foundation',required=True,type=Path)
    p.add_argument('--archive',required=True,type=Path)
    p.add_argument('--kind',required=True,choices=('tracker','dashboard'))
    p.add_argument('--version',required=True,choices=('0.0.23','0.0.24'))
    p.add_argument('--regression-only',action='store_true')
    p.add_argument('--host',choices=('windows-2025','windows-11-arm'),default='windows-2025')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--execute-windows',action='store_true',help='actual Windows runtime only; absent means static verification')
    a=p.parse_args();a.candidate=a.candidate.resolve();a.foundation=a.foundation.resolve();a.archive=a.archive.resolve();a.out=a.out.resolve()
    profile=expected_profile(a.kind,a.version,a.regression_only)
    fail_if(a.out.exists(),'output must be a fresh path')
    if a.execute_windows and os.name!='nt':p.error('Actual Windows execution requires Windows; not performed.')
    manifest,spec=pinned_manifest(a.candidate,a.foundation,a.kind,a.execute_windows and a.kind=='dashboard')
    report={'project':a.kind,'compiler_version':a.version,'compiler_profile':profile,'regression_only':a.regression_only,
            'project_candidate_manifest_sha256':PINS['manifest_sha256'],'static_source_verified':True,
            'native_arm64_qualified':False,'qualification':'HOLD','project_execution_verified':False,
            'planned_native_process_case_count':sum(1 for _ in cases(a.candidate,a.kind))}
    report['static_archive']=static_archive(a.archive,a.version,a.foundation)
    a.out.mkdir(parents=True)
    def save():(a.out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    save()
    if not a.execute_windows:
        report['scope']='static PE/archive/source/oracle metadata only; no Windows process invoked';save()
        print('STATIC_ONLY_HOLD');return 0
    try:
        sys.path.insert(0,str(a.foundation))
        from pe_probe import X64,inspect,query_process
        from win_observe import run_observed
        # Reuse the independently reviewed generic compiler known-answer gate,
        # including actual suspended child architecture, not a submitted receipt.
        report['scope']='actual project CLI smoke, x64 ABI only; no Windows ARM64 native claim or publication'
        generic=a.out/'foundation'
        q=subprocess.run([sys.executable,str(a.foundation/'windows_gate.py'),'--profile',profile,'--archive',str(a.archive),'--host',a.host,'--out',str(generic)],capture_output=True,timeout=1500)
        fail_if(q.returncode!=0,'generic observed compiler smoke gate did not qualify')
        general=json.loads((generic/'receipt.json').read_text(encoding='utf-8'))
        host={'windows-2025':0x8664,'windows-11-arm':0xAA64}[a.host]
        fixture_hashes={name:sha_file(generic/('pair-'+name.removeprefix('execute-')+'.exe')) for name in ('execute-dev','execute-release-opt0','execute-release')}
        cc=os.environ.get('BLOOD_CC') or shutil.which('clang.exe')
        lld=shutil.which('lld-link.exe')
        fail_if(not cc or not lld,'Clang/LLD not present')
        preflight_pins={name:inspect(Path(exe)) for name,exe in [('clang-version',cc),('lld-version',lld)]}
        foundation_receipt(general,profile,a.version,a.host,host,report['static_archive']['compiler_PE']['bin/blood.exe']['sha256'],fixture_hashes,preflight_pins)
        report['foundation_receipt_sha256']=sha_file(generic/'receipt.json')
        rt=generic/'r';compiler=rt/'bin/blood.exe'
        fail_if(sha_file(compiler)!=report['static_archive']['compiler_PE']['bin/blood.exe']['sha256'],'staged compiler bytes mismatch')
        fail_if(query_process()['host_machine']!=host,'runner label differs from observed host')
        allowed={'PATH','PATHEXT','SystemRoot','WINDIR','SystemDrive','ComSpec','ProgramFiles','ProgramFiles(x86)','ProgramW6432','INCLUDE','LIB','LIBPATH','VSINSTALLDIR','VCINSTALLDIR','VCToolsInstallDir','WindowsSdkDir','WindowsSDKVersion','UniversalCRTSdkDir','UCRTVersion','VSCMD_ARG_TGT_ARCH'}
        env={k:v for k,v in os.environ.items() if k.upper() in {x.upper() for x in allowed}}
        cc=os.environ.get('BLOOD_CC') or shutil.which('clang.exe')
        fail_if(not cc or not shutil.which('lld-link.exe'),'Clang/LLD not present')
        home=a.out/'h';cache=a.out/'c';tmp=a.out/'t'
        for path in (home,cache,tmp,home/'local',home/'roaming'):path.mkdir(parents=True,exist_ok=True)
        env.update(USERPROFILE=str(home),HOME=str(home),LOCALAPPDATA=str(home/'local'),APPDATA=str(home/'roaming'),TEMP=str(tmp),TMP=str(tmp),BLOOD_CACHE_DIR=str(cache),BLOOD_STD_STORE=str(rt/'share/blood/std-store'),BLOOD_CC=str(Path(cc).resolve()),BLOOD_NO_VERDICT_CACHE='1',BLOOD_CPU='x86-64')
        project=a.out/'p';shutil.copytree(a.candidate/spec['source_path'],project)
        source_hash={x.relative_to(project).as_posix():sha_file(x) for x in project.rglob('*') if x.is_file()}
        stages=[['check'],['--frozen','check'],['--frozen','test','--engine','vm','--dev'],['--frozen','test','--engine','native','--dev'],['--frozen','test','--engine','native','--release']]
        expected_tests=14 if a.kind=='tracker' else 3
        report['build_stages']=[]
        for args in stages:
            obs,out,err=run_observed(compiler,args,project,env,host)
            x64_observation(obs,host,sha_file(compiler))
            fail_if(obs['rc']!=0,'compiler source/test gate failed')
            text=normalize(out)+normalize(err)
            if 'test' in args:fail_if(re.search(rb'picked='+str(expected_tests).encode()+rb' executed='+str(expected_tests).encode()+rb' passed='+str(expected_tests).encode()+rb' failed=0 skipped=0 refused=0',text) is None,'project test counts differ')
            else:fail_if(b'ok: check' not in text,'source admission output absent')
            report['build_stages'].append({'argv':args,'rc':obs['rc'],'output_sha256':sha_bytes(out+err)})
        exe=a.out/'app.exe'
        obs,out,err=run_observed(compiler,['--frozen','build',spec['entry'],'--target','x86_64-pc-windows-msvc','--release','-o',str(exe)],project,env,host)
        x64_observation(obs,host,sha_file(compiler))
        fail_if(obs['rc']!=0,'project compilation failed')
        # Test the separately copied artifact, never substitute the build-tree path.
        extracted=a.out/'artifact';extracted.mkdir();app=extracted/'app.exe';shutil.copyfile(exe,app)
        binary=inspect(app);fail_if(binary['machine']!=X64 or binary['dll'] or binary['sha256']!=sha_file(exe),'packaged PE differs from compiled output')
        report['compiled_PE']=binary
        fail_if(a.kind=='dashboard' and 'stdin_data' not in pyinspect.signature(run_observed).parameters,'foundation stdin observation extension unavailable')
        # No data or argv written into the receipt; only hashes, counts and failures.
        report['native_cases_passed']=0;aggregate=hashlib.sha256()
        for i,case in enumerate(cases(a.candidate,a.kind)):
            args,data=case[:2]
            kwargs={'stdin_data':data} if data is not None else {}
            obs,out,err=run_observed(app,args,project,env,host,timeout=30,**kwargs)
            row=observed_result(obs,out,err,case,host,binary["sha256"])
            aggregate.update(json.dumps(row,sort_keys=True).encode())
            report['native_cases_passed']=i+1
        fail_if(any(sha_file(project/f)!=h for f,h in source_hash.items()),'candidate source changed')
        report['normalized_native_receipt_aggregate_sha256']=aggregate.hexdigest()
        report['project_execution_verified']=0<report['native_cases_passed']==report['planned_native_process_case_count']
        fail_if(not report['project_execution_verified'],'no complete project execution')
        report['qualification']='experimental-project-x64-observed-on-x64' if host==X64 else 'experimental-project-x64-observed-on-arm64-compatibility'
        save();print(report['qualification']);return 0
    except Exception as e:
        report['error_type']=type(e).__name__;report['windows_error_code']=getattr(e,'winerror',None);report['qualification']='HOLD';save()
        print('HOLD: project Windows gate error; local receipt only.',type(e).__name__,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
