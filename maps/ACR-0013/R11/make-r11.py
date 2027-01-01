"""Hush Vault R11: native vapor witness, exact R10 immutable."""
from pathlib import Path
import sys, json, zlib, hashlib, struct, collections
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r10.json').read_bytes(); c=(P/'sheet-hush-vault-r10.play').read_bytes()
assert git(j)=='09fd81554eff850cce50cd871ad759b7af6aea35' and git(c)=='e0c09d2c02cd3f72ac6349f6a43dc41deda03ec3'
old=json.loads(j); d=json.loads(j); raw=zlib.decompress(c); p=bytearray(raw)
assert sha(raw)==old['play']['sha256']
A=(1210,500,1900,603)
assert all(raw[(y*W+A[0])*3:(y*W+A[2])*3]==bytes((A[2]-A[0])*3) for y in range(A[1],A[3]))
def rect(layer,x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
 if layer=='play':
  b=struct.pack('<HB',m,f)*w
  for yy in range(y,y+h):
   i=(yy*W+x)*3
   assert p[i:i+len(b)]==bytes(len(b))
   p[i:i+len(b)]=b
 else:d['planes'][layer].append([x,y,w,h,m|(f<<16)])
def clip(rows,zone):
 x0,y0,x1,y1=zone;out=[]
 for x,y,w,h,m in rows:
  a,b=max(x,x0),max(y,y0);c,e=min(x+w,x1),min(y+h,y1)
  if a>=c or b>=e:out.append([x,y,w,h,m]);continue
  for l,t,r,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)]:
   if l<r and t<bb:out.append([l,t,r-l,bb-t,m])
 return out
X=[1280,1640]
for x in X:
 z=(x-12,504,x+168,599)
 for layer in ('background','scripted','effects'):d['planes'][layer]=clip(d['planes'][layer],z)
 def b(layer,xx,y,w,h,m,f=0):rect(layer,x+xx,y,w,h,m,f)
 # real sealed chamber, vapor stock below removable native plate, upper reactive witness.
 for xx in (0,152):b('play',xx,510,4,83,1)
 b('play',4,510,148,4,1); b('play',4,589,148,4,1)
 b('play',4,551,148,4,76)
 # Scale strips are never in direct contact with lower vapor at t0.
 b('play',20,516,116,3,256)
 b('play',6,524,3,20,256); b('play',147,524,3,20,256)
 b('play',16,570,124,14,22)
 # Rear vessel casing and inset shadow/calibrated trim; not a pressure structure claim.
 b('background',-8,505,172,94,58,1)
 b('background',4,514,148,75,40,17)
 b('background',10,520,136,28,72,35)
 b('background',10,556,136,31,40,17)
 for yy in (505,595):b('scripted',-8,yy,172,3,62,7)
 for xx in (-8,160):
  b('scripted',xx,508,4,87,69,48)
 for xx in (14,140):
  b('scripted',xx,559,2,27,69,48)
 for xx in (40,79,118):
  b('scripted',xx-9,505,18,3,119,42)
 for yy in (517,535,550,566,585):
  for xx in (-7,161):b('scripted',xx,yy,3,2,119,42)
 b('scripted',12,548,132,2,62,7)
 b('scripted',12,586,132,2,69,48)
# rear pipe spanning the spacious service walk (no collision).
rect('background',1246,501,568,2,69,48)
for x in (1260,1500,1610,1800):
 rect('scripted',x,501,5,2,119,42)
assert all(d[k]==old[k] for k in ('structures','actors','lights','route','rides'))
diff=collections.Counter()
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert A[0]<=x<A[2] and A[1]<=y<A[3] and raw[i:i+3]==bytes(3)
  diff[struct.unpack_from('<H',p,i)[0]]+=1
digest=sha(p)
d.update(id='sheet-hush-vault-r11',title='Hush Vault - Vapour Witness Chambers R11',about=d['about']+' R11 adds paired sealed native Steam witness chambers in the formerly empty east midlevel. Remove only the left separating plate x1284..1431 y551..554; watch Steam rise into the upper Boiler Scale witness surface. The right chamber is the untouched control. Fictional game rules, not industrial equipment.',play={'bytes':len(p),'sha256':digest})
(R/'sheet-hush-vault-r11.play').write_bytes(zlib.compress(p,9))
(R/'sheet-hush-vault-r11.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
r=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,changed_play_cells=sum(diff.values()),material_counts=dict(diff),zone=list(A),structures_actors_lights_routes_rides_identical=True,steam_stock_each=1736,scale_cells_each=468,gates=[[1284,551,148,4],[1644,551,148,4]])
(R/'receipt-static.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

