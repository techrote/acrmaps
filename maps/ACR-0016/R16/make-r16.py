from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent;W,H=1536,768
P=D.parent/'R15'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes(1)+b).hexdigest()
j=(P/'sheet-siltcrown-r15.json').read_bytes();c=(P/'sheet-siltcrown-r15.play').read_bytes()
assert blob(j)=='a460180fe5cdca0e83937d7bb55f1e03dcc544d9' and blob(c)=='0130de4854388bf60c038cad313fa0a856bead6f'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
zones=[(92,34,98,57),(242,34,98,57)]
for x,y,w,h in zones:assert all(raw[3*(yy*W+xx):3*(yy*W+xx)+3]==bytes(3) for yy in range(y,y+h) for xx in range(x,x+w))
def box(x,y,w,h,m,f=0):
 assert any(a<=x and b<=y and x+w<=a+cw and y+h<=b+ch for a,b,cw,ch in zones)
 v=bytes((m&255,m>>8,f))
 for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=v*w
for x,_,_,_ in zones:
 def q(xx,y,w,h,m,f=0):box(x+xx,y,w,h,m,f)
 q(0,34,98,4,58,2);q(0,38,4,53,58,2);q(94,38,4,53,58,2);q(4,87,90,4,58,2)
 # header: brine falls through a finite metering bar, splitting among living filter stems in a shallow settling receiver.
 q(4,58,90,4,76);q(10,44,78,14,24)
 # visible support feet; allow liquid to contact all filter branches
 for xx in range(10,89,12):
  q(xx,84,5,3,38)
  q(xx+2,75,1,9,221)
  q(xx+1,78,3,1,221)
 # side observation window framing only as physical non-reactive casings
 q(4,66,3,3,58,2);q(91,66,3,3,58,2)
changed=0
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  assert raw[i:i+3]==bytes(3);x=i//3%W;y=i//3//W
  assert any(a<=x<a+w and b<=y<b+h for a,b,w,h in zones);changed+=1
assert all(d[k]==old[k] for k in ['actors','route','lights','lighting','looks','extent','rides','planes'])
d.update(id='sheet-siltcrown-r16',title='Silt Crown - Roof Desalting Cassettes R16',about=d['about']+' R16: roof inspection cassettes contain finite native Brine above identical Desalt Reed beds. Remove only the left metering bar (x96..185, y58..61); leave the right twin sealed. The living filter bed converts brine delivered through the opened bar to Water. No real-world process claim.')
d['play']={'bytes':len(p),'sha256':sha(p)}
(D/'sheet-siltcrown-r16.play').write_bytes(zlib.compress(p,9));(D/'sheet-siltcrown-r16.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
(D/'receipt-static.json').write_text(json.dumps({'parent_recipe_git_blob':blob(j),'parent_play_git_blob':blob(c),'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(p),'zones':zones,'changed_play_cells':changed,'prior_nonempty_play_preserved':True,'all_rear_arrays_preserved':True,'native_qualified':False},indent=2)+'\n')
print('candidate',sha(p),changed)
