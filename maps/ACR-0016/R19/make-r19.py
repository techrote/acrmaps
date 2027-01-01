from pathlib import Path
import json,zlib,hashlib,collections,math
D=Path(__file__).resolve().parent; W,H=1536,768
old_path=D.parent/'R18/sheet-siltcrown-r18.json'; play_path=D.parent/'R18/sheet-siltcrown-r18.play'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes(1)+b).hexdigest()
old_bytes=old_path.read_bytes()
assert blob(old_bytes)=='df71620f8c0f7a57702354eb644e882cf3800304'
old=json.loads(old_bytes); compressed=play_path.read_bytes(); raw=zlib.decompress(compressed)
assert blob(compressed)=='307e201663796949fa608426b599c80b5f9ec45e'
assert sha(raw)==old['play']['sha256']
d=json.loads(json.dumps(old)); layer='scripted'; prior=d['planes'][layer]; blocked=bytearray(W*H)
for x,y,w,h,m in prior:
 for yy in range(y,y+h):blocked[yy*W+x:yy*W+x+w]=bytes([1])*w
for i in range(W*H):
 if raw[i*3:i*3+3]!=bytes(3):blocked[i]=1
paint={}; Z=(1074,418,169,107)
def box(x,y,w,h,m,f=0):
 assert Z[0]<=x<x+w<=Z[0]+Z[2] and Z[1]<=y<y+h<=Z[1]+Z[3],(x,y,w,h)
 for yy in range(y,y+h):
  for xx in range(x,x+w):
   i=yy*W+xx
   if not blocked[i]:paint[i]=m|f<<16
def oval(cx,cy,rx,ry,m,f,inner=0):
 for y in range(cy-ry,cy+ry+1):
  for x in range(cx-rx,cx+rx+1):
   q=((x-cx)/rx)**2+((y-cy)/ry)**2
   if inner**2<=q<=1:box(x,y,1,1,m,f)
# Eastern sediment bay pressure-door recesses. Leave the actual central trough,
# ramp and native stock unchanged. Three offset rings evoke cast vessel ports
# rather than repeating the rail/gantry/manifold architecture.
for x,y in ((1088,464),(1206,448),(1208,505)):
 oval(x,y,13,17,58,1,.72)
 oval(x,y,11,15,62,6,.77)
 oval(x,y,7,10,62,7,.79)
 for dx,dy in ((0,-14),(0,14),(-10,0),(10,0)):
  box(x+dx-1,y+dy-1,3,3,119,49)
 box(x-3,y-2,7,4,62,5)
# Chamfered wall-recess borders with vertical rib tiles in unused areas.
for x,y,w,h in ((1101,420,91,22),(1100,504,90,18)):
 box(x+4,y,w-8,2,62,6); box(x+4,y+h-2,w-8,2,62,5)
 box(x,y+4,2,h-8,58,1); box(x+w-2,y+4,2,h-8,58,1)
 for off in range(8,w-7,9):
  box(x+off,y+4,5,h-8,62,7)
  box(x+off,y+4,1,h-8,119,49)
# Dark scroll-shaped cast ribs between the portholes in the right wall.
for x in (1223,1231,1239):
 box(x,469,3,30,58,1); box(x,471,1,26,62,6)
rows=collections.defaultdict(list)
for i,v in sorted(paint.items()):rows[i//W].append((i%W,v))
active={};out=[]
for y in range(H):
 runs=[]
 for x,v in rows[y]:
  if runs and runs[-1][0]+runs[-1][1]==x and runs[-1][2]==v:
   u,w,m=runs[-1];runs[-1]=(u,w+1,m)
  else:runs.append((x,1,v))
 next_active={}
 for k in runs:
  if k in active:r=active[k];r[3]+=1
  else:x,w,v=k;r=[x,y,w,1,v]
  next_active[k]=r
 out.extend(r for k,r in active.items() if k not in next_active);active=next_active
out.extend(active.values())
assert len(paint)>1200 and sum(r[2]*r[3] for r in out)==len(paint)
d['planes'][layer].extend(out)
assert all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items())
assert all(d[k]==old[k] for k in old if k not in ('id','title','about','planes'))
d.update(id='sheet-siltcrown-r19',title='Silt Crown - Cast Sediment Bay Recesses R19',about=d['about']+' R19: cast inspection-port rings, offset recessed wall rib tiles and rusted fittings beneath the eastern return bay. Editable rear scenery only; no new physical support, flow or route.')
(D/'sheet-siltcrown-r19.play').write_bytes(compressed)
(D/'sheet-siltcrown-r19.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'parent_recipe_git_blob':blob(old_bytes),'parent_play_git_blob':blob(compressed),'changed_play_cells':0,'added_scripted_cells':len(paint),'added_scripted_rectangles':len(out),'previous_scripted_cells_preserved':True,'prior_layer_rectangles_preserved':True,'existing_lights_and_routes_preserved':True,'new_bounds':[min(i%W for i in paint),min(i//W for i in paint),max(i%W for i in paint),max(i//W for i in paint)],'materials':dict(collections.Counter(str(v) for v in paint.values())),'native_qualified':False,'vulkan_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)
