"""Hush Vault R07: two finite fictional oil-sorbent damper wells."""
import hashlib,json,zlib,struct,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent/'R06'
W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r06.json').read_bytes(); c=(P/'sheet-hush-vault-r06.play').read_bytes()
assert git(j)=='4d693e578bcaf9b99ae051c3663e84456e105c69' and git(c)=='ab36faa9340e99a61597704d438e71c7573860ec'
d=json.loads(j); raw=zlib.decompress(c); M=bytearray(raw)
assert sha(raw)==d['play']['sha256']=='fd0f88ba61929e1cd4da6b396631d82892519417f1accae04380b48a002716be'
A=(250,490,650,612)
assert all(M[(yy*W+A[0])*3:(yy*W+A[2])*3]==bytes((A[2]-A[0])*3) for yy in range(A[1],A[3]))
def v(m,f):return m|(f<<16)
WALL=1; OIL=16; AEROGEL=137; GATE=76; DARK=v(40,17); SOOT=v(58,1); BRIGHT=v(62,7); BRASS=v(119,42); COPPER=v(69,48); JADE=v(72,35); AMBER=v(231,25)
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
rect('background',250,490,400,122,DARK)
# Staggered dark machinery ribs, no physical foreground obstruction.
for x,y,w,h in [(253,493,18,116),(390,497,19,76),(420,552,26,54),(625,493,21,116)]:
 rect('background',x,y,w,h,SOOT);rect('scripted',x,y,w,3,BRASS)
 for yy in range(y+9,y+h-3,11):rect('scripted',x+2,yy,w-4,2,BRIGHT)
for x in (280,470):
 rect('play',x,500,4,101,WALL);rect('play',x+106,500,4,101,WALL)
 rect('play',x+4,500,102,4,WALL);rect('play',x+4,597,102,4,WALL)
 rect('play',x+4,508,102,10,OIL)
 rect('play',x+4,526,102,3,GATE)
 # Material island is off the floor with an unimpeded side bypass.
 rect('play',x+35,550,40,4,AEROGEL)
 rect('play',x+35,554,40,3,WALL)
 rect('background',x-4,496,118,108,SOOT)
 rect('background',x+5,530,100,66,DARK)
 rect('background',x+5,562,100,34,JADE)
 for yy in [567,580,593]:rect('scripted',x+7,yy,96,1,BRIGHT)
 rect('scripted',x-4,496,118,3,BRASS);rect('scripted',x-4,603,118,3,BRASS)
 for xx in (x-4,x+111):rect('scripted',xx,499,3,104,COPPER)
 rect('scripted',x+30,559,50,2,BRIGHT)
 # narrow shuttered inspection trim around the physical sorbent, not drawn on Play
 for xx in (x+28,x+77):rect('scripted',xx,545,3,14,BRASS)
for xx in range(252,646,18):rect('scripted',xx,607,2,4,BRASS)
rect('scripted',252,606,396,1,BRASS)
old=json.loads(j);assert all(d[k]==old[k] for k in ('structures','actors','lights'))
diff=collections.Counter()
for yy in range(H):
 for xx in range(W):
  i=(yy*W+xx)*3
  if raw[i:i+3]!=M[i:i+3]:
   assert A[0]<=xx<A[2] and A[1]<=yy<A[3] and raw[i:i+3]==bytes(3)
   diff[struct.unpack_from('<H',M,i)[0]]+=1
out=bytes(M);digest=sha(out)
d.update(id='sheet-hush-vault-r07',title='Hush Vault - Sorption Wells R07',about=d['about']+' Lower west sorption wells: remove the left metering plate (x284..385, y526..528). Oil contacts a finite Aerogel island and drains around its shoulders; sealed right well is the matched negative. All prior revisions retained.',play={'bytes':len(out),'sha256':digest})
(R/'sheet-hush-vault-r07.play').write_bytes(zlib.compress(out,9));(R/'sheet-hush-vault-r07.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
q=dict(format='source-static-only',native_qualified=False,parent_json_git=git(j),parent_play_git=git(c),parent_raw=sha(raw),candidate_raw=digest,changed_play_cells=sum(diff.values()),by_material=dict(diff),annex_half_open=list(A),outside_region_byte_identical=True,structures_actors_lights_identical=True,gates=[[284,526,102,3],[474,526,102,3]],oil_initial_each=1020,aerogel_initial_each=160)
(R/'receipt-static.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf-8');print(json.dumps(q))
