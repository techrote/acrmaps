from pathlib import Path
import struct,zlib,json,hashlib,math
D=Path(__file__).resolve().parent
R1=D.parent/"ACR0039-TempestSpires-20270101"
W,H=2048,1024
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
source=(R1/"sheet-tempest-spires-r01.json").read_bytes()
packed=(R1/"sheet-tempest-spires-r01.play").read_bytes()
assert blob(source)=="e9208df1a4a23d8580bf0dd6b1ff67fab07f4bac" and blob(packed)=="4a81377806137fc119b182b3866643c22b227ae7"
r=json.loads(source);original=zlib.decompress(packed)
assert len(original)==W*H*3 and sha(original)=="ac2e2dc57b6e56a82b4ff0b9aaa5a9ba858421b9442a28da2a22bfeb4b64422b"
assert sha((R1/"concept.png").read_bytes())=="10557045e09d90afda7517fe71876827642fc30ea53277a6abc00cbf6ff3613c"
raw=bytearray(original); wet=[]
def mat(x,y):return struct.unpack_from("<H",original,3*(y*W+x))[0]
# Three irregular overlapping rain beads, entirely inside the natural cleft mouth.
for y in range(704,722):
 for x in range(1532,1580):
  v=any(((x-cx)/rx)**2+((y-cy)/ry)**2<=1 for cx,cy,rx,ry in [(1541,711,9,4),(1555,714,12,6),(1569,709,7,4)])
  if not v:continue
  assert mat(x,y)==0,(x,y)
  struct.pack_into("<HB",raw,3*(y*W+x),3,0);wet.append([x,y])
assert len(wet)>200 and sum(a!=b for a,b in zip(raw,original))==len(wet)
# Matched fixture only: a thin irregular broken-crag band that closes the
# actual natural cleft across both walls, rather than a visible platform in R02.
sealed=bytearray(raw);plug=[]
for x in range(1498,1648):
 top=778+round(3*math.sin((x-1498)/22)+1.5*math.cos(x/11))
 for y in range(top,top+10):
  if mat(x,y)==0:
   struct.pack_into("<HB",sealed,3*(y*W+x),40,16);plug.append([x,y])
assert plug and all(760<q[1]<800 for q in plug)
r["id"]="sheet-tempest-spires-r02";r["title"]="Tempest Spires - Raincleft R02"
r["about"]="Unchanged rustleaf upland and twisted trunks: a finite rain bead falls inside the existing irregular natural cleft and gathers below, using actual native water. No synthetic structure, route, living behaviour or added machinery."
r["play"]={"bytes":len(raw),"sha256":sha(raw)}
(D/"sheet-tempest-spires-r02.json").write_bytes((json.dumps(r,separators=(",",":"))+"\n").encode())
(D/"sheet-tempest-spires-r02.play").write_bytes(zlib.compress(raw,9))
(D/"raincleft-coordinates.json").write_bytes((json.dumps(dict(material=3,stock=len(wet),water=wet,fixture_only_plug=plug,plug_material=40,plug_finish=16,negative_raw_sha256=sha(sealed),positive_raw_sha256=sha(raw),parent_raw_sha256=sha(original),zone=[1380,680,1700,900],receiver=[1490,810,1625,855],concept_sha256="10557045e09d90afda7517fe71876827642fc30ea53277a6abc00cbf6ff3613c",only_empty_play_cells_replaced=True,rear_planes_unchanged=True),separators=(",",":"))+"\n").encode())
print("water",len(wet),"plug fixture",len(plug),"source SHA",sha(raw),"fixture",sha(sealed))

