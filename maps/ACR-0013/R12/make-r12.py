"""Hush Vault R12: reference-grounded service hatch architecture; exact R11 remains intact."""
from pathlib import Path
import sys,json,zlib,hashlib,struct,math,collections,array
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r11.json').read_bytes(); c=(P/'sheet-hush-vault-r11.play').read_bytes()
assert git(j)=='ecb302a4fd4088eb102443ad9197ed1cd956a0e0' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
old=json.loads(j);d=json.loads(j);raw=zlib.decompress(c)
assert len(raw)==6291456 and sha(raw)==old['play']['sha256']=='16b1c0c3f8d70a0b0a2a7262a2396845793ee0e5c37b0dcf9709dded079396d6'
f=lambda m,n=0:m|(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); AMBER=f(231,25); LIGHT=80; HAZ=76
doors=[(260,64),(700,64),(1785,64),(260,238),(700,404),(1785,404),(700,554)]
zones=[]
def raster(rows):
 a=array.array('I',[0])*(W*H)
 for x,y,w,h,v in rows:
  b=array.array('I',[v])*w
  for yy in range(y,y+h):a[yy*W+x:yy*W+x+w]=b
 return a
for i,(x,y) in enumerate(doors):
 assert [x,y,44,69,DARK] in old['planes']['scripted']
 assert all(raw[(yy*W+x)*3:(yy*W+x+44)*3]==bytes(44*3) for yy in range(y,y+69))
 zone=(x-12,y-12,x+56,y+71);zones.append(zone)
 def rect(layer,xx,yy,w,h,v):
  xx+=x;yy+=y
  assert zone[0]<=xx<xx+w<=zone[2] and zone[1]<=yy<yy+h<=zone[3] and w>0 and h>0
  d['planes'][layer].append([xx,yy,w,h,v])
 def poly(pts,v):
  for yy in range(min(y for x,y in pts),max(y for x,y in pts)):
   xs=[]
   for (a,b),(c,e) in zip(pts,pts[1:]+pts[:1]):
    if b<=yy+.5<e or e<=yy+.5<b:xs.append(a+(yy+.5-b)*(c-a)/(e-b))
   for l,r in zip(sorted(xs)[::2],sorted(xs)[1::2]):
    s,t=math.ceil(l),math.ceil(r)
    if t>s:rect('scripted',s,yy,t-s,1,v)
 # Faceted frame, broad outer steel and bevel return give each old square
 # doorway a genuine architectural surround on the noncolliding strata only.
 poly([(-12,70),(-12,4),(-1,-12),(45,-12),(56,4),(56,70)],SOOT)
 poly([(-10,69),(-10,5),(0,-10),(44,-10),(54,5),(54,69)],WELD)
 poly([(-7,68),(-7,5),(1,-7),(43,-7),(51,5),(51,68)],STEEL)
 poly([(-3,68),(-3,7),(5,-3),(39,-3),(47,7),(47,68)],SCORE)
 poly([(0,67),(0,8),(7,0),(37,0),(44,8),(44,67)],DARK)
 # Highlights follow angled top mitres; left door return catches the lamp.
 for dy in range(0,10):
  rect('scripted',-9+dy,-1-dy,2,1,BRIGHT)
  rect('scripted',51-dy,-1-dy,2,1,BRASS)
 rect('scripted',1,-9,42,2,BRIGHT)
 rect('scripted',4,-5,36,2,BRASS)
 rect('scripted',-9,6,2,59,BRIGHT)
 rect('scripted',51,6,2,59,SCORE)
 rect('scripted',-5,12,2,49,BRASS)
 rect('scripted',47,12,2,49,BRASS)
 # Asymmetric hinged/sliding panel parked at one side. Retained dark central
 # aperture and actual empty Play opening are never painted over physically.
 side=2 if i%2==0 else 35
 rect('scripted',side,12,7,46,WELD)
 rect('scripted',side+1,14,3,40,STEEL)
 rect('scripted',side+5,16,1,37,BRIGHT)
 for yy in (17,37,51):rect('scripted',side,yy,7,2,BRASS)
 # Deep lit lintel, warm threshold and two small corner retainers.
 rect('scripted',8,3,28,5,SOOT)
 rect('scripted',10,4,24,3,AMBER)
 rect('effects',13,4,18,1,LIGHT)
 rect('scripted',5,61,34,3,BRASS)
 rect('scripted',1,65,42,2,HAZ)
 rect('scripted',-7,67,58,3,SCORE)
 for xx in (-9,48):
  for yy in (9,29,49,60):rect('scripted',xx,yy,4,3,COPPER)
 # one asymmetric compact lock housing on frame edge, not a live trigger
 pin=-10 if i%2==0 else 49
 rect('scripted',pin,39,7,12,SCORE);rect('scripted',pin+1,40,5,4,BRASS)
 rect('scripted',pin+2,46,2,2,AMBER)

counts={};ids={}
for layer in ('scripted','effects','background'):
 assert d['planes'][layer][:len(old['planes'][layer])]==old['planes'][layer]
 before=raster(old['planes'][layer]);after=raster(d['planes'][layer])
 count=0;per=[0]*len(zones)
 for i,(a,b) in enumerate(zip(before,after)):
  if a==b:continue
  y,x=divmod(i,W)
  ix=next((k for k,(x0,y0,x1,y1) in enumerate(zones) if x0<=x<x1 and y0<=y<y1),None)
  assert ix is not None,(layer,x,y)
  per[ix]+=1;count+=1
 counts[layer]=dict(changed_packed_cells=count,per_door=per,added_rectangles=len(d['planes'][layer])-len(old['planes'][layer]))
 ids[layer]=sum((a&65535)!=(b&65535) for a,b in zip(before,after))
assert all(p>500 for p in counts['scripted']['per_door']) and not counts['background']['changed_packed_cells']
assert all(d[k]==old[k] for k in old if k not in ('planes','id','title','about'))
d.update(id='sheet-hush-vault-r12',title='Hush Vault - Faceted Service Portals R12',about=d['about']+' R12 enriches seven existing service hatches with chamfered steel, brass jambs, recessed panel returns and amber thresholds on noncolliding Strata; the exact Play plane and prior mechanisms are unchanged.')
(R/'sheet-hush-vault-r12.play').write_bytes(c)
(R/'sheet-hush-vault-r12.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),changed_play_cells=0,native_play_bytes=len(raw),all_nonvisual_keys_identical=True,doors=[dict(anchor=list(a),zone=list(z),original_open_play_cells=44*69) for a,z in zip(doors,zones)],visual_source=counts,material_id_only_changes=ids,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
