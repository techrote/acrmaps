from pathlib import Path
import json,hashlib,zlib,math,collections
W=1536; H=768; root=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
p=root.parent/'R08'
raw=zlib.decompress((p/'sheet-siltcrown-r08.play').read_bytes())
old=json.loads((p/'sheet-siltcrown-r08.json').read_text(encoding='utf-8')); d=json.loads(json.dumps(old))
assert sha(raw)==old['play']['sha256']=='5a068dcab978e409208fcdd70c1219d008ea673491ea2a869fd355d31d4f0efb'
# All geometry lives on the editable non-Play rear planes and is clipped against the
# exact occupied Play plane. Preserve the actual silhouette, gates, fluid and clear passages.
count=collections.Counter()
touched=set()
def rect(x,y,w,h,m,f=0,layer='scripted'):
 assert 0<=x<x+w<=W and 0<=y<y+h<=H
 v=m|(f<<16)
 # combine unobstructed scanline runs vertically, never overwrite a functional Play cell
 active={}; rows=[]
 for yy in range(y,y+h):
  runs=[]; xx=x
  while xx<x+w:
   if raw[3*(yy*W+xx):3*(yy*W+xx)+3]!=bytes(3):
    xx+=1;continue
   l=xx
   while xx<x+w and raw[3*(yy*W+xx):3*(yy*W+xx)+3]==bytes(3):
    xx+=1
   runs.append((l,xx))
   count[layer]+=xx-l; touched.update((q,yy,layer) for q in range(l,xx))
  for k in list(active):
   if k not in runs:
    start=active.pop(k); rows.append([k[0],start,k[1]-k[0],yy-start,v])
  for k in runs:
   if k not in active:active[k]=yy
 for k,start in active.items():rows.append([k[0],start,k[1]-k[0],y+h-start,v])
 d['planes'][layer].extend(rows)
def line(x0,y0,x1,y1,t,m,f=0,layer='scripted'):
 n=max(abs(x1-x0),abs(y1-y0));last=None
 for i in range(n+1):
  x=round(x0+(x1-x0)*i/max(1,n)); y=round(y0+(y1-y0)*i/max(1,n))
  if (x,y)==last:continue
  rect(x,y,t,t,m,f,layer);last=(x,y)
def panel(x,y,w,h):
 rect(x,y,w,h,58,1,'background');rect(x+3,y+3,w-6,h-6,62,5,'background')
 rect(x+4,y+4,w-8,2,62,7)
 rect(x+4,y+h-6,w-8,2,62,6)
 rect(x+4,y+6,2,h-12,62,7);rect(x+w-6,y+6,2,h-12,62,6)
 for a in (x+7,x+w-10):
  for b in (y+7,y+h-10):rect(a,b,3,3,119,49)
def pipe_path(path,thick=9):
 for i in range(len(path)-1):
  (x,y),(xx,yy)=path[i:i+2]
  line(x,y,xx,yy,thick,58,1,'background')
  line(x+1,y+1,xx+1,yy+1,max(2,thick-2),62,5,'background')
  line(x+2,y+2,xx+2,yy+2,2,62,7,'background')
  # joint collars: near scripted 5px flanged fixtures
  if i!=len(path)-2:rect(xx-2,yy-2,thick+4,thick+4,62,6)
# Useful asymmetric rear utility risers and joined turn-down headers. They frame,
# rather than replace, the existing playable left slopes and the central vessels.
pipe_path([(112,22),(112,43),(225,43),(225,112),(302,112),(302,139)],7)
pipe_path([(31,264),(31,331),(126,331),(126,399),(160,399)],8)
pipe_path([(28,516),(28,545),(185,545),(185,581),(227,581)],7)
pipe_path([(484,34),(484,98),(467,98),(467,267),(482,267),(482,521),(469,521),(469,704)],8)
pipe_path([(1063,20),(1063,111),(1047,111),(1047,248),(1064,248),(1064,396),(1049,396),(1049,694)],8)
pipe_path([(1291,37),(1291,106),(1321,106),(1321,176),(1291,176),(1291,240)],8)
pipe_path([(1486,252),(1486,308),(1458,308),(1458,385),(1490,385),(1490,445)],7)
# Floor and wall detailing in the broad center voids, emphasizing the joining of
# the two ceramic basins. Diagonal gussets visibly meet the existing rear piers.
for (a,b,c,e) in [(505,181,570,238),(505,278,573,240),(1049,195,1002,244),(505,355,642,419),(505,506,635,451),(1048,346,1013,405),(1049,495,998,448)]:
 line(a,b,c,e,6,58,1,'background')
 line(a+2,b+2,c+2,e+2,2,62,6,'background')
# Exterior angular flanges echo the tessellated, reinforced asymmetric apron in the art.
# Place along the exterior, never the fluid surface or functional cell.
for left,top,right,tl,tr,floor in [(593,177,1000,770,806,285),(666,344,1030,852,888,475)]:
 for side,x0,x1 in [(-1,left,tl-12),(1,right,tr)]:
  for j in range(1,6):
   u=j/7; y=round(top+(floor-2-top)*u); x=round(x0+(x1-x0)*u)
   xo=x+side*27; yo=y+14
   line(x+side*13,y+2,xo,yo,3,62,7)
   rect(xo-3,yo-2,6,4,119,49)
# Service portals, shaped footings and grouped grating close to existing walkways.
# Nonphysical backplane only; apertures remain untouched Play.
for x,y,w,h in [(520,186,48,56),(523,248,52,41),(1016,88,28,62),(1015,258,31,42),(525,467,51,32),(1028,521,26,72),(1460,18,44,70),(1238,269,40,38),(1461,592,42,49)]:
 panel(x,y,w,h)
 rect(x+8,y+9,w-16,4,69,48)
 rect(x+10,y+15,w-20,h-29,40,17,'background')
 rect(x+11,y+h-13,w-22,3,62,7)
# Tall central wheel housings behind transfer machinery: separated depth from actual stock.
for x,y in [(708,303),(901,507),(741,684)]:
 panel(x,y,36,28)
 for j in range(4):rect(x+7+j*6,y+9,3,12,62,6)
# Small warm ceiling apertures / rail fixtures across formerly empty upper gallery.
for x,y,w in [(40,30,78),(261,60,48),(397,39,55),(524,18,90),(862,24,92),(1101,23,67),(1312,27,72),(1438,21,44),(544,309,45),(960,309,50),(777,691,85),(902,690,83),(1366,546,63)]:
 rect(x,y,w,5,62,6);rect(x+3,y+5,w-6,2,69,48)
# Keep original 12 lights and location, with warm/cool hierarchy and stronger broad ambient
# readability for subdued metal and connected corridors. No new dynamic simulation fixture.
# Normalize only newly authored rectangles into non-overlapping scanline runs.
for k in old['planes']:
 raster={}
 for x,y,w,h,v in d['planes'][k][len(old['planes'][k]):]:
  for yy in range(y,y+h):
   for xx in range(x,x+w):raster[yy*W+xx]=v
 active={}; rows=[]
 for y in range(H):
  runs=[];x=0
  while x<W:
   v=raster.get(y*W+x)
   if v is None:x+=1;continue
   l=x
   while x<W and raster.get(y*W+x)==v:x+=1
   runs.append((l,x,v))
  for r in list(active):
   if r not in runs:
    a=active.pop(r);rows.append([r[0],a,r[1]-r[0],y-a,r[2]])
  for r in runs:
   if r not in active:active[r]=y
 for r,a in active.items():rows.append([r[0],a,r[1]-r[0],H-a,r[2]])
 d['planes'][k]=old['planes'][k]+rows
d['lighting']['ambient']=0.46;d['lighting']['haze']=0.16;d['lighting']['bloom']=0.22;d['lighting']['shadow']=0.73
for i in [0,1,2,3,7,8,10,11]:
 d['lights'][i]['strength']=round(old['lights'][i]['strength']*1.24,3)
 d['lights'][i]['reach']=min(220,old['lights'][i]['reach']+16)
 d['lights'][i]['spread']=min(75,old['lights'][i]['spread']+10)
for i in [4,5,6,9]:d['lights'][i]['soft']=0.38
d['id']='sheet-siltcrown-r09';d['title']='Silt Crown - Connected Gallery Polish R09'
d['about']=old['about']+' R09 rear architectural treatment only: connected utility risers, angular flange brackets, framed service portals and balanced warm/cool lighting; no Play or reaction edits.'
for k in old['planes']:assert d['planes'][k][:len(old['planes'][k])]==old['planes'][k]
assert d['play']==old['play'] and d['actors']==old['actors'] and d['route']==old['route']
(root/'sheet-siltcrown-r09.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(root/'sheet-siltcrown-r09.play').write_bytes((p/'sheet-siltcrown-r08.play').read_bytes())
s={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'compressed_play_exact':True,'play_cells_changed':0,'all_prior_layer_rectangles_preserved':True,'added_layer_rectangles':{k:len(d['planes'][k])-len(old['planes'][k]) for k in d['planes']},'unique_rear_cells_authored':{k:sum(1 for x,y,l in touched if l==k) for k in old['planes']},'added_rear_cells_overlap_play':0,'actor_route_unchanged':True,'old_light_positions_preserved':True,'native_qualified':False,'vulkan_qualified':False}
(root/'receipt-static.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(s))
