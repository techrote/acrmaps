from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent
W,H=1536,768
old_path=D.parent/'R16/sheet-siltcrown-r16.json'
play_path=D.parent/'R16/sheet-siltcrown-r16.play'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes(1)+b).hexdigest()
old_bytes=old_path.read_bytes()
assert blob(old_bytes)=='4d7a5c6fc26f30275a8fc311bfef598e5b82c81f'
old=json.loads(old_bytes);compressed=play_path.read_bytes();raw=zlib.decompress(compressed)
assert blob(compressed)=='307e201663796949fa608426b599c80b5f9ec45e'
assert sha(raw)==old['play']['sha256']
d=json.loads(json.dumps(old));layer='scripted';prior=d['planes'][layer];blocked=bytearray(W*H)
for x,y,w,h,m in prior:
    for yy in range(y,y+h):blocked[yy*W+x:yy*W+x+w]=bytes([1])*w
for i in range(W*H):
    if raw[i*3:i*3+3]!=bytes(3):blocked[i]=1
paint={}
Z=(1060,325,430,105)
def box(x,y,w,h,m,f=0):
    assert Z[0]<=x<x+w<=Z[0]+Z[2] and Z[1]<=y<y+h<=Z[1]+Z[3],(x,y,w,h)
    value=m|f<<16
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            i=yy*W+xx
            if not blocked[i]:paint[i]=value
def beam(a,b,width=3,m=62,f=5):
    x0,y0=a;x1,y1=b;n=max(abs(x1-x0),abs(y1-y0),1)
    h=width//2
    for i in range(n+1):
        x=round(x0+(x1-x0)*i/n);y=round(y0+(y1-y0)*i/n);box(x-h,y-h,width,width,m,f)
# Sectioned long overhead crane rail, truss and cable guides, suspended from rear wall.
box(1110,340,372,5,62,5);box(1110,340,372,2,62,6)
box(1110,353,372,4,62,5);box(1110,353,372,1,62,7)
for x in range(1111,1470,30):
    beam((x,345),(x+13,352),2,62,6)
    beam((x+13,352),(x+26,345),2,62,5)
for x in (1115,1202,1368,1474):
    box(x,328,6,30,58,1);box(x+1,329,2,29,62,6)
    box(x-5,329,16,3,119,49)
# Carriage with visible guide rollers, cable drums, two suspension lines.
box(1240,348,55,21,58,1);box(1243,349,49,4,62,6)
for x in (1247,1284):
    box(x,354,6,7,53,47)
box(1251,366,33,6,62,5);box(1255,368,25,3,119,49)
for x in (1257,1278):box(x,372,2,28,62,7)
# Narrow spreader and visibly open containment basket. No physical collision claim.
box(1246,398,45,4,62,6)
beam((1247,402),(1237,414),2,62,5);beam((1290,402),(1300,414),2,62,5)
box(1234,414,71,4,62,5);box(1234,418,4,9,62,6);box(1301,418,4,9,62,6)
for x in range(1241,1300,10):box(x,419,2,8,62,7)
box(1234,426,71,3,62,6)
# Receiver guides, counterweight and end-stop markings.
for x in (1130,1450):
    box(x,358,9,60,58,1);box(x+2,360,2,57,62,6)
    for y in range(365,413,10):box(x-3,y,15,2,62,5)
    box(x-5,418,20,4,62,6)
for x in (1117,1470):box(x,349,9,7,119,49)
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
    out.extend(r for k,r in active.items() if k not in next_active)
    active=next_active
out.extend(active.values())
assert len(paint)>1000 and sum(r[2]*r[3] for r in out)==len(paint)
d['planes'][layer].extend(out)
assert all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items())
assert all(d[k]==old[k] for k in ['actors','route','lights','lighting','looks','extent','rides','play'])
d.update(id='sheet-siltcrown-r17',title='Silt Crown - Suspended Sampling Gantry R17',about=d['about']+' R17: the formerly open eastern service bay is bridged with a rear overhead rail, carriage with paired support lines and open sampling basket, end stanchions and visible guide rollers. Editable rear architectural scenery only; not an operative crane or new player platform.')
(D/'sheet-siltcrown-r17.play').write_bytes(compressed)
(D/'sheet-siltcrown-r17.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'parent_recipe_git_blob':blob(old_bytes),'parent_play_git_blob':blob(compressed),'changed_play_cells':0,'added_scripted_cells':len(paint),'added_scripted_rectangles':len(out),'previous_scripted_cells_preserved':True,'prior_layer_rectangles_preserved':True,'existing_lights_and_routes_preserved':True,'new_bounds':[min(i%W for i in paint),min(i//W for i in paint),max(i%W for i in paint),max(i//W for i in paint)],'materials':dict(collections.Counter(str(v) for v in paint.values())),'native_qualified':False,'vulkan_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)

