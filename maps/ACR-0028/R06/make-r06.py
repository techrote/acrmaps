"""R06: decorative rear wall medallion, exact immutable R05 Play."""
from pathlib import Path
import hashlib,json,zlib,struct,math,sys
D=Path(__file__).parent
P=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'R05'
W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
parent=P/'sheet-catenary-basilica-r05.json'
assert sha(parent.read_bytes())=='4c1c851ba2f52eb126ed7b95026eb5dcd236e96fab979a74d697bd0410f23e39'
old=json.loads(parent.read_bytes());row=json.loads(parent.read_bytes())
compressed=(P/'sheet-catenary-basilica-r05.play').read_bytes()
assert sha(compressed)=='563c66ebe4bf2295078bba3842530c4e03e926f96fb62c71be3f5d1adc2112d8'
raw=zlib.decompress(compressed)
assert sha(raw)==old['play']['sha256']=='1c3a182414b3730eba13a0341048614c96c597381af9e96fae0db30a4feb7e88'
ZONE=(510,806,640,863)
def intersects(r,z):
 x,y,w,h,_=r;a,b,c,d=z
 return x<c and x+w>a and y<d and y+h>b
assert not any(intersects(r,ZONE) for r in old['planes']['scripted'])
assert not any(intersects(r,ZONE) for r in old['planes']['effects'])
assert all(raw[(y*W+x)*3:(y*W+x)*3+3]==b'\0'*3 for y in range(ZONE[1],ZONE[3]) for x in range(ZONE[0],ZONE[2]))
def f(m,n):return m+(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); SCORE=f(62,6)
BRIGHT=f(62,7); WELD=f(62,45); COPPER=f(69,48); BRASS=f(119,42)
def box(layer,x,y,w,h,m):
 assert ZONE[0]<=x<x+w<=ZONE[2] and ZONE[1]<=y<y+h<=ZONE[3]
 row['planes'][layer].append([x,y,w,h,m])
def b(x,y,w,h,m):box('background',x,y,w,h,m)
def s(x,y,w,h,m):box('scripted',x,y,w,h,m)
# Far wall recessed panel: broad charcoal recess, steel bevel, thin inner edge.
for y in range(808,861):
 inset=max(0,8-min(y-808,860-y))
 b(514+inset,y,122-2*inset,1,SOOT)
b(525,815,100,39,DARK);b(527,814,96,2,SCORE)
b(520,821,4,29,STEEL);b(630,821,4,29,STEEL)
b(527,854,96,3,STEEL);b(532,857,86,2,SCORE)
# Near rear decoration: round architectural seal, not an operable hatch or play obstacle.
def oval(cx,cy,rx,ry,m):
 for dy in range(-ry,ry+1):
  dx=int(rx*math.sqrt(max(0,1-(dy/ry)**2)))
  s(cx-dx,cy+dy,2*dx+1,1,m)
oval(575,836,28,25,SOOT);oval(575,832,26,24,STEEL)
oval(575,832,24,22,BRASS);oval(575,832,21,19,SCORE)
oval(575,832,17,15,DARK)
# Radial ornament: broad decorative spokes interspersed with contrast.
for dx,dy in [(0,-17),(0,17),(-19,0),(19,0),(-13,-12),(13,-12),(-13,12),(13,12)]:
 s(575+dx-2,832+dy-2,5,5,STEEL)
 s(575+dx-1,832+dy-2,3,2,BRIGHT)
oval(575,832,9,8,BRASS);oval(575,832,6,5,STEEL);oval(575,832,3,3,DARK)
# Two attached horizontal panel tabs, with restrained warm accents.
for x in (531,608):
 s(x,828,12,9,WELD);s(x+1,830,10,2,BRASS)
 s(x+2,838,8,2,COPPER)
for x in (542,606):
 s(x,813,4,4,STEEL);s(x,813,2,2,BRIGHT)
 s(x,852,4,4,STEEL);s(x,852,2,2,BRASS)
for k in old:
 if k!='planes':assert old[k]==row[k]
assert row['planes']['effects']==old['planes']['effects']
for k in ('scripted','background'):
 assert row['planes'][k][:len(old['planes'][k])]==old['planes'][k]
 assert len(row['planes'][k])<=32768
row.update(id='sheet-catenary-basilica-r06',title='Catenary Basilica - Tensionworks R06: Rose Window Backplate',
 about='A warm round architectural relief set into a recessed far wall of the lower west service bay. Rear artwork only; no operative door or mechanism. Complete R05 Play, finite stock, all existing layer records, other artwork, lights and joins retained.')
out=D/'sheet-catenary-basilica-r06.json'
out.write_text(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
(D/'sheet-catenary-basilica-r06.play').write_bytes(compressed)
rep=dict(parent_archive='74cad28224f675605132d097d751ff7af30cf99d',parent_recipe_blob='39fee966546c5eb1cc2044ba7dd226458a56f3cc',
 parent_play_blob='b51cbe4e3bf1aa40828230c079094cca6e8fba33',parent_recipe_sha256=sha(parent.read_bytes()),
 native_play_sha256=sha(raw),compressed_play_sha256=sha(compressed),candidate_recipe_sha256=sha(out.read_bytes()),
 zone=ZONE,exact_play=True,zone_empty_play=True,zone_prior_scripted_empty=True,zone_prior_effects_empty=True,
 old_records_retained=True,effects_unchanged=True,lights=len(row['lights']),joins=len(row['structures']['joins']),
 added_rectangles={k:len(row['planes'][k])-len(old['planes'][k]) for k in row['planes']},
 concept_sha256='f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7')
(D/'receipt-static.json').write_text(json.dumps(rep,indent=2)+'\n',encoding='utf8')
print(json.dumps(rep))
