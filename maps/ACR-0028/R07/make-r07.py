from pathlib import Path
import json,zlib,hashlib,struct,sys,collections
R=Path(__file__).resolve().parent;P=Path(sys.argv[1]);W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-catenary-basilica-r06.json').read_bytes();c=(P/'sheet-catenary-basilica-r06.play').read_bytes()
assert blob(j)=='7f117ddb013675fa222800004df292252568efd4' and blob(c)=='b51cbe4e3bf1aa40828230c079094cca6e8fba33'
old=json.loads(j);d=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
assert len(raw)==6291456 and sha(raw)==old['play']['sha256']=='1c3a182414b3730eba13a0341048614c96c597381af9e96fae0db30a4feb7e88'
A=(70,700,320,766)
assert all(raw[(y*W+A[0])*3:(y*W+A[2])*3]==bytes((A[2]-A[0])*3) for y in range(A[1],A[3]))
def rect(x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3]
 b=struct.pack('<HB',m,f)*w
 for yy in range(y,y+h):
  i=(yy*W+x)*3
  # Exact local native cell authoring; ceramic slot holes replace stock only.
  p[i:i+len(b)]=b
teeth=[]
for x in [82,206]:
 # Service-scale open bench, physical walls and isolated lower catch.
 rect(x,705,4,53,1);rect(x+92,705,4,53,1);rect(x+4,754,88,4,1)
 rect(x+4,732,88,6,31)
 target=[]
 for xx in range(x+8,x+90,4):
  rect(xx,732,1,1,0);rect(xx,731,1,1,307);target.append([xx,732])
 teeth.append(target)
assert all(d[k]==old[k] for k in old if k not in {'id','title','about','play'})
diff=collections.Counter()
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert A[0]<=x<A[2] and A[1]<=y<A[3] and raw[i:i+3]==bytes(3)
  diff[struct.unpack_from('<H',p,i)[0]]+=1
digest=sha(p)
d.update(id='sheet-catenary-basilica-r07',title='Catenary Basilica - Self-Seating Shim Benches R07',about=d['about']+' R07 adds two local fictional ceramic shim benches. Paint water only into left bench x86..173 y724..728; existing game SlipGrout teeth seat into preformed slots. Right dry reference remains untouched. No gate or decorative rear pass.',play={'bytes':len(p),'sha256':digest})
(R/'sheet-catenary-basilica-r07.play').write_bytes(zlib.compress(p,9))
(R/'sheet-catenary-basilica-r07.json').write_bytes((json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode())
s=dict(parent_archive='4eed5b32e91088ba0d84f256767bd95cae7afa66',parent_recipe_blob=blob(j),parent_play_blob=blob(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,changed_play_cells=sum(diff.values()),material_counts=dict(diff),zone=list(A),teeth=teeth,water_intervention=[86,724,88,5],all_other_nonvisual_and_rear_equal=True,concept_sha256='f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7')
(R/'receipt-static.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s))
