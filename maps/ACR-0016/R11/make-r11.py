from pathlib import Path
import json,zlib,hashlib,collections
R=Path(__file__).resolve().parent
W,H=1536,768
sha=lambda b:hashlib.sha256(b).hexdigest()
p=R.parent/'R10'
raw=zlib.decompress((p/'sheet-siltcrown-r10.play').read_bytes())
old=json.loads((p/'sheet-siltcrown-r10.json').read_text(encoding='utf8'))
assert sha(raw)==old['play']['sha256']=='2ad92dc2572171063df9ca5ac5f9c7ee615a9deaf89cad969a7e4aafdd06ec4c'
d=json.loads(json.dumps(old))
# Reface only the deep existing vessel shell, not its physical lip/interior or its
# existing near-plane braces/ladders. Preserve historical parent stamps in order.
base=[0]*(W*H)
for x,y,w,h,v in old['planes']['background']:
 for yy in range(y,y+h):base[yy*W+x:yy*W+x+w]=[v]*w
V=lambda m,f:m|(f<<16)
wall=V(58,2)
chosen={}
bounds=[(593,177,1000,770,806,285),(666,344,1030,852,888,475)]
for stage,(left,top,right,tl,tr,floor) in enumerate(bounds):
 for y in range(top+11,floor-9):
  f=(y-top)/(floor-top)
  a=round(left+(tl-20-left)*f)+17
  b=round(right+(tr+17-right)*f)-16
  r=(y-top-11)//19
  for x in range(a,b):
   i=y*W+x
   if base[i]!=wall:continue
   # Large staggered ceramic courses read as jacket panels rather than a
   # painted liquid; every course has dark joints, no flowing shapes.
   c=x+(r%2)*23
   if (y-top-11)%19<2 or c%46<2:
    v=V(62,5)
   elif (y-top-11)%19==2 or c%46==2:
    v=V(62,6)
   else:
    cell=(c//46+3*r+stage)%11
    if stage==0:
     # warm upper vessel lower worn ochre slabs with visible pale ceramic
     v=V(43,50) if f>0.50 and cell not in (0,5) else V(57,9) if cell%3==0 else V(70,59)
    else:
     # cooler lower vessel: pale panels transitioning to green glazed brick
     v=V(57,10) if f>0.48 and cell not in (0,4) else V(58,39) if f>0.48 or cell%4==0 else V(70,59)
   chosen[(x,y)]=v
# Compact exact same-value runs into bounded rear stamps.
active={};rectangles=[]
for y in range(H+1):
 runs=[];x=0
 while x<W:
  v=chosen.get((x,y))
  if v is None:x+=1;continue
  a=x;x+=1
  while x<W and chosen.get((x,y))==v:x+=1
  runs.append((a,x,v))
 for k in list(active):
  if k not in runs:
   top=active.pop(k);rectangles.append([k[0],top,k[1]-k[0],y-top,k[2]])
 for k in runs:
  if k not in active:active[k]=y
assert not active and len(chosen)>15000
d['planes']['background'].extend(rectangles)
d['id']='sheet-siltcrown-r11'; d['title']='Silt Crown - Glazed Metering Vessels R11'
d['about']+=' R11: staggered refractory jacket tiles and warm-to-cool glazing on the deep vessel rear planes, intentionally not simulated liquid or new collision geometry.'
assert all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items())
assert d['planes']['scripted']==old['planes']['scripted'] and d['planes']['effects']==old['planes']['effects']
assert d['play']==old['play']
(R/'sheet-siltcrown-r11.play').write_bytes((R.parent/'R10'/'sheet-siltcrown-r10.play').read_bytes())
(R/'sheet-siltcrown-r11.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'parent_play_file_sha256':sha((p/'sheet-siltcrown-r10.play').read_bytes()),'background_rectangles_appended':len(rectangles),'background_replaced_unique_cells':len(chosen),'background_existing_wall2_only':True,'background_material_counts':{str(k):v for k,v in collections.Counter(chosen.values()).items()},'prior_rectangles_retained':True,'native_qualified':False,'reference_image_sha256':'1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c'}
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
print(receipt)
