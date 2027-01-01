from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent
W,H=1536,768
old=json.loads((D.parent/'R13/sheet-siltcrown-r13.json').read_text(encoding='utf8'))
raw=zlib.decompress((D.parent/'R13/sheet-siltcrown-r13.play').read_bytes())
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(raw)==old['play']['sha256']=='3fe50821279a3f5fdd0a15592f382c0ca6c15abdac0bb5176b1e7b662418aecb'
a=bytearray(raw);d=json.loads(json.dumps(old));Z=(1080,20,400,68)
assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for y in range(20,88) for x in range(1080,1480))
def box(x,y,w,h,m,f=0,layer=None):
    assert 1080<=x<x+w<=1480 and 20<=y<y+h<=88,(x,y,w,h)
    if layer:
        d['planes'][layer].append([x,y,w,h,m|f<<16]);return
    for yy in range(y,y+h):a[3*(yy*W+x):3*(yy*W+x+w)]=bytes((m&255,m>>8,f))*w
# Two finite communicating chambers: closed top and bottom, a low exposed transfer channel.
# Water charge above Oil in the tall left vessel. No fuel/ignition source.
box(1135,25,5,56,58,2);box(1210,25,5,45,58,2)
box(1135,25,80,5,58,2);box(1135,81,261,5,58,2)
box(1261,36,5,34,58,2);box(1391,36,5,50,58,2);box(1261,36,135,5,58,2)
box(1210,65,56,5,58,2)
# Inverted local liquid layers first, no artificial flow or source.
box(1140,56,70,12,3)
box(1140,68,70,10,16)
# rear architectural shelving: staggered windows, exposed low channel, overhead supply manifold
b='background';s='scripted'
box(1082,23,392,62,62,5,b)
for x,w,y,h in [(1128,94,21,66),(1253,149,31,56)]:
    box(x,y,w,h,58,1,b);box(x+3,y+3,w-6,h-6,62,33,b);box(x+7,y+7,w-14,h-14,58,39,b)
    for q in range(x+11,x+w-11,19):
        box(q,y+9,2,h-16,69,48,b);box(q-1,y+5,5,3,119,49,s)
    box(x+3,y+1,w-6,3,62,6,s)
    box(x+1,y+h-5,w-2,3,62,7,s)
# Decorative end cabinet and warm risers, not fake liquid.
for x,w in [(1088,31),(1410,51)]:
    box(x,31,w,49,58,1,b);box(x+3,35,w-6,41,62,5,b)
    for q in range(x+6,x+w-4,7):
        box(q,39,2,25,72,35,s)
    box(x+2,69,w-4,5,62,45,s);box(x+4,34,w-8,3,119,49,s)
box(1218,23,40,4,53,47,b);box(1234,23,5,36,53,47,b)
box(1229,54,15,8,62,6,s);box(1232,56,9,4,119,49,s)
box(1215,69,46,12,57,10,b)
for x in (1220,1238,1254):
    box(x,69,3,13,62,6,s);box(x-1,66,5,3,119,49,s)
box(1084,84,389,3,62,6,s)
changes=[i//3 for i in range(0,len(a),3) if a[i:i+3]!=raw[i:i+3]]
assert all(raw[i*3:i*3+3]==bytes(3) and 1080<=i%W<1480 and 20<=i//W<88 for i in changes)
assert all(d[k]==old[k] for k in ['actors','route','lights','lighting','looks','extent','rides'])
assert all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items())
d.update(id='sheet-siltcrown-r14',title='Silt Crown - Communicating Inspection Vessels R14',about=d['about']+' R14: the east roof gallery holds two finite native Water/Oil inspection vessels connected through a low ceramic channel. The initially separated liquid layers are actual Play; no artificial flow or reaction is asserted.')
d['play']={'bytes':len(a),'sha256':sha(a)}
(D/'sheet-siltcrown-r14.play').write_bytes(zlib.compress(a,9))
(D/'sheet-siltcrown-r14.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(a),'zone':list(Z),'changed_play_cells':len(changes),'prior_nonempty_play_preserved':True,'prior_layer_rectangles_preserved':True,'control_rect':[1232,70,4,11],'initial_water_cells':840,'initial_oil_cells':700,'reference_image_sha256':'1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c','native_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)

