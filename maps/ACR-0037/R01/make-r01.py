"""Independent authored polygon / tapered ribbon Thalassic Crown. No reference pixels are sampled."""
from pathlib import Path
import math, random, struct, zlib, json, hashlib, re
from collections import Counter
from array import array
D=Path(__file__).parent
W,H=2048,1024; S=2; GW,GH=W//S,H//S
rng=random.Random(370131)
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
# A new independent marine fantasy silhouette, not a reference-image conversion.
# Rear-only colours use admitted material appearances; only basalt, rock and Water occupy Play.
INK=F(40,17); PLUM=F(63,123); MID=222; LILAC=223; RIM=F(72,29); SHADE=F(252,79)
DEEPBLUE=F(62,5); COBALT=205; TEAL=F(62,120); CYAN=197; FOAM=F(72,34); CORAL=F(72,28); AMBER=F(53,47); VINE=F(97,38); FERN=F(97,23)
def rect(layer,x,y,w,h,m):poly(layer,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],m)
def disc(layer,x,y,rx,ry,m):
    poly(layer,[(x+rx*math.cos(i*math.tau/18),y+ry*math.sin(i*math.tau/18)) for i in range(18)],m)
def gill(layer,base,crest,w,body,pleat,highlight,n=21):
    """Crest spline and variable tapered ribs; asymmetric scroll silhouette and pleated cap."""
    x,y=base; top=curve(crest,n*2)
    # Uneven scallop normal to rim, amplitude tapers near tips.
    lip=[]
    for i,(u,v) in enumerate(top):
        t=i/(len(top)-1); dx,dy=top[min(i+1,len(top)-1)][0]-top[max(0,i-1)][0],top[min(i+1,len(top)-1)][1]-top[max(0,i-1)][1]
        le=max(1,math.hypot(dx,dy)); amp=(math.sin(math.pi*t)**.6)*(5+4*math.sin(i*2.7))
        lip.append((u+dy/le*amp,v-dx/le*amp))
    cr=[]
    for i,(u,v) in enumerate(lip):
        t=i/(len(lip)-1); bx=x+(t-.5)*w; by=y+8*math.sin(t*math.pi)
        # Curved, lifted ribs flare out late, forming the hooded tapered form.
        cr.append([(bx,by),(x+(t-.5)*w*.45+(u-x)*.19,y+(v-y)*.55),(u+(x-u)*.18,v-abs(v-y)*(.16+.12*t)),(u,v)])
    for i in range(len(cr)-1):
        l=curve(cr[i],24); r=curve(cr[i+1],24)
        poly(layer,l+r[::-1],body if i%5 in (0,1,2,3) else SHADE)
    for i,p in enumerate(cr):
        if i%2==0:ribbon(layer,p,max(2,w*.034),2,highlight if i%6==0 else pleat,24)
    # Irregular rim accent curves and tiny holes are rear appearance, no fake collision.
    for i in range(0,len(lip)-2,2):
        a,b,c=lip[i:i+3]; ribbon(layer,[a,b,b,c],5 if i%6==0 else 3,2,highlight,5)
    for i in range(3,len(cr)-3,4):
        p=curve(cr[i],36); u,v=p[-4]
        disc(layer,u,v,3+(i%3),4+(i%4),body)
# Far hazy blue-violet wash with dangling vine silhouettes and smaller folded fans.
rect('background',0,0,W,H,COBALT)
for k in range(16):
    x=k*144+rng.randrange(-25,26)
    path=[(x-90,H),(x+120,720),(x-70,320),(x+60,-35)]
    ribbon('background',path,rng.randrange(28,68),rng.randrange(9,17),DEEPBLUE)
    for j in range(3):
        xx=x+j*25-24; ribbon('background',[(xx,-4),(xx-40,140),(xx+80,490),(xx+rng.randrange(-35,36),rng.randrange(420,780))],5,1,INK,18)
for a in [((175,750),[(-80,100),(180,-80),(420,180),(365,395)],80),((830,733),[(610,75),(765,-145),(1200,30),(1070,385)],100),((1450,747),[(1130,80),(1410,-100),(1640,70),(1710,390)],115),((1875,810),[(1690,140),(1900,40),(2130,130),(2170,330)],85)]:
    gill('background',a[0],a[1],a[2],DEEPBLUE,COBALT,FOAM,10)
# Far basalt masses; non-collision silhouettes behind open water and near roots.
for k in range(13):
    x=k*179+rng.randrange(-40,41); y=rng.randrange(520,700); w=rng.randrange(110,220)
    poly('background',[(x-w,y+80),(x-w*.7,y),(x-w*.1,y-40),(x+w*.45,y-16),(x+w,y+47),(x+w*.7,938),(x-w,938)],INK)
    for j in range(5):
        u=x-w*.6+j*w*.3
        ribbon('background',[(u,y+28),(u+8,y+100),(u-18,y+165),(u+16,936)],5,2,DEEPBLUE,12)
# Two dominant hooded crowns with broad curling lips and close pleats.
gill('scripted',(590,763),[(-80,125),(165,-180),(690,-165),(940,270)],134,PLUM,MID,LILAC,15)
gill('scripted',(680,738),[(405,158),(695,-5),(1120,95),(1010,490)],116,INK,PLUM,MID,10)
gill('scripted',(1495,795),[(1168,380),(1365,-115),(1900,-120),(2028,485)],132,PLUM,MID,LILAC,14)
gill('scripted',(180,745),[(-120,210),(9,-30),(295,9),(250,338)],75,INK,PLUM,MID,10)
# Mid-size fan cluster, staggered silhouettes, no artificial geometry.
for base,crest,w in [
 ((875,807),[(660,436),(747,337),(1120,407),(1160,609)],82),
 ((1233,820),[(964,540),(1105,438),(1350,449),(1400,649)],81),
 ((321,797),[(155,711),(220,562),(411,633),(419,736)],66),
 ((1870,812),[(1690,642),(1810,500),(2000,525),(2058,690)],70),
 ((54,824),[(-76,548),(-28,428),(132,528),(124,668)],64),
 ((1010,821),[(876,754),(943,625),(1110,628),(1144,765)],49),
 ((1396,801),[(1230,720),(1312,600),(1448,621),(1490,730)],43)]:
    gill('scripted',base,crest,w,PLUM,MID,LILAC,9)
# Occlusion makes rock lighter on upper facets and darker below. Entire terrain basin is bounded,
# single connected water body at rest-start, no imposed motion or procedural simulation.
WATER_Y=844
def floor(x):return int(964+16*math.sin(x/142)+12*math.sin(x/38)-12*math.sin(x/9))
points=[(x,max(910,floor(x))) for x in range(0,W+1,8)]
poly('play',points+[(W,H),(0,H)],100)
# Local natural bank walls at left and right, continuous water row between them.
poly('play',[(0,690),(16,704),(28,731),(28,H),(0,H)],100)
poly('play',[(W,706),(W-16,690),(W-30,740),(W-30,H),(W,H)],100)
for x in range(36,W-35,79):
    y=floor(x);w=rng.randrange(20,52);h=rng.randrange(12,44)
    poly('play',[(x-w,y+12),(x-w*.62,y-h*.55),(x-w*.18,y-h),(x+w*.45,y-h*.72),(x+w,y+9)],INK)
    poly('play',[(x-w*.62,y-h*.55),(x-w*.18,y-h),(x+w*.45,y-h*.72),(x+w*.30,y-h*.42),(x-w*.22,y-h*.58)],F(40,16))
# Fill all open cells below the surface, between bank walls. No other Play material at open air.
for gy in range(WATER_Y//S,GH):
    for gx in range(0,GW):
        i=gy*GW+gx
        if planes['play'][i]==0:planes['play'][i]=3
# Keep the intended single connected basin: close tiny sealed pockets under rock polygons.
from collections import deque
q=deque([WATER_Y//S*GW+15]); seen={q[0]}
while q:
    i=q.popleft()
    for j in (i-1,i+1,i-GW,i+GW):
        if 0<=j<GW*GH and abs(i%GW-j%GW)<2 and planes['play'][j]==3 and j not in seen:
            seen.add(j);q.append(j)
for i,v in enumerate(planes['play']):
    if v==3 and i not in seen:planes['play'][i]=100
# Rear basalt shoreline rises to varying heights. Unlike the physical floor this is distant terrain art.
for x in [60,190,330,395,505,620,745,840,1010,1190,1280,1440,1575,1730,1890,2000]:
    y=rng.randrange(640,789); w=rng.randrange(55,105)
    rock=[(x-w,y+90),(x-w*.8,y+15),(x-w*.18,y),(x+w*.38,y+7),(x+w*.7,y+40),(x+w,y+185),(x-w*.77,y+202)]
    poly('scripted',rock,INK)
    poly('scripted',rock[1:5]+[(x+w*.25,y+43),(x-w*.32,y+41)],F(40,16))
    for j in range(4):
        u=x-w*.55+j*w*.34; ribbon('scripted',[(u,y+26),(u-13,y+62),(u+3,y+125),(u-10,y+170)],5,2,DEEPBLUE,13)
    for j in range(2):fern('scripted',x+rng.randrange(-40,40),y+12,rng.randrange(35,65),rng.uniform(-2.8,-.3),VINE,FERN)
# Organic vines wrapping over the crown stems and bank. Warm coral-orange tips stay local.
for x,y,span in [(140,760,510),(430,721,480),(698,799,370),(1150,799,300),(1620,784,340),(1890,807,470)]:
    p=[(x,y),(x-170,y-span*.43),(x+140,y-span*.70),(x-50,y-span)]
    ribbon('scripted',p,12,3,VINE)
    ribbon('scripted',[(u+4,v-2) for u,v in p],4,1,FERN)
    for u,v in curve(p,6)[1:5]:
        fern('scripted',u,v,48,rng.uniform(-3.0,0),VINE,FERN)
for x,y in [(340,485),(405,525),(685,821),(1290,659),(1815,685),(1905,714)]:
    gill('scripted',(x,y+52),[(x-42,y+8),(x-30,y-30),(x+75,y-30),(x+65,y+21)],19,AMBER,CORAL,FOAM,7)
# Submerged rear relief: cyan filaments curl around dark stones, no new physics.
for x in range(35,W-20,58):
    y=rng.randrange(875,945);w=rng.randrange(15,38)
    poly('background',[(x-w,y+33),(x-w*.7,y),(x,y-13),(x+w*.8,y),(x+w,y+29),(x,y+40)],INK)
    for j in range(2):
        p=[(x,y+25),(x-30+j*45,y+13),(x+32-j*17,y-29),(x+rng.randrange(-25,26),y-42)]
        ribbon('scripted',p,4,1,CYAN,12)
        for u,v in curve(p,5)[1:4]:leaf('scripted',u,v,rng.uniform(-3,0),rng.randrange(13,28),3,TEAL,CYAN)
# Speckled cyan colonies only as static art, arranged in distinct clusters not uniformly sprinkled.
for cx,cy in [(243,300),(775,365),(1005,648),(1769,560),(1358,800),(513,760)]:
    for j in range(25):
        u=cx+rng.gauss(0,20);v=cy+rng.gauss(0,20);disc('effects',u,v,rng.uniform(1,3),rng.uniform(1,3),CYAN)
# A thin separated reflective surface dressing follows actual initial waterline, not a platform.
for x in range(32,W-34,18):
    if rng.random()<.65:rect('effects',x,WATER_Y-2,rng.randrange(7,19),2,FOAM)
# Art-directed native dynamic lights: upper cool grazing and localized cyan / warm accents.
lights=[]
for i,(x,y,c,aim,spread,reach,s) in enumerate([(1370,10,'bfccff',105,80,730,1.7),(380,10,'c7b6ff',80,78,650,1.4),(935,410,'8edcff',90,75,270,.8),(290,520,'ffae72',88,95,180,.75),(1830,670,'ffae74',104,90,190,.7),(510,864,'4cc7ff',90,100,200,.75),(1300,867,'60d8ff',90,92,195,.8),(1950,850,'9cd4ff',95,78,140,.55)]):
    lights.append(dict(kind='spot',name=f'Crown-filter-{i+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.62,soft=.38,strength=s,colour=c,pattern='none',scale=1.,drift=0.,length=64.,shadows=False,mounted=False))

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
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-thalassic-crown-r01',title='The Thalassic Crown R01',about='Curved violet-black gill fans, spiraling vines, native bounded continuous water and irregular basalt substrate, with submerged decorative cyan filaments. Rear fans are static authored art; no living behaviour or tested traversal claimed.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(raw),'sha256':sha},planes=encoded,actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.045,fog=.14,depths={'scripted':0,'effects':.05,'background':.8},lighting=dict(relief=1.0,light=1.,shadow=.72,ambient=.35,mirror=.45,foliage=.68,surface=.85,bloom=.17,haze=.24,shafts=.75),lights=lights,structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]})
(D/'sheet-thalassic-crown-r01.play').write_bytes(zlib.compress(raw,9))
(D/'sheet-thalassic-crown-r01.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf8')
receipt={'reference_sha256':'cbfd1e8c747f3934df8370c5be683f6219b71ba4f5261f3f1ac8485a9daf0e02','native_raw_sha256':sha,'extent':[W,H],'rectangles':{k:len(v) for k,v in encoded.items()},'play_cells':dict(Counter(planes['play'])),'lights':len(lights),'concept_pixels_sampled':0,'authoring_method':'deterministic authored polygons and tapered Bezier ribbons, exact 2-cell grid rectangle compaction','water_surface_y':WATER_Y,'water_cell_count':planes['play'].count(3)*4,'continuous_water_surface':all(planes['play'][WATER_Y//S*GW+gx]==3 for gx in range(15,GW-15)),'no_route_claim':True}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
# Approximate raw palette preview using actual admitted finish mid-swatches; no lighting or native shading.
colors={3: (25, 78, 159, 158), 100: (54, 56, 61, 255), 197: (114, 235, 209, 255), 205: (92, 120, 148, 255), 222: (112, 96, 160, 255), 223: (96, 110, 178, 255), 327742: (47, 55, 63, 255), 1048616: (90, 93, 104, 255), 1114152: (40, 43, 52, 255), 1507425: (76, 122, 68, 255), 1835080: (214, 150, 74, 235), 2228296: (100, 142, 155, 46), 2490465: (40, 71, 56, 255), 3080245: (191, 102, 64, 255), 5177596: (120, 82, 113, 255), 7864382: (42, 75, 80, 255), 8060991: (63, 39, 82, 255)}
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





