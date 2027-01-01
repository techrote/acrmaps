"""Independent authored polygon / tapered ribbon grove. No reference pixels are sampled."""
from pathlib import Path
import math, random, struct, zlib, json, hashlib, re
from collections import Counter
from array import array
D=Path(__file__).parent
W,H=2048,1024; S=2; GW,GH=W//S,H//S
rng=random.Random(360131)
F=lambda m,f=0:m|(f<<16)
TAR=F(46,3); BARK=F(46,37); COPPICE=F(83,56); SMOKE=F(81,55); ROCK=F(40,17); FACE=F(40,16)
MOSS=F(97,22); LEAF=F(97,38); GOLD=F(97,24); TIP=F(97,23)
JADE=F(72,35); IVORY=F(72,15); PALE=F(72,34); ROSE=F(72,61); PLUM=F(63,123)
VIOLET=204; DARK=100; BRONZE=F(72,107); DEEP=F(58,1); SEED=F(70,59)
planes={k:array('I',[0])*(GW*GH) for k in ('background','scripted','effects','play')}
def poly(layer, pts, m):
    if len(pts)<3:return
    p=planes[layer]; lo=max(0,int(min(y for x,y in pts)//S)); hi=min(GH,math.ceil(max(y for x,y in pts)/S))
    for gy in range(lo,hi):
        y=(gy+.5)*S
        hits=[]
        for (ax,ay),(bx,by) in zip(pts,pts[1:]+pts[:1]):
            if (ay<=y<by) or (by<=y<ay):hits.append(ax+(y-ay)*(bx-ax)/(by-ay))
        hits.sort()
        for a,b in zip(hits[::2],hits[1::2]):
            x=max(0,math.ceil(a/S-.5)); xx=min(GW,math.ceil(b/S-.5))
            if xx>x:p[gy*GW+x:gy*GW+xx]=array('I',[m])*(xx-x)
def curve(p, n=32):
    a,b,c,d=p
    return [tuple(sum(v[i]*q for v,q in zip(p,((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3))) for i in (0,1)) for t in [j/n for j in range(n+1)]]
def ribbon(layer,p,w0,w1,m,n=28):
    pts=curve(p,n); a=[];b=[]
    for i,(x,y) in enumerate(pts):
        x0,y0=pts[max(i-1,0)]; x1,y1=pts[min(i+1,n)]; dx,dy=x1-x0,y1-y0; l=max(1,math.hypot(dx,dy))
        r=(w0+(w1-w0)*i/n)/2
        a.append((x-dy/l*r,y+dx/l*r));b.append((x+dy/l*r,y-dx/l*r))
    poly(layer,a+b[::-1],m)
def leaf(layer,x,y,angle,length,width,m,vein=None):
    d=(math.cos(angle),math.sin(angle)); e=(-d[1],d[0])
    # pointed asymmetrical blade, broad shoulder then taper, not circles
    a=[];b=[]
    for i in range(13):
        t=i/12; w=width*(math.sin(math.pi*t)**.85)*(1.25-.55*t)
        u=x+d[0]*length*t+e[0]*width*.35*math.sin(math.pi*t)
        v=y+d[1]*length*t+e[1]*width*.35*math.sin(math.pi*t)
        a.append((u+e[0]*w,v+e[1]*w));b.append((u-e[0]*w*.76,v-e[1]*w*.76))
    poly(layer,a+b[::-1],m)
    if vein:
        tip=(x+d[0]*length,y+d[1]*length)
        ribbon(layer,[(x,y),(x+d[0]*length*.3+e[0]*width*.28,y+d[1]*length*.3+e[1]*width*.28),(x+d[0]*length*.68,y+d[1]*length*.68),tip],max(2,width*.11),1,vein,12)
def fern(layer,x,y,size,angle,body,edge):
    # Each side has distinct tapered pinnae attached to a bent frond.
    d=(math.cos(angle),math.sin(angle)); n=(-d[1],d[0]); end=(x+d[0]*size,y+d[1]*size)
    p=[(x,y),(x+d[0]*size*.25+n[0]*size*.16,y+d[1]*size*.25+n[1]*size*.16),(x+d[0]*size*.72+n[0]*size*.23,y+d[1]*size*.72+n[1]*size*.23),end]
    q=curve(p,12);ribbon(layer,p,max(2,size*.025),1,edge,12)
    for i,(u,v) in enumerate(q[2:12],2):
        t=i/12
        for side in (-1,1):
            leaf(layer,u,v,angle+side*(1.1-.45*t),size*.27*(1-t)**.55,size*.045*(1-t)**.6,body,edge if i%3==0 else None)
def fork(layer, path,w,base,edge):
    ribbon(layer,path,w,w*.21,base)
    for shift in (-.3,-.07,.18,.37):
        p=[(x+shift*w*(1-i*.19),y) for i,(x,y) in enumerate(path)]
        ribbon(layer,p,max(2,w*.085),max(1,w*.015),edge if shift in (-.07,.37) else TAR,22)
def ground(x):
    return int(895 + 34*math.sin(x/182)+20*math.sin(x/63)-max(0,x-1180)*.16 -max(0,255-x)*.14)
# Far atmosphere silhouette. Actual rear fill, no concept raster, forest light opens at upper east.
poly('background',[(0,0),(W,0),(W,H),(0,H)],VIOLET)
for k in range(8):
    x=120+k*264+rng.randrange(-75,76)
    p=[(x-80,1024),(x+160,650),(x-130,270),(x+70,-80)]
    ribbon('background',p,rng.randrange(70,145),rng.randrange(16,40),PLUM if k%3==0 else ROCK)
    for sign in (-1,1):
        q=[(x,420),(x+sign*75,250),(x+sign*175,220),(x+sign*230,30)]
        ribbon('background',q,42,6,ROCK if k%2 else PLUM)
for i in range(55):
    x=rng.randrange(-100,2100);y=rng.randrange(-60,730)
    leaf('background',x,y,rng.uniform(-3.1,3.1),rng.randrange(75,225),rng.randrange(12,37),rng.choice([PLUM,VIOLET,ROCK,BRONZE]))
# Overlapping leaf fans and dusky understory recover reference density without obscuring the open middle.
for x,y,scale in [(50,600,230),(215,730,165),(680,670,210),(780,875,210),(980,550,190),(1160,780,220),(1430,675,170),(1910,570,260),(2030,760,240)]:
    for j in range(5):
        leaf('background',x,y,-2.9+j*.61+ rng.uniform(-.17,.17),scale*rng.uniform(.82,1.25),scale*.15,rng.choice([PLUM,ROCK,BRONZE]),VIOLET)
for x,y,scale in [(605,700,245),(915,850,185),(1150,716,215),(1410,830,155)]:
    for j in range(3):
        fern('background',x,y,scale*rng.uniform(.66,1.0),-2.7+j*.63,PLUM,VIOLET)
# Near canopy: broad left trunk, opposite sweeping right trunk, branching across top.
left=[(340,945),(610,645),(12,360),(455,-75)]
right=[(1678,860),(1963,483),(1260,357),(1130,-70)]
for path,w in ((left,215),(right,165)):
    fork('scripted',path,w,TAR,SMOKE)
    # independent offset braids express torsion, not rail lines
    for off in (-75,-42,35,67):
        p=[(x+off*(1 if i%2==0 else -0.5),y+off*.24) for i,(x,y) in enumerate(path)]
        ribbon('scripted',p,abs(off)*.6+13,7,BARK if off%2 else COPPICE)
branches=[
 ([(180,337),(282,110),(610,137),(889,-15)],125),
 ([(242,242),(45,101),(-50,80),(-130,40)],88),
 ([(1515,452),(1320,236),(1105,124),(742,85)],103),
 ([(1695,429),(1740,187),(1995,205),(2120,-42)],95),
 ([(390,173),(615,23),(850,80),(1120,-70)],82),
 ([(1495,292),(1320,15),(1390,40),(1720,-80)],65)]
for p,w in branches:fork('scripted',p,w,TAR,BARK)
for i in range(73):
    x=rng.randrange(-80,2100); y=rng.randrange(-60,175)
    leaf('scripted',x,y,rng.uniform(.1,3.1),rng.randrange(40,128),rng.randrange(10,25),rng.choice([LEAF,MOSS,PLUM,SMOKE]))
# Genuine irregular physical floor: basalt under a moss rim, organic slopes and safe broad central air.
# Large side roots and a few low boulders, not fabricated platforms.
surface=[(x,ground(x)) for x in range(0,W+1,8)]
poly('play',surface+[(W,H),(0,H)],DARK)
poly('play',surface+[(x,y+20+6*math.sin(x/23)) for x,y in surface[::-1]],MOSS)
for x in (30,195,420,705,1080,1415,1720,1980):
    y=ground(x); w=rng.randrange(40,105); h=rng.randrange(12,37)
    poly('play',[(x-w,y+10),(x-w*.6,y-h*.6),(x-w*.1,y-h),(x+w*.45,y-h*.7),(x+w,y+9)],ROCK)
    poly('play',[(x-w,y+6),(x-w*.6,y-h*.6),(x-w*.1,y-h),(x+w*.45,y-h*.7),(x+w*.65,y-h*.31),(x,y-h*.45)],FACE)
# Ground-level visible twisting roots on rear; physical extent stays legible.
for p,w in [([(405,755),(390,881),(220,939),(-20,946)],105), ([(402,754),(395,868),(570,875),(780,900)],85), ([(1640,688),(1630,802),(1810,822),(2080,824)],90), ([(1640,702),(1510,824),(1420,854),(1200,891)],100)]:
    fork('scripted',p,w,TAR,BARK)
# Pendant seedfall: asymmetric seed hulls with fine lattice ribs and thin stalks.
pods=[(515,111,155,24),(590,80,250,36),(661,136,192,27),(858,98,138,23),(952,101,194,27),(1256,243,185,27),(1328,271,240,30),(1395,306,160,24),(1715,133,187,26),(1901,245,165,23),(65,190,127,20)]
for i,(x,y,h,w) in enumerate(pods):
    sway=(-1 if i%2 else 1)*w*.8
    ribbon('scripted',[(x,y),(x+4,y+24),(x+sway*.4,y+39),(x+sway*.4,y+54)],3,2,GOLD,12)
    a=[];b=[]
    for j in range(29):
        t=j/28; cx=x+sway*math.sin(t*math.pi*.84); cy=y+38+t*h
        radius=w*(math.sin(t*math.pi)**1.5)*(1.3-.7*t)
        a.append((cx-radius,cy));b.append((cx+radius*.84,cy))
    poly('scripted',a+b[::-1],JADE if i in (0,2,4,7,8) else F(72,28))
    for frac in (-.62,0,.55):
        p=[(x,y+38),(x+sway*.55+w*frac,y+h*.33),(x+sway+w*frac*.55,y+h*.74),(x+sway*.48,y+38+h)]
        ribbon('effects',p,3.6 if frac==0 else 2.3,1,F(72,29),20)
    for j in (0.34,.48,.62,.75):
        u=x+sway*math.sin(j*math.pi*.84); v=y+38+j*h
        ribbon('effects',[(u,v),(u-w*.25,v-5),(u-w*.38,v-15),(u-w*.54,v-20)],2,1,PALE,8)
        ribbon('effects',[(u,v),(u+w*.22,v-9),(u+w*.30,v-16),(u+w*.37,v-24)],2,1,PALE,8)
# Epiphytes clustered around branches; offset forms create a dense natural ground without collision ambiguity.
for x,y,sc in [(218,334,95),(338,510,90),(445,164,72),(1375,285,95),(1530,395,70),(1770,274,93),(1000,149,67)]:
    for j in range(6):fern('scripted',x+rng.randrange(-20,21),y+rng.randrange(-8,9),sc*rng.uniform(.55,1.1),rng.uniform(.05,3.0),LEAF,GOLD)
for i in range(48):
    x=rng.randrange(-40,2090); y=ground(x)+rng.randrange(-8,18)
    scale=rng.randrange(38,110) if 650<x<1350 else rng.randrange(67,155)
    for j in range(3):
        a=rng.uniform(-2.95,-.15)
        if i%3:fern('scripted',x,y,scale*rng.uniform(.7,1.1),a,rng.choice([LEAF,MOSS,GOLD]),TIP)
        else:leaf('scripted',x,y,a,scale*rng.uniform(.85,1.4),scale*.19,rng.choice([PLUM,JADE,MOSS,ROSE]),GOLD)
# Broad near-leaf highlights and natural ground attachment, avoiding uniform litter.
for x,y,sz in [(35,804,155),(130,850,122),(235,800,150),(465,877,95),(1500,780,120),(1785,750,130),(1965,645,173),(2050,720,155)]:
    for j in range(3):
        leaf('scripted',x,y,-2.75+j*.68,sz*rng.uniform(.78,1.22),sz*.17,rng.choice([LEAF,JADE,ROSE]),GOLD)
# Native lighting: filtered east upper shaft plus subtle ambient pools, no fixtures.
lights=[]
for i,(x,y,c,aim,spread,reach,s) in enumerate([(1800,0,'ffd8a0',130,48,760,2.1),(2020,38,'ffce94',139,38,690,1.8),(1520,0,'ffcfa1',113,28,630,1.45),(810,5,'f3c8a8',95,63,510,.85),(410,60,'d3dfbf',70,55,410,.6),(1170,535,'d6c1ab',90,92,260,.4)]):
    lights.append(dict(kind='spot',name=f'Canopy-filter-{i+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.62,soft=.35,strength=s,colour=c,pattern='none',scale=1.,drift=0.,length=64.,shadows=False,mounted=False))
def rects(a):
    # Maximal identical horizontal spans, merged vertically, preserving exact material pixels.
    out=[]; prev={}
    for y in range(GH):
        nxt={}; x=0
        while x<GW:
            m=a[y*GW+x]; start=x;x+=1
            while x<GW and a[y*GW+x]==m:x+=1
            if not m:continue
            key=(start,x,m)
            if key in prev: idx=prev[key];out[idx][3]+=S
            else:idx=len(out);out.append([start*S,y*S,(x-start)*S,S,m])
            nxt[key]=idx
        prev=nxt
    return out
encoded={k:rects(v) for k,v in planes.items() if k!='play'}
raw=bytearray()
for y in range(GH):
    row=b''.join(struct.pack('<HB',m&65535,m>>16)*S for m in planes['play'][y*GW:(y+1)*GW]);raw.extend(row*S)
sha=hashlib.sha256(raw).hexdigest()
assert len(raw)==W*H*3
assert all(len(v)<32768 for v in encoded.values()),{k:len(v) for k,v in encoded.items()}
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-sable-orchard-r01',title='The Sable Orchard - Lanternless Seedfall R01',about='Organic grove: braided roots, pendant seedforms, lush rear layers and real irregular basalt/moss floor. Rear pods and plants are authored art only; no simulated growth or tested traversal claimed.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(raw),'sha256':sha},planes=encoded,actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.045,fog=.19,depths={'scripted':0,'effects':.05,'background':.8},lighting=dict(relief=1.0,light=1.,shadow=.72,ambient=.39,mirror=.45,foliage=.68,surface=.85,bloom=.17,haze=.24,shafts=.75),lights=lights,structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]})
(D/'sheet-sable-orchard-r01.play').write_bytes(zlib.compress(raw,9))
(D/'sheet-sable-orchard-r01.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf8')
receipt={'reference_sha256':'db56ae89280307de98d4b3353c6201ce92437efba020c5aadcf6901d35e972b1','native_raw_sha256':sha,'extent':[W,H],'rectangles':{k:len(v) for k,v in encoded.items()},'play_cells':dict(Counter(planes['play'])),'lights':len(lights),'concept_pixels_sampled':0,'authoring_method':'deterministic authored polygons and tapered Bezier ribbons, exact 2-cell grid rectangle compaction','no_route_claim':True}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
# Approximate raw palette preview using actual admitted finish mid-swatches; no lighting or native shading.
colors={100: (54, 56, 61, 255), 204: (112, 84, 88, 255), 196654: (46, 39, 38, 255), 1048616: (90, 93, 104, 255), 1114152: (40, 43, 52, 255), 1441889: (37, 60, 42, 255), 1507425: (76, 122, 68, 255), 1572961: (138, 120, 68, 255), 1835080: (214, 150, 74, 235), 1900616: (140, 188, 202, 235), 2228296: (100, 142, 155, 46), 2293832: (46, 115, 90, 122), 2424878: (88, 64, 51, 255), 2490465: (40, 71, 56, 255), 3604561: (84, 51, 40, 255), 3670099: (87, 52, 32, 255), 3997768: (154, 97, 80, 112), 7012424: (96, 104, 91, 130), 8060991: (63, 39, 82, 255)}
assert all(m==0 or m in colors for p in planes.values() for m in set(p))
lines=[]
for y in range(GH):
    line=bytearray()
    for x in range(GW):
        i=y*GW+x;r,g,b=19,18,21
        for k in ('background','scripted','effects','play'):
            m=planes[k][i]
            if m:
                rr,gg,bb,a=colors[m];r=(r*(255-a)+rr*a)//255;g=(g*(255-a)+gg*a)//255;b=(b*(255-a)+bb*a)//255
        line.extend([r,g,b])
    lines.append(b'\0'+line)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
(D/'palette-diagnostic.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',GW,GH,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(lines),9))+chunk(b'IEND',b''))
print(json.dumps(receipt))

