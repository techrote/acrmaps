from pathlib import Path
import json, hashlib, struct,zlib,math,sys,random
from collections import Counter
# Hush Vault ACR-0013 R01. Native schema 2 independent exemplar.
# All authored decorative rectangles are editable native material stamps.
R=Path(__file__).resolve().parent
if len(sys.argv) != 2: raise SystemExit("Usage: make.py <godot-project>")
P=Path(sys.argv[1])
W,H=2048,1024
X,Y=944,96
M=bytearray(W*H*3)
planes={'scripted':[],'effects':[],'background':[]}
lights=[]
rng=random.Random(1301729)
def f(m,n): return m|(n<<16)
WALL=1; STEEL=f(62,5); BRIGHT=f(62,7); SCORE=f(62,6); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); DARK=f(40,17); SOOT=f(58,1); TEAL=f(63,43); JADE=f(72,35); WHITE=80; HAZ=76; AMBER=f(231,25)
def rect(layer,x,y,w,h,v):
    x,y,w,h=map(int,(x,y,w,h))
    if w<=0 or h<=0:return
    x1,y1=max(0,x),max(0,y);x2,y2=min(W,x+w),min(H,y+h)
    if x2<=x1 or y2<=y1:return
    if layer=='play':
        b=struct.pack('<HB',v&65535,(v>>16)&255)*(x2-x1)
        for yy in range(y1,y2):
            a=(yy*W+x1)*3;M[a:a+len(b)]=b
    else:planes[layer].append([x1,y1,x2-x1,y2-y1,v])
def line(layer,a,b,width,v):
    x1,y1=a;x2,y2=b
    n=max(abs(x1-x2),abs(y1-y2),1)
    for k in range(0,n+1,max(1,width//2)):
        t=k/n;rect(layer,round(x1+(x2-x1)*t)-width//2,round(y1+(y2-y1)*t)-width//2,width,width,v)
def poly(layer,pts,v):
    for yy in range(max(0,min(y for x,y in pts)),min(H,max(y for x,y in pts))+1,2):
        xs=[]
        for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
            if b<=yy<d or d<=yy<b:xs.append(a+(yy-b)*(c-a)/(d-b))
        for l,r in zip(sorted(xs)[::2],sorted(xs)[1::2]):rect(layer,int(l),yy,max(1,int(r-l)),2,v)
def light(label,x,y,colour='f9d098',aim=90,spread=65,reach=150,strength=2.0,shadow=True):
    lights.append(dict(kind='spot',name=label,on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.55,soft=.15,strength=strength,colour=colour,pattern='none',scale=1.0,drift=0.,length=64.,shadows=shadow,mounted=False))
def portal(x,y,w,h):
    # visible recessed hatch opening; the walk region remains air.
    rect('scripted',x-6,y-7,w+12,h+9,WELD)
    rect('scripted',x,y,w,h,DARK)
    rect('scripted',x-5,y-7,w+10,3,BRIGHT)
    rect('scripted',x-3,y+4,2,h-6,BRASS)
    rect('scripted',x+w+1,y+4,2,h-6,BRASS)
    rect('scripted',x+4,y+h-2,w-8,3,HAZ)
    rect('scripted',x+8,y+2,w-16,3,AMBER)
def deck(x1,x2,y):
    rect('play',x1,y,x2-x1,11,WALL)
    rect('scripted',x1,y-1,x2-x1,4,BRIGHT)
    rect('scripted',x1,y+5,x2-x1,8,SCORE)
    for x in range(x1+10,x2-4,35):
        rect('scripted',x,y-20,2,17,BRASS)
        rect('scripted',x,y+8,5,3,BRASS)
    rect('scripted',x1,y-18,x2-x1,2,BRASS)
def stairs(x1,y1,x2,y2):
    n=abs(x2-x1)//12
    for i in range(n+1):
        t=i/max(n,1);xx=round(x1+(x2-x1)*t);yy=round(y1+(y2-y1)*t)
        rect('play',xx-6,yy,16,8,WALL);rect('scripted',xx-6,yy,16,3,BRIGHT)
        if i%3==0:rect('scripted',xx,yy-18,2,18,BRASS)
    line('scripted',(x1,y1-20),(x2,y2-20),2,BRASS)
    line('background',(x1,y1+14),(x2,y2+14),6,STEEL)
def wallskin(x,y,w,h):
    rect('scripted',x,y,w,h,STEEL);rect('scripted',x,y,2,h,BRIGHT)
    rect('scripted',x+w-3,y,2,h,BRIGHT)
    for yy in range(y+12,y+h-6,28):rect('scripted',x+4,yy,4,3,BRASS)
def coil(cx,cy,w=48,h=38):
    rect('background',cx-w//2,cy,w,h,STEEL)
    rect('scripted',cx-w//2,cy,w,5,BRIGHT);rect('scripted',cx-w//2,cy+h,w,4,SCORE)
    for j in range(5):
        pts=[(cx-w//2+3,cy+5+j*6),(cx+w//2-3,cy+8+j*6)]
        line('scripted',pts[0],pts[1],4,BRASS)
    rect('scripted',cx-4,cy-8,8,8,BRIGHT)
def chevron(x,y,h=90,w=94):
    p=[(x+w,y),(x+w-32,y),(x,y+h//2),(x+w-32,y+h),(x+w,y+h),(x+46,y+h//2)]
    poly('scripted',p,SCORE)
    line('scripted',(x+w-32,y),(x,y+h//2),5,BRIGHT);line('scripted',(x,y+h//2),(x+w-32,y+h),4,BRIGHT)
    line('scripted',(x+46,y+h//2),(x+w,y+h),3,BRASS)
    coil(x+w//2,y+h+4,31,16)
def bulb(cx,y,h=70,w=56):
    # rear-only display fixtures. Functional release assembly is separately Play-plane.
    line('scripted',(cx,y-26),(cx,y+3),3,BRASS)
    for dy in range(0,h,2):
        s=dy/h; ww=max(2,int(w*math.sin(math.pi*s)**.72*(.6+.4*s)))
        rect('scripted',cx-ww//2,y+dy,ww,2,f(62,33));rect('scripted',cx-ww//2+3,y+dy,3,2,BRIGHT)
    rect('scripted',cx-w//2-5,y+h-9,w+10,4,BRASS)
def tank(x,y,w,h):
    rect('scripted',x,y,w,h,WELD);rect('scripted',x+6,y+5,w-12,h-10,JADE)
    rect('effects',x+8,y+7,w-16,3,BRASS)
    for px in [x-6,x+w-5]:rect('scripted',px,y+4,10,h-8,SCORE);rect('scripted',px+3,y+8,2,h-16,BRIGHT)
    line('background',(x+w//2,y-13),(x+w//2,y),8,COPPER)
    line('background',(x+w//2,y+h),(x+w//2,y+h+15),8,COPPER)
    for j in range(8):
        xx=x+12+rng.randrange(max(1,w-24));yy=y+8+rng.randrange(max(1,h-16));rect('effects',xx,yy,2,2,BRIGHT)
def blower(x,y,w=90,h=40):
    rect('scripted',x,y,w,h,SCORE);rect('scripted',x+6,y+5,w-12,h-10,STEEL)
    for xx in range(x+12,x+w-8,7):rect('scripted',xx,y+6,2,h-12,BRIGHT)
    rect('scripted',x-5,y+5,8,h-10,BRASS);rect('scripted',x+w-4,y+5,8,h-10,BRASS)
    rect('scripted',x+15,y+h,w-30,7,WELD)
# Rear bulkhead is tiled with nonrepeating depth details; blackened ribbed steel.
rect('background',0,0,W,H,DARK)
for y in range(10,H,142):
    for x in range(14,W,112):
        rect('background',x,y,108,138,STEEL)
        rect('background',x+4,y+4,100,130,SOOT)
        rect('background',x+7,y+7,94,124,STEEL)
        if (x//112+y//142)%3==0:
            for xx in range(x+18,x+98,26):rect('background',xx,y+13,3,112,SCORE)
        else:
            for yy in range(y+15,y+120,28):rect('background',x+11,yy,85,2,STEEL)
            rect('background',x+10,y+13,3,110,SCORE);rect('background',x+94,y+13,3,110,SCORE)
        rect('background',x+2,y+2,104,2,BRASS)
for y in [22,151,315,489,645,810,960]:
    rect('background',10,y,W-20,8,COPPER)
    for xx in range(30,W-25,80):rect('background',xx,y-3,12,14,BRASS)
for xx in [36,290,635,912,1720,1968]:
    rect('background',xx,9,9,H-17,STEEL);rect('background',xx+3,9,3,H-17,COPPER)
# Map hull. Walls only where needed for meaningful movement.
rect('play',0,0,W,12,WALL);rect('play',0,H-16,W,16,WALL)
rect('play',0,0,12,H,WALL);rect('play',W-12,0,12,H,WALL)
for xx in [12, W-24]:wallskin(xx,0,12,H)
levels=[136,310,476,626,790,944]
# Lower three levels connect via alternating side ramps; upper two leave module opening.
for y in levels:
    gap=(80,225) if y in [310,626,944] else (1830,1990)
    segments=[(12,gap[0]),(gap[1],W-12)]
    for a,b in segments:
        if 96<=y<480:
            if a<X:deck(a,min(b,X),y)
            if b>X+768:deck(max(a,X+768),b,y)
        else:deck(a,b,y)
# Upper service stair left, alternating lower ramps right/left.
stairs(75,310,223,136);stairs(1987,476,1835,310);stairs(78,626,225,476)
stairs(1989,790,1825,626);stairs(77,944,226,790)
# Dark upper service booths and live chambers outside the proof bay.
for y in [136,310,476,626,790,944]:
    for xx in [260,700,1785]:
        if y<480 and X<=xx<X+768:continue
        portal(xx,y-72,44,69)
        light(f"walk-{xx}-{y}",xx+22,y-66,'f2bc78',90,55,110,1.4,False)
for cx in [408,535,662,789]:
    chevron(cx-55,166,88,108)
for x in [328,565]:tank(x,370,121,57)
for x in [334,650,816,1744]:blower(x,562,82,42)
for x in [450,552,923,1058,1175]:coil(x,718,52,43)
for x in [345,550,790,1118,1390,1558,1790]:
    blower(x,886,112,43)
for cx in [1245,1372,1500,1628,1756]:
    chevron(cx-38,507,72,78)
for cx in [370,495,625,780]:
    bulb(cx,683,67,59)
for x in [1029,1164,1436,1574]:tank(x,841,106,56)
for y in [136,310,476,626,790,944]:
    for x in [220,630,850,1805]:
        if y<480 and X<=x<X+768:continue
        rect('scripted',x-18,y-113,36,4,WHITE)
        light(f"deck-pool-{x}-{y}",x,y-109,'fff2d8',90,50,180,1.95,False)
# Distinct upper machinery rooms and service recesses, hand-authored unequal scale.
def elbow(points,width=9):
    for a,b in zip(points,points[1:]):
        line('background',a,b,width,STEEL)
        line('background',(a[0]-1,a[1]-2),(b[0]-1,b[1]-2),max(3,width//2),COPPER)
    for x,y in points[1:-1]:
        rect('scripted',x-width//2,y-width//2,width,width,BRASS)
def panel(x,y,w,h,style):
    rect('background',x-7,y-7,w+14,h+14,STEEL)
    rect('scripted',x,y,w,h,WELD)
    rect('scripted',x+4,y+4,w-8,h-8,SOOT)
    if style==0:
        for yy in range(y+10,y+h-9,10):rect('scripted',x+8,yy,w-16,3,SCORE)
    elif style==1:
        for xx in range(x+9,x+w-8,15):rect('scripted',xx,y+10,6,h-20,JADE)
    else:
        rect('scripted',x+8,y+7,w-16,6,BRASS);rect('scripted',x+8,y+19,w-16,h-28,STEEL)
        for xx in range(x+11,x+w-11,15):rect('scripted',xx,y+23,5,5,AMBER)
    for Xp in (x+5,x+w-9):
        for Yp in (y+5,y+h-9):rect('scripted',Xp,Yp,4,4,BRASS)
# Upper x=12..944: control benches, tall plenum, differently sized shutters.
blower(50,84,110,35);panel(341,42,109,77,1);panel(485,61,121,61,2)
tank(748,52,116,49);elbow([(427,27),(427,17),(675,17),(675,102)],10)
elbow([(40,37),(180,37),(197,54),(197,122)],12)
# Second-level edge, louvred cabinets under the resonator combs.
panel(250,198,70,76,0);panel(860,209,56,63,2)
elbow([(222,155),(298,155),(308,165),(308,185)],9)
# Inspection deck left: separate fluid observation, service cabinet and narrow coils.
panel(239,349,66,93,0);panel(754,385,97,65,1);coil(863,408,38,31)
elbow([(315,325),(315,351),(399,351),(421,366)],12)
elbow([(592,338),(650,338),(670,358),(670,387)],10)
# Right-hand upper service wing; two different enclosed panels and actual openings.
panel(1750,38,82,75,0);blower(1870,40,120,38)
panel(1775,194,68,74,2);tank(1891,198,112,59);elbow([(1733,157),(1870,157),(1886,173),(1886,197)],11)
panel(1749,375,74,61,1);blower(1873,393,100,42)
# Lower plenum level is busy but has a clear continuous walk above the fixed deck.
panel(260,502,54,85,2);panel(430,519,100,74,0);panel(738,505,65,51,1)
elbow([(295,496),(567,496),(586,515),(586,561)],10)
elbow([(600,539),(681,539),(697,555),(697,595)],8)
panel(931,535,83,54,0);panel(1034,513,120,95,2)
# Counterweights and spring bank on the penultimate deck, offset horizontal ducts.
panel(239,650,71,86,0);panel(842,654,67,78,2);panel(1280,671,105,90,1)
tank(1430,691,134,56);blower(1641,713,127,51)
elbow([(327,643),(535,643),(553,659),(553,674)],8)
elbow([(964,659),(1173,659),(1193,679),(1193,698)],13)
# Foundation-level transfer machinery and asymmetric close-grained panels.
panel(247,816,65,101,0);panel(476,812,65,48,1);panel(690,816,59,44,2)
panel(931,824,67,89,0);panel(1279,812,91,66,2);panel(1713,815,60,63,1)
elbow([(52,892),(52,940),(150,940),(168,923),(168,875)],18)
elbow([(1812,813),(1988,813),(2003,830),(2003,928)],15)
# Selectively bevel portal/ceiling transitions through rear ribs, not false paths.
for y in [136,310,476,626,790,944]:
    for xx in [12,2020]:
        if 96<=y<480 and xx==2020:pass
        line('scripted',(xx,y-43),(xx+(43 if xx==12 else -43),y),5,SCORE)
        line('scripted',(xx,y-45),(xx+(39 if xx==12 else -39),y-6),2,BRIGHT)
# Exact shipped Glasshouse native release geometry as an embedded, offset adapter.
donor=(P/'data/exemplar_maps/glasshouse.play').read_bytes();raw=zlib.decompress(donor);g=json.loads((P/'data/exemplar_maps/glasshouse.json').read_text(encoding='utf-8'))
assert g['version']==1 and g['extent']==[768,512] and len(raw)==768*512*2
assert hashlib.sha256(raw).hexdigest()==g['play']['sha256']
# include initial roof/crown and both receiving bays, plus the continuous exit deck.
for yy in range(0,396):
    for xx in range(768):
        i=(yy*768+xx)*2
        a,b=raw[i:i+2];d=((Y+yy)*W+X+xx)*3
        M[d:d+3]=struct.pack('<HB',a,b)
# all donor region records used by copied geometry have same offset.
structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]}
for rr in g['structures']['regions']:
    rr=dict(rr);rr['box']=[rr['box'][0]+X,rr['box'][1]+Y,*rr['box'][2:]]
    structures['regions'].append(rr)
for jj in g['structures']['joins']:
    jj=dict(jj);jj['a']=[jj['a'][0]+X,jj['a'][1]+Y];jj['b']=[jj['b'][0]+X,jj['b'][1]+Y];structures['joins'].append(jj)
for ff in g['structures']['foreground']:
    if ff['id'] in ['suspender','gantry']:
        ff=dict(ff);ff['box']=[ff['box'][0]+X,ff['box'][1]+Y,*ff['box'][2:]];structures['foreground'].append(ff)
# Proof bay dressing has separate metal fittings/connectors, clear of release travel.
for a in [0,48,304,392,720,752]:
    wallskin(X+a,Y+3,11,390)
for a in [54,310,398,728]:
    rect('background',X+a,Y+62,12,270,COPPER)
for a in [0,384]:
    rect('scripted',X+a+18,Y+15,340,5,WHITE)
    light(f"suspension-bank-{a}",X+a+184,Y+40,'fff0db',90,64,230,2.8,True)
for xx in [128,240,464,616]:
    x=X+xx
    # Native live join is the hanging line: retain crown mounting only.
    rect('scripted',x-8,Y+54,16,5,BRASS)
    rect('scripted',x-6,Y+59,12,4,AMBER)
# Do not paint fake weight: actual steel slab and catch deck remain visible and can fall.
# Separate decorative enclosure panels in each functional bay do not impersonate a suspended body.
panel(X+25,Y+80,45,78,0);panel(X+330,Y+91,43,60,2)
panel(X+415,Y+80,35,66,1);panel(X+651,Y+84,55,72,0)
elbow([(X+61,Y+65),(X+61,Y+145),(X+71,Y+155),(X+97,Y+155)],8)
elbow([(X+703,Y+65),(X+703,Y+169),(X+692,Y+181),(X+663,Y+181)],8)
# Thin rear resonator recesses fill visual background but do not intersect the Play plane.
for xx in [75,174,273,422,520,619]:
    rect('background',X+xx,Y+149,24,72,STEEL)
    rect('background',X+xx+4,Y+155,16,62,SOOT)
    rect('background',X+xx+8,Y+165,8,42,SCORE)
# Receiver and room edges are visually surfaced via static background only, not fake slabs.
for xx in [67,315,410,713]:
    portal(X+xx-20,Y+294,35,50)
for cx in [X+180,X+566]:
    coil(cx,Y+268,58,26)
# local maintenance light pools, one cyan window cluster for contrast.
light("service-crossover",X+350,Y+314,'d1f0d7',90,55,135,1.75,False)
# Engine supports 12 authored lights. Keep both actual bank shadow lamps and ten strategic pools.
priority=['suspension-bank-0','suspension-bank-384','service-crossover','deck-pool-220-136','deck-pool-630-310','deck-pool-220-476','deck-pool-1805-476','deck-pool-630-626','deck-pool-1805-626','deck-pool-220-790','deck-pool-850-944','deck-pool-1805-944']
lights=[next(l for l in lights if l['name']==name) for name in priority]
for l in lights:
    if not l['shadows']:l['reach']=260.;l['spread']=85.;l['strength']=1.8
# Preserve the release cell identity; no objects/text injected in play or actors.
B=bytes(M); digest=hashlib.sha256(B).hexdigest()
# Atmosphere/backdrop from ordinary exemplar ABI, no engine modifications.
r=dict(format='cybersand-exemplar-map',version=2,id='sheet-hush-vault-r01',title='Hush Vault - Resonance Dampers R01',about='West suspension ties release the steel resonator into its catch; east bay remains held. Decorative machinery is rear dressing, not simulated motion.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(B),'sha256':digest},planes=planes,atmosphere=[],actors=[],route=[],rides=[],parallax=.06,fog=.14,depths={'scripted':0,'effects':.08,'background':.8},lighting=dict(relief=.93,light=1.,shadow=.78,ambient=.54,mirror=.8,foliage=.5,surface=1.,bloom=.28,haze=.2,shafts=.8),lights=lights,structures=structures)
R.joinpath('sheet-hush-vault-r01.play').write_bytes(zlib.compress(B,9))
R.joinpath('sheet-hush-vault-r01.json').write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf-8')
counts=Counter(struct.unpack_from('<H',B,at)[0] for at in range(0,len(B),3))
R.joinpath('source-receipt.json').write_text(json.dumps(dict(map_sha256=digest,donor_raw_sha256=g['play']['sha256'],donor_extent=g['extent'],offset=[X,Y],donor_crop=[0,0,768,396],rectangles={k:len(v) for k,v in planes.items()},lights=len(lights),play_counts=counts,reference_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720'),indent=2)+'\n')
print("map",W,H,"planes",{k:len(v) for k,v in planes.items()},"lights",len(lights),"sha",digest)

