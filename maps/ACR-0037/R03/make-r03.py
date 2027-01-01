from pathlib import Path
import json,zlib,hashlib,struct,math,sys,collections
R=Path(__file__).parent;P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-thalassic-crown-r02.json').read_bytes();c=(P/'sheet-thalassic-crown-r02.play').read_bytes()
assert blob(j)=='a737d17f1275fc474fa5105e056bc188ef97ff33' and blob(c)=='3435c220647f12d3c0a8550395798ce736628e4e'
old=json.loads(j);d=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
assert len(raw)==6291456 and sha(raw)==old['play']['sha256']=='6dc03a15db607ace7f803d204d452ed46f35376aec1aec4c54d9e98fe74615d7'
host=set()
# A slender curving living root: asymmetric scalloped segments, no straight
# traversable deck. Same local shape used at each of two different positions.
for u in range(-66,67):
 y=round(516+25*math.cos(u/67*math.pi/2))
 radius=3+int(2*math.cos(u/67*math.pi/2))
 for x in range(u-radius,u+radius+1):
  for yy in range(y-radius,y+radius+1):
   if (x-u)**2+(yy-y)**2<=radius**2:host.add((x,yy))
# Roots split into narrow upward tendrils rather than a horizontal shelf.
for sign in [-1,1]:
 for i in range(55):
  x=sign*round(58+26*math.sin(i/54*1.15));y=525-i
  for u in range(x-2,x+3):
   for v in range(y-2,y+3):
    if (u-x)**2+(v-y)**2<=4:host.add((u,v))
host=sorted(host,key=lambda q:(q[1],q[0]))
seed_y=max(y for x,y in host if x==0)+1
centers=[550,1450]
for center in centers:
 for u,y in host:
  i=(y*W+center+u)*3;assert p[i:i+3]==bytes(3);p[i:i+3]=struct.pack('<HB',7,0)
 for du,m in [(0,193),(-1,139),(1,139)]:
  i=(seed_y*W+center+du)*3;assert p[i:i+3]==bytes(3);p[i:i+3]=struct.pack('<HB',m,0)
changed=collections.Counter()
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert raw[i:i+3]==bytes(3) and 465<=y<=seed_y and any(abs(x-c)<=90 for c in centers);changed[struct.unpack_from('<H',p,i)[0]]+=1
assert changed=={7:2*len(host),193:2,139:4}
d.update(id='sheet-thalassic-crown-r03',title='The Thalassic Crown R03 - Rooted Tide Fronds',about=d['about']+' R03 adds two narrow naturally curving living root hosts, each bearing a hanging epiphyte seed and tiny fictional feed. Allow growth, then remove only one host root using ordinary edit; observe native attachment-dependent retirement while its twin remains. No built platform or people.',play={'bytes':len(p),'sha256':sha(p)})
assert all(old[k]==d[k] for k in old if k not in ['id','title','about','play'])
(R/'sheet-thalassic-crown-r03.json').write_bytes((json.dumps(d,separators=(',',':'))+'\n').encode())
(R/'sheet-thalassic-crown-r03.play').write_bytes(zlib.compress(p,9))
s=dict(parent_archive='626acce32933151112f2586b6df5b68b8df0100e',parent_recipe_blob=blob(j),parent_play_blob=blob(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(p),changed_play_cells=sum(changed.values()),material_counts=dict(changed),root_points=host,root_cells_each=len(host),seed_y=seed_y,centers=centers,all_other_nonvisual_and_rear_equal=True,concept_sha256='cbfd1e8c747f3934df8370c5be683f6219b71ba4f5261f3f1ac8485a9daf0e02')
(R/'receipt-static.json').write_text(json.dumps(s,indent=2)+'\n');print(sha(p),len(host),seed_y)

