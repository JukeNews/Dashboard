"""Apply the MIT-licensed, pinned vendor/csv delta in a DISPOSABLE build copy only.
Original files stay at Blood v0.0.24; each .28 output must equal its official Git blob.
Source: https://github.com/anomalyco/blood/tree/c3b7430d145ebedb7248e0b92a86780d14c8c211/pkg/csv
The unchanged vendor/csv/LICENSE applies to the upstream lines in the edits below.
"""
import hashlib,json
from pathlib import Path
META=json.loads(r'''{
 "count.blood":{
  "before":"1e90ec907baf73c643b199f378d49ae553faf3adba0d4fc184f458f550499d59",
  "after":"1e90ec907baf73c643b199f378d49ae553faf3adba0d4fc184f458f550499d59",
  "upstream_git_blob":"0166dd79fe47a42cb1bfdd2f70619333f2203b10",
  "edits":[]
 },
 "csv.blood":{
  "before":"b86950f9ac89ffc368f481607ea2e11b8f5eeb4477b25ce0d19688e67f6372cf",
  "after":"e6fa7f2b8646549ef9536dcc525e3a9b92afcb6811deaff2ed29766b31fc1a09",
  "upstream_git_blob":"af99cfc53ed0cc3a6ffc654bc8f361633c67b3de",
  "edits":[
   [
    65,
    67,
    [
     "/// `unescape` is sampled once at entry to each scan, [[fold_all]], [[StreamReader.drain_sink]],\n",
     "/// feed (including [[StreamReader.feed_projected]]), or finish call; toggling it in `on_field`,\n",
     "/// `on_row`, or [[PlainSink]] / [[QuotedSink]] callbacks takes effect on the next call, not\n",
     "/// mid-pass.\n"
    ]
   ],
   [
    110,
    111,
    [
     "    priv buf: Vec<u8>\n"
    ]
   ],
   [
    124,
    125,
    [
     "        buf: Vec.new<u8>(), offs: Vec.new<u64>(), raw_len: 0, total: 0, nfields: 0,\n"
    ]
   ],
   [
    132,
    133,
    [
     "    r.buf.resize_u8(if bytes > 64u64 { bytes + 64u64 } else { 128u64 }, 0u8)\n"
    ]
   ],
   [
    174,
    175,
    [
     "    r.buf.resize_u8(next, 0u8)\n"
    ]
   ],
   [
    191,
    192,
    [
     "priv fn record_fill_escaped(mut buf: Vec<u8>, raw: [u8], qch: u8, tail: u64) -> (u64, u64, u64) {\n"
    ]
   ],
   [
    195,
    196,
    [
     "        buf.resize_u8(next, 0u8)\n"
    ]
   ]
  ]
 },
 "escape.blood":{
  "before":"bf390faf0cfa50be2419655ca3a1201a338ae83aefb6f7d702a9b8ee28d00787",
  "after":"952e4b9af1cb7a898d8f0115958c4c589eedf1df013a9ccca9ebf4445682aedb",
  "upstream_git_blob":"097dd37c6932de42ccf013db50c4237b1ad3d86d",
  "edits":[
   [
    250,
    251,
    [
     "priv fn grow_scratch(mut scratch: Vec<u8>, need: u64) {\n"
    ]
   ],
   [
    254,
    255,
    [
     "    scratch.resize_u8(next, 0u8)\n"
    ]
   ],
   [
    276,
    277,
    [
     "priv fn unescape_to_overflow(raw: [u8], qch: u8, mut overflow: Vec<u8>) -> u64 {\n"
    ]
   ],
   [
    284,
    285,
    [
     "priv fn emit_escaped_fast<S: FieldSink>(\n",
     "    mut sink: S, data: [u8], o: Options, start: u64, end: u64,\n",
     "    mut scratch: [u8], mut overflow: Vec<u8>,\n",
     ") {\n"
    ]
   ],
   [
    487,
    488,
    [
     "priv fn emit_escaped_straddle<S: FieldSink>(\n",
     "    mut sink: S, data: [u8], o: Options, start: u64, end: u64,\n",
     "    mut sc: [u8], mut overflow: Vec<u8>,\n",
     ") {\n"
    ]
   ],
   [
    495,
    496,
    [
     "    unesc: Unescape, mut scratch: [u8], mut overflow: Vec<u8>,\n"
    ]
   ],
   [
    506,
    508,
    [
     "    priv scratch: Vec<u8>\n",
     "    priv overflow: Vec<u8>\n"
    ]
   ],
   [
    511,
    512,
    [
     "    UnescBuf { scratch: Vec.new<u8>(), overflow: Vec.new<u8>() }\n"
    ]
   ]
  ]
 },
 "grammar.blood":{
  "before":"f04fe8cc29a060060f68908560cae19743c772abb8e7de9ecef58e7f36d4a039",
  "after":"1bdadeedc52fcc6bbd09125786e09d056ab1543ff86013a21f76566edc13c126",
  "upstream_git_blob":"70508e648ca354a04a506ab9407639f45b7903e1",
  "edits":[
   [
    340,
    341,
    [
     "priv fn finish_one_cold_row<S: FieldSink>(\n",
     "    data: [u8], p: u64, fields: u64, line: u64, o: Options,\n",
     "    mut sink: S, unesc: Unescape, mut scratch: [u8], mut overflow: Vec<u8>,\n",
     ") -> Row fails { Error } {\n"
    ]
   ]
  ]
 },
 "mode.blood":{
  "before":"1d8308792bd745381f52e87c9cf79ca917fcbd89eaf1112694148fda31a19562",
  "after":"37c9c28a158c4ec453c9654cb14be1a99afeecb86869626013c4a633d0550ed4",
  "upstream_git_blob":"6cdc2605519cb35947c31497d3ae3b9cf81b2683",
  "edits":[
   [
    145,
    146,
    []
   ],
   [
    224,
    225,
    [
     "priv fn flush_buf<P: Pending, S: FieldSink>(\n",
     "    mut p: P, mut sink: S, data: [u8], o: Options,\n",
     "    unesc: Unescape, mut scratch: [u8], mut overflow: Vec<u8>,\n",
     ") {\n"
    ]
   ]
  ]
 },
 "package.blood":{
  "before":"9c00ba950e370a67c54778a5f411f8c1cc107ce1d358e62156cdbb5165f2dd0a",
  "after":"9c00ba950e370a67c54778a5f411f8c1cc107ce1d358e62156cdbb5165f2dd0a",
  "upstream_git_blob":"26e2e4d30444f771a9932bc870495b46a2be7fa8",
  "edits":[]
 },
 "simd.blood":{
  "before":"2120bc69df431cbadb52f80fecceaa74b6c38e75e4e07718fd6c222255e40a8c",
  "after":"68f63cd12bd6495c5e216f6d94e3d400be988fd5dee7e3078dbd8e7dfd446c92",
  "upstream_git_blob":"58b65377d19fd4f77d8b55829ea71873234e7d44",
  "edits":[
   [
    293,
    294,
    [
     "    mut scratch: [u8], mut overflow: Vec<u8>,\n"
    ]
   ],
   [
    339,
    340,
    [
     "    unesc: Unescape, mut pending: P, mut sink: S, mut scratch: [u8], mut overflow: Vec<u8>,\n"
    ]
   ]
  ]
 },
 "stream.blood":{
  "before":"43403b479ed649404221511f7dd9c88b0949260c2983d2acfea6956f81285180",
  "after":"21e3e28bc5312d95df0ef891f59ec9feb82fed5b1103b19b04b74c5bce84e62d",
  "upstream_git_blob":"d92cde9dfc6c048cab911fd7b5767172bf6d41c0",
  "edits":[
   [
    19,
    20,
    [
     "    priv buf: Vec<u8>\n"
    ]
   ],
   [
    42,
    43,
    [
     "        buf: Vec.with_capacity<u8>(cap),\n"
    ]
   ],
   [
    247,
    250,
    []
   ],
   [
    254,
    254,
    [
     "            if unesc is .Decode && !pending.all_plain && r.ubuf.scratch.len() < SCRATCH_INIT {\n",
     "                grow_scratch(mut r.ubuf.scratch, SCRATCH_INIT)\n",
     "            }\n"
    ]
   ],
   [
    382,
    385,
    []
   ],
   [
    406,
    406,
    [
     "            if unesc is .Decode && r.ubuf.scratch.len() < SCRATCH_INIT {\n",
     "                grow_scratch(mut r.ubuf.scratch, SCRATCH_INIT)\n",
     "            }\n"
    ]
   ]
  ]
 }
}''')
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def upgraded(before):
    need(set(before)==set(META),'Vendor source inventory differs')
    out={}
    for name,record in META.items():
        raw=before[name];need(sha(raw)==record['before'],'Unexpected baseline vendor bytes')
        lines=raw.decode('utf-8').splitlines(True);at=0;buf=[]
        for start,end,new_lines in record['edits']:
            need(type(start) is int and type(end) is int and at<=start<=end<=len(lines),'Invalid ordered delta')
            buf.extend(lines[at:start]);buf.extend(new_lines);at=end
        buf.extend(lines[at:]);data=''.join(buf).encode('utf-8')
        blob=hashlib.sha1(b'blob '+str(len(data)).encode()+bytes([0])+data).hexdigest()
        need(sha(data)==record['after'] and blob==record['upstream_git_blob'],'Computed bytes differ from official .28 source')
        out[name]=data
    return out
def apply_to_build_copy(project):
    root=Path(project).resolve(strict=True);d=root/'vendor/csv'
    need(d.resolve(strict=True)==d and not (root/'.git').exists(),'Private source tree expected')
    files={p.name:p for p in d.glob('*.blood')};need(all(p.is_file() and not p.is_symlink() and p.resolve()==p for p in files.values()),'Invalid vendor member')
    blobs=upgraded({n:f.read_bytes() for n,f in files.items()})
    for n,b in blobs.items():
        if b!=files[n].read_bytes():files[n].write_bytes(b)
    need(all(f.read_bytes()==blobs[n] for n,f in files.items()),'Vendor bytes changed during staging')
    return {'vendor/csv/'+n:b for n,b in blobs.items()}
