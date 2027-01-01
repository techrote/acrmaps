"""Hush Vault R09 — finite game-material casting wells. Exact R08 is immutable."""
import hashlib,json,zlib,struct,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent
P=Path(sys.argv[1]) if len(sys.argv)>1 else R.parent/'R08'
W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r08.json').read_bytes()
c=(P/'sheet-hush-vault-r08.play').read_bytes()
assert git(j)=='ee328457fe60a926b075c3a945211ec298f52233'
assert git(c)=='afbd662cbfe7831b82df52b59afd5551f62330f7'
d=json.loads(j); old=json.loads(j); raw=zlib.decompress(c); p=bytearray(raw)
assert sha(raw)==d['play']['sha256']=='07b0c44d5e6c55ec331eb4f7240d6a1a2cfb528b8dc5c8e8eb0c5e5e81b9146f'
A=(1610,160,1930,295)
assert all(raw[(yy*W+A[0])*3:(yy*W+A[2])*3]==bytes((A[2]-A[0])*3) for yy in range(A[1],A[3]))
def rect(layer,x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3] and w>0 and h>0,(layer,x,y,w,h)
 if layer=='play':
  b=struct.pack('<HB',m,f)*w
  for yy in range(y,y+h):
   i=(yy*W+x)*3;assert p[i:i+len(b)]==bytes(len(b));p[i:i+len(b)]=b
 else:d['planes'][layer].append([x,y,w,h,m|(f<<16)])
# Clip visual-only layers in precisely the two occupied well recesses; service aisles preserved.
def remove_rect(rows,zone):
 x0,y0,x1,y1=zone; out=[]
 for x,y,w,h,m in rows:
  a,b=max(x,x0),max(y,y0);c,e=min(x+w,x1),min(y+h,y1)
  if a>=c or b>=e:out.append([x,y,w,h,m]);continue
  for l,t,rr,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)]:
   if l<rr and t<bb:out.append([l,t,rr-l,bb-t,m])
 return out
zones=[(1622,164,1748,290),(1782,164,1908,290)]
for layer in ('background','scripted','effects'):
 for z in zones:d['planes'][layer]=remove_rect(d['planes'][layer],z)
for x0,_,_,_ in zones:
 def b(layer,x,y,w,h,m,f=0):rect(layer,x+x0,y,w,h,m,f)
 # continuous enclosure; ordinary wall, not an emulated structural or chemistry claim.
 for x in (8,114):b('play',x,174,4,105,1)
 b('play',12,174,102,4,1)
 b('play',12,275,102,4,1)
 # finite stock, side-pocket top ledges are metering geometry rather than flat floor.
 b('play',26,181,74,18,30)
 b('play',12,202,102,4,76)
 # first short shelf leaves a long right-hand fall; second offset shelf and quiet catch.
 b('play',12,223,38,4,1)
 b('play',73,239,41,4,1)
 # Real lower basin stock remains unconnected to neighboring room.
 # Rear metal vessel, copper intake collar, gauge bars, stepped supports.
 b('background',3,168,120,121,58,1)
 b('background',12,178,102,97,40,17)
 b('background',12,251,102,24,72,35)
 b('scripted',3,168,120,4,62,7)
 b('scripted',3,285,120,4,62,6)
 for xx in (3,120):b('scripted',xx,172,3,113,69,48)
 for yy in (183,198,215,235,255,272):
  b('scripted',4,yy,3,2,119,42);b('scripted',119,yy,3,2,119,42)
 b('scripted',16,169,22,3,119,42);b('scripted',88,169,22,3,119,42)
 b('scripted',16,280,29,3,62,7);b('scripted',80,280,29,3,62,7)
 b('scripted',13,228,35,2,69,48);b('scripted',75,244,37,2,69,48)
# Connecting visual conduit along upper rear, not a physical claim.
rect('background',1613,161,306,3,69,48)
for x in (1640,1730,1800,1890):rect('scripted',x,161,5,3,119,42)
assert all(d[k]==old[k] for k in ('structures','actors','lights','route','rides'))
diff=collections.Counter()
for yy in range(H):
 for xx in range(W):
  i=(yy*W+xx)*3
  if p[i:i+3]!=raw[i:i+3]:
   assert A[0]<=xx<A[2] and A[1]<=yy<A[3] and raw[i:i+3]==bytes(3)
   diff[struct.unpack_from('<H',p,i)[0]]+=1
digest=sha(p)
d.update(id='sheet-hush-vault-r09',title='Hush Vault - Casting Damper Wells R09',about=d['about']+' R09 upper east twin casting wells: remove only the left metering plate (x1634..1735, y202..205) to deliver finite native Cement stock through an offset chute into the lower casting catch. Sealed twin retains stock upstream. A fictional game-material curing demonstration; not industrial engineering.',play={'bytes':len(p),'sha256':digest})
(R/'sheet-hush-vault-r09.play').write_bytes(zlib.compress(p,9))
(R/'sheet-hush-vault-r09.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode('utf-8'))
r=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,source_plane_exact=True,changed_play_cells=sum(diff.values()),material_counts=dict(diff),zone=list(A),visual_clip_zones=zones,structures_actors_lights_routes_rides_identical=True,stock_initial_each=74*18,gates=[[1634,202,102,4],[1794,202,102,4]],native_qualified=False)
(R/'receipt-static.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print(json.dumps(r))

