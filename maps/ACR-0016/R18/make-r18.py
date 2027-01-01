from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent
W,H=1536,768
old_path=D.parent/'R17/sheet-siltcrown-r17.json'
play_path=D.parent/'R17/sheet-siltcrown-r17.play'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes(1)+b).hexdigest()
old_bytes=old_path.read_bytes()
assert blob(old_bytes)=='5474d104065d1bdfc31f2f0c0482dd04e8f8592b'
old=json.loads(old_bytes);compressed=play_path.read_bytes();raw=zlib.decompress(compressed)
assert blob(compressed)=='307e201663796949fa608426b599c80b5f9ec45e'
assert sha(raw)==old['play']['sha256']
d=json.loads(json.dumps(old));layer='scripted';prior=d['planes'][layer];blocked=bytearray(W*H)
for x,y,w,h,m in prior:
    for yy in range(y,y+h):blocked[yy*W+x:yy*W+x+w]=bytes([1])*w
for i in range(W*H):
    if raw[i*3:i*3+3]!=bytes(3):blocked[i]=1
paint={}
Z=(145,258,198,395)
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
# Return-side manifold and sight-glass architecture in the west stacked terraces.
# Pipes are visual rear geometry, never edit or obstruct physical Play.
# Backbone with broken-up flanged bands and contrasting oxidized supports.
box(173,265,9,382,58,1);box(176,265,4,382,62,6)
box(323,265,9,382,58,1);box(326,265,4,382,62,6)
for y in range(273,635,30):
    for x in (170,320):
        box(x,y,15,4,62,5);box(x+2,y,2,4,119,49)
# Three distinct local assemblies: stepped branches, open reducer/sight section, lower bypass.
for y,mid in ((280,248),(400,270),(520,231),(640,253)):
    box(176,y,154,5,62,5);box(179,y,145,2,62,6)
    for x in (192,310):
        box(x,y-5,5,15,58,1);box(x+1,y-3,3,11,119,49)
    # Pair of dark outlined flange blocks around the open bay.
    box(mid-17,y-8,9,20,58,1);box(mid+9,y-8,9,20,58,1)
    box(mid-15,y-7,5,18,62,7);box(mid+11,y-7,5,18,62,7)
    box(mid-8,y-8,17,3,62,6);box(mid-8,y+9,17,3,62,5)
    box(mid-5,y-5,2,14,62,7);box(mid+4,y-5,2,14,62,7)
# Lower return: nested, genuinely open negative-space bypass arc.
beam((181,530),(201,550),5,62,6);box(201,548,92,6,62,5);beam((293,551),(323,529),5,62,6)
for x in (205,238,270,291):box(x,544,4,14,119,49)
# Local brackets behind existing transfer terraces. No assistance to traversal.
for y in (285,405,525,645):
    for x in (158,334):
        beam((x, y), (x+7 if x==158 else x-7,y+6),2,62,7)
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
d.update(id='sheet-siltcrown-r18',title='Silt Crown - Terrace Return Manifolds R18',about=d['about']+' R18: four west terrace return-manifold branches, flanged vertical trunks, open inspection sections and a nested lower bypass. Editable rear architecture only; no new physical support, flow or route.')
(D/'sheet-siltcrown-r18.play').write_bytes(compressed)
(D/'sheet-siltcrown-r18.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'parent_recipe_git_blob':blob(old_bytes),'parent_play_git_blob':blob(compressed),'changed_play_cells':0,'added_scripted_cells':len(paint),'added_scripted_rectangles':len(out),'previous_scripted_cells_preserved':True,'prior_layer_rectangles_preserved':True,'existing_lights_and_routes_preserved':True,'new_bounds':[min(i%W for i in paint),min(i//W for i in paint),max(i%W for i in paint),max(i//W for i in paint)],'materials':dict(collections.Counter(str(v) for v in paint.values())),'native_qualified':False,'vulkan_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)


