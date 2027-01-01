from pathlib import Path
import sys,json,zlib,hashlib,math,array
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r14.json').read_bytes();c=(P/'sheet-hush-vault-r14.play').read_bytes()
assert git(j)=='51549bcd22daf11f0bcfa84a02dcb8e9d93dce51' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c)
assert len(raw)==6291456 and sha(raw)==d['play']['sha256']
f=lambda m,n=0:m|(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); AMBER=f(231,25)
zones=[(1030,396,1218,452),(1390,396,1648,452)]
def raster(rows):
 a=array.array('I',[0])*(W*H)
 for x,y,w,h,v in rows:
  b=array.array('I',[v])*w
  for yy in range(y,y+h):a[yy*W+x:yy*W+x+w]=b
 return a
def drive(x,y,box):
 x0,y0,x1,y1=box; X=x-x0; Y=y-(y0+y1)//2; L=x1-x0
 v=0
 # Shallow dark machine pocket, subtle cut corners rather than full-panel fill.
 if 4<=X<=L-5 and abs(Y)<=24 and (abs(Y)<20 or 9<=X<=L-10):
  v=SOOT if abs(Y)>=22 or X in (4,L-5) else DARK
 # Recessed chassis feet fixed to deck, behind shafts.
 if 14<=X<=L-15 and 19<=Y<=23:v=SCORE if Y==23 else STEEL
 if (18<=X<=32 or L-33<=X<=L-19) and 11<=Y<=20:v=SCORE if Y>17 else WELD
 # Continuous exposed shaft across both mounting blocks.
 if 7<=X<=L-8 and abs(Y)<=5:v=BRIGHT if Y<-2 else STEEL if Y<2 else SCORE
 # Twin stepped bearings, visible semicircular outlines.
 for cx in (22,L-23):
  r=math.sqrt(((X-cx)/13)**2+(Y/15)**2)
  if r<=1:
   v=SOOT if r>.92 else COPPER if r>.75 else STEEL if Y<0 else SCORE
   if r<.42:v=BRASS if Y<=0 else COPPER
 # Main cylindrical housing and longitudinal louver ribs.
 a,b=44,L-45
 if a<=X<=b and abs(Y)<=17:
  v=SOOT if abs(Y)>=16 else SCORE if Y>9 else STEEL if Y>1 else WELD if Y<-8 else STEEL
  if (X-a)%11 in (0,1,2) and abs(Y)<15:v=BRIGHT if Y<-5 else SCORE
  elif (X-a)%11 in (3,4) and abs(Y)<15:v=WELD if Y<1 else STEEL
  if Y==-14:v=BRIGHT
  if Y==13:v=SOOT
 # End rings have a stepped silhouette and exact left/right highlights.
 for cx in (a,b):
  if abs(X-cx)<=7 and abs(Y)<=20- max(0,abs(X-cx)-4):
   v=SOOT if abs(Y)>=19 or abs(X-cx)==7 else SCORE if Y>10 else WELD if Y< -9 else STEEL
   if abs(X-cx)<=2 and abs(Y)<18:v=BRASS if Y<5 else COPPER
 # Small sight tubes and top fasteners, not emissive gameplay materials.
 if a+12<=X<=b-12 and Y in (-22,-21):v=COPPER
 if a+10<=X<=b-10 and (X-a)%33 in (0,1,2,3) and -24<=Y<=-19:v=WELD
 return v
for zone in zones:
 x0,y0,x1,y1=zone
 for y in range(y0,y1):
  runs=[];start=x0;past=0
  for x in range(x0,x1+1):
   v=0
   if x<x1 and raw[(y*W+x)*3:(y*W+x)*3+2]==b'\0\0':v=drive(x,y,zone)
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
d.update(id='sheet-hush-vault-r15',title='Hush Vault - Transfer Drum Gallery R15',about=d['about']+' R15 introduces recessed ribbed axial transfer drums, with stepped bearing blocks, exposed shaft and copper/brass end rings beneath the central damper assemblies. Editable noncolliding rear architecture; Play preserved.')
(R/'sheet-hush-vault-r15.play').write_bytes(c)
(R/'sheet-hush-vault-r15.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),changed_play_cells=0,native_play_bytes=len(raw),all_nonvisual_keys_identical=True,zones=zones,visual_source=counts,material_id_only_changes=ids,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

