import pathlib,json,zlib,hashlib,collections
HERE=pathlib.Path(__file__).resolve().parent; PARENT=HERE.parent/'R03'; W,H=1536,768
raw=zlib.decompress((PARENT/'sheet-siltcrown-r03.play').read_bytes()); d=json.loads((PARENT/'sheet-siltcrown-r03.json').read_text(encoding='utf-8'))
assert hashlib.sha256(raw).hexdigest()==d['play']['sha256']=='20338aaf570c14343920377603eb0faa0d99897649e255b2df7e5a38b89d7553'
p=bytearray(raw)
zones=[(1100,575,94,74),(1360,575,94,74)]
def box(x,y,w,h,m,f=0,layer=None):
 v=m|(f<<16); assert 0<=x<x+w<=W and 0<=y<y+h<=H
 if layer: d['planes'][layer].append([x,y,w,h,v]);return
 s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
 for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
# Two matched play chambers in the otherwise unoccupied lower compressor room.
# The left sorbent cassette has warm bronze ribs; right is a tall cooler inspection casing.
for (x,y,w,h),liquid in zip(zones,(16,3)):
 assert all(raw[3*(yy*W+xx):3*(yy*W+xx)+3]==b'\0\0\0' for yy in range(y,y+h) for xx in range(x,x+w)), (x,y)
 box(x,y,6,h,58,2);box(x+w-6,y,6,h,58,2);box(x,y+h-6,w,6,58,2)
 box(x+6,y+27,w-12,4,76)
 box(x+15,y+12,w-30,15,liquid)
 box(x+6,y+56,w-12,12,137)
 # Rear frame and front viewing bezel; no gameplay effect from decorations.
 box(x-5,y-4,w+10,4,62,7,'scripted');box(x-4,y+30,4,40,62,6,'scripted');box(x+w,y+30,4,40,62,6,'scripted')
 box(x+6,y+32,w-12,2,72,35,'effects');box(x+6,y+54,w-12,2,62,7,'scripted')
 for xx in range(x+7,x+w-7,16): box(xx,y+3,5,5,119,49,'scripted')
# Distinct central cache bank: non-interactive pipes and a clear unpainted play-space through the service deck.
for x,w in [(1212,25),(1248,43),(1304,35)]:
 box(x,581,w,55,62,45,'background');box(x+5,586,w-10,5,119,49,'scripted');box(x+5,598,w-10,26,72,35,'effects')
 for yy in (602,614):box(x+6,yy,w-12,2,62,6,'scripted')
box(1199,639,154,4,69,48,'scripted')
box(1211,575,6,66,69,48,'scripted');box(1342,575,6,66,69,48,'scripted')
changed=[]
for yy in range(H):
 for xx in range(W):
  i=3*(yy*W+xx)
  if p[i:i+3]!=raw[i:i+3]:
   assert any(x<=xx<x+w and y<=yy<y+h for x,y,w,h in zones);changed.append((xx,yy))
sha=hashlib.sha256(p).hexdigest();d.update(id='sheet-siltcrown-r04',title='Silt Crown - Sorbent Service Gallery R04',about=d['about']+' Lower service gallery: use Paint to remove the two new metering plates at y602..605; observe Oil uptake and Water comparison in the matched Aerogel cassettes. Ordinary simulated materials only.');d['play']={'bytes':len(p),'sha256':sha}
(HERE/'sheet-siltcrown-r04.play').write_bytes(zlib.compress(p,9));(HERE/'sheet-siltcrown-r04.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(HERE/'receipt-static.json').write_text(json.dumps({'parent':hashlib.sha256(raw).hexdigest(),'candidate':sha,'changed_play_cells':len(changed),'outside_zones_byte_equal':True,'zones':zones,'sealed_stock_per_chamber':960,'aerogel_per_chamber':984,'native_qualified':False},indent=2)+'\n')
print(sha,len(changed))

