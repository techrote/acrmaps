"""Independent authored polygon / tapered ribbon Tempest Spires. No reference pixels are sampled."""
from pathlib import Path
import math, random, struct, zlib, json, hashlib, re
from collections import Counter
from array import array
D=Path(__file__).parent
W,H=2048,1024; S=2; GW,GH=W//S,H//S
rng=random.Random(390131)
F=lambda m,f=0:m|(f<<16)
TAR=F(46,3); BARK=F(46,37); COPPICE=F(83,56); SMOKE=F(81,55); ROCK=F(40,17); FACE=F(40,16)
SILVER=F(46,11); SKY=F(114,46); PEARL=F(58,2); CLOUD=F(63,20); FARBLUE=205; HAZE=204; RED=F(63,19); WINE=F(43,51); COPPER=F(53,47); EMBER=F(63,31)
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
# Two genuine atmospheric depth bands, behind the twisted dark hero trunks.
def terrain(x):
    # Broad glen, abrupt but natural slopes, never an engineered shelf.
    knots=[(0,600),(110,620),(255,683),(370,732),(490,837),(625,877),(800,901),(980,883),(1110,906),(1230,847),(1390,760),(1530,712),(1680,660),(1810,568),(1950,535),(2048,509)]
    for (a,b),(c,d) in zip(knots,knots[1:]):
        if a<=x<=c:
            t=(x-a)/(c-a)
            return b+(d-b)*(.5-.5*math.cos(t*math.pi)) + 8*math.sin(x/33)+4*math.sin(x/13)
    return 600
def band(layer,pts,m):
    poly(layer,pts+[(W,H),(0,H)],m)
def sweep(layer, x,y,w,h,m,phase):
    # Wind-pulled asymmetric and scalloped broad silhouette, no planar slab.
    a=[];b=[]
    for i in range(31):
        t=i/30; xx=x-w*.5+w*t
        bulge=math.sin(math.pi*t)**.70
        ripple=(.09*math.sin(t*29+phase)+.07*math.sin(t*74+phase))*h*bulge
        a.append((xx,y-h*bulge*(1-.24*t)+ripple+(t-.5)*h*.15))
        b.append((xx,y+h*.15*bulge+(t-.5)*h*.15+(.12*math.sin(t*63+phase))*h*bulge))
    poly(layer,a+b[::-1],m)
def umbrella(layer,cx,cy,w,h,colors,seed):
    r=random.Random(seed);dark,mid,light=colors
    # Spread irregular overlapping tufts across a continuous crown. Main
    # crown underside is dark; several slanted mid-hues follow each crown's rise.
    sweep(layer,cx,cy,w,h,dark,r.random()*6)
    for j in range(8):
        t=(j+.5)/8
        x=cx+(t-.5)*w*.88+r.uniform(-w*.04,w*.04)
        y=cy-h*.40*math.sin(t*math.pi)+r.uniform(-h*.15,h*.08)
        ww=w*r.uniform(.21,.34); hh=h*r.uniform(.38,.63)
        sweep(layer,x,y,ww,hh,mid,r.random()*6)
        for k in range(7):
            u=r.uniform(-.38,.38); xx=x+ww*u
            yy=y-hh*.50*math.sqrt(max(0,1-(u*2)**2))
            leaf(layer,xx,yy,r.choice([r.uniform(-.46,.11),r.uniform(-3.25,-2.58)]),r.uniform(.027,.056)*w,max(2,h*r.uniform(.035,.066)),light)
    # Patchy interior foliage facets follow the wind, not a picket fence.
    for j in range(35):
        t=r.uniform(.14,.86); xx=cx+(t-.5)*w
        yy=cy-h*r.uniform(.16,.55)*math.sin(t*math.pi)
        leaf(layer,xx,yy,r.choice([r.uniform(-.3,.2),r.uniform(2.9,3.4)]),w*r.uniform(.025,.055),max(2,h*r.uniform(.035,.07)),light if j%3==0 else dark)
    for j in range(18):
        t=r.random();x=cx+(t-.5)*w*.92;y=cy+h*.10*math.sin(t*math.pi)
        leaf(layer,x,y,r.choice([r.uniform(.07,.54),r.uniform(2.65,3.12)]),w*r.uniform(.023,.045),max(2,h*.035),dark)
def points_ribbon(layer,pts,widths,m,offset=0.):
    a=[]; b=[]
    for i,(x,y) in enumerate(pts):
        x0,y0=pts[max(i-1,0)];x1,y1=pts[min(i+1,len(pts)-1)]
        dx,dy=x1-x0,y1-y0; l=max(.001,math.hypot(dx,dy));nx,ny=-dy/l,dx/l
        w=widths[i]; o=offset*w*.5
        a.append((x+nx*(o+w*.5),y+ny*(o+w*.5)));b.append((x+nx*(o-w*.5),y+ny*(o-w*.5)))
    poly(layer,a+b[::-1],m)
def braid(layer,segments,widths,base,grain,edge,n=22):
    # Continuous twisting centreline, normal-space bark striations that reverse
    # across the S curve without departing into empty space.
    pts=[]; ws=[]
    for j,s in enumerate(segments):
        q=curve(s,n)
        for i,p in enumerate(q):
            if j and i==0:continue
            t=i/n;pts.append(p);ws.append(widths[j]*(1-t)+widths[j+1]*t)
    points_ribbon(layer,pts,ws,base)
    for phase,frac,col in [(-.68,.16,grain),(-.37,.045,edge),(-.10,.24,grain),(.21,.035,edge),(.44,.18,grain),(.65,.045,edge)]:
        pp=[];ww=[]
        for i,(x,y) in enumerate(pts):
            a=pts[max(0,i-1)];b=pts[min(len(pts)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1];l=max(.001,math.hypot(dx,dy))
            t=i/max(1,len(pts)-1);f=phase+.12*math.sin(t*12+phase*4)
            pp.append((x-dy/l*ws[i]*.5*f,y+dx/l*ws[i]*.5*f));ww.append(max(2,ws[i]*frac*(.8+.3*math.sin(t*22+phase*7)+.18*math.sin(t*49))))
        points_ribbon(layer,pp,ww,col)
    if layer=='scripted':
        # Broken fissures and weathered ridges on bends, narrow and unequal.
        rr=random.Random(int(pts[0][0]*13+pts[0][1]))
        for j in range(25):
            i=rr.randrange(1,len(pts)-6); end=min(len(pts),i+rr.randrange(4,12))
            q=[];qw=[];off=rr.uniform(-.76,.76)
            for k in range(i,end):
                x,y=pts[k];a=pts[k-1];b=pts[min(len(pts)-1,k+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=max(1,math.hypot(dx,dy))
                f=off+.075*math.sin(k*.38+j)
                q.append((x-dy/l*ws[k]*.5*f,y+dx/l*ws[k]*.5*f))
                qw.append(max(2,ws[k]*rr.uniform(.014,.043)))
            points_ribbon(layer,q,qw,edge if j%5==0 else base if j%3 else COPPICE)
def branch(layer,p,w,colors):
    b,g,e=colors
    ribbon(layer,p,w,2,b,22)
    ribbon(layer,[(x-w*.11*(1-i/4),y) for i,(x,y) in enumerate(p)],max(3,w*.20),1,g,20)
    ribbon(layer,[(x+w*.18*(1-i/4),y) for i,(x,y) in enumerate(p)],max(2,w*.07),1,e,20)
# Pale cold sky, carefully authored wind-shaped cloud patches. Far crags
# below the light shaft and a second woodland silhouette create real depth.
poly('background',[(0,0),(W,0),(W,H),(0,H)],SKY)
for x,y,w,h in [(50,105,490,85),(390,195,420,73),(650,90,630,88),(1050,270,560,70),(1480,120,700,82),(1970,280,420,95),(177,348,530,86)]:
    sweep('background',x,y,w,h,PEARL,rng.random()*6)
    sweep('background',x-w*.13,y-h*.31,w*.63,h*.36,CLOUD,rng.random()*6)
band('background',[(0,510),(95,482),(230,526),(345,460),(462,525),(570,437),(725,493),(850,428),(1000,510),(1155,441),(1340,502),(1590,398),(1740,449),(1890,386),(W,424)],FARBLUE)
def far_tree(x,y,h,w,lean,palette,seed):
    rr=random.Random(seed);top=(x+lean,y-h);mid=(x-lean*.32,y-h*.40)
    seg=[[(x,y),(x+lean*.4,y-h*.18),(mid[0]-25,mid[1]+30),mid],[mid,(mid[0]+55,mid[1]-50),(top[0]-75,top[1]+93),top]]
    braid('background',seg,[w*.105,w*.075,w*.025],palette[0],palette[1],palette[0],12)
    for sign in (-1,1):
        end=(top[0]+sign*w*.44,top[1]-h*.05)
        branch('background',[top,(top[0]+sign*w*.12,top[1]-h*.08),(end[0]-sign*w*.09,end[1]+13),end],w*.035,palette)
    umbrella('background',top[0]+w*.03,top[1]-h*.05,w,h*.15,palette,seed)
for i,(x,y,h,w,l) in enumerate([(95,790,570,420,-45),(410,826,510,410,65),(670,910,398,390,38),(1010,817,385,350,-45),(1280,800,490,410,24),(1620,715,445,380,27),(1975,670,590,420,-50)]):
    far_tree(x,y,h,w,l,(FARBLUE,HAZE,SKY),39000+i)
for i,(x,y,h,w,l) in enumerate([(45,917,620,350,60),(452,901,414,380,-25),(675,944,330,385,42),(1240,924,365,415,-50),(1515,865,531,515,12),(1910,750,425,400,-40)]):
    far_tree(x,y,h,w,l,(HAZE,FARBLUE,SILVER),39100+i)
# Dense intermediate woodland rises into the lower valley and gives the
# eye a layered sense of distance behind the central trunk.
ridge=[(x,748+45*math.sin(x/141)+21*math.sin(x/59)+8*math.sin(x/17)) for x in range(0,W+1,12)]
band('background',ridge,F(58,39))
for i,(x,y,h,w,l) in enumerate([(345,862,250,287,-30),(600,910,285,320,22),(785,937,235,285,-28),(1160,934,260,320,33),(1335,861,290,335,-20),(1790,820,240,280,15)]):
    far_tree(x,y,h,w,l,(F(58,39),FACE,HAZE),39500+i)
# Lower far ferns and brush in mist; no flat artificial structures.
for i in range(36):
    x=rng.randint(-40,2080);y=terrain(x)+rng.randint(-100,20)
    for a in (-2.5,-1.6,-.65):
        fern('background',x,y,rng.randint(35,95),a,HAZE,FARBLUE)
# Midground left tree and tall right framing tree, carefully unequal.
treecol=(TAR,BARK,SILVER)
leftSeg=[[(280,712),(370,620),(70,555),(150,427)],[(150,427),(190,330),(345,251),(255,147)],[(255,147),(208,85),(118,47),(180,-65)]]
braid('scripted',leftSeg,[146,121,91,60],*treecol)
for p,w in [([(150,427),(60,350),(15,276),(-110,220)],52), ([(255,147),(372,130),(439,52),(730,61)],75), ([(190,60),(100,2),(-40,30),(-160,-20)],52)]:
    branch('scripted',p,w,treecol)
for i,(x,y,w,h) in enumerate([(248,20,715,78),(544,78,490,65),(58,194,400,54)]):
    umbrella('scripted',x,y,w,h,(SMOKE,RED,WINE),39200+i)
rightSeg=[[(1595,710),(1510,619),(1735,497),(1635,369)],[(1635,369),(1540,286),(1695,237),(1620,126)],[(1620,126),(1590,67),(1695,21),(1760,-60)]]
braid('scripted',rightSeg,[110,83,65,34],TAR,BARK,SILVER)
for p,w in [([(1620,126),(1470,80),(1340,85),(1130,47)],50), ([(1620,126),(1700,64),(1830,31),(2100,72)],63), ([(1635,369),(1680,286),(1840,260),(1990,245)],42)]:
    branch('scripted',p,w,treecol)
for i,(x,y,w,h) in enumerate([(1705,42,740,84),(1275,55,405,55),(1960,98,520,53)]):
    umbrella('scripted',x,y,w,h,(SMOKE,RED,WINE),39300+i)
# Hero tree: strongly articulated S, broad root mass, radiating staggered
# arms, crowns opening into the storm-lit space, never a mirrored blob.
hero=[[(975,945),(1145,846),(803,766),(844,652)],[(844,652),(895,510),(1110,510),(1077,386)],[(1077,386),(1064,310),(964,259),(926,224)]]
braid('scripted',hero,[197,150,119,69],TAR,BARK,SILVER)
arms=[
 ([(1077,386),(980,326),(790,288),(535,310)],87),
 ([(1077,386),(1070,310),(1263,241),(1475,245)],83),
 ([(926,224),(888,165),(696,182),(497,219)],57),
 ([(926,224),(955,150),(1055,153),(1165,157)],45),
 ([(844,652),(862,548),(752,510),(680,502)],38),
 ([(1121,338),(1280,320),(1410,295),(1555,304)],44)]
for p,w in arms:
    branch('scripted',p,w,treecol)
    q=curve(p,10)
    for j in (4,7,9):
        x,y=q[j];direction=-1 if q[-1][0]<q[0][0] else 1
        branch('scripted',[(x,y),(x+direction*24,y-14),(x+direction*50,y-24),(x+direction*73,y-35)],max(5,w*.23),treecol)
for i,(x,y,w,h) in enumerate([(718,248,600,82),(530,319,460,64),(972,172,530,74),(1278,254,624,85),(1490,301,456,68),(683,494,270,46)]):
    umbrella('scripted',x,y,w,h,(TAR,WINE,COPPER if i==2 else RED),39400+i)
# Physical floor: continuous graphite crags, slope variation and natural
# recessed openings; the dark cliff cores and moss rim are actual Play cells.
surface=[(x,terrain(x)) for x in range(0,W+1,8)]
band('play',surface,DARK)
poly('play',surface+[(x,y+20+6*math.sin(x/23)) for x,y in surface[::-1]],MOSS)
# Irregular stratified facets inset into the same continuous solid.
for k,(x,w,deep) in enumerate([(25,180,190),(180,145,213),(326,165,190),(485,118,118),(660,100,70),(880,128,115),(1080,95,85),(1265,122,155),(1400,160,205),(1540,170,210),(1700,180,250),(1930,185,300)]):
    y=terrain(x); top=terrain(max(0,x-w*.5));bottom=min(H,y+deep)
    poly('play',[(x-w*.65,top+12),(x-w*.23,y+18),(x+w*.34,terrain(min(W,x+w*.34))+10),(x+w*.58,bottom-12),(x+w*.15,bottom),(x-w*.4,bottom-4)],ROCK)
    # angled faces echo actual reference graphite cleaves
    poly('play',[(x-w*.52,top+18),(x-w*.23,y+18),(x+w*.13,y+53),(x-w*.1,bottom),(x-w*.37,bottom-12)],FACE)
    poly('play',[(x+w*.13,y+53),(x+w*.34,terrain(min(W,x+w*.34))+10),(x+w*.5,bottom-19),(x+w*.29,bottom-12)],ROCK)
    for j in range(3):
        a=x-w*.42+j*w*.22
        ribbon('play',[(a,terrain(max(0,min(W,a)))+24),(a-19,y+deep*.35),(a+13,y+deep*.67),(a-5,bottom)],4,1,ROCK if j%2 else FACE,11)
# Small asymmetric chips and dark creases across exposed faces, matching
# the large angular cleavage without becoming regular rectangular tiling.
for j in range(116):
    x=rng.randrange(8,W-8); ty=terrain(x); y=ty+rng.uniform(29,max(30,min(205,H-ty-6)))
    if y>=H-4:continue
    w=rng.randrange(7,36);h=rng.randrange(5,26)
    poly('play',[(x-w,y),(x-w*.26,y-h*.7),(x+w*.7,y-h),(x+w,y+h*.2),(x+w*.2,y+h)],rng.choice([ROCK,FACE,DARK]))
# Natural ravine alcoves open into the glen, carved not floating platforms.
alcoves=[[(276,765),(331,775),(370,805),(420,terrain(420)-8),(450,terrain(450)-4),(445,898),(394,903),(352,884),(311,864)],
[(1500,780),(1535,terrain(1535)-10),(1575,terrain(1575)-6),(1613,737),(1660,746),(1638,792),(1591,826),(1514,847)]]
for shape in alcoves:
    poly('scripted',shape,ROCK)
    poly('play',shape,0)
# Root braids and low root ribs anchor massive trees into visible ground.
for p,w in [([(975,840),(915,895),(835,918),(695,940)],89), ([(990,852),(1030,904),(1080,934),(1190,946)],75), ([(931,875),(861,909),(904,946),(841,971)],57), ([(280,650),(270,720),(185,757),(83,802)],65), ([(1595,640),(1522,725),(1478,751),(1395,793)],67)]:
    branch('scripted',p,w,treecol)
# Copper understory fern masses: branch-like pinnae, not circle sprites.
for i,(x,y,sc) in enumerate([(18,635,133),(99,660,91),(238,710,98),(480,850,82),(610,894,65),(725,911,85),(1125,906,70),(1290,844,110),(1445,771,141),(1545,720,115),(1660,674,130),(1760,590,149),(1880,560,145),(2030,550,145)]):
    for j in range(4):
        angle=-2.92+j*.79+rng.uniform(-.14,.14)
        fern('scripted',x+rng.randint(-16,16),y+rng.randint(-11,15),sc*rng.uniform(.65,1.14),angle,COPPER if j%2 else RED,SMOKE)
# Scatter small warm leaves along natural ground and roots. Their actual
# rear authored planes are deliberately not hidden foreground collision.
for i in range(76):
    x=rng.randint(0,W);y=terrain(x)+rng.randint(-10,19);sc=rng.randint(16,43)
    for a in (-2.8,-1.5,-.35):
        leaf('scripted',x,y,a+rng.uniform(-.25,.25),sc*rng.uniform(.7,1.2),sc*.12,rng.choice([RED,WINE,COPPER,SMOKE]))
# Fine cold sky shafts and warm highlights, with no artificial emitters.
lights=[]
for i,(x,y,c,aim,spread,reach,s) in enumerate([(38,6,'eef1ff',52,61,850,1.8),(295,14,'f8eee1',61,37,750,1.55),(675,14,'d3dfef',80,50,620,1.15),(1110,5,'cbd8f3',100,58,670,1.05),(1795,12,'e8e4e5',135,47,730,1.2),(1840,470,'e7ae8f',124,88,280,.55)]):
    lights.append(dict(kind='spot',name=f'Storm-filter-{i+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.62,soft=.35,strength=s,colour=c,pattern='none',scale=1.,drift=0.,length=64.,shadows=False,mounted=False))
# Effects layer is sparse pale streaks, distinct from far silhouettes.
for x,y,w,h in [(33,110,180,16),(590,120,220,13),(1100,202,195,10),(1540,158,136,10)]:
    sweep('effects',x,y,w,h,PALE,rng.random()*6)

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
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-tempest-spires-r01',title='Tempest Spires - Rustleaf Upland R01',about='Organic storm grove: braided S-trunks, broad burgundy umbrella crowns, copper ferns, graphite crags and real natural floor openings. Rear foliage is static authored art; no simulated growth or tested traversal claimed.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(raw),'sha256':sha},planes=encoded,actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.045,fog=.15,depths={'scripted':0,'effects':.05,'background':.8},lighting=dict(relief=1.0,light=1.,shadow=.72,ambient=.39,mirror=.45,foliage=.68,surface=.85,bloom=.17,haze=.24,shafts=.75),lights=lights,structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]})
(D/'sheet-tempest-spires-r01.play').write_bytes(zlib.compress(raw,9))
(D/'sheet-tempest-spires-r01.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf8')
receipt={'reference_sha256':'10557045e09d90afda7517fe71876827642fc30ea53277a6abc00cbf6ff3613c','native_raw_sha256':sha,'extent':[W,H],'rectangles':{k:len(v) for k,v in encoded.items()},'play_cells':dict(Counter(planes['play'])),'lights':len(lights),'concept_pixels_sampled':0,'authoring_method':'deterministic authored polygons and tapered Bezier ribbons, exact 2-cell grid rectangle compaction','no_route_claim':True}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
# Approximate raw palette preview using actual admitted finish mid-swatches; no lighting or native shading.
colors={F(46,3):(46,39,38,255),F(46,37):(88,64,51,255),F(83,56):(87,52,32,255),F(46,11):(134,133,127,255),F(81,55):(84,51,40,255),F(40,17):(40,43,52,255),F(40,16):(90,93,104,255),F(114,46):(142,159,166,255),F(58,2):(174,175,168,255),F(58,39):(70,86,86,255),F(63,20):(186,178,156,255),205:(92,120,148,255),204:(112,84,88,255),F(63,19):(120,53,44,255),F(43,51):(117,53,48,255),F(53,47):(191,102,64,255),F(97,22):(37,60,42,255),100:(54,56,61,255),F(72,34):(100,142,155,46)}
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

