from pathlib import Path
import json,zlib,hashlib,struct,math,random
D=Path(__file__).resolve().parent
R1=D.parent/"ACR0036-SableOrchard-20270101-1631"
W,H=2048,1024
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
source=(R1/"sheet-sable-orchard-r01.json").read_bytes()
assert blob(source)=="3ee1a652be1de1b07b3c8895c49a88663efc4d7e"
r=json.loads(source)
original=zlib.decompress((R1/"sheet-sable-orchard-r01.play").read_bytes())
assert len(original)==W*H*3 and sha(original)=="98951dbe9d8c4b9f4a783ddd4788ffdbd924f6e3acf9195a29648eaa3edb9138"
assert sha((R1/"concept.png").read_bytes())=="db56ae89280307de98d4b3353c6201ce92437efba020c5aadcf6901d35e972b1"
raw=bytearray(original);rng=random.Random(3602)
def mat(x,y):return struct.unpack_from("<H",original,3*(y*W+x))[0]
def surface(x):return next(y for y in range(H) if mat(x,y)!=0)
runs=[];points=[];zones=[]
for x in (531,1037,1509):
 floor=min(surface(q) for q in range(x-30,x+31))
 cy=floor-59
 pts=set()
 # Three tiny asymmetrical drifting loose husk clusters, scattered rather than a rectilinear slot.
 for i in range(70):
  dx=rng.randrange(-23,24);dy=rng.randrange(-13,14)
  if (dx/24)**2+(dy/14)**2<1 and rng.random()<0.84:
   pts.add((x+dx,cy+dy))
 assert len(pts)>=32
 for u,v in sorted(pts,key=lambda p:(p[1],p[0])):
  off=3*(v*W+u);assert raw[off:off+3]==b'\0\0\0'
  struct.pack_into("<HB",raw,off,14,0)
  runs.append([u,v,1,1,14]);points.append([u,v])
 zones.append(dict(center=x,floor_reference=floor,initial_bounds=[min(q[0] for q in pts),min(q[1] for q in pts),max(q[0] for q in pts),max(q[1] for q in pts)],count=len(pts),bounds=[x-75,cy-24,x+76,min(H,floor+50)]))
assert sum(a!=b for a,b in zip(raw,original))==len(points)
r["id"]="sheet-sable-orchard-r02";r["title"]="The Sable Orchard - Drifting Pod Husk R02"
r["about"]="Same independently authored organic grove and unchanged solid floor. Three localized drifts of actual native loose Dust (art interpretation: dry pod-husk litter) fall into existing uneven ground. Rear seedforms remain decorative and static. No biological growth model, literal sand, platforms, people or route requirement."
r["play"]={"bytes":len(raw),"sha256":sha(raw)}
(D/"sheet-sable-orchard-r02.play").write_bytes(zlib.compress(raw,9))
(D/"sheet-sable-orchard-r02.json").write_bytes((json.dumps(r,separators=(",",":"))+"\n").encode())
(D/"husk-coordinates.json").write_bytes((json.dumps(dict(material=14,interpretation="loose decorative husk litter, native Dust",count=len(points),points=points,negative_rectangles=runs,zones=zones,parent_recipe_blob=blob(source),parent_play_sha256=sha(original),new_play_sha256=sha(raw),concept_sha256="db56ae89280307de98d4b3353c6201ce92437efba020c5aadcf6901d35e972b1",rear_planes_unchanged=True,only_empty_play_cells_replaced=True),indent=2)+"\n").encode())
print(len(points),zones,sha(raw))


