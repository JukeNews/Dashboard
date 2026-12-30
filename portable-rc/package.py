"""Make a portable unsigned Windows-x64 Moon CLI candidate, never install or publish a release."""
from pathlib import Path
import hashlib, json, os, re, struct, subprocess, sys, tempfile, zipfile
BASE='98cf6bfbe95a84f498a2b1899a4fb39255fb8b31';TREE='05afd40148809081af75a2a7d4edc94be1f06ee3';PREVIOUS='727cfe42ba04afedc1d02bda87dc5610337ad758'
ARCHIVE='096ab95093b94792736121437f43f5eed7a240d14030196c126db79dd1f6aa0b';COMPILER='e2a1d678905cff4d0b4b49f8431a51142958643cea372db82a0faef96617b911'
TRACKER_LICENSE='9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a'
NOTICES={'LICENSE':'b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021','THIRD-PARTY-NOTICES.md':'64e61d840d0c7d7ed629eccf392f2845a9e1ab32f03d3ea94bc3eb0575fc179d','UNICODE-LICENSE.txt':'e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96'}
NAMES={'moon_phase.exe','README.txt','BUILD.json','SHA256SUMS.txt','LICENSE-Tracker.txt','LICENSE-Blood.txt','THIRD-PARTY-NOTICES.md','UNICODE-LICENSE.txt'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def H(data):return hashlib.sha256(data).hexdigest()
def dumps(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def makezip(p,files):
    need(set(files)==NAMES-{'SHA256SUMS.txt'},'package input whitelist')
    data=dict(files);data['SHA256SUMS.txt']=''.join(H(v)+'  '+n+'\n' for n,v in sorted(files.items())).encode('ascii')
    with zipfile.ZipFile(p,'x') as z:
        for n,v in sorted(data.items()):
            i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,v,compresslevel=9)
def readzip(p,exe_hash):
    with zipfile.ZipFile(p) as z:
        ids=z.infolist();need(len(ids)==len(NAMES) and {i.filename for i in ids}==NAMES and all(i.file_size<55_000_000 and i.external_attr>>16==0o100644 for i in ids),'zip members/limits');need(z.testzip() is None,'CRC')
        d={i.filename:z.read(i) for i in ids}
    lines=''.join(H(v)+'  '+n+'\n' for n,v in sorted(d.items()) if n!='SHA256SUMS.txt');need(d['SHA256SUMS.txt']==lines.encode(),'checklist')
    need(H(d['moon_phase.exe'])==exe_hash==json.loads(d['BUILD.json'])['exe_sha256'],'PE digest')
    need(H(d['LICENSE-Tracker.txt'])==TRACKER_LICENSE and H(d['LICENSE-Blood.txt'])==NOTICES['LICENSE'] and all(H(d[n])==NOTICES[n] for n in ['UNICODE-LICENSE.txt','THIRD-PARTY-NOTICES.md']),'attributions')
    raw=d['moon_phase.exe'];pos=struct.unpack_from('<I',raw,0x3c)[0];need(raw[:2]==b'MZ' and raw[pos:pos+4]==b'PE\0\0' and struct.unpack_from('<H',raw,pos+4)[0]==0x8664 and struct.unpack_from('<H',raw,pos+24)[0]==0x20b,'not x64 portable PE32+');return d
def main():
    need(os.name=='nt','requires actual Windows CI runtime');control=Path(os.environ['GITHUB_WORKSPACE']).resolve();tmp=Path(os.environ['RUNNER_TEMP']).resolve();head=os.environ['GITHUB_SHA'];work=tmp/'blood-tracker-source'
    need(os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REPOSITORY'].lower()=='jukenews/dashboard' and os.environ['GITHUB_REF']=='refs/heads/verify/tracker-moon-windows' and re.fullmatch('[0-9a-f]{40}',head) and os.environ['VALIDATED_TRACKER_TREE']==TREE,'wrong context')
    for cwd,args,wanted in [(control,['rev-parse','HEAD'],head),(work,['rev-parse','HEAD'],BASE),(work,['write-tree'],TREE)]:
        need(subprocess.check_output(['git','--no-replace-objects',*args],cwd=cwd,text=True).strip()==wanted,'control or product tree drift')
    scratch=tmp/'blood-moon-028-rc-job';product=scratch/'web-product';report=json.loads((product/'receipt.json').read_bytes())
    ck=report['checkout'];row=report['component'];need(report['qualification']=='experimental-web-cli-windows-x64-native-host' and row['actual_cases']==462 and row['output_exact'] is True and ck['control_sha']==head and ck['product_base']==BASE and ck['product_tree']==TREE,'incomplete exact product proof')
    old_zip=product/'web-product.zip';need(H(old_zip.read_bytes())==report['package']['zip_sha256'],'proof ZIP hash')
    with zipfile.ZipFile(old_zip) as z:
        need(sorted(z.namelist())==['ARTIFACT-MANIFEST.json','app.exe'],'product ZIP inventory');old=json.loads(z.read('ARTIFACT-MANIFEST.json'));exe=z.read('app.exe')
    eh=H(exe);need(old['profile']=='tracker-0.0.28' and eh==old['artifact_sha256']==report['package']['extracted_artifact_sha256']==H((product/'extracted/app.exe').read_bytes()) and old['compiler_sha256']==COMPILER,'not the observed product')
    archive=scratch/'blood-0.0.28-windows-x86_64.zip';need(H(archive.read_bytes())==ARCHIVE,'tool archive');lic=(control/'tracker-validation/Tracker-LICENSE.txt').read_bytes();need(H(lic)==TRACKER_LICENSE,'product license')
    with zipfile.ZipFile(archive) as z: notices={('LICENSE-Blood.txt' if k=='LICENSE' else k):z.read(k) for k in NOTICES}
    provenance={'name':'Tracker Moon CLI','status':'experimental unsigned candidate, not the Tracker app or a release','target':'Windows x86_64','blood':'0.0.28','blood_compiler_sha256':COMPILER,'blood_archive_sha256':ARCHIVE,'exe_sha256':eh,'product_base':BASE,'product_full_tree':TREE,'control_repo':'JukeNews/Dashboard','control_sha':head,'ci_run_id':os.environ['GITHUB_RUN_ID'],'prior_parity_control':PREVIOUS,'compiler_banner':'blood 0.0.28 (#905363dd, store vintage #b6a0044a)','cases_observed_before_packaging':462,'observed_case_ledger_sha256':row['actual_io_receipt_aggregate_sha256']}
    about='''Tracker Moon CLI | optional Blood 0.0.28 Windows x64 candidate\n\nNot the Tracker web app, not a production release, and not an installer. No account, browser, tracker records, internet connection, or admin rights required. It is unsigned. Extract to a new directory; do not bypass platform security warnings. Nothing is installed. To remove it, delete the extracted folder.\n\nIn PowerShell in the extracted directory:\n  Get-FileHash .\\moon_phase.exe -Algorithm SHA256\nCompare the result with BUILD.json and the published CI receipt. Then, if you trust the file:\n  .\\moon_phase.exe 0 es 12\n  .\\moon_phase.exe 0 en 12\nThe first prints JSON containing "Cuarto menguante"; the second says "Last quarter". Syntax: moon_phase.exe <Unix timestamp in milliseconds> [en|es] [hour 0-23]. With a bad argument it returns exit code 2 and no JSON.\n\nSupported by this packaging check: Windows x64, on a clean hosted runner. The same source passed x64-on-ARM Windows compatibility; this ZIP is not an ARM64 executable. No claim about native ARM64 execution, older Windows versions or every computer.\n'''
    files={'moon_phase.exe':exe,'README.txt':about.encode(),'BUILD.json':dumps(provenance),'LICENSE-Tracker.txt':lic,**notices};out=tmp/'tracker-moon-deliverable';out.mkdir();p=out/'Tracker-Moon-CLI-Blood-0.0.28-Windows-x64-RC.zip';makezip(p,files);d=readzip(p,eh)
    fixture=work/'blood/qa/moon_core/known-cli.json';need(H(fixture.read_bytes())==old['source_sha256']['blood/qa/moon_core/known-cli.json'],'fixture identity');cases=json.loads(fixture.read_bytes());need(len(cases)==462,'fixture count')
    with tempfile.TemporaryDirectory(prefix='Moon release path space ',dir=tmp) as td:
        dest=Path(td)
        for n,b in d.items():(dest/n).write_bytes(b)
        app=dest/'moon_phase.exe';clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','COMSPEC'}};clean['PATH']=str(Path(clean['SystemRoot'] if 'SystemRoot' in clean else os.environ['SystemRoot'])/'System32')
        good=bad=0
        for i,c in enumerate(cases):
            q=subprocess.run([str(app),*c['args']],cwd=dest,env=clean,stdin=subprocess.DEVNULL,capture_output=True,timeout=15)
            norm=lambda v:v.replace(b'\r\n',b'\n')
            need(q.returncode==c['rc'] and norm(q.stdout)==c['stdout'].encode() and norm(q.stderr)==c['stderr'].encode(),'Release-named entry mismatch at '+str(i));good+=q.returncode==0;bad+=q.returncode!=0
        need((good,bad)==(401,61) and H(app.read_bytes())==eh,'release boundary')
    sha=H(p.read_bytes());(out/'SHA256SUMS.txt').write_text(sha+'  '+p.name+'\n',encoding='ascii')
    print(f'RELEASE_SHAPE_OK: native Windows x64; extracted moon_phase.exe; 462/462 (401 valid, 61 rejected); exe={eh}; zip={sha}; bytes={p.stat().st_size}; tree={TREE}',flush=True)
if __name__=='__main__':main()
