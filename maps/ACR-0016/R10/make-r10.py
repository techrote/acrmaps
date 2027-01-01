from pathlib import Path
import json,zlib,hashlib,collections
R=Path(__file__).resolve().parent; W,H=1536,768
raw=zlib.decompress((R.parent/'R09'/'sheet-siltcrown-r09.play').read_bytes())
d=json.loads((R.parent/'R09'/'sheet-siltcrown-r09.json').read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)==d['play']['sha256']=='5a068dcab978e409208fcdd70c1219d008ea673491ea2a869fd355d31d4f0efb'
p=bytearray(raw)
zones=[(25,250,101,89),(136,250,101,89)]
for x0,y0,w,h in zones:
 assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for y in range(y0,y0+h) for x in range(x0,x0+w))
def box(x,y,w,h,m,f=0,layer=None):
 v=m|(f<<16)
 if layer:
  d['planes'][layer].append([x,y,w,h,v]);return
 assert any(a<=x and b<=y and x+w<=a+c and y+h<=b+e for a,b,c,e in zones)
 for yy in range(y,y+h):
  p[3*(yy*W+x):3*(yy*W+x+w)]=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
for b,yy,_,_ in zones:
 def q(x,y,w,h,m,f=0,layer=None):box(b+x,y,w,h,m,f,layer)
 # physical enclosing sidewalls and frame. Water header directly over Oil sump; physically lower catch.
 q(0,250,5,89,58,2); q(96,250,5,89,58,2);q(0,334,101,5,58,2);q(0,250,101,4,58,2)
 q(5,255,44,4,58,2)
 q(45,255,4,41,58,2)
 q(5,288,40,4,76)
 q(9,260,34,27,3)
 # The short sill can overflow only after water enters the already partly filled sump.
 q(45,310,5,24,58,2)
 q(5,323,40,11,16)
 q(54,327,38,7,137)
 # layered, warm-edged viewing frame and contrasting pale receiver
 q(5,257,40,20,40,17,'background')
 q(50,259,46,47,58,1,'background')
 q(51,311,44,20,72,35,'effects')
 q(5,285,39,24,40,17,'background')
 q(7,303,36,2,62,6,'scripted')
 q(52,307,42,2,62,7,'scripted')
 for xx in (9,35,56,84):q(xx,252,6,3,119,49,'scripted')
 for xx in (53,63,73,83):q(xx,264,5,37,62,5,'background')
 q(47,303,7,3,119,49,'scripted')
 q(4,332,92,2,69,48,'scripted')
changed=0
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  assert raw[i:i+3]==bytes(3)
  x=i//3%W;y=i//3//W
  assert any(a<=x<a+c and b<=y<b+e for a,b,c,e in zones)
  changed+=1
d.update(id='sheet-siltcrown-r10',title='Silt Crown - Displacement Skim Gallery R10',about=d['about']+' West second terrace: open only the left header plate (x30..69, y288..291), leaving its twin sealed. Observe a finite liquid displacement and sorbent catch.')
d['play']={'bytes':len(p),'sha256':sha(p)}
(R/'sheet-siltcrown-r10.play').write_bytes(zlib.compress(p,9))
(R/'sheet-siltcrown-r10.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
(R/'receipt-static.json').write_text(json.dumps({'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(p),'zones':zones,'changed_play_cells':changed,'prior_play_preserved':True,'native_qualified':False},indent=2)+'\n')
print(sha(p),changed)

