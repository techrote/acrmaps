from pathlib import Path
from collections import Counter,deque
from array import array
import math,random,struct,zlib,json,hashlib
D=Path(__file__).parent
W,H,S=2048,1024,2
GW,GH=W//S,H//S
rng=random.Random(460110)
F=lambda m,f=0:m|(f<<16)
INK=F(40,17); SKY=F(63,30); BLUE=205; CLOUD=F(49,53); DEEP=101; SLATE=49; GRAY=F(40,16)
CHALK=99; LIMESTONE=38; PEAT=202; BASALT=100; EARTH=201; CHAR=90; ROOT=F(46,11); ROOT_D=F(46,3)
VIOLET=222; INDIGO=223; PLUM=F(63,123); LILAC=195; PALE=F(114,46)
WATER=3; BRINE=24; TURQ=197; COOL=F(72,29); HAZE=F(72,34); LIGHT=F(70,59)
STAIN=F(58,39); WHITE=105
planes={k:array('I',[0])*(GW*GH) for k in ('background','scripted','effects','play')}
def poly(layer, pts, m, clip=False):
 if len(pts)<3:return
 p=planes[layer];lo=max(0,int(min(y for x,y in pts)//S));hi=min(GH,math.ceil(max(y for x,y in pts)/S))
 for gy in range(lo,hi):
  y=(gy+.5)*S;hits=[]
  for (ax,ay),(bx,by) in zip(pts,pts[1:]+pts[:1]):
   if (ay<=y<by) or (by<=y<ay):hits.append(ax+(y-ay)*(bx-ax)/(by-ay))
  hits.sort()
  for a,b in zip(hits[::2],hits[1::2]):
   x=max(0,math.ceil(a/S-.5));xx=min(GW,math.ceil(b/S-.5))
   if xx>x:
    if clip:
     for i in range(gy*GW+x,gy*GW+xx):
      if p[i]!=0 and p[i] not in (WATER,BRINE):p[i]=m
    else:p[gy*GW+x:gy*GW+xx]=array('I',[m])*(xx-x)
def curve(p,n=18):
 return [tuple(sum(v[i]*q for v,q in zip(p,((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3))) for i in (0,1)) for t in [j/n for j in range(n+1)]]
def ribbon(layer,p,w0,w1,m,n=14,clip=False):
 pts=curve(p,n);a=[];b=[]
 for i,(x,y) in enumerate(pts):
  x0,y0=pts[max(i-1,0)];x1,y1=pts[min(i+1,n)];dx,dy=x1-x0,y1-y0;l=max(.01,math.hypot(dx,dy));r=(w0+(w1-w0)*i/n)/2
  a.append((x-dy/l*r,y+dx/l*r));b.append((x+dy/l*r,y-dx/l*r))
 poly(layer,a+b[::-1],m,clip)
def blob(layer,x,y,rx,ry,m,ph=0,n=44,clip=False):
 pts=[]
 for i in range(n):
  t=i*math.tau/n;r=1+.12*math.sin(t*5+ph)+.065*math.sin(t*9-ph)
  pts.append((x+rx*math.cos(t)*r,y+ry*math.sin(t)*r))
 poly(layer,pts,m,clip)
def band(layer,pts,m):poly(layer,pts+[(W,H),(0,H)],m)
def smooth(knots,x):
 x=max(0,min(W,x))
 for (a,b),(c,d) in zip(knots,knots[1:]):
  if a<=x<=c:
   t=(x-a)/(c-a);return b+(d-b)*(.5-.5*math.cos(t*math.pi))
 return knots[-1][1]
# Low expansive clouded night: moon as rear geological colour only, no raster.
band('background',[(0,0),(W,0)],SKY)
poly('background',[(1544+74*math.cos(i*math.tau/90),109+74*math.sin(i*math.tau/90)) for i in range(90)],WHITE)
for i in range(25):
 x=1544+rng.uniform(-52,52);y=109+rng.uniform(-52,52)
 if math.hypot(x-1544,y-109)<51:
  blob('background',x,y,rng.uniform(4,13),rng.uniform(3,9),rng.choice([PALE,LIMESTONE,BLUE]),rng.random()*6,16)
# Irregular vapor bands, irregular edge highlights, no broad repeat.
for x,y,rx,ry in [(90,65,195,54),(440,72,220,65),(810,104,140,62),(1050,175,270,45),(1790,193,280,58),(2010,115,175,44),(380,230,370,46),(790,260,270,29)]:
 for j in range(11):
  xx=x+rx*rng.uniform(-.8,.8);yy=y+ry*rng.uniform(-.4,.4);rrx=rx*rng.uniform(.18,.48);rry=ry*rng.uniform(.35,.72)
  blob('background',xx,yy,rrx,rry,CLOUD,rng.random()*6,23)
  if j%4==0:blob('background',xx+rrx*.1,yy-rry*.25,rrx*.62,rry*.34,BLUE,rng.random()*6,16)
# Far woodland contours deliberately layered by scale, sparse trunks/needle tips.
def fan_tree(layer,x,y,h,w,cols,seed):
 rr=random.Random(seed);dark,mid,rim=cols
 lean=rr.uniform(-.22,.22)*w;cx=x+lean;cy=y-h*.48
 trunk=[(x,y),(x-lean*.4,y-h*.25),(cx+lean*.2,cy+h*.08),(cx,cy)]
 ribbon(layer,trunk,max(3,w*.105),max(2,w*.05),dark,12)
 # unequal major forks, then coral needle fans ending in narrow, angled tips
 for j,t in enumerate([-.94,-.66,-.38,-.04,.28,.57,.88]):
  ex=cx+t*w*.56;ey=y-h*(.81+.18*(1-abs(t)))+rr.uniform(-.07,.065)*h
  bend=(cx+t*w*.24,cy-h*.07)
  ribbon(layer,[(cx,cy),(cx+t*w*.05,cy-h*.08),bend,(ex,ey)],max(2,w*.048),1.5,mid,10)
  for k in range(3 if h<48 else 5):
   a=-math.pi*.5+(k-2)*.37+t*.32+rr.uniform(-.10,.10)
   ln=h*rr.uniform(.115,.24);px=ex+math.cos(a)*ln;py=ey+math.sin(a)*ln
   ribbon(layer,[(ex,ey),(ex+math.cos(a)*ln*.25,ey+math.sin(a)*ln*.22),(px-t*w*.015,py+ln*.15),(px,py)],max(2.25,w*.024),1.35,rim if k%2 else mid,7)
   if h>64 and k%2==0:
    for s in (-1,1):
     aa=a+s*.56;dd=ln*.35
     ribbon(layer,[(px,py),(px+math.cos(aa)*dd*.3,py+math.sin(aa)*dd*.3),(px+math.cos(aa)*dd*.7,py+math.sin(aa)*dd*.7),(px+math.cos(aa)*dd,py+math.sin(aa)*dd)],2.1,1.2,rim,5)
for k,(base,amp,spacing,hh,col) in enumerate([(386,38,28,35,(INK,CLOUD,BLUE)),(453,42,36,53,(INK,PLUM,INDIGO)),(510,39,43,71,(DEEP,INDIGO,VIOLET))]):
 ridge=lambda x:base+amp*math.sin(x/(145+26*k)+k*.9)+13*math.sin(x/51+k)+7*math.sin(x/19)
 band('background',[(x,ridge(x)) for x in range(0,W+1,8)],col[0])
 for j,x0 in enumerate(range(-18,W+30,spacing)):
  x=x0+rng.uniform(-8,8);y=ridge(x)+6;h=hh*rng.uniform(.60,1.45)
  fan_tree('background',x,y,h,h*rng.uniform(.78,1.5),col,46000+k*200+j)
# Mist outlined through multiple rear woodland depths, never foreground opacity.
for j in range(32):
 x=rng.uniform(0,W);y=414+30*math.sin(x/212)+rng.uniform(-22,55)
 blob('effects',x,y,rng.uniform(32,100),rng.uniform(3,9),HAZE,rng.random()*6,18)
# Foreground cross-section: pale raised left porous shelf and fractured right promontory,
# shallow centre with dark raised hummocks and actual separate wet pockets.
knots=[(0,174),(115,195),(255,224),(350,262),(415,405),(455,526),(512,526),(560,599),(655,610),(710,533),(775,523),(827,533),(886,602),(965,613),(1038,539),(1090,530),(1165,552),(1221,626),(1315,622),(1370,545),(1440,526),(1506,559),(1570,596),(1624,563),(1680,456),(1790,358),(1935,289),(2048,282)]
def surf(x):return smooth(knots,x)+6*math.sin(x/23)+3.7*math.sin(x/9.6)+3*math.sin(x/47)
surface=[(x,surf(x)) for x in range(0,W+1,4)]
band('play',surface,BASALT)
# Geologic undulating mineral seams; clip to existing ground, no detached decoration.
for j,(b,thick,mat) in enumerate([(735,160,LIMESTONE),(872,85,GRAY),(953,60,CHALK),(1031,42,INK)]):
 def line(x):return b+38*math.sin(x/(137+j*36)+j*.6)+18*math.sin(x/54+j*1.3)+7*math.sin(x/18)
 top=[(x,line(x)) for x in range(0,W+1,7)]
 poly('play',top+[(x,y+thick+16*math.sin(x/91+j)) for x,y in top[::-1]],mat,True)
# Cap dark peat hummocks, left and right pale mineral skin with broken strata.
poly('play',surface+[(x,y+64+19*math.sin(x/59)+10*math.sin(x/18)) for x,y in surface[::-1]],PEAT,True)
poly('play',surface+[(x,y+17+8*math.sin(x/29)) for x,y in surface[::-1]],EARTH,True)
for lo,hi in [(0,432),(1660,2048)]:
 pts=[(x,surf(x)) for x in range(lo,hi+1,4)]
 poly('play',pts+[(x,y+148+28*math.sin(x/58)+10*math.sin(x/21)) for x,y in pts[::-1]],LIMESTONE,True)
 poly('play',pts+[(x,y+17+7*math.sin(x/15)) for x,y in pts[::-1]],CHALK,True)
# Mineral flakes and asymmetric fractured facets.
for j in range(200):
 x=rng.uniform(0,W); y=max(surf(x)+8,rng.uniform(surf(x),H-5));w=rng.uniform(10,41);h=rng.uniform(5,25)
 m=rng.choice([GRAY,LIMESTONE,CHALK,BASALT,EARTH]) if x<440 or x>1650 else rng.choice([GRAY,EARTH,PEAT,BASALT,LIMESTONE])
 poly('play',[(x-w,y),(x-w*.48,y-h*.88),(x+w*.2,y-h),(x+w,y-h*.12),(x+w*.43,y+h*.65),(x-w*.38,y+h*.4)],m,True)
# Branching hollows and near-surface natural eroded side openings. No geometric platforms.
caves=[(68,300,82,35),(238,310,89,36),(329,403,118,47),(113,474,112,32),(171,601,85,37),(398,633,77,31),(570,760,99,38),(775,731,72,38),(1008,775,112,41),(1233,740,82,31),(1420,823,106,46),(1590,734,101,43),(1820,551,107,46),(1930,646,113,44),(1940,823,82,38),(263,822,92,43),(508,903,78,34),(897,892,82,38),(1230,931,79,31)]
for i,(x,y,rx,ry) in enumerate(caves):
 blob('play',x,y,rx*1.17,ry*1.30,LIMESTONE,i*.76,44,True)
 blob('play',x,y-2,rx*1.08,ry*1.12,CHALK,i*.76,44,True)
 blob('scripted',x,y,rx*1.11,ry*1.18,INK,i*.76)
 blob('play',x,y,rx,ry,0,i*.76)
 # irregular pale rim integrated with the lower overburden
 for k in range(4):
  a=rng.uniform(.05,math.pi-.05);px=x+math.cos(a)*rx*.87;py=y+math.sin(a)*ry*.88
  blob('play',px,py,rng.uniform(10,22),rng.uniform(4,10),CHALK,rng.random()*6,15,True)
# Jagged thin fractures on pale strata and mineral rims: contiguous authored rock, not artificial tiles.
for j in range(185):
 x=rng.uniform(0,W);y=rng.uniform(surf(x)+28,H-10);w=rng.uniform(12,42);h=rng.uniform(9,25)
 col=rng.choice([GRAY,INK,SLATE,LIMESTONE])
 ribbon('play',[(x-w,y),(x-w*.27,y-h*.75),(x+w*.35,y+h*.6),(x+w,y-h*.35)],rng.uniform(2.0,4.5),1.6,col,8,True)
# Branching seep channels connecting actual hollows, as narrow rear exposed seams.
for p in [[(314,403),(380,455),(260,527),(171,601)],[(570,760),(626,795),(724,675),(775,731)],[(1008,775),(1080,808),(1160,708),(1233,740)],[(1420,823),(1530,860),(1510,766),(1590,734)],[(1820,551),(1890,587),(1890,620),(1930,646)],[(263,822),(317,857),(408,904),(508,903)]]:
 ribbon('scripted',p,19,13,STAIN,20);ribbon('play',p,14,10,0,20);ribbon('scripted',p,3,2,COOL,20)
# Root-rich exposed peat. Real thin woody/slate-coloured veins constrained inside existing solid.
for j in range(88):
 x=rng.uniform(0,W);y=surf(x)+rng.uniform(4,19);end=y+rng.uniform(60,155);lean=rng.uniform(-36,36)
 p=[(x,y),(x+lean*.2,y+23),(x+lean*.6,end-30),(x+lean,end)]
 ribbon('play',p,rng.uniform(5,9),2,ROOT_D,14,True)
 ribbon('play',[(a+1,b) for a,b in p],3,1.4,ROOT,14,True)
 for k in (2,5,8):
  q=curve(p,11)[k];d=rng.choice([-1,1])*rng.uniform(15,39)
  ribbon('play',[q,(q[0]+d*.3,q[1]+8),(q[0]+d*.74,q[1]+19),(q[0]+d,q[1]+rng.uniform(28,48))],3.5,1.3,ROOT,8,True)
# Dark cave fungus accents represented solely in editable rear art, not living mechanics.
for i,(x,y,rx,ry) in enumerate(caves):
 for j in range(rng.randint(3,8)):
  xx=x+rng.uniform(-rx*.52,rx*.52);yy=y+ry*.66;hh=rng.uniform(5,14)
  ribbon('scripted',[(xx,yy),(xx-1,yy-hh*.3),(xx+1,yy-hh*.8),(xx,yy-hh)],2.3,2.1,BLUE,7)
  blob('scripted',xx,yy-hh,hh*.43,hh*.20,INDIGO,rng.random()*6,15)
  blob('scripted',xx,yy-hh-1,hh*.26,hh*.10,COOL,rng.random()*6,13)
# Surface woodland: enough variation, repeated families at macro scale without giant hero tree.
for j,x0 in enumerate(range(13,W,48)):
 x=x0+rng.uniform(-14,14);y=surf(x)-2
 if any(a<x<b for a,b in [(530,680),(860,980),(1200,1330),(1540,1610)]):continue
 h=rng.uniform(35,86)*(1.14 if x<400 or x>1660 else .86)
 fan_tree('scripted',x,y,h,h*rng.uniform(.75,1.35),(DEEP,PLUM,rng.choice([INDIGO,VIOLET,LILAC])),46600+j)
for j in range(114):
 x=rng.uniform(0,W);y=surf(x)-2
 if any(a<x<b for a,b in [(530,680),(860,980),(1200,1330),(1540,1610)]):continue
 sc=rng.uniform(7,25)
 for a in (-1.05,-1.55,-2.10):
  ex=x+math.cos(a)*sc;ey=y+math.sin(a)*sc
  ribbon('scripted',[(x,y),(x+math.cos(a)*sc*.28,y-sc*.2),(ex+2,ey+3),(ex,ey)],2.4,1.2,rng.choice([PALE,VIOLET,INDIGO,BLUE]),6)
# Construct exactly closed-at-initial-level independent shallow Water/Brine pockets.
water_rows=[]
for lo,hi,level,mat in [(512,708,557,WATER),(821,1037,568,BRINE),(1168,1370,579,WATER),(1495,1660,574,BRINE)]:
 p=planes['play'];count=0
 for gx in range(max(0,lo//S),min(GW,hi//S)):
  sx=(gx+.5)*S;top=int(math.ceil(surf(sx)/S-.5))
  # fill only true surface-open cells, stop at physical substrate not below cave holes
  if top<=level//S:continue
  for gy in range(level//S,min(top,GH)):
   idx=gy*GW+gx
   if p[idx]==0:p[idx]=mat;count+=1
 water_rows.append({'range':[lo,hi],'level':level,'material':mat,'cells':count*S*S})
 # waterline sparkle is separate art, not collision
 for k in range(5):
  x=rng.uniform(lo+30,hi-30)
  ribbon('effects',[(x-12,level-1),(x-6,level-2),(x+5,level-2),(x+14,level-1)],2.7,1.5,COOL,7)
# Remove only isolated geometry from design construction; preserve native anchor topology.
p=planes['play'];solid=lambda m:m!=0 and m not in (WATER,BRINE)
stack=deque(i for i in range((GH-1)*GW,GH*GW) if solid(p[i]));seen=set(stack)
while stack:
 i=stack.popleft()
 for j in (i-1,i+1,i-GW,i+GW):
  if 0<=j<len(p) and abs(j%GW-i%GW)<=1 and solid(p[j]) and j not in seen:seen.add(j);stack.append(j)
removed=0
for i,m in enumerate(p):
 if solid(m) and i not in seen:p[i]=0;removed+=1
print("anchored",len(seen)*S*S,"removed",removed*S*S); assert len(seen)>170000
# Confirm wet subrange cannot reach outer edges/bottom at initial level through actual grid.
wet=[]
for r in water_rows:
 mat=r['material'];row=r['level']//S;lo,hi=r['range'];start=[i for i in range(row*GW+lo//S,row*GW+hi//S) if p[i]==mat]
 assert start,r
 q=deque(start);v=set(start)
 while q:
  i=q.popleft()
  for j in (i-1,i+1,i-GW,i+GW):
   if 0<=j<len(p) and j//GW>=row and abs(j%GW-i%GW)<=1 and not solid(p[j]) and j not in v:v.add(j);q.append(j)
 edge=any(i%GW in (0,GW-1) or i//GW==GH-1 for i in v)
 assert not edge,r
 wet.append({**r,'reachable_void_or_liquid_below_level':len(v)*S*S,'no_outer_edge_below_level':not edge})
lights=[]
for i,(x,y,c,aim,spread,reach,s) in enumerate([(1544,18,'c9defb',110,70,950,1.2),(1780,35,'a6b9ff',129,64,750,.7),(490,30,'93b6de',76,64,640,.55),(200,318,'7a9ee6',88,88,210,.52),(760,707,'74c7ff',86,105,128,.52),(1420,800,'6ca9f5',90,100,145,.5),(1820,547,'74bfff',95,105,155,.48),(490,756,'63bde9',90,120,120,.42)]):
 lights.append(dict(kind='spot',name=f'Moon-seep-{i+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.62,soft=.35,strength=s,colour=c,pattern='none',scale=1.,drift=0.,length=64.,shadows=False,mounted=False))
def rects(a):
 out=[];prev={}
 for y in range(GH):
  nxt={};x=0
  while x<GW:
   m=a[y*GW+x];start=x;x+=1
   while x<GW and a[y*GW+x]==m:x+=1
   if not m:continue
   key=(start,x,m)
   if key in prev:idx=prev[key];out[idx][3]+=S
   else:idx=len(out);out.append([start*S,y*S,(x-start)*S,S,m])
   nxt[key]=idx
  prev=nxt
 return out
encoded={k:rects(v) for k,v in planes.items() if k!='play'}
raw=bytearray()
for y in range(GH):
 row=b''.join(struct.pack('<HB',m&65535,m>>16)*S for m in p[y*GW:(y+1)*GW]);raw.extend(row*S)
sha=hashlib.sha256(raw).hexdigest()
assert len(raw)==W*H*3
assert all(len(v)<32768 for v in encoded.values()),{k:len(v) for k,v in encoded.items()}
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-moonbrine-shelf-r01',title='The Moonbrine Shelf - Indigo Halophyte Forest R01',about='Moonlit macro woodland, branching needle fans, dark peat hummocks, limestone weathering and connected exposed natural hollows, separate true shallow fictional seep pockets. Rear decoration is static and not live flora.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(raw),'sha256':sha},planes=encoded,actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.04,fog=.15,depths={'scripted':0,'effects':.06,'background':.8},lighting=dict(relief=1.,light=1.,shadow=.78,ambient=.27,mirror=.57,foliage=.68,surface=.85,bloom=.18,haze=.3,shafts=.52),lights=lights,structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]})
(D/'sheet-moonbrine-shelf-r01.play').write_bytes(zlib.compress(raw,9))
(D/'sheet-moonbrine-shelf-r01.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf8')
receipt={'reference_sha256':'560d4836e803086fff23b903dfa2531fbd4588219eedcd183f0ecf4e2dc63278','reference_git_blob':'58d1012d6860d4434d387c15b9aeceb9d512620e','native_raw_sha256':sha,'extent':[W,H],'rectangles':{k:len(v) for k,v in encoded.items()},'play_cells':dict(Counter({m:n*S*S for m,n in Counter(p).items()})),'anchored_solid_cells':len(seen)*S*S,'isolated_construction_removed':removed*S*S,'wet_pockets':wet,'lights':len(lights),'cavities_authored':len(caves),'concept_pixels_sampled':0,'no_route_claim':True}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
# Exact mid swatch colors from admitted material LUT/finish table, with diagnostic
# night tint only; physical and native renderer colors are not modified.
colors={INK:0x282b34ff,SKY:0x1d2a3eff,BLUE:0x5c7894ff,CLOUD:0x344858ff,DEEP:0x181320ff,SLATE:0x465363ff,GRAY:0x5a5d68ff,CHALK:0xeae7dcff,LIMESTONE:0xc5bfafff,PEAT:0x543a2cff,BASALT:0x36383dff,EARTH:0x3a3842ff,CHAR:0x262121ff,ROOT:0x86857fff,ROOT_D:0x2e2726ff,VIOLET:0x7060a0ff,INDIGO:0x606eb2ff,PLUM:0x3f2752ff,LILAC:0xd5bedeff,PALE:0x8e9fa6ff,WATER:0x2f7fd2ff,BRINE:0x5ca6c2ff,TURQ:0x72ebd1ff,COOL:0x8cbccaff,HAZE:0x648e9b2e,LIGHT:0xc4ddd7ff,STAIN:0x465656ff,WHITE:0xe8f0f8ff}
assert not set(v for p0 in planes.values() for v in set(p0) if v and v not in colors)
lines=[]
for y in range(GH):
 line=bytearray()
 for x in range(GW):
  i=y*GW+x;r,g,b=8,11,18
  for k in ('background','scripted','effects','play'):
   m=planes[k][i]
   if m:
    c=colors[m];rr,gg,bb,a=(c>>24)&255,(c>>16)&255,(c>>8)&255,c&255
    r=(r*(255-a)+rr*a)//255;g=(g*(255-a)+gg*a)//255;b=(b*(255-a)+bb*a)//255
  line.extend([r,g,b])
 lines.append(b'\0'+line)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
(D/'palette-diagnostic.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',GW,GH,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(lines),9))+chunk(b'IEND',b''))
print(json.dumps(receipt))

