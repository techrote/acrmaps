from pathlib import Path
import json,zlib,hashlib,collections
R=Path(__file__).resolve().parent; P=R.parent/'R05'; W,H=1536,768
raw=zlib.decompress((P/'sheet-siltcrown-r05.play').read_bytes())
d=json.loads((P/'sheet-siltcrown-r05.json').read_text(encoding='utf-8'))
sha=lambda v:hashlib.sha256(v).hexdigest()
assert sha(raw)==d['play']['sha256']=='d1e3f4c88aa9789e3e259f1a84079f6aa1092f98183e3ed448b72b6ea404a40d'
p=bytearray(raw); zone=(520,80,460,77)
x,y,w,h=zone
assert all(raw[3*(yy*W+xx):3*(yy*W+xx)+3]==bytes(3) for yy in range(y,y+h) for xx in range(x,x+w))
def box(x,y,w,h,m,f=0,layer=None):
    assert 520<=x<x+w<=980 and 80<=y<y+h<=157
    v=m|(f<<16)
    if layer:d['planes'][layer].append([x,y,w,h,v]);return
    s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
    for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
# Finite shared header above a real two-way sloping floor.
box(725,84,5,24,58,2);box(770,84,5,24,58,2);box(725,84,50,4,58,2)
box(730,89,40,15,3);box(730,104,40,4,76)
# Opposite slopes and central impermeable divider route streams away from each other.
for i in range(23):
    box(745-i,109+i,1,4,1);box(754+i,109+i,1,4,1)
box(746,109,8,43,1)
# Distinct receiver compartments are real, solid and equal-capacity; only the board differs.
box(640,116,6,38,58,2);box(854,116,6,38,58,2)
box(638,151,222,3,58,2)
box(646,135,100,1,107);box(754,135,100,1,1)
# Rear structure only: existing upper lamps unchanged. Asymmetric frames and visible stock gauges.
box(524,82,450,3,62,7,'scripted');box(524,152,450,3,62,6,'scripted')
for xx in (526,615,884,972):box(xx,85,4,67,62,6,'scripted')
box(534,89,77,57,40,17,'background');box(538,91,69,4,119,42,'scripted')
box(538,137,69,4,62,7,'scripted')
for xx in (542,558,574,590):box(xx,98,8,35,72,35,'scripted')
box(620,89,83,3,62,7,'scripted');box(620,93,4,26,62,6,'scripted')
box(622,94,80,2,69,48,'scripted');box(698,95,2,12,69,48,'scripted')
box(785,94,75,3,62,6,'scripted');box(858,96,2,16,69,48,'scripted')
box(890,89,78,57,40,17,'background');box(894,92,70,4,62,7,'scripted')
for yy in (101,111,121,131):box(900,yy,58,3,69,48,'scripted')
box(894,140,70,3,119,42,'scripted')
changed=0; counts=collections.Counter()
for yy in range(H):
 for xx in range(W):
  i=3*(yy*W+xx)
  if p[i:i+3]!=raw[i:i+3]:
   assert 520<=xx<980 and 80<=yy<157 and raw[i:i+3]==bytes(3)
   changed+=1;counts[p[i]|p[i+1]<<8]+=1
d.update(id='sheet-siltcrown-r06',title='Silt Crown - Split Wash Gallery R06',about=d['about']+' Upper gallery: remove a single central header plate, feed both shelves via the real split trough. Gypsum stock becomes paste and drops in one receiver; permanent Wall comparison remains in the other. All game material mechanics fictional.')
d['play']={'bytes':len(p),'sha256':sha(p)}
(R/'sheet-siltcrown-r06.play').write_bytes(zlib.compress(p,9));(R/'sheet-siltcrown-r06.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(R/'receipt-static.json').write_text(json.dumps({'parent':sha(raw),'candidate':sha(p),'changed_play_cells':changed,'outside_zone_byte_equal':True,'zone':zone,'materials_changed':dict(counts),'native_qualified':False},indent=2)+'\n')
print(sha(p),changed,counts)
