from pathlib import Path
import json,zlib,hashlib,struct,math,sys,collections
R=Path(__file__).resolve().parent;P=Path(sys.argv[1]);W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-thalassic-crown-r01.json').read_bytes();c=(P/'sheet-thalassic-crown-r01.play').read_bytes()
assert blob(j)=='a04976245effa8cea2723adae8736aa85e409263' and blob(c)=='e37decd43147a501eec3a2c92bf9ec3bb0d7ed23'
old=json.loads(j);d=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
assert len(raw)==6291456 and sha(raw)==old['play']['sha256']=='d3dc52b4e7eba23a7cd98a23f4b7341e07ddd88d6dd8e458787410ec929941c2'
def m(x,y):return struct.unpack_from('<H',raw,3*(y*W+x))[0]
def carve(x,y):
 assert 900<=y<=1011 and 670<=x<=770 or 970<=y<=1011 and 1630<=x<=1730
 assert m(x,y) in [3,40,100],(x,y,m(x,y))
 if m(x,y)!=3:p[3*(y*W+x):3*(y*W+x)+3]=bytes(3)
# Matched scalloped natural cavities entirely within previously solid basalt.
shape=[]
for v in range(-21,22):
 for u in range(-36,37):
  a=math.atan2(v/21,u/36)
  if math.hypot(u/36,v/21)<.94+.043*math.sin(5*a)+.018*math.sin(9*a):
   shape.append((u,v))
for x in (720,1680):
 for u,v in shape:
  assert m(x+u,990+v) in [40,100]
  carve(x+u,990+v)
# One narrow natural fault connects only the west hollow to the old ocean;
# the east cavity remains sealed and physically separate. No scripted release.
for y in range(900,984):
 cx=720+round(7*math.sin((y-900)/84*math.pi*1.6))
 w=5+int(2*(1+math.sin((y-900)*.17)))
 for x in range(cx-w,cx+w+1):carve(x,y)
# Confirm the sealed control has no source path and no existing Water modified.
changed=[]
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert m(x,y) in [40,100] and p[i:i+3]==bytes(3)
  assert (670<=x<=770 or 1630<=x<=1730) and 900<=y<=1011
  changed.append((x,y))
assert sum(struct.unpack_from('<H',raw,i)[0]==3 for i in range(0,len(raw),3))==sum(struct.unpack_from('<H',p,i)[0]==3 for i in range(0,len(p),3))==210304
digest=sha(p)
d.update(id='sheet-thalassic-crown-r02',title='The Thalassic Crown R02 - Basalt Tide Hollows',about=d['about']+' Two scalloped basalt hollows below the original continuous pool: one natural fault open to native Water, the other physically enclosed. Play to investigate wet and sealed cave contrast. No built platforms, actors or new decoration.',play={'bytes':len(p),'sha256':digest})
assert all(old[k]==d[k] for k in old if k not in {'id','title','about','play'})
(R/'sheet-thalassic-crown-r02.play').write_bytes(zlib.compress(p,9));(R/'sheet-thalassic-crown-r02.json').write_bytes((json.dumps(d,separators=(',',':'))+'\n').encode())
s=dict(parent_archive='2d2734bc4f9658f2ec339cd2af833f37f74a44f8',parent_recipe_blob=blob(j),parent_play_blob=blob(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,changed_play_cells=len(changed),wet_zone=[670,900,771,1012],sealed_zone=[1630,970,1731,1012],cavity_shape_points=shape,cavity_cells_each=len(shape),original_water_cells=210304,original_water_cells_exact=True,all_other_nonvisual_and_rear_equal=True,concept_sha256='cbfd1e8c747f3934df8370c5be683f6219b71ba4f5261f3f1ac8485a9daf0e02')
(R/'receipt-static.json').write_text(json.dumps(s,indent=2)+'\n');print(digest,len(changed),len(shape))
