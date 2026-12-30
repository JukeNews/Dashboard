#!/usr/bin/env python3
"""Branch-only offline native candidate QA. Never writes or publishes a repository."""
import argparse,hashlib,json,os,platform,re,shutil,struct,subprocess,sys,tempfile
from pathlib import Path
from cases import cases
HERE=Path(__file__).resolve().parent
PINS={
 '0.0.28':('6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b','988ce52183d0709b86602a9cc49d8a83282b25a636c196c384806868568cba10','ace2885b0a9b4dac4965fd630314dc88b2fa9e2ca54989e799b5819ca19b63f0'),
 '0.0.23':('22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a','94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654','a03bbe161e9e86bcfdc99735ba41288688cd59157e6ce8d5674aa0b778cb42c4'),
 '0.0.24':('e17a873659d8efbc8b772a50fdfda5d4caa34918f03d69b7bbc519028aceda94','d3a0e24a5fc91c127fc4adf8ea4be7aa233795ffec217e6ed886522de62c35c9','c0bc4ffe12d0f35a75593698d27ba019e9cdd734e83c91730176a8013232cbe3'),
}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,reason):
    if not ok:raise ValueError(reason)
def elf(p):
    b=p.open('rb').read(64)
    require(len(b)==64 and b[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',b,18)[0]==62,'wrong ELF architecture')
def main():
    p=argparse.ArgumentParser();p.add_argument('--version',required=True,choices=PINS)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--compiler',type=Path,required=True)
    p.add_argument('--regression-only',action='store_true')
    a=p.parse_args();B=a.compiler.resolve();archive=a.archive.resolve();root=HERE.parents[2]
    m=json.loads((HERE/'manifest.json').read_text())
    require(platform.system()=='Linux' and platform.machine().lower()=='x86_64','Linux/x86_64 only')
    require(a.version==m['primary_version'] and not a.regression_only or a.version in m['regression_only'] and a.regression_only,'wrong compiler version/profile')
    require((sha(archive),sha(B),sha(B.parent/'std-store/sysroot.k2'))==PINS[a.version],'compiler/archive/store pin mismatch')
    elf(B)
    for rel,h in m['pins'].items():require(sha(root/rel)==h,'source/oracle digest mismatch')
    actual={x.relative_to(root).as_posix() for x in (root/m['source']).rglob('*.blood')}
    expected={rel for rel in m['pins'] if rel.startswith(m['source']+'/') and rel.endswith('.blood')}
    require(actual==expected,'extra or missing Blood source')
    all_receipts=[]
    for pass_index in range(2):
        with tempfile.TemporaryDirectory(prefix='blood-branch-check-') as tmp:
            w=Path(tmp)
            # No tokens, credentials, or app/user state inherited into the candidate process.
            env={k:v for k,v in os.environ.items() if k in ('PATH','LD_LIBRARY_PATH','BLOOD_CC','LANG','LC_ALL','LC_CTYPE')}
            for label,key in [('home','HOME'),('cache','XDG_CACHE_HOME'),('data','XDG_DATA_HOME'),('temp','TMPDIR')]:
                q=w/label;q.mkdir();env[key]=str(q)
            def cmd(args,cwd):
                q=subprocess.run([str(x) for x in args],cwd=cwd,env=env,capture_output=True,timeout=180)
                require(q.returncode==0 and q.stderr==b'','tool command failed')
                return q.stdout
            version=cmd([B,'--version'],w).decode().strip()
            require(version.startswith('blood '+a.version),'actual compiler version differs')
            if a.version=='0.0.28':require(version=='blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)','wrong .28 vintage')
            cc=env.get('BLOOD_CC') or shutil.which('clang',path=env.get('PATH'))
            require(cc is not None,'Clang missing')
            cv=cmd([cc,'--version'],w).decode()
            require(re.search(r'clang version 19\.',cv,re.I)!=None,'Clang 19 required')
            def build(scope,entry,tests):
                require(cmd([B,'check'],scope)==b'ok: check\n','compiler check did not pass')
                require(cmd([B,'--frozen','check'],scope)==b'ok: check\n','frozen check did not pass')
                for engine in ('vm','native'):
                    out=cmd([B,'--frozen','test','--engine',engine],scope)
                    expected_line=f'ok listed=0 picked={tests} executed={tests} passed={tests} failed=0 skipped=0 refused=0\n'.encode()
                    require(out==expected_line,'test counts differ')
                exe=scope/'native-artifact'
                require(b'ok: built' in cmd([B,'--frozen','build',entry,'--release','-o',exe],scope),'release build did not pass')
                elf(exe);return exe
            canary=w/'compiler-canary';canary.mkdir()
            for f in (HERE/'compiler-canary').glob('*.blood'):shutil.copyfile(f,canary/f.name)
            g=build(canary,'pair_gate.main',5)
            require(cmd([g],canary)==(HERE/'compiler-canary/expected.txt').read_bytes(),'compiler known-answer mismatch')
            source=w/'project';source.mkdir()
            for rel in expected:
                dst=source/Path(rel).relative_to(m['source']);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/rel,dst)
            if a.version=='0.0.28' and m['kind']=='dashboard':
                import runpy
                vendor=runpy.run_path(str(HERE/'vendor_028.py'))['apply_to_build_copy'](source)
                require(len(vendor)==8,'incomplete pinned .28 CSV vendor')
            exe=build(source,m['entry'],m['tests'])
            n=0;aggregate=hashlib.sha256()
            for args,data,rc,out,err in cases(HERE,m['kind']):
                q=subprocess.run([str(exe),*args],input=data,capture_output=True,env=env,timeout=30)
                require((q.returncode,q.stdout,q.stderr)==(rc,out,err),'native known-answer mismatch')
                aggregate.update(str(rc).encode()+q.stdout+q.stderr);n+=1
            require(n==m['native_case_count'],'native fixture count discrepancy')
            all_receipts.append({'compiler':version,'clang_version':cv.splitlines()[0],'elf_sha256':sha(exe),'native_cases':n,'output_aggregate_sha256':aggregate.hexdigest(),'actual_linux_native_execution':True})
    require(all_receipts[0]==all_receipts[1],'two independent fresh same-host builds differ')
    print(json.dumps({'project':m['kind'],'profile':'regression-only' if a.regression_only else 'primary-experimental','target':'Linux/x86_64','two_independent_fresh_builds':all_receipts,'no_publication':True},indent=2))
if __name__=='__main__':main()
