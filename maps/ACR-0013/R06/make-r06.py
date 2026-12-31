"""Hush Vault R06: paired fluid damper reclamation windows in an untouched annex."""
import hashlib,json,zlib,struct,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent/'R05'
W,H=2048,1024; sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r05.json').read_bytes();c=(P/'sheet-hush-vault-r05.play').read_bytes()
assert git(j)=='63e5ff892d5f5ff7acf364661d83eb93f42a17a0' and git(c)=='5a1dc8e7b94d97610310e1f9f7d088c95205a81e'
d=json.loads(j);raw=zlib.decompress(c);M=bytearray(raw);assert sha(raw)==d['play']['sha256']=='2fe84c9d3a43d5a5568baf26bf8244a15a60a39bccff79f87bade4b5c0d0ebcc'
A=(246,330,628,456)
assert all(M[(yy*W+A[0])*3:(yy*W+A[2])*3]==bytes((A[2]-A[0])*3) for yy in range(A[1],A[3]))
def v(m,f):return m|(f<<16)
WALL=1; WATER=3; BRINE=24; SLUDGE=32; GATE=76; STEEL=62; DARK=v(40,17); SOOT=v(58,1); BRIGHT=v(62,7); BRASS=v(119,42); COPPER=v(69,48); JADE=v(72,35); AMBER=v(231,25)
def rect(layer,x,y,w,h,m):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3] and w>0 and h>0,(x,y,w,h)
 if layer=='play':
  cell=struct.pack('<HB',m&65535,(m>>16)&255);line=cell*w
  for yy in range(y,y+h):
   off=(yy*W+x)*3;assert M[off:off+len(line)]==bytes(len(line));M[off:off+len(line)]=line
 else:d['planes'][layer].append([x,y,w,h,m])
def clip(row):
 x,y,w,h,m=row;a,b=max(x,A[0]),max(y,A[1]);c,e=min(x+w,A[2]),min(y+h,A[3])
 if a>=c or b>=e:return [row]
 return [[l,t,rr-l,bb-t,m] for l,t,rr,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)] if l<rr and t<bb]
for k,rows in d['planes'].items():d['planes'][k]=[piece for old in rows for piece in clip(old)]
rect('background',246,330,382,126,DARK)
for x,m in [(280,WATER),(470,BRINE)]:
 # two entirely independent game-material pulse chambers. No virtual scripts or joins.
 rect('play',x,340,5,100,WALL);rect('play',x+104,340,5,100,WALL)
 rect('play',x+5,340,99,5,WALL);rect('play',x+5,435,99,5,WALL)
 rect('play',x+5,346,99,12,m)
 rect('play',x+5,364,99,4,GATE)
 rect('play',x+5,426,99,9,SLUDGE)
 # frame and low inspection gallery, actual fluid chambers never obscured
 rect('background',x-10,334,129,114,SOOT)
 rect('scripted',x-10,334,129,3,BRIGHT);rect('scripted',x-10,445,129,3,BRASS)
 rect('scripted',x-10,337,3,108,BRASS);rect('scripted',x+116,337,3,108,BRASS)
 for yy in [350,370,391,412,433]:
  rect('scripted',x-7,yy,5,3,BRIGHT);rect('scripted',x+109,yy,6,3,BRIGHT)
 rect('background',x+7,374,95,47,DARK)
 for xx in range(x+11,x+102,13):rect('background',xx,376,2,43,JADE)
 rect('scripted',x+3,333,103,2,COPPER)
# Asymmetric braced maintenance gap / bypass remains physically empty.
for xx,yy,ww,hh in [(250,338,17,102),(400,338,18,43),(425,380,32,55),(589,339,30,102)]:
 rect('background',xx,yy,ww,hh,SOOT);rect('scripted',xx,yy,ww,3,BRASS)
 for i in range(yy+8,yy+hh-2,10):rect('scripted',xx+2,i,ww-4,2,BRIGHT)
rect('background',401,388,24,3,COPPER)
rect('scripted',430,389,23,13,JADE);rect('scripted',430,412,23,4,AMBER)
for xx in range(249,625,18):rect('scripted',xx,449,2,5,BRASS)
rect('scripted',249,448,376,2,BRASS)
old=json.loads(j);assert d['structures']==old['structures'] and d['actors']==old['actors'] and d['lights']==old['lights']
diff=collections.Counter()
for yy in range(H):
 for xx in range(W):
  i=(yy*W+xx)*3
  if raw[i:i+3]!=M[i:i+3]:
   assert A[0]<=xx<A[2] and A[1]<=yy<A[3] and raw[i:i+3]==b'\0\0\0'
   diff[struct.unpack_from('<H',M,i)[0]]+=1
out=bytes(M);digest=sha(out)
d.update(id='sheet-hush-vault-r06',title='Hush Vault - Twin Fluid Dampers R06',about='Two isolated native game-material reservoirs. Remove metering rows in the turquoise inspection gallery x285..383 and x475..573 at y364..367. Fresh Water meets ToxicSludge; separate Brine chamber is a matched control. All earlier R05 mechanisms retained.',play={'bytes':len(out),'sha256':digest})
(R/'sheet-hush-vault-r06.play').write_bytes(zlib.compress(out,9));(R/'sheet-hush-vault-r06.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
q=dict(format='source-static-only',native_qualified=False,parent_json_git=git(j),parent_play_git=git(c),parent_raw=sha(raw),candidate_raw=digest,changed_play_cells=sum(diff.values()),by_material=dict(diff),annex_half_open=list(A),outside_region_byte_identical=True,structures_actors_lights_identical=True,gates=[[285,364,99,4],[475,364,99,4]],liquid_initial_each=1188,sludge_initial_each=891)
(R/'receipt-static.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf-8');print(json.dumps(q))
