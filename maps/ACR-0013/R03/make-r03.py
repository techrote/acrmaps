"""Hush Vault R03: independent lower-east damper gallery, source-only native authoring."""
from pathlib import Path
import json,zlib,struct,hashlib,math,sys
R=Path(__file__).resolve().parent
P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else (R if (R/'sheet-hush-vault-r02.json').exists() else R.parent/'R02')
W,H=2048,1024
d=json.loads((P/'sheet-hush-vault-r02.json').read_text(encoding='utf-8-sig'))
raw=zlib.decompress((P/'sheet-hush-vault-r02.play').read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert d['version']==2 and d['extent']==[W,H] and len(raw)==W*H*3
assert sha(raw)==d['play']['sha256']=='0803e36aee336b28e3f93727d9f7c14a80e48155c5274318529a3679b89309c1'
A=(940,640,1800,938); M=bytearray(raw)
f=lambda m,n:m|(n<<16)
WALL=1; STEEL=62; HAZ=76
BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48)
DARK=f(40,17); SOOT=f(58,1); JADE=f(72,35); AMBER=f(231,25)
def rect(layer,x,y,w,h,v):
    x,y,w,h=map(int,(x,y,w,h))
    assert w>0 and h>0 and A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
    if layer=='play':
        b=struct.pack('<HB',v&65535,(v>>16)&255)*w
        for yy in range(y,y+h):
            off=(yy*W+x)*3;M[off:off+len(b)]=b
    else:d['planes'][layer].append([x,y,w,h,v])
def clipped(r):
    x,y,w,h,v=r;x2,y2=x+w,y+h
    a,b=max(x,A[0]),max(y,A[1]);c,e=min(x2,A[2]),min(y2,A[3])
    if a>=c or b>=e:return [r]
    return [[l,t,rr-l,bb-t,v] for l,t,rr,bb in [(x,y,x2,b),(x,e,x2,y2),(x,b,a,e),(c,b,x2,e)] if l<rr and t<bb]
for k,rows in d['planes'].items():d['planes'][k]=[piece for old in rows for piece in clipped(old)]
rect('play',940,640,860,298,0)
def line(layer,x,y,X,Y,width,v):
    n=max(abs(X-x),abs(Y-y),1)
    for j in range(0,n+1,max(1,width//2)):
        rect(layer,round(x+(X-x)*j/n),round(y+(Y-y)*j/n),width,width,v)
def deck(a,b,y):
    rect('play',a,y,b-a,11,WALL);rect('scripted',a,y,b-a,3,BRIGHT)
    rect('scripted',a,y+7,b-a,3,SCORE);rect('scripted',a,y-18,b-a,2,BRASS)
    for x in range(a+6,b-3,20):rect('scripted',x,y-18,2,17,BRASS)
def stairs(a,ya,b,yb):
    n=math.ceil(abs(b-a)/10)
    for j in range(n+1):
        x=round(a+(b-a)*j/n);y=round(ya+(yb-ya)*j/n)
        rect('play',x,y,12,8,WALL);rect('scripted',x,y,12,2,BRIGHT)
        if j%3==0:rect('scripted',x,y-17,2,16,BRASS)
    line('scripted',a,ya-18,b,yb-18,2,BRASS)
def portal(x,y,w,h):
    rect('scripted',x,y,w,h,WELD);rect('scripted',x+4,y+5,w-8,h-5,DARK)
    rect('scripted',x+5,y+3,w-10,3,AMBER);rect('scripted',x+2,y+8,2,h-8,BRIGHT)
    rect('scripted',x+w-4,y+8,2,h-8,BRASS)
def panel(x,y,w,h,kind):
    rect('background',x,y,w,h,SCORE);rect('scripted',x+3,y+3,w-6,h-6,WELD)
    rect('scripted',x+6,y+6,w-12,h-12,SOOT)
    if kind=='rib':
        for yy in range(y+10,y+h-8,9):rect('scripted',x+9,yy,w-18,3,BRIGHT)
    elif kind=='glass':
        rect('scripted',x+9,y+9,w-18,h-18,JADE)
        for xx in range(x+14,x+w-10,13):rect('effects',xx,y+10,2,h-20,BRIGHT)
    else:
        for xx in range(x+11,x+w-9,14):rect('scripted',xx,y+10,4,5,AMBER)
        rect('scripted',x+8,y+21,w-16,3,BRASS)
def tank(cx,y,w,h):
    # Rounded, layered rear silhouette. Not a second physical shutter.
    for yy in range(h):
        q=(yy+.5-h/2)/(h/2); ww=max(8,round(w*math.sqrt(max(0,1-q*q))));ww+=ww%2
        rect('scripted',cx-ww//2,y+yy,ww,1,WELD)
    rect('scripted',cx-w//2+10,y+h//3,w-20,h//3,JADE)
    rect('scripted',cx-w//2+6,y+h//3-5,w-12,4,BRASS)
    rect('scripted',cx-w//2+6,y+2*h//3+2,w-12,4,BRASS)
    rect('scripted',cx-6,y-8,12,8,COPPER)
# Distinct stepped room shells with dense vertical ribs and segmented copper pipes.
rect('background',940,640,860,298,DARK)
for x,y,w,h in [(944,644,160,125),(944,779,150,150),(1110,644,314,248),(1432,651,164,131),(1604,643,192,155),(1432,800,364,129)]:
    rect('background',x,y,w,h,STEEL);rect('background',x+4,y+4,w-8,h-8,SOOT)
    for xx in range(x+9,x+w-9,18):rect('background',xx,y+6,2,h-12,SCORE)
    rect('scripted',x,y,w,4,BRASS);rect('scripted',x,y,4,h,WELD);rect('scripted',x+w-4,y,4,h,WELD)
    for yy in range(y+12,y+h-10,46):rect('scripted',x+4,yy,5,4,BRASS)
# Real staggered walking-surface silhouettes (not a route qualification).
stairs(940,790,1037,744);deck(1049,1107,744)
stairs(950,821,1040,916);deck(1052,1800,916)
deck(1434,1520,838);stairs(1508,838,1601,782);deck(1613,1798,782)
stairs(1730,840,1786,916)
# Deliberately open portal through left buttress, and differentiated consoles.
rect('play',1096,774,9,37,WALL);rect('play',1096,865,9,51,WALL);portal(1087,811,27,54)
panel(952,654,66,75,'rib');panel(1023,650,74,49,'glass');portal(960,748,32,38)
panel(958,851,60,56,'switch');panel(1059,846,28,58,'rib')
# Gallery: physical foreground strip drops from fixed anchor join into a fixed cradle.
S=d['structures']
def region(i,box,fixed=True,**kw):S['regions'].append(dict(id=i,box=list(box),fixed=fixed,**kw))
crown=(1190,651,160,12);bracket=(1260,690,20,11);panelbox=(1205,715,130,12)
for i,b in [('damper-crown',crown),('damper-bracket',bracket)]:
    rect('play',*b,STEEL);region(i,b)
rect('scripted',1190,651,160,3,BRIGHT)
join=dict(id='damper-shutter-link',a=[1270,657],b=[1270,695],ma=STEEL,mb=STEEL,strength=40.)
S['joins'].append(join)
S['foreground'].append(dict(id='damper-slide',box=list(panelbox),material=STEEL,physical=True,joins=[join['id']],mass=1.2))
# Receiving ledges have real support, an open gap, and bottom catch far below.
deck(1160,1229,826);deck(1311,1380,826)
rect('play',1160,885,220,10,WALL);rect('scripted',1160,885,220,3,BRASS)
rect('play',1150,826,10,69,WALL);rect('play',1380,826,10,69,WALL)
# Visible rear guided shaft with open Play corridor and no duplicate shutter art.
for x in [1178,1358]:
    rect('background',x,672,8,140,SCORE);rect('scripted',x+2,672,2,140,BRASS)
for yy in range(680,805,22):
    rect('scripted',1146,yy,24,3,BRASS);rect('scripted',1370,yy,28,3,BRASS)
portal(1120,745,33,70);panel(1394,740,24,70,'switch')
# Right inspection platform remains a fixed native plate, contrasting new foreground.
fixed=(1622,727,130,12);rect('play',*fixed,STEEL);region('damper-fixed-inspection',fixed)
rect('scripted',1622,727,130,3,BRIGHT)
for x in [1612,1752]:
    b=(x,727,10,45);rect('play',*b,STEEL);region('inspection-foot-'+str(x),b)
panel(1439,661,147,68,'rib')
tank(1645,654,56,60);tank(1727,654,56,60)
portal(1446,778,32,59);panel(1500,851,90,53,'glass');panel(1630,834,72,62,'switch');panel(1713,841,50,55,'rib')
for x,y,X,Y in [(951,647,1090,647),(1105,653,1167,653),(1402,665,1419,690),(1437,790,1595,790),(1575,815,1686,815),(1690,815,1690,800),(1765,804,1790,804)]:
    line('background',x,y,X,Y,4,COPPER)
# Reuse one rear local lighting pool; preserve all R02 lighting and upper pools.
for l in d['lights']:
    if l['name']=='deck-pool-1805-944':
        l.update(name='damper-gallery',at=[1270,670],reach=245.,spread=72.,strength=2.5,colour='ffe8b5',shadows=True)
# Static exactness, empty destination, intact receiver and old regional controls.
def mat(x,y):return struct.unpack_from('<H',M,(y*W+x)*3)[0]
for yy in range(H):
    base=yy*W*3
    if A[1]<=yy<A[3]:
        assert raw[base:base+A[0]*3]==M[base:base+A[0]*3]
        assert raw[base+A[2]*3:base+W*3]==M[base+A[2]*3:base+W*3]
    else:assert raw[base:base+W*3]==M[base:base+W*3]
assert mat(*join['a'])==STEEL and mat(*join['b'])==STEEL and mat(1270,676)==0
assert all(mat(x,y)==0 for x in range(1205,1335) for y in range(715,826))
assert all(mat(x,y)==WALL for x in list(range(1160,1229))+list(range(1311,1380)) for y in range(826,837))
assert all(mat(x,y)==0 for x in range(1229,1311) for y in range(826,837))
assert all(mat(x,y)==0 for x in range(1096,1105) for y in range(811,865))
assert all(mat(x,y)==STEEL for x in range(1622,1752) for y in range(727,739))
assert len(d['lights'])==12 and len(S['joins'])==7
ids=[v['id'] for k in ('regions','joins','foreground') for v in S[k]]
assert len(ids)==len(set(ids))
assert len(S['regions'])<=512 and len(S['joins'])<=256 and len(S['foreground'])<=128
assert all(0<=x<x+w<=W and 0<=y<y+h<=H for rows in d['planes'].values() for x,y,w,h,_ in rows)
out=bytes(M);digest=sha(out)
d.update(id='sheet-hush-vault-r03',title='Hush Vault - Damper Gallery R03',about='Lower-east stepped damper bay with one linked native foreground shutter and fixed receiving ledges; R02 retained outside local gallery.',play={'bytes':len(out),'sha256':digest})
R.joinpath('sheet-hush-vault-r03.play').write_bytes(zlib.compress(out,9))
R.joinpath('sheet-hush-vault-r03.json').write_text(json.dumps(d,separators=(',',':'))+'\n',encoding='utf-8')
receipt=dict(format='source-static-geometry-only',native_qualified=False,reference_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720',extent=[W,H],r02_plane_sha256=sha(raw),r03_plane_sha256=digest,annex_half_open=list(A),preserved_cells=W*H-(A[2]-A[0])*(A[3]-A[1]),shutter=panelbox,shutter_cells=130*12,join=join,cut=[1270,676],ledges=[[1160,826,69,11],[1311,826,69,11]],gap=[1229,826,82,11],fixed_plate=fixed,checks=['outside Gallery byte-identical','real fixed anchor endpoints and empty cut','empty Play destination and clear drop corridor','real lower ledges and gap','fixed inspection plate','open buttress portal','unique region/join/foreground identities and 12 lights'])
R.joinpath('receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
