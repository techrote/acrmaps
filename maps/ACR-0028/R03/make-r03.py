"""R03: exact R02 parent. Recessed tension distribution assemblies; noncolliding layer geometry."""
import json,zlib,hashlib,struct,math,shutil
from pathlib import Path
D=Path(__file__).parent
W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
parent=D/'sheet-catenary-basilica-r02.json'
old=json.loads(parent.read_text(encoding='utf8'))
row=json.loads(parent.read_text(encoding='utf8'))
raw=(D/'sheet-catenary-basilica-r02.play').read_bytes()
assert sha(zlib.decompress(raw))==old['play']['sha256']=='03d804408e81b002bb2a5852abf786c0f4dfe6b362c6ec42a8d9877514d78109'
P=row['planes']
def f(m,n=0):return m+(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); SCORE=f(62,6); BRIGHT=f(62,7); WELD=f(62,45); COPPER=f(69,48); BRASS=f(119,42)
# Four inward-looking mechanical saddles on the twin central towers.
# Exact zones preserve existing actor paths, suspended slabs/ties, lamps, and lower bridge.
zones=[(640,210,761,301),(1285,219,1406,310),(640,376,761,467),(1285,391,1406,482)]
def r(x,y,w,h,m):
 assert 0<=x<x+w<=W and 0<=y<y+h<=H
 assert any(a<=x and b<=y and x+w<=c and y+h<=d for a,b,c,d in zones)
 P['scripted'].append([x,y,w,h,m])
def octagon(cx,cy,rx,ry,m):
 for yy in range(cy-ry,cy+ry):
  dx=rx-max(0,abs(yy-cy)-(ry//2))
  r(cx-dx,yy,2*dx,1,m)
for i,(x,y,xx,yy) in enumerate(zones):
 # The inward face of each saddle is toward the cable bay.
 flip=i%2
 def box(l,t,w,h,m):
  r(x+(121-l-w if flip else l),y+t,w,h,m)
 # chamfered armour flange, dark recess, high-light top edge and lower shadow
 for yy0 in range(5,86):
  margin=max(0,13-min(yy0-5,85-yy0))
  box(4+margin,yy0,113-2*margin,1,SOOT)
 box(10,18,102,51,DARK)
 box(15,14,86,3,BRIGHT)
 box(10,71,102,5,SCORE)
 box(7,78,107,3,SOOT)
 # wall attachment is inset into tower, converging gussets
 box(34,8,22,72,STEEL)
 box(37,10,3,68,SCORE)
 box(53,11,3,67,BRASS)
 for k in [12,72]:
  box(30,k,30,6,SCORE);box(32,k+1,25,2,BRIGHT)
  box(33,k+2,4,3,BRASS);box(53,k+2,4,3,BRASS)
 # Capstan in three-quarter side profile: dark back, stacked winding ribs,
 # bright end rim, dark end disc and brass bearing; not represented as a real winch.
 box(45,36,61,23,SOOT)
 box(42,39,64,17,STEEL)
 box(43,38,3,19,BRIGHT)
 for k in range(48,95,5):
  box(k,35,3,25,SCORE);box(k,36,1,20,BRIGHT)
  box(k+1,58,2,2,SOOT)
 cx=x+(101 if not flip else 20);cy=y+47
 octagon(cx,cy,13,18,BRASS)
 octagon(cx,cy,10,15,SOOT)
 octagon(cx,cy,7,11,STEEL)
 octagon(cx,cy,4,6,BRASS)
 r(cx-2,cy-2,4,4,DARK)
 # Rods and clamp jaws under the winch; interrupted structure for depth.
 box(55,64,56,3,COPPER);box(58,69,48,2,BRASS)
 for j in (61,79,99):
  box(j,64,4,7,SCORE);box(j,62,4,2,BRIGHT)
 box(13,25,18,6,SCORE);box(15,25,2,5,BRASS)
 box(13,55,18,6,SCORE);box(15,55,2,5,BRASS)
 # Warm metal highlights at top/bottom shoulders.
 box(22,17,8,3,BRASS);box(22,67,8,3,COPPER)
 # Thin recessed plate stack, overlaid shadows distinct from the central cable silhouette.
 for j in (19,26,86,93):
  box(j,80,4,3,SCORE)
# Independent raster check for native lower material byte, plus packed finishing.
def raster(rects):
 a=bytearray(W*H)
 for x,y,w,h,m in rects:
  v=bytes([int(m)&255])*w
  for k in range(y,y+h):a[k*W+x:k*W+x+w]=v
 return a
a=raster(old['planes']['scripted']);b=raster(P['scripted'])
hits=[0]*len(zones)
for idx,(k,l) in enumerate(zip(a,b)):
 if k==l:continue
 x,y=idx%W,idx//W
 z=[i for i,(u,v,w,h) in enumerate(zones) if u<=x<w and v<=y<h]
 assert len(z)==1
 hits[z[0]]+=1
assert min(hits)>3000
assert P['scripted'][:len(old['planes']['scripted'])]==old['planes']['scripted']
assert len(P['scripted'])<=32768
for k in old:
 if k not in ['planes']:assert old[k]==row[k]
for k in P:
 if k!='scripted':assert P[k]==old['planes'][k]
row.update(id='sheet-catenary-basilica-r03',title='Catenary Basilica - Tensionworks R03: Distribution Saddle Galleries',about='Four recessed cable tension distribution saddle assemblies on the two existing central towers, with chamfered dark housings, structural gussets, wound capstan cores, rim bearings and attached clamps inspired by the concept. All physical Play, lighting and other planes remain unchanged; assemblies are decorative rear architecture, not simulated winches.')
(D/'sheet-catenary-basilica-r03.json').write_text(json.dumps(row,separators=(',',':'))+'\n',encoding='utf8')
(D/'sheet-catenary-basilica-r03.play').write_bytes(raw)
report=dict(parent='5adb988551087543313a07734a102d1751bfffc1',raw_play_sha256=old['play']['sha256'],parent_compressed_sha256=sha(raw),candidate_compressed_sha256=sha(raw),zones=zones,material_id_changes=sum(hits),by_zone=hits,added_scripted_rectangles=len(P['scripted'])-len(old['planes']['scripted']),before_count=len(old['planes']['scripted']),after_count=len(P['scripted']),source_parent_sha256=sha(parent.read_bytes()),candidate_source_sha256=sha((D/'sheet-catenary-basilica-r03.json').read_bytes()),other_planes_equal=True,all_original_records_retained=True,concept_sha256='f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7')
(D/'receipt-static.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
print(json.dumps(report))

