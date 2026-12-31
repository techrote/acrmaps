from pathlib import Path
import json,zlib,hashlib,collections
R=Path(__file__).resolve().parent; P=R.parent/'R06'; W,H=1536,768
raw=zlib.decompress((P/'sheet-siltcrown-r06.play').read_bytes())
d=json.loads((P/'sheet-siltcrown-r06.json').read_text(encoding='utf-8'))
sha=lambda v:hashlib.sha256(v).hexdigest()
assert sha(raw)==d['play']['sha256']=='33f1d7c88f9e7cb5b4313131991e62028a1dfe6cb7657564ae5e8a937358b485'
p=bytearray(raw); zone=(1195,164,221,163)
zx,zy,zw,zh=zone
assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for x in range(zx,zx+zw) for y in range(zy,zy+zh))
def box(x,y,w,h,m,f=0,layer=None):
 assert zx<=x<x+w<=zx+zw and zy<=y<y+h<=zy+zh
 v=m|(f<<16)
 if layer:d['planes'][layer].append([x,y,w,h,v]);return
 s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
 for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
# Closed, asymmetric return tower inside the existing east cabinet bank.
# Outer ceramic-lined actual enclosure and separate left water header.
box(1200,176,5,148,58,2);box(1200,319,162,5,58,2)
box(1357,176,5,148,58,2);box(1200,176,162,5,58,2)
box(1249,181,6,111,1)
box(1205,233,44,4,58,2)
box(1210,237,34,25,3)
box(1205,262,44,4,76)
# Real low chamber joins water and hot (fictional) game stock.
box(1270,308,70,11,8)
# Ice ribs suspended across the high dome; steam can rise through pockets.
for xx in (1263,1279,1295,1311,1327,1343):
 box(xx,184,8,12,9)
# High return shelf: no incoming liquid can reach this rise directly.
box(1260,223,92,3,1)
box(1260,211,3,15,1);box(1349,211,3,15,1)
# Apertures let the gas rise. Their exact asymmetry makes the gallery read.
# Make three discrete openings at the shelf edges; no product explicitly painted.
for xx in (1265,1304,1343):box(xx,223,4,3,0)
# Dry matched isolated rack (same count cold stock); glass appearance via rear framing.
box(1370,176,41,5,58,2);box(1370,176,5,67,58,2)
box(1406,176,5,67,58,2);box(1370,238,41,5,58,2)
for xx in (1378,1386,1394):box(xx,184,8,24,9)
# Rear structure, asymmetric access gallery, no characters or labels.
box(1197,166,216,4,62,7,'scripted')
box(1197,324,216,3,62,7,'scripted')
for xx in (1197,1254,1363,1410):box(xx,170,3,154,62,6,'scripted')
box(1211,181,32,46,40,17,'background')
for xx in (1214,1224,1234):box(xx,184,4,35,69,48,'scripted')
box(1258,181,95,44,40,17,'background')
box(1261,199,89,3,69,48,'scripted')
box(1261,228,89,3,62,7,'scripted')
box(1261,237,89,63,40,17,'background')
for yy in (243,257,271,285):box(1286,yy,5,10,69,48,'scripted')
box(1375,183,30,52,72,35,'background')
box(1375,232,30,4,62,7,'scripted')
for yy in (251,270,289,308):box(1372,yy,39,4,62,6,'scripted')
for i in range(8):
 box(1365+i*4,246+i*8,4,3,62,7,'scripted')
changed=0; counts=collections.Counter()
for y in range(H):
 for x in range(W):
  i=3*(y*W+x)
  if p[i:i+3]!=raw[i:i+3]:
   assert zx<=x<zx+zw and zy<=y<zy+zh and raw[i:i+3]==bytes(3)
   changed+=1;counts[p[i]|p[i+1]<<8]+=1
d.update(id='sheet-siltcrown-r07',title='Silt Crown - Vapor Return Gallery R07',about=d['about']+' Eastern return gallery: remove only the low water header plate. Actual native material quench and vapor return intended; independently sealed ice rack remains dry.')
d['play']={'bytes':len(p),'sha256':sha(p)}
(R/'sheet-siltcrown-r07.play').write_bytes(zlib.compress(p,9))
(R/'sheet-siltcrown-r07.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(R/'receipt-static.json').write_text(json.dumps({'parent':sha(raw),'candidate':sha(p),'changed_play_cells':changed,'outside_zone_byte_equal':True,'zone':zone,'materials_changed':dict(counts),'native_qualified':False},indent=2)+'\n')
print(sha(p),changed,counts)
