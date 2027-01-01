"""R04: exact R03 parent, recessed relay lamellae and structural bus gallery; visual-only."""
import json,zlib,hashlib
from pathlib import Path
D=Path(__file__).parent; W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
parent=D/'sheet-catenary-basilica-r03.json'
assert sha(parent.read_bytes())=='8033934fec8289fb459bced16757e980ff22b9f14de2cef27dd31c07588ed24d'
old=json.loads(parent.read_text(encoding='utf8')); row=json.loads(parent.read_text(encoding='utf8'))
raw=(D/'sheet-catenary-basilica-r03.play').read_bytes()
assert sha(zlib.decompress(raw))==old['play']['sha256']=='03d804408e81b002bb2a5852abf786c0f4dfe6b362c6ec42a8d9877514d78109'
P=row['planes']
def f(m,n=0):return m+(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); SCORE=f(62,6); BRIGHT=f(62,7); WELD=f(62,45); COPPER=f(69,48); BRASS=f(119,42)
# Under the central crossed support: two recessed distribution galleries. No gameplay geometry.
zones=[(750,852,1012,963),(1036,852,1298,963)]
def r(x,y,w,h,m):
 assert 0<=x<x+w<=W and 0<=y<y+h<=H
 assert any(a<=x and b<=y and x+w<=c and y+h<=d for a,b,c,d in zones)
 P['scripted'].append([x,y,w,h,m])
for i,(x,y,xx,yy) in enumerate(zones):
 def box(l,t,w,h,m):r(x+(262-l-w if i else l),y+t,w,h,m)
 # Heavy chamfered perimeter at rear, shadowed inset; gaps at corners imply attachment.
 for t in range(4,104):
  j=max(0,15-min(t-4,103-t))
  box(3+j,t,256-2*j,1,SOOT)
 box(17,17,228,70,DARK);box(20,13,220,3,BRIGHT);box(16,91,232,4,SCORE)
 box(14,19,6,68,STEEL);box(242,19,6,68,STEEL)
 # two distinct stacked louver cassettes, not winding drums: varied length for asymmetry.
 for k,l in enumerate((29,111)):
  width=72 if k==0 else 82
  box(l,25,width,57,STEEL)
  box(l+3,29,width-6,49,SOOT)
  box(l+2,25,width-4,3,BRIGHT)
  for t in range(33,73,7):
   box(l+5,t,width-10,3,SCORE)
   box(l+6,t,width-12,1,BRIGHT)
   box(l+6,t+3,width-12,1,DARK)
  for u in (l+8,l+width-11):
   box(u,29,3,47,STEEL);box(u,31,1,43,BRASS)
 # stacked ceramic terminal block and miniature armored junction niches.
 box(202,29,29,45,SOOT)
 for t in range(33,69,9):
  box(205,t,23,6,SCORE);box(208,t,17,2,BRIGHT)
 box(199,24,35,3,BRASS);box(202,76,29,3,COPPER)
 # overhead copper colored bus, angular drops, brackets and bottom mounting rail.
 box(29,19,187,3,COPPER);box(62,22,3,6,COPPER);box(150,22,3,6,COPPER);box(216,22,3,7,COPPER)
 box(28,83,206,3,STEEL);box(31,87,200,2,BRASS)
 for u in (36,91,117,181,221):
  box(u,83,6,8,SCORE);box(u+1,84,3,2,BRIGHT)
 # tie-down bolts, shadows and outer steel ribs.
 for u in (22,234):
  for t in (21,80):
   box(u,t,4,4,BRASS);box(u+1,t+1,2,2,DARK)
 for t in (8,97):
  box(57,t,26,3,STEEL);box(179,t,26,3,STEEL)
def raster(rects):
 a=bytearray(W*H)
 for x,y,w,h,m in rects:
  v=bytes([int(m)&255])*w
  for k in range(y,y+h):a[k*W+x:k*W+x+w]=v
 return a
a=raster(old['planes']['scripted']);b=raster(P['scripted']);hits=[0]*len(zones)
for idx,(k,l) in enumerate(zip(a,b)):
 if k==l:continue
 x,y=idx%W,idx//W
 z=[i for i,(u,v,w,h) in enumerate(zones) if u<=x<w and v<=y<h]
 assert len(z)==1
 hits[z[0]]+=1
assert min(hits)>6000
assert P['scripted'][:len(old['planes']['scripted'])]==old['planes']['scripted']
assert len(P['scripted'])<=32768
for k in old:
 if k!='planes':assert old[k]==row[k]
for k in P:
 if k!='scripted':assert P[k]==old['planes'][k]
row.update(id='sheet-catenary-basilica-r04',title='Catenary Basilica - Tensionworks R04: Recessed Lamella Galleries',about='Twin lower recessed louver galleries integrated below the central crossed supports. Stepped armour, dark cavity, layered louvers, miniature terminal stacks, copper-colored visual conduits and a mounting rail. Decorative rear geometry only; all physical Play, lights and other planes unchanged.')
(D/'sheet-catenary-basilica-r04.json').write_text(json.dumps(row,separators=(',',':'))+'\n',encoding='utf8')
(D/'sheet-catenary-basilica-r04.play').write_bytes(raw)
report=dict(parent='a8afffa7f50759bc3ccbfceac611853fec2117a2', raw_play_sha256=old['play']['sha256'],parent_compressed_sha256=sha(raw),candidate_compressed_sha256=sha(raw),zones=zones,material_id_changes=sum(hits),by_zone=hits,added_scripted_rectangles=len(P['scripted'])-len(old['planes']['scripted']),before_count=len(old['planes']['scripted']),after_count=len(P['scripted']),source_parent_sha256=sha(parent.read_bytes()),candidate_source_sha256=sha((D/'sheet-catenary-basilica-r04.json').read_bytes()),other_planes_equal=True,all_original_records_retained=True,concept_sha256='f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7')
(D/'receipt-static.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
print(json.dumps(report))

