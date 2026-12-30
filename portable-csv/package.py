"""Make a portable unsigned Windows-x64 Dashboard CSV structural preflight candidate, never install or publish a release."""
from pathlib import Path
import hashlib, json, os, re, struct, subprocess, sys, tempfile, zipfile
BASE='5797e535ee7a8f6a3acfa8c0b03af598e28faf72';TREE='7c8187e5b9da89f326e878abcfc43d7b679d95c4';PREVIOUS='b2e943a3e18943d580306c1650c92a3d4b247685'
ARCHIVE='096ab95093b94792736121437f43f5eed7a240d14030196c126db79dd1f6aa0b';COMPILER='e2a1d678905cff4d0b4b49f8431a51142958643cea372db82a0faef96617b911'
DASHBOARD_LICENSE='78fefd8c43863fbf2f9e37f40c163fe71b9c03beea7d7868e9b54700f6e1a3e4'
NOTICES={'LICENSE':'b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021','THIRD-PARTY-NOTICES.md':'64e61d840d0c7d7ed629eccf392f2845a9e1ab32f03d3ea94bc3eb0575fc179d','UNICODE-LICENSE.txt':'e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96'}
NAMES={'dashboard_csv.exe','README.txt','BUILD.json','SHA256SUMS.txt','LICENSE-Dashboard.txt','LICENSE-Blood.txt','THIRD-PARTY-NOTICES.md','UNICODE-LICENSE.txt','sample.csv'}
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
    need(H(d['dashboard_csv.exe'])==exe_hash==json.loads(d['BUILD.json'])['exe_sha256'],'PE digest')
    need(H(d['LICENSE-Dashboard.txt'])==DASHBOARD_LICENSE and H(d['LICENSE-Blood.txt'])==NOTICES['LICENSE'] and all(H(d[n])==NOTICES[n] for n in ['UNICODE-LICENSE.txt','THIRD-PARTY-NOTICES.md']),'attributions')
    raw=d['dashboard_csv.exe'];pos=struct.unpack_from('<I',raw,0x3c)[0];need(raw[:2]==b'MZ' and raw[pos:pos+4]==b'PE\0\0' and struct.unpack_from('<H',raw,pos+4)[0]==0x8664 and struct.unpack_from('<H',raw,pos+24)[0]==0x20b,'not x64 portable PE32+');return d
def main():
    import runpy
    need(os.name=='nt','requires actual Windows CI runtime');control=Path(os.environ['GITHUB_WORKSPACE']).resolve();tmp=Path(os.environ['RUNNER_TEMP']).resolve();head=os.environ['GITHUB_SHA']
    need(os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REPOSITORY'].lower()=='jukenews/dashboard' and os.environ['GITHUB_REF']=='refs/heads/blood/dashboard-csv-preflight' and re.fullmatch('[0-9a-f]{40}',head),'wrong context')
    def git(*args):return subprocess.check_output(['git','--no-replace-objects',*args],cwd=control,text=True).strip()
    need(git('rev-parse','HEAD')==head and git('rev-parse','HEAD^')==PREVIOUS and git('rev-parse','HEAD^^{tree}')==TREE,'control commit or prior .28 tree drift')
    diff=set(git('diff','--name-status','HEAD^','HEAD').splitlines());need(diff=={'A\t.github/workflows/portable-dashboard-csv-028.yml','A\tportable-csv/package.py'},'nonpackaging change')
    scratch=tmp/'blood-dashboard-csv-028-rc-job';product=scratch/'web-product';report=json.loads((product/'receipt.json').read_bytes())
    ck=report['checkout'];row=report['component'];need(report['qualification']=='experimental-web-cli-windows-x64-native-host' and row['actual_cases']==690 and row['output_exact'] is True and ck['commit']==head and ck['repo'].lower()=='jukenews/dashboard','incomplete exact component proof')
    old_zip=product/'web-product.zip';need(H(old_zip.read_bytes())==report['package']['zip_sha256'],'proof ZIP hash')
    with zipfile.ZipFile(old_zip) as z:
        need(sorted(z.namelist())==['ARTIFACT-MANIFEST.json','app.exe'],'product ZIP inventory');old=json.loads(z.read('ARTIFACT-MANIFEST.json'));exe=z.read('app.exe')
    eh=H(exe);need(old['profile']=='dashboard-0.0.28' and eh==old['artifact_sha256']==report['package']['extracted_artifact_sha256']==H((product/'extracted/app.exe').read_bytes()) and old['compiler_sha256']==COMPILER,'not the observed product')
    qa=control/'blood/qa/dashboard_csv'
    need(H((qa/'cases.py').read_bytes())=='83b8c5b9bcb1dfe30a0c556a29629499a4a9d6218c91d95285bee8186c63df15','independent case generator identity differs')
    for n in ['vendor_028.py','csv_fixtures.json']:
        need(H((qa/n).read_bytes())==old['source_sha256']['blood/qa/dashboard_csv/'+n],'fixture or migration identity differs')
    metadata=runpy.run_path(str(qa/'vendor_028.py'))['META'];need(len(metadata)==8,'vendor module census')
    vendor={'vendor/csv/'+n:m['after'] for n,m in metadata.items()};need(report['effective_vendor_source_sha256']==vendor and all(H((product/'project'/n).read_bytes())==digest for n,digest in vendor.items()),'not the exact fully vendored .28 build')
    archive=scratch/'blood-0.0.28-windows-x86_64.zip';need(H(archive.read_bytes())==ARCHIVE,'tool archive');lic=(control/'LICENSE').read_bytes();need(H(lic)==DASHBOARD_LICENSE,'product license')
    with zipfile.ZipFile(archive) as z: notices={('LICENSE-Blood.txt' if k=='LICENSE' else k):z.read(k) for k in NOTICES}
    provenance={'name':'Dashboard CSV structural preflight','status':'experimental unsigned candidate, not the Dashboard app or a release','target':'Windows x86_64','blood':'0.0.28','blood_compiler_sha256':COMPILER,'blood_archive_sha256':ARCHIVE,'exe_sha256':eh,'production_base':BASE,'prior_parity_commit':PREVIOUS,'prior_parity_tree':TREE,'control_sha':head,'control_tree':git('rev-parse','HEAD^{tree}'),'control_repo':'JukeNews/Dashboard','ci_run_id':os.environ['GITHUB_RUN_ID'],'compiler_banner':'blood 0.0.28 (#905363dd, store vintage #b6a0044a)','all_eight_vendor_source_sha256':vendor,'cases_observed_before_packaging':690,'observed_case_ledger_sha256':row['actual_io_receipt_aggregate_sha256']}
    about='''Dashboard CSV | optional Blood 0.0.28 Windows x64 structural checker\n\nThis is NOT Dashboard/Streamlit/Pandas. It checks CSV structure ONLY; it does not validate numbers, prices, types, missing-value semantics or chart-ready content. Successful JSON explicitly requests authoritative Pandas validation. Nothing is installed. No account, internet connection or production data are needed. This is an unsigned portable program. Do not override platform security warnings.\n\nExtract to a new directory. Windows UCRT and compatible x64 Microsoft Visual C++ v14 redistributable may be required; build tools and Blood compiler are not supplied. Microsoft guidance: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/ . Windows 2025 x64 hosted test only. Source also tested in Windows ARM x64 compatibility; not native ARM64.\n\nUse CMD (not PowerShell's text pipeline; raw bytes matter). From the extracted folder:\n  dashboard_csv.exe < sample.csv\n  echo %ERRORLEVEL%\nThe included sample is synthetic. Expected: {"structure_only":true,"rows":1,"pandas_validation_still_required":true} and exit 0.\nTo use a local CSV through binary stdin from CMD:\n  dashboard_csv.exe < "myfile.csv"\nAn error returns exit 2 with no JSON. Only CSV up to 8 MiB, UTF-8 without NUL, strict expected headers/record structure. Do not replace your CSV or existing Pandas workflow; this tool reads stdin only.\n\nVerify SHA256SUMS.txt and BUILD.json before using. Remove by deleting the extracted folder.\n'''
    sample=b'price,odometer,type\n100,200,sedan\n'
    files={'dashboard_csv.exe':exe,'README.txt':about.encode(),'BUILD.json':dumps(provenance),'LICENSE-Dashboard.txt':lic,'sample.csv':sample,**notices}
    out=tmp/'dashboard-csv-deliverable';out.mkdir();p=out/'Dashboard-CSV-Blood-0.0.28-Windows-x64-RC.zip';makezip(p,files);d=readzip(p,eh)
    cases=list(runpy.run_path(str(qa/'cases.py'))['dashboard_cases'](qa));need(len(cases)==690,'fixture count')
    with tempfile.TemporaryDirectory(prefix='CSV release path space ',dir=tmp) as td:
        dest=Path(td)
        for n,b in d.items():(dest/n).write_bytes(b)
        app=dest/'dashboard_csv.exe';clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','COMSPEC'}};clean['PATH']=str(Path(os.environ['SystemRoot'])/'System32')
        good=bad=0
        norm=lambda v:v.replace(b'\r\n',b'\n')
        for i,(argv,csv,rc,expected,err) in enumerate(cases):
            q=subprocess.run([str(app),*argv],cwd=dest,env=clean,input=csv,capture_output=True,timeout=30)
            need(q.returncode==rc and norm(q.stdout)==expected and norm(q.stderr)==err,'Release-named entry mismatch at '+str(i));good+=q.returncode==0;bad+=q.returncode!=0
        with (dest/'sample.csv').open('rb') as source:
            q=subprocess.run([str(app)],cwd=dest,env=clean,stdin=source,capture_output=True,timeout=10)
        need((q.returncode,norm(q.stdout),norm(q.stderr))==(0,b'{"structure_only":true,"rows":1,"pandas_validation_still_required":true}\n',b''),'readme sample mismatch')
        need((good,bad)==(229,461) and H(app.read_bytes())==eh,'release boundary')
    sha=H(p.read_bytes());(out/'SHA256SUMS.txt').write_text(sha+'  '+p.name+'\n',encoding='ascii')
    print(f'CSV_RELEASE_SHAPE_OK: native Windows x64; extracted dashboard_csv.exe; 690/690 (229 accepted, 461 rejected); exact sample passed; exe={eh}; zip={sha}; bytes={p.stat().st_size}; tree={TREE}',flush=True)
if __name__=='__main__':main()
