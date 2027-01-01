from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent
W,H=1536,768
old=json.loads((D.parent/'R11/sheet-siltcrown-r11.json').read_text(encoding='utf8'))
raw=zlib.decompress((D.parent/'R11/sheet-siltcrown-r11.play').read_bytes())
sha=lambda x: hashlib.sha256(x).hexdigest()
assert sha(raw)==old['play']['sha256']=='2ad92dc2572171063df9ca5ac5f9c7ee615a9deaf89cad969a7e4aafdd06ec4c'
a=bytearray(raw); d=json.loads(json.dumps(old)); Z=(250,160,226,72)
assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for y in range(160,232) for x in range(250,476))
def box(x,y,w,h,m,f=0,layer=None):
 assert 250<=x<x+w<=476 and 160<=y<y+h<=232,(x,y,w,h)
 v=m|f<<16
 if layer:d['planes'][layer].append([x,y,w,h,v]);return
 for yy in range(y,y+h):a[3*(yy*W+x):3*(yy*W+x+w)]=bytes((m&255,m>>8,f))*w
# Compact source tray flows freely through a downward opening, then its first
# finite cargo crosses the first fall, second steep apron, and final catch.
# Source and both physical sloped walls are discrete native fixed cells.
box(258,162,5,31,58,2);box(295,162,5,21,58,2);box(258,162,42,3,58,2)
box(263,165,32,13,2)
for j in range(17):
 box(258+j,178+j,5,4,58,2)
# lip leaving an 11-cell outlet at x280..290, above a two-cell drop
box(275,194,5,4,70,59);box(291,183,5,15,58,2)
# steering apron: stock falls on left and rolls down steep native slope
for j in range(21):
 box(274+j,199+j,4,4,58,2)
# isolated receiving chamber at stage 2 with walkable top edge.
box(273,197,4,35,58,2)
box(295,224,170,8,58,2);box(465,203,5,29,58,2)
box(295,222,170,2,70,59)
# Physically distinguish the stage 1 drop and lower collector. Background
# architecture is framing only; no fake stock.
b='background';s='scripted'
box(250,160,226,72,62,5,b)
box(254,165,44,36,57,9,b);box(258,168,37,28,62,5,b)
box(302,164,164,53,58,39,b)
for x in range(310,457,32):
 box(x,167,26,44,62,5,b);box(x+3,170,20,4,62,6,s)
 box(x+4,178,4,26,69,48,s);box(x+19,178,3,26,69,48,s)
 box(x+4,207,18,3,62,6,s)
box(250,160,226,3,62,6,s);box(250,160,4,72,62,6,s);box(472,160,4,72,62,6,s)
for j in range(21):
 if j%3==0:box(271+j,202+j,3,3,69,48,s)
box(295,217,170,2,62,7,s)
for x in range(302,465,14):box(x,211,2,8,62,7,s)
box(298,209,164,2,62,6,s)
# lower front-facing receiving deck bracing and distinct adjacent cabinet
box(301,229,165,3,62,6,s)
for x in range(307,462,24):box(x,226,3,6,69,48,s)
# A control cap is not in the public map; applied as ordinary test edit
# before the first tick, to close the first fall.
control=[258,183,42,4]
changes=[i//3 for i in range(0,len(a),3) if a[i:i+3]!=raw[i:i+3]]
assert all(raw[i*3:i*3+3]==bytes(3) for i in changes)
assert all(250<=i%W<476 and 160<=i//W<232 for i in changes)
d.update(id='sheet-siltcrown-r12',title='Silt Crown - Terrace Stock Run R12',about=d['about']+' R12: the western stock balcony now contains a freely draining finite sediment run with an actual sloped lower apron and stock catch; no player gate required.')
d['play']={'bytes':len(a),'sha256':sha(a)}
(D/'sheet-siltcrown-r12.play').write_bytes(zlib.compress(a,9))
(D/'sheet-siltcrown-r12.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(a),'zone':list(Z),'changed_play_cells':len(changes),'prior_play_nonempty_preserved':True,'prior_layer_rectangles_preserved':all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items()),'control_rect':control,'added_sand':sum(a[i*3]==2 for i in changes),'reference_image_sha256':'1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c','native_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)


