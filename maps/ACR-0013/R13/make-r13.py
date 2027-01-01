from pathlib import Path
import sys,json,zlib,hashlib,math,array
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r12.json').read_bytes();c=(P/'sheet-hush-vault-r12.play').read_bytes()
assert git(j)=='ed32a5e93346444e528755f961044db9e95445df' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c)
assert len(raw)==6291456 and sha(raw)==d['play']['sha256']
f=lambda m,n=0:m|(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); AMBER=f(231,25)
# Broad turned ducts occupy rear corner niches, not the traversable Play aisle.
# Flatten smooth pipe cross sections into editable native material rectangles.
zones=[(25,828,332,1008),(1716,828,2023,1008)]
paths=[[(58,840),(58,925),(62,945),(74,962),(92,973),(117,978),(319,978)],[(1990,840),(1990,925),(1986,945),(1974,962),(1956,973),(1931,978),(1729,978)]]
def raster(rows):
 a=array.array('I',[0])*(W*H)
 for x,y,w,h,v in rows:
  b=array.array('I',[v])*w
  for yy in range(y,y+h):a[yy*W+x:yy*W+x+w]=b
 return a
def closest(x,y,pts):
 best=(1e9,0,0)
 u=0
 for (a,b),(c,e) in zip(pts,pts[1:]):
  dx,dy=c-a,e-b;l=math.hypot(dx,dy)
  t=max(0,min(1,((x-a)*dx+(y-b)*dy)/(l*l)))
  dist=math.hypot(x-a-t*dx,y-b-t*dy)
  side=((x-a-t*dx)*dy-(y-b-t*dy)*dx)/l
  if dist<best[0]:best=(dist,side,u+l*t)
  u+=l
 return best
for k,(zone,path) in enumerate(zip(zones,paths)):
 x0,y0,x1,y1=zone
 for y in range(y0,y1):
  runs=[];start=x0;past=0
  for x in range(x0,x1+1):
   v=0
   if x<x1 and raw[(y*W+x)*3:(y*W+x)*3+2]==b'\0\0':
    r,s,u=closest(x+.5,y+.5,path)
    if r<=28:
     if r>25:v=SOOT
     elif r>22:v=SCORE
     elif u%66<5:v=BRASS if r<20 else COPPER
     elif u%66<9:v=WELD
     elif abs(s)<5:v=STEEL
     elif (s if k==0 else -s)<-10:v=BRIGHT
     elif (s if k==0 else -s)>14:v=DARK
     else:v=STEEL
     # small bright rim and circumferential seams make near pipes distinct from wall behind
     if 24<r<26 and u%66<7:v=COPPER
   if v!=past:
    if past:runs.append([start,y,x-start,1,past])
    start=x;past=v
  d['planes']['scripted'].extend(runs)
counts={};ids={}
for layer in ('scripted','effects','background'):
 before=raster(old['planes'][layer]);after=raster(d['planes'][layer]);per=[0,0];n=0
 for i,(a,b) in enumerate(zip(before,after)):
  if a==b:continue
  y,x=divmod(i,W);ix=next((k for k,(x0,y0,x1,y1) in enumerate(zones) if x0<=x<x1 and y0<=y<y1),None)
  assert ix is not None and raw[i*3:i*3+2]==b'\0\0'
  per[ix]+=1;n+=1
 counts[layer]=dict(changed_packed_cells=n,per_zone=per,added_rectangles=len(d['planes'][layer])-len(old['planes'][layer]))
 ids[layer]=sum((a&65535)!=(b&65535) for a,b in zip(before,after))
assert all(p>1000 for p in counts['scripted']['per_zone'])
assert all(d[k]==old[k] for k in old if k not in ('planes','id','title','about'))
d.update(id='sheet-hush-vault-r13',title='Hush Vault - Recessed Transfer Ducts R13',about=d['about']+' R13 adds deep, turned, segmented transfer ducts with a contrasting round silhouette in the lower corner niches; they reside on noncolliding Scripted strata behind the preserved Play stairs.')
(R/'sheet-hush-vault-r13.play').write_bytes(c)
(R/'sheet-hush-vault-r13.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),changed_play_cells=0,native_play_bytes=len(raw),all_nonvisual_keys_identical=True,zones=zones,visual_source=counts,material_id_only_changes=ids,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


