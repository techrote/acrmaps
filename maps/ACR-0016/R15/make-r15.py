from pathlib import Path
import json,zlib,hashlib,collections
D=Path(__file__).resolve().parent
W,H=1536,768
old_path=D.parent/'R14/sheet-siltcrown-r14.json'
play_path=D.parent/'R14/sheet-siltcrown-r14.play'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes(1)+b).hexdigest()
old_bytes=old_path.read_bytes()
assert blob(old_bytes)=='228e3e467412a8920be2e25596bc8bc67cf04d45'
old=json.loads(old_bytes);compressed=play_path.read_bytes();raw=zlib.decompress(compressed)
assert blob(compressed)=='0130de4854388bf60c038cad313fa0a856bead6f'
assert sha(raw)==old['play']['sha256']=='8c41bc2187dc1110f37b1a1fe2748b4e5c99837de5f01aa1e196bb11d7c1ae22'
d=json.loads(json.dumps(old));layer='scripted';prior=d['planes'][layer];blocked=bytearray(W*H)
for x,y,w,h,m in prior:
    for yy in range(y,y+h):blocked[yy*W+x:yy*W+x+w]=bytes([1])*w
for i in range(W*H):
    if raw[i*3:i*3+3]!=bytes(3):blocked[i]=1
# New motifs share a local authored raster. Earlier authored scripted and Play
# cells are locked out, so no feature is painted over. Later new motifs can
# detail earlier new material just as a layer artist would.
paint={}
Z=(590,158,455,544)
def box(x,y,w,h,m,f=0):
    assert 590<=x<x+w<=1045 and 158<=y<y+h<=702,(x,y,w,h)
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
def platform(x0,x1,y,rail=True):
    # Steel inverted web, narrower bright edge, closely spaced handrail posts.
    box(x0,y,x1-x0,7,62,5);box(x0,y,x1-x0,2,62,6)
    for x in range(x0+5,x1-3,18):
        box(x,y+3,3,6,53,47)
        if rail:box(x,y-12,2,12,62,7)
    if rail:box(x0,y-13,x1-x0,2,62,6)
def post(x,y0,y1):
    box(x,y0,6,y1-y0,58,1);box(x+1,y0,2,y1-y0,62,6)
    for y in range(y0+7,y1-3,19):box(x-2,y,10,3,62,7)
def flange(x,y):
    box(x-7,y-4,14,8,62,5);box(x-5,y-3,10,2,62,6)
    box(x-5,y+1,3,2,119,49);box(x+3,y+1,3,2,119,49)
def stair(x0,y0,x1,y1):
    # Four-cell descent/ascent along a distinct footfall line, rear only.
    n=max(abs(y1-y0)//5,1)
    for k in range(n+1):
        x=round(x0+(x1-x0)*k/n);y=round(y0+(y1-y0)*k/n)
        box(x-4,y,10,3,62,6);box(x-4,y+3,10,3,62,5)
    beam((x0,y0-12),(x1,y1-12),2,62,7)
    for k in range(0,n+1,3):
        x=round(x0+(x1-x0)*k/n);y=round(y0+(y1-y0)*k/n)
        box(x,y-10,2,10,62,7)
# Under-bowl receiver bridge: a framed transverse maintenance catwalk,
# with inspection void below and triangular brackets supporting the deck.
platform(616,965,325)
for x,y0 in [(624,285),(697,304),(861,304),(951,285)]:
    post(x,y0,345);flange(x+3,325)
for a,b in [((624,333),(658,351)),((694,333),(660,351)),((862,333),(896,351)),((951,333),(918,351))]:
    beam(a,b,3,62,5)
for x in [645,733,826,921]:
    box(x,316,10,3,119,49)
# Left access from upper inspection shelf to lower service landing:
# pair of short zig-zag stair ribbons, separating working bowls from the shaft.
platform(596,660,250)
stair(604,250,651,288);platform(625,663,294)
stair(652,294,612,325)
post(598,239,329);flange(601,250);flange(601,325)
# Lower catch's auxiliary service gantry occupies the empty western flank,
# connects to the old glaze jacket at the next level and visibly returns to
# the base; no new traversable Play, actor, or collision claim.
platform(645,789,502)
for x in (650,776):post(x,502,560);flange(x+3,502)
beam((652,509),(687,541),3,62,5);beam((776,509),(742,541),3,62,5)
stair(658,503,715,552);platform(691,741,557);stair(719,557,665,607);platform(646,717,613)
post(650,500,617);flange(653,557);flange(653,613)
# Continuous narrow utility column linking upper and lower side galleries,
# alternating flanges and small wall-mounted amber inspection lamps.
for x in (1017,1025):
    box(x,163,3,485,53,47)
for y in range(170,640,28):flange(1022,y)
for y in (205,325,502,613):box(1008,y,13,4,119,49)
# Convert to deterministic row runs and vertically merge identical spans.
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
        if k in active:
            r=active[k];r[3]+=1
        else:
            x,w,v=k;r=[x,y,w,1,v]
        next_active[k]=r
    out.extend(r for k,r in active.items() if k not in next_active)
    active=next_active
out.extend(active.values())
assert len(paint)>2800 and len(out)<3000
assert sum(r[2]*r[3] for r in out)==len(paint)
d['planes'][layer].extend(out)
assert all(d['planes'][k][:len(v)]==v for k,v in old['planes'].items())
assert all(d[k]==old[k] for k in ['actors','route','lights','lighting','looks','extent','rides','play'])
d.update(id='sheet-siltcrown-r15',title='Silt Crown - Bowl Service Galleries R15',about=d['about']+' R15: a connected rear steel service bridge beneath the first bowl, paired stair ribbons and lower catch gantries, and a continuous flanged utility riser. These architectural fixtures are editable scripted rear materials only; no newly traversable platform or operating mechanism is asserted.')
(D/'sheet-siltcrown-r15.play').write_bytes(compressed)
(D/'sheet-siltcrown-r15.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
# Native capture ROIs cover the actual new regions, and exact added bytes can
# be reconstructed independently from the new recipe.
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'parent_recipe_git_blob':blob(old_bytes),'parent_play_git_blob':blob(compressed),'changed_play_cells':0,'added_scripted_cells':len(paint),'added_scripted_rectangles':len(out),'previous_scripted_cells_preserved':True,'prior_layer_rectangles_preserved':True,'existing_lights_and_routes_preserved':True,'new_bounds':[min(i%W for i in paint),min(i//W for i in paint),max(i%W for i in paint),max(i//W for i in paint)],'materials':dict(collections.Counter(str(v) for v in paint.values())),'native_qualified':False,'vulkan_qualified':False}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(receipt)
