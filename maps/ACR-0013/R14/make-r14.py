from pathlib import Path
import sys,json,zlib,hashlib,math,array
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]); W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r13.json').read_bytes();c=(P/'sheet-hush-vault-r13.play').read_bytes()
assert git(j)=='960bb1956f90eb2bda3ede614acd0669a3efb913' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c)
assert len(raw)==6291456 and sha(raw)==d['play']['sha256']
f=lambda m,n=0:m|(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); AMBER=f(231,25)
# Two monumental rear suspension coil banks, scaled to the reference's
# gold springs and silver pedestals. Actual foreground Play is untouched.
zones=[(1157,672,1260,920),(1300,672,1403,920)]
def raster(rows):
 a=array.array('I',[0])*(W*H)
 for x,y,w,h,v in rows:
  b=array.array('I',[v])*w
  for yy in range(y,y+h):a[yy*W+x:yy*W+x+w]=b
 return a
def coil(x,y,cx):
 X=x-cx
 # dark recess and bevel under the mounting plates; preserve open walkway
 v=0
 if 702<=y<=882 and abs(X)<=44:v=SOOT if abs(X)>40 else DARK
 if 712<=y<=872 and abs(X)<=9:v=STEEL if X<-2 else SCORE
 # projected helix: alternating depth along the diagonal lobe
 for cy in range(731,858,21):
  rr=math.sqrt((X/39)**2+((y-cy-X*.105)/8.4)**2)
  if .51<=rr<=1.18:
   v=SOOT if rr>1.06 else COPPER if rr>.97 else BRASS
   if y<cy+X*.105-2 and rr<.98:v=AMBER
   if X< -22 and rr<.93:v=WELD
 # raised cap, foot and darker backing flange
 for a,b in [(695,714),(864,885)]:
  if a<=y<=b and abs(X)<=48:
   v=SOOT if abs(X)>44 else SCORE if y in (a,b) else WELD if y<a+4 else STEEL
   if a+7<=y<=b-5 and abs(abs(X)-34)<=2:v=BRASS
 if 680<=y<=694 and abs(X)<=13:v=STEEL if X<0 else SCORE
 if 886<=y<=902 and abs(X)<=22:v=BRASS if y<890 else STEEL
 return v
for zone in zones:
 x0,y0,x1,y1=zone;cx=(x0+x1)//2
 for y in range(y0,y1):
  runs=[];start=x0;past=0
  for x in range(x0,x1+1):
   v=0
   if x<x1 and raw[(y*W+x)*3:(y*W+x)*3+2]==b'\0\0':
    v=coil(x,y,cx)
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
assert all(p>1500 for p in counts['scripted']['per_zone'])
assert all(d[k]==old[k] for k in old if k not in ('planes','id','title','about'))
d.update(id='sheet-hush-vault-r14',title='Hush Vault - Twin Suspension Coil Gallery R14',about=d['about']+' R14 introduces twin recessed coil stacks in the lower central service gallery, with braced caps, mounting foot, nested helix silhouettes and alternating warm metallic relief; noncolliding Scripted architecture behind preserved Play.')
(R/'sheet-hush-vault-r14.play').write_bytes(c)
(R/'sheet-hush-vault-r14.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),changed_play_cells=0,native_play_bytes=len(raw),all_nonvisual_keys_identical=True,zones=zones,visual_source=counts,material_id_only_changes=ids,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

