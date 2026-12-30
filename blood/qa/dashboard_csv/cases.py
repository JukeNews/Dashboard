import json,random
def tracker_cases(candidate):
    for f in json.loads((candidate/'known-cli.json').read_text(encoding='utf-8')):
        yield (f['args'],None,f['rc'],f['stdout'].encode(),f['stderr'].encode())
def dashboard_cases(candidate):
    def success(rows):
        return ('{"structure_only":true,"rows":'+str(rows)+',"pandas_validation_still_required":true}\n').encode()
    def error(text):
        return ('error: '+text+'; use the existing Pandas loader for authoritative validation\n').encode()
    reason={1:'unsupported or malformed CSV dialect',2:'missing required exact header',3:'no nonblank data records',4:'ragged row or duplicate required header',5:'input exceeded size bound'}
    for f in json.loads((candidate/'csv_fixtures.json').read_text(encoding='utf-8')):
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
