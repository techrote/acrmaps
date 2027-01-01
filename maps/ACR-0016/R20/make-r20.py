from pathlib import Path
import json,zlib,hashlib,struct,collections
D=Path(__file__).parent; P=D.parent/'R19'; W,H=1536,768
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
oldbytes=(P/'sheet-siltcrown-r19.json').read_bytes()
assert blob(oldbytes)=='8c498cc621b0db5c7a97bec72fd17527f33e2e55'
comp=(P/'sheet-siltcrown-r19.play').read_bytes()
assert blob(comp)=='307e201663796949fa608426b599c80b5f9ec45e'
old=json.loads(oldbytes); raw=zlib.decompress(comp); assert sha(raw)==old['play']['sha256']
row=json.loads(oldbytes); a=bytearray(raw); Z=(344,406,498,495)
def at(x,y):return (y*W+x)*3
def box(x,y,w,h,m,f=0):
 assert Z[0]<=x<x+w<=Z[2] and Z[1]<=y<y+h<=Z[3]
 for yy in range(y,y+h):
  i=at(x,yy); assert a[i:i+3*w]==bytes(3*w),(x,yy,w)
  a[i:i+3*w]=struct.pack('<HB',m,f)*w
# A small enclosed sample gallery, with a centered finite decorative Rust charge,
# two catch compartments and a user-editable diagonal wall ribbon.
box(348,408,145,3,1);box(348,411,3,78,1);box(490,411,3,78,1)
box(348,489,145,3,1);box(419,470,3,19,1)
box(417,412,7,5,29)
# slope descends to left; mirror about x=420 switches destination.
left=[]
for x in range(391,450):
 y=467-(x-391)
 # keep top edge below enclosing roof; slope upper end y409 for x449.
 if x>445: break
 left += [(x,yy) for yy in range(y,y+3)]
for x,y in left:box(x,y,1,1,1)
right=sorted((840-x,y) for x,y in left)
# rear trim lives in authored editable layer and never replaces previous rectangles.
# restrained amber frame with two dark inset service alcoves.
for x,y,w,h,m,f in [(351,411,137,3,62,6),(351,485,137,3,62,5),(353,414,3,70,58,1),(485,414,3,70,58,1),(355,478,62,3,119,49),(424,478,61,3,119,49)]:
 row['planes']['scripted'].append([x,y,w,h,m|(f<<16)])
row.update(id='sheet-siltcrown-r20',title='Silt Crown - Reversible Sample Chute R20',about=old['about']+' R20: a small native fictional Rust-grain route selector, two closed catch bays, and a removable/rebuildable diagonal game wall ribbon. Left ramp authored; mirror it to change which bin receives the same finite stock. No automatic machinery or physical-world process.')
row['play']={'bytes':len(a),'sha256':sha(a)}
assert all((raw[i:i+3]==a[i:i+3] or raw[i:i+3]==bytes(3)) for i in range(0,len(a),3))
(D/'sheet-siltcrown-r20.json').write_text(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
(D/'sheet-siltcrown-r20.play').write_bytes(zlib.compress(a,9))
(D/'selector.json').write_text(json.dumps({'left':left,'right':right,'zone':Z,'stock':35,'split_x':420},indent=2)+'\n')
receipt=dict(parent_recipe_blob=blob(oldbytes),parent_play_blob=blob(comp),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(a),zone=Z,stock=35,changed_play_cells=sum(raw[i:i+3]!=a[i:i+3] for i in range(0,len(a),3)),prior_play_preserved=True,prior_layers_preserved=True,selector_cells=len(left),concept_sha256='1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c')
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
