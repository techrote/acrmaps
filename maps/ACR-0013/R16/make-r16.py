from pathlib import Path
import sys,json,zlib,hashlib,math,array
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r15.json').read_bytes();c=(P/'sheet-hush-vault-r15.play').read_bytes()
assert git(j)=='88e183b7a8cdd6462f1be221c959978ea2cae49a' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c)
assert len(raw)==6291456 and sha(raw)==d['play']['sha256']
f=lambda m,n=0:m|(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); AMBER=f(231,25)
zones=[(1050,248,1198,356),(1430,248,1590,354)]
def raster(rows):
 a=array.array('I',[0])*(W*H)
 for x,y,w,h,v in rows:
  b=array.array('I',[v])*w
  for yy in range(y,y+h):a[yy*W+x:yy*W+x+w]=b
 return a
prior=raster(old['planes']['scripted'])
def flywheel(x,y,box,k):
 x0,y0,x1,y1=box; X=x-x0; Y=y-y0; L=x1-x0; D=y1-y0
 U=X-L/2; V=Y-D/2
 v=0
 # Deep rear mounting panel with chamfered corners, visible structural shadow.
 if 10<=X<=L-11 and 7<=Y<=D-9 and (14<=X<=L-15 or 12<=Y<=D-14):
  v=SOOT if X in (10,L-11) or Y in (7,D-9) else DARK
  if X in (13,L-14) or Y in (10,D-12):v=SCORE
  if Y==11 and 15<X<L-16:v=WELD
 # Floor-supported brake frame, square bases and exposed fastener balls.
 if (17<=X<=31 or L-32<=X<=L-18) and D-31<=Y<=D-12:
  v=SOOT if Y>=D-14 else SCORE if Y>D-23 else STEEL
 if 14<=X<=L-15 and D-16<=Y<=D-12:v=SCORE if Y==D-13 else STEEL
 if (abs(X-24)<=2 or abs(X-(L-25))<=2) and Y in (D-19,D-20):v=BRASS
 # A thin stationary cross brace behind the moving-looking wheel.
 if abs(V)<=5 and 19<=X<L-19:v=WELD if V<-2 else SCORE
 # Distinct, asymmetric faceted brake jaws at wheel's outer rim.
 for cx in (19,L-20):
  if abs(X-cx)<=7 and abs(V)<=15-abs(X-cx)//2:
   v=SOOT if abs(X-cx)>=6 else COPPER if V>6 else BRASS if V<-5 else STEEL
   if abs(X-cx)<=3 and abs(V)<=2:v=BRIGHT
 # Sepia ring, radial spoke lattice and raised toroidal rim.
 rx,ry=(47,40) if k==0 else (54,39)
 r=math.hypot(U/rx,V/ry); angle=math.atan2(V/ry,U/rx)
 if r<=1.03:
  v=SOOT
  if .83<=r<=1.0:
   v=SOOT if r>=.97 else SCORE if V>12 else WELD if V<-10 else STEEL
   if .89<=r<=.93:v=BRASS if V<0 else COPPER
   if .94<=r<=.96 and V<0:v=BRIGHT
  elif .19<r<.83:
   # Two distinct phase arrangements, open spaces are retained by the deep mounting panel.
   if r<.78:v=DARK
   phase=((angle+(.04 if k==0 else .27))/(2*math.pi/(6 if k==0 else 7)))%1
   if min(phase,1-phase)<.052+.045*(1-r):
    v=STEEL if V>0 else WELD
    if min(phase,1-phase)<.025:v=SCORE if V>0 else BRIGHT
   if .77<=r<.83:v=COPPER if V>0 else SCORE
  else:
   v=BRASS if r>.13 else STEEL
   if r>.16 and V<0:v=BRIGHT
   if r<=.075:v=SOOT
   if r<=.035:v=WELD
  # Gold witness marks and isolated circular rivets at 8 discrete ring points.
  a=(angle/(math.pi/4))%1
  if .86<r<.90 and min(a,1-a)<.035:v=AMBER
 # Brake actuator brackets and copper return stubs, not another pipe or axial drum.
 if (13<=X<=20 or L-21<=X<=L-14) and 19<=Y<=D-36:
  if X in (17,L-18):v=COPPER
  elif Y in (21,D-38):v=WELD
  elif abs(V)<=5:v=STEEL
 return v
for k,zone in enumerate(zones):
 x0,y0,x1,y1=zone
 merged=[];active={}
 for y in range(y0,y1):
  runs=[];start=x0;past=0
  for x in range(x0,x1+1):
   v=0
   if x<x1 and raw[(y*W+x)*3:(y*W+x)*3+2]==b'\0\0' and prior[y*W+x]==0:v=flywheel(x,y,zone,k)
   if v!=past:
    if past:runs.append([start,y,x-start,1,past])
    start=x;past=v
  next_active={}
  for x,yy,w,h,v in runs:
   key=(x,w,v)
   if key in active and merged[active[key]][1]+merged[active[key]][3]==yy:
    idx=active[key];merged[idx][3]+=1
   else:
    idx=len(merged);merged.append([x,yy,w,h,v])
   next_active[key]=idx
  active=next_active
 d['planes']['scripted'].extend(merged)
counts={};ids={}
for layer in ('scripted','effects','background'):
 before=raster(old['planes'][layer]);after=raster(d['planes'][layer]);per=[0,0];n=0
 for i,(a,b) in enumerate(zip(before,after)):
  if a==b:continue
  y,x=divmod(i,W);ix=next((k for k,(x0,y0,x1,y1) in enumerate(zones) if x0<=x<x1 and y0<=y<y1),None)
  assert ix is not None and raw[i*3:i*3+2]==b'\0\0' and a==0
  per[ix]+=1;n+=1
 counts[layer]=dict(changed_packed_cells=n,per_zone=per,added_rectangles=len(d['planes'][layer])-len(old['planes'][layer]))
 ids[layer]=sum((a&65535)!=(b&65535) for a,b in zip(before,after))
assert all(n>3000 for n in counts['scripted']['per_zone'])
assert all(d[k]==old[k] for k in old if k not in ('planes','id','title','about'))
d.update(id='sheet-hush-vault-r16',title='Hush Vault - Flywheel Brake Gallery R16',about=d['about']+' R16 adds recessed flywheel brake assemblies with open radial spokes, round bronze rims and paired stationary brake jaws in the two vacant upper service bays. Decorative only, no Play changes.')
(R/'sheet-hush-vault-r16.play').write_bytes(c)
(R/'sheet-hush-vault-r16.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),changed_play_cells=0,native_play_bytes=len(raw),all_nonvisual_keys_identical=True,zones=zones,visual_source=counts,material_id_only_changes=ids,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

