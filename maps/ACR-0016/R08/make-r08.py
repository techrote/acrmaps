from pathlib import Path
import json,zlib,hashlib,collections
R=Path(__file__).resolve().parent; P=R.parent/'R07'; W,H=1536,768
raw=zlib.decompress((P/'sheet-siltcrown-r07.play').read_bytes())
d=json.loads((P/'sheet-siltcrown-r07.json').read_text(encoding='utf-8'))
sha=lambda v:hashlib.sha256(v).hexdigest()
assert sha(raw)==d['play']['sha256']=='4efc5d7979b944475ac4935dcc109adecac8595bac6c4d88ed584b49ce916a74'
p=bytearray(raw); zone=(802,485,212,186)
zx,zy,zw,zh=zone
assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for x in range(zx,zx+zw) for y in range(zy,zy+zh))
def box(x,y,w,h,m,f=0,layer=None):
 assert zx<=x<x+w<=zx+zw and zy<=y<y+h<=zy+zh
 v=m|(f<<16)
 if layer: d['planes'][layer].append([x,y,w,h,v]);return
 s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
 for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
# Actual twin load-triggered sediment drops. Matched broken signal trace is
# the only functional difference between chambers, apart from translation.
for b,live in [(806,True),(910,False)]:
 def q(x,y,w,h,m,f=0,layer=None):box(b+x,y,w,h,m,f,layer)
 # upper Sand sensor hopper and metering plate, no contact with sensor at start
 q(3,492,4,63,58,2);q(27,492,4,63,58,2)
 q(3,492,28,4,58,2);q(7,499,20,15,2)
 q(7,514,20,4,76)
 q(3,550,28,4,58,2)
 q(17,550,1,1,226)
 # separate finite Salt receptacle, funnel narrows to one Trip Bolt
 q(39,508,4,67,58,2);q(89,508,4,67,58,2)
 q(39,508,54,4,58,2);q(46,519,39,19,23)
 for i in range(23):
  y=548+i
  q(43,y,i+1,1,58,2)
  q(88-i,y,i+1,1,58,2)
 q(43,570,50,1,58,2)
 q(66,570,1,1,253)
 # native conductor from the load cell, routed along underside, leaving
 # the one-cell outlet itself clear. Control removes exactly four wire cells.
 q(17,551,1,21,146)
 q(17,571,49,1,146)
 if not live:q(42,571,4,1,0)
 # receiver holds both falling actuator filings and the delivered Salt
 q(39,575,4,80,58,2);q(89,575,4,80,58,2);q(39,651,54,4,58,2)
 # support and visually readable architecture; all additions remain local.
 q(0,487,98,4,62,7,'scripted');q(0,658,98,4,62,7,'scripted')
 for xx in (0,34,94):q(xx,491,3,167,62,6,'scripted')
 q(7,495,20,51,40,17,'background')
 for yy in (499,511,523,535):q(8,yy,18,2,69,48,'scripted')
 q(43,513,46,55,40,17,'background')
 q(43,575,46,75,72,35,'background')
 for yy in (581,603,625,647):q(43,yy,46,2,62,7,'scripted')
 q(18,566,45,3,62,7,'scripted')
 q(18,562,45,2,69,48,'scripted')
 for i in range(6):q(34+i,632+i*4,6,3,62,6,'scripted')
# Exact parent differences: no previous Play cells overwritten.
changed=0;counts=collections.Counter()
for y in range(H):
 for x in range(W):
  i=3*(y*W+x)
  if p[i:i+3]!=raw[i:i+3]:
   assert zx<=x<zx+zw and zy<=y<zy+zh and raw[i:i+3]==bytes(3)
   changed+=1;counts[p[i]|p[i+1]<<8]+=1
d.update(id='sheet-siltcrown-r08',title='Silt Crown - Weighed Stock Transfer R08',about=d['about']+' Lower stalk gallery: open both Sand header plates. The linked Load Cell and Synaptech trace release a Trip Bolt and the secondary Salt stock; matching interrupted trace holds its charge.')
d['play']={'bytes':len(p),'sha256':sha(p)}
(R/'sheet-siltcrown-r08.play').write_bytes(zlib.compress(p,9))
(R/'sheet-siltcrown-r08.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(R/'receipt-static.json').write_text(json.dumps({'parent':sha(raw),'candidate':sha(p),'changed_play_cells':changed,'outside_zone_byte_equal':True,'zone':zone,'materials_changed':dict(counts),'native_qualified':False},indent=2)+'\n')
print(sha(p),changed,counts)
