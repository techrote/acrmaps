"""Additive Hush Vault R02 source authoring. Native format 2, no engine edits."""
from pathlib import Path
import json, zlib, struct, hashlib, math, sys
from collections import Counter, deque
R = Path(__file__).resolve().parent
P = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent
W,H=2048,1024
orig=json.loads((P/'sheet-hush-vault-r01.json').read_text(encoding='utf-8'))
raw=zlib.decompress((P/'sheet-hush-vault-r01.play').read_bytes())
sha=lambda b: hashlib.sha256(b).hexdigest()
assert orig['version']==2 and orig['extent']==[W,H] and len(raw)==W*H*3
assert sha(raw)==orig['play']['sha256']=='240432aeb543a734841bde5675629afef705c6d8452cfdd9bc9dc92d033086b3'
d=orig; M=bytearray(raw)
# Rebuild only this annex, preserving every other Play cell, region and join.
A=(240,640,940,938)
def f(m,n):return m|(n<<16)
WALL=1; STEEL=62; TIMBER=46; PAINTED=63; HAZ=76; WHITE=80
BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48)
DARK=f(40,17); SOOT=f(58,1); JADE=f(72,35); AMBER=f(231,25)
def rect(layer,x,y,w,h,v):
    x,y,w,h=map(int,(x,y,w,h))
    assert w>0 and h>0 and A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
    if layer=='play':
        b=struct.pack('<HB',v&65535,(v>>16)&255)*w
        for yy in range(y,y+h):
            off=(yy*W+x)*3; M[off:off+len(b)]=b
    else:d['planes'][layer].append([x,y,w,h,v])
# Clip prior rear art exactly to the changed annex; original layer order outside stays.
def clipped(r):
    x,y,w,h,v=r; x2,y2=x+w,y+h
    ix1,iy1=max(x,A[0]),max(y,A[1]);ix2,iy2=min(x2,A[2]),min(y2,A[3])
    if ix1>=ix2 or iy1>=iy2:return [r]
    pieces=[(x,y,x2,iy1),(x,iy2,x2,y2),(x,iy1,ix1,iy2),(ix2,iy1,x2,iy2)]
    return [[l,t,b-l,c-t,v] for l,t,b,c in pieces if l<b and t<c]
for k,rows in d['planes'].items():
    d['planes'][k]=[part for old in rows for part in clipped(old)]
rect('play',A[0],A[1],A[2]-A[0],A[3]-A[1],0)
def line(layer,x1,y1,x2,y2,width,v):
    n=max(abs(x2-x1),abs(y2-y1),1)
    for j in range(0,n+1,max(1,width//2)):
        x=round(x1+(x2-x1)*j/n); y=round(y1+(y2-y1)*j/n)
        rect(layer,x,y,width,width,v)
def deck(a,b,y):
    rect('play',a,y,b-a,11,WALL)
    rect('scripted',a,y,b-a,3,BRIGHT)
    rect('scripted',a,y+6,b-a,5,SCORE)
    rect('scripted',a,y-18,b-a,2,BRASS)
    for x in range(a+8,b-4,25):rect('scripted',x,y-18,2,17,BRASS)
def stairs(a,ya,b,yb):
    # adjacent overlapping actual tread stamps; rail and soffit separate.
    n=math.ceil(abs(b-a)/10)
    for j in range(n+1):
        x=round(a+(b-a)*j/n);y=round(ya+(yb-ya)*j/n)
        rect('play',x,y,12,8,WALL);rect('scripted',x,y,12,2,BRIGHT)
        if j%3==0:rect('scripted',x,y-18,2,17,BRASS)
    line('scripted',a,ya-19,b,yb-19,2,BRASS)
def panel(x,y,w,h,kind):
    rect('background',x,y,w,h,SCORE)
    rect('scripted',x+3,y+3,w-6,h-6,WELD)
    rect('scripted',x+6,y+6,w-12,h-12,SOOT)
    if kind=='rib':
        for yy in range(y+10,y+h-9,10):rect('scripted',x+8,yy,w-16,2,BRIGHT)
    elif kind=='glass':
        rect('scripted',x+10,y+10,w-20,h-20,JADE)
        for xx in range(x+15,x+w-11,17):rect('effects',xx,y+12,2,h-24,BRIGHT)
    else:
        for xx in range(x+11,x+w-12,14):rect('scripted',xx,y+10,4,6,AMBER)
        rect('scripted',x+8,y+22,w-16,3,BRASS)
    for xx in (x+6,x+w-10):
        for yy in (y+6,y+h-10):rect('scripted',xx,yy,4,4,BRASS)
def portal(x,y,w,h):
    rect('scripted',x,y,w,h,WELD);rect('scripted',x+5,y+5,w-10,h-5,DARK)
    rect('scripted',x+5,y+3,w-10,3,AMBER)
    rect('scripted',x+2,y+8,2,h-8,BRIGHT);rect('scripted',x+w-4,y+8,2,h-8,BRASS)
# Recessed high roof, lower service trench. Keep tall bay visually darker behind actual steel.
rect('background',240,640,700,298,DARK)
for x,y,w,h in [(242,642,184,117),(242,769,173,150),(435,642,212,237),(669,652,218,240),(894,642,44,288)]:
    rect('background',x,y,w,h,STEEL)
    rect('background',x+4,y+4,w-8,h-8,SOOT)
    for xx in range(x+10,x+w-9,22):rect('background',xx,y+7,2,h-14,SCORE)
    rect('scripted',x,y,w,3,BRASS)
    rect('scripted',x,y,3,h,WELD);rect('scripted',x+w-3,y,3,h,WELD)
# Left offset landing climbs from the old floor. Separate descent to shared lower deck.
deck(240,300,790);stairs(288,790,389,744);deck(390,438,744)
stairs(252,818,365,916);deck(365,940,916)
stairs(825,916,925,790);deck(925,940,790)
# One deliberate portal through left-side play buttress, rather than closed decorative arch.
rect('play',416,758,11,49,WALL);rect('play',416,870,11,46,WALL)
portal(408,807,27,63)
# dense left consoles; distinguish tall window, coil bench, and dark vertical shutters.
panel(248,653,62,96,'rib');panel(321,660,89,58,'glass');portal(251,752,34,38)
panel(250,845,73,67,'switch');panel(350,824,50,62,'rib')
for a,b,c,e in [(256,647,401,647),(401,647,418,666),(241,801,284,801),(710,898,809,898)]:
    line('background',a,b,c,e,5,COPPER)
# Real independent weight bays. Same relative drop witness geometry, distinct y offsets.
S=d['structures']; added=[]
def region(i,box,fixed,**kw):S['regions'].append(dict(id=i,box=list(box),fixed=fixed,**kw))
for tag,cx,cy,threshold in [('screen-drop',545,684,55.),('held-reference',773,706,260.)]:
    # Support crown and teardrop are actual Play steel. Single join has real occupied endpoints.
    crown=(cx-77,cy-37,154,12); rect('play',*crown,STEEL)
    region(tag+'-crown',crown,True)
    rect('scripted',cx-77,cy-37,154,3,BRIGHT)
    # No static foreground silhouette over moving body; actual Play teardrop.
    widths=[]
    for j in range(54):
        t=j/53
        # shoulder-to-rounded bulb, wide bottom taper leaves single contiguous mass.
        ww=max(12,round(78*math.sin(math.pi*(.12+.88*t))**.65*(.72+.28*t)))
        ww+=ww%2; widths.append(ww)
        rect('play',cx-ww//2,cy+j,ww,1,STEEL)
    weight=(cx-42,cy,84,54)
    region(tag+'-weight',weight,False,strength=10.)
    join=dict(id=tag+'-join',a=[cx,cy-29],b=[cx,cy+2],ma=STEEL,mb=STEEL,strength=40.)
    S['joins'].append(join)
    # One nonphysical vane tied to actual join, no extra decorative rigid body.
    S['foreground'].append(dict(id=tag+'-vane',box=[cx-24,cy-18,48,7],material=HAZ,physical=False,joins=[join['id']]))
    # Catch plane contains actual Oak Timber and fixed sockets. Weak-vs-strong independent region.
    floor_y=cy+126; catch=(cx-65,floor_y,130,8)
    rect('play',*catch,TIMBER)
    region(tag+'-catch',catch,False,bending=.025,impact_threshold=threshold)
    for sign in (-1,1):
        sx=cx+sign*65-(12 if sign<0 else 0)
        socket=(sx,floor_y-8,12,24);rect('play',*socket,STEEL);region(tag+f'-socket-{sign}',socket,True,bending=.025)
    # Fixed lower sump floor and walls confine local fragments; no fragile global deck.
    rect('play',cx-80,floor_y+42,160,10,WALL)
    rect('play',cx-80,floor_y+18,8,24,WALL);rect('play',cx+72,floor_y+18,8,24,WALL)
    rect('scripted',cx-80,floor_y+42,160,3,BRIGHT)
    # Static guard framing is behind the z plane, not a second physical weight.
    for side in (-1,1):
        xx=cx+side*89
        rect('background',xx,cy-23,7,148,SCORE);rect('scripted',xx+2,cy-23,2,148,BRASS)
    panel(cx-72,cy+74,28,42,'glass')
    for q in range(4):rect('scripted',cx+44,cy+68+8*q,24,3,BRASS)
    added.append(dict(tag=tag,center=[cx,cy],crown=crown,weight=weight,body_cells=sum(widths),join=join['id'],cut=[cx,cy-21],catch=catch,initial_catch=130*8,threshold=threshold))
# Explicit use existing light schema. Move two old local pools to target the actual masses.
for l in d['lights']:
    if l['name']=='deck-pool-630-626':
        l.update(name='annex-released-weight',at=[545,661],reach=210.,spread=68.,strength=2.4,colour='ffe0ad',shadows=True)
    if l['name']=='deck-pool-220-790':
        l.update(name='annex-held-reference',at=[773,683],reach=210.,spread=68.,strength=2.25,colour='d2eee3',shadows=True)
# Static proof: no modifications outside rectangle, shape exactly connected and separate,
# interior join points steel, both catch spans actual timber, distinct clear fall path.
def mat(x,y):return struct.unpack_from('<H',M,(y*W+x)*3)[0]
for yy in range(H):
    base=yy*W*3
    if A[1]<=yy<A[3]:
        assert raw[base:base+A[0]*3]==M[base:base+A[0]*3]
        assert raw[base+A[2]*3:base+W*3]==M[base+A[2]*3:base+W*3]
    else:assert raw[base:base+W*3]==M[base:base+W*3]
for a in added:
    x,y,w,h=a['weight']
    cells={(i,j) for j in range(y,y+h) for i in range(x,x+w) if mat(i,j)==STEEL}
    assert len(cells)==a['body_cells']
    seed=next(iter(cells));seen={seed};q=deque([seed])
    while q:
        px,py=q.popleft()
        for v in [(px-1,py),(px+1,py),(px,py-1),(px,py+1)]:
            if v in cells and v not in seen:seen.add(v);q.append(v)
    assert seen==cells
    for ix,iy in cells:
        for vx,vy in [(ix-1,iy),(ix+1,iy),(ix,iy-1),(ix,iy+1)]:
            assert (vx,vy) in cells or mat(vx,vy)==0, (a['tag'],vx,vy,mat(vx,vy))
    j=next(j for j in S['joins'] if j['id']==a['join'])
    assert mat(*j['a'])==STEEL and mat(*j['b'])==STEEL and mat(*a['cut'])==0
    cx,cy=a['center'];fx,fy,fw,fh=a['catch']
    assert all(mat(xx,yy)==0 for xx in range(cx-42,cx+42) for yy in range(cy+54,fy))
    assert all(mat(xx,yy)==TIMBER for xx in range(fx,fx+fw) for yy in range(fy,fy+fh))
assert all(mat(x,y)==0 for x in range(416,427) for y in range(807,870))
assert all(mat(x,916)==WALL for x in range(365,940))
assert len(d['lights'])==12
for rows in d['planes'].values():
    assert all(0<=x<x+w<=W and 0<=y<y+h<=H for x,y,w,h,_ in rows)
ids=[v['id'] for k in ('regions','joins','foreground') for v in S[k]];assert len(ids)==len(set(ids))
assert len(S['regions'])<=512 and len(S['joins'])<=256 and len(S['foreground'])<=128
out=bytes(M); digest=sha(out)
d.update(id='sheet-hush-vault-r02',title='Hush Vault - Counterweight Annex R02',about='Single-tie suspended weights and local catch thresholds in the lower stepped annex. R01 upper hoists preserved. New annex not yet native qualified.',play={'bytes':len(out),'sha256':digest})
R.joinpath('sheet-hush-vault-r02.play').write_bytes(zlib.compress(out,9))
R.joinpath('sheet-hush-vault-r02.json').write_text(json.dumps(d,separators=(',',':'))+'\n',encoding='utf-8')
receipt=dict(format='source-static-geometry-only',native_qualified=False,reference_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720',extent=[W,H],r01_plane_sha256=sha(raw),r02_plane_sha256=digest,annex_half_open=list(A),preserved_cells=W*H-(A[2]-A[0])*(A[3]-A[1]),added=added,rectangles={k:len(v) for k,v in d['planes'].items()},lights=len(d['lights']),checks=['outside annex byte-identical','both real steel masses separately 4-connected with empty perimeter','join expected steel endpoints and empty cut point','clear vertical drop corridors','complete actual Oak Timber catch spans','lower passage through buttress and continuous service floor','native region/join/foreground IDs unique; bounded rectangles and 12 lights'],pending=['native load, sealed turns, single cut, actual foreground vane retirement and local steel body drop','weak impact floor loss with untouched reference and upper R01 stable','ordinary save/reopen and Again exact restoration','Vulkan render'])
R.joinpath('receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
