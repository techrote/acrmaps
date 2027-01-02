"""Original authored map from the visual brief, not a sampled concept bitmap."""
from pathlib import Path
from array import array
from collections import Counter, deque
import random, math, struct, zlib, json, hashlib
D=Path(__file__).parent
W,H=2048,1024; S=2; GW,GH=W//S,H//S
rng=random.Random(453219)
F=lambda mat,finish=0:mat|(finish<<16)
SKY=99; CLOUD=98; HAZE=38; FAR=205; VIOLET=204; PLUM=F(63,123)
OXIDE=F(63,19); RED=204; SLATE=49; ROCK=F(40,16); INK=F(40,17); BASALT=100
PALE=38; IVORY=98; GRAY=F(40,18); MOSS=F(97,22); GOLD=F(97,24); GREEN=F(97,38)
BARK=F(46,37); TRUNK=F(46,3); LICHEN=218; FERN=190; RUSSET=48; RUST=103; TEAL=F(63,43)
FARTEAL=F(72,35); WHITE=F(72,29); WATER=3
planes={k:array('I',[0])*(GW*GH) for k in ('background','scripted','effects','play')}
def poly(layer,pts,m):
 a=planes[layer];lo=max(0,int(min(y for x,y in pts)//S));hi=min(GH,math.ceil(max(y for x,y in pts)/S))
 for gy in range(lo,hi):
  y=(gy+.5)*S; hits=[]
  for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
   if y0<=y<y1 or y1<=y<y0:hits.append(x0+(y-y0)*(x1-x0)/(y1-y0))
  hits.sort()
  for i,j in zip(hits[::2],hits[1::2]):
   x=max(0,math.ceil(i/S-.5)); xx=min(GW,math.ceil(j/S-.5))
   if xx>x:a[gy*GW+x:gy*GW+xx]=array('I',[m])*(xx-x)
def points(points,x):
 for (a,u),(b,v) in zip(points,points[1:]):
  if a<=x<=b:
   t=(x-a)/(b-a);t=t*t*(3-2*t);return u+(v-u)*t
 return points[0][1] if x<points[0][0] else points[-1][1]
def profile(knots,x,jag=0):
 return points(knots,x)+jag*(math.sin(x*.028)+.38*math.cos(x*.073)+.19*math.sin(x*.18))
def ellipse(layer,x,y,rx,ry,m,tilt=0,n=26):
 pts=[]
 for i in range(n):
  t=i*math.tau/n;u=math.cos(t)*rx;v=math.sin(t)*ry
  pts.append((x+u*math.cos(tilt)-v*math.sin(tilt),y+u*math.sin(tilt)+v*math.cos(tilt)))
 poly(layer,pts,m)
def rockpoly(layer,x,y,rx,ry,m,tilt=0,seed=0,facets=13,base=1):
 rr=random.Random(seed)
 pts=[]
 for i in range(facets):
  t=i*math.tau/facets;u=math.cos(t)*rx*(.88+.18*rr.random());v=math.sin(t)*ry*(.86+.16*rr.random())
  pts.append((x+u*math.cos(tilt)-v*math.sin(tilt),min(y+ry*base,y+u*math.sin(tilt)+v*math.cos(tilt))))
 poly(layer,pts,m)
def ribbon(layer,ctrl,w0,w1,m,n=20):
 pts=[]
 for i in range(n+1):
  t=i/n;w=((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3)
  pts.append(tuple(sum(p[j]*q for p,q in zip(ctrl,w)) for j in (0,1)))
 a=[];b=[]
 for i,(x,y) in enumerate(pts):
  u,v=pts[max(0,i-1)];q,r=pts[min(n,i+1)];dx,dy=q-u,r-v;l=max(1,math.hypot(dx,dy));w=(w0+(w1-w0)*i/n)/2
  a.append((x-dy/l*w,y+dx/l*w));b.append((x+dy/l*w,y-dx/l*w))
 poly(layer,a+b[::-1],m)
def hill(layer,fn,m):
 pts=[(x,fn(x)) for x in range(-16,W+17,12)];poly(layer,pts+[(W+16,H+4),(-16,H+4)],m)
def canopy(layer,x,y,scale,wind,far=False):
 # Low wide wind-shaped crowns on a curved trunk, split into asymmetric lobes.
 h=scale*rng.uniform(.50,.78);u=x+wind*scale*.28;v=y-h
 trunk=PLUM if far else TRUNK
 colors=(VIOLET,FARTEAL,FAR) if far else (TEAL,MOSS,LICHEN)
 ribbon(layer,[(x,y+3),(x-wind*scale*.13,y-h*.31),(u-wind*scale*.12,v+h*.19),(u,v+2)],max(2,scale*.12),max(1,scale*.036),trunk,12)
 for side,offset in [(-1,-.34),(1,.29),(1,.60)]:
  ex=u+offset*scale*wind;ey=v+scale*(.05+abs(offset)*.06)
  ribbon(layer,[(u-wind*scale*.06,v+h*.18),(u,v+h*.1),(ex-wind*scale*.11,ey),(ex,ey-2)],max(2,scale*.055),1,trunk,9)
  ellipse(layer,ex,ey,scale*(.35+abs(offset)*.07),max(3,scale*.15),colors[0],-.10*wind,14)
  if not far:poly(layer,[(ex-scale*.22,ey),(ex-scale*.1,ey-scale*.08),(ex+scale*.14,ey-scale*.10),(ex+scale*.24,ey-scale*.018),(ex+scale*.04,ey-scale*.03)],colors[2])
 ellipse(layer,u,v-scale*.055,scale*.36,max(3,scale*.14),colors[1],-.08*wind,14)
def fern(layer,x,y,scale,angle,m=RUSSET):
 for j in range(5):
  a=angle+(.47*(j-2));d=(math.cos(a),math.sin(a));l=scale*(1-abs(j-2)*.13)
  ex=x+d[0]*l;ey=y+d[1]*l; ribbon(layer,[(x,y),(x+d[0]*l*.26,y+d[1]*l*.25),(ex-d[0]*l*.3,ey-d[1]*l*.1),(ex,ey)],max(2,scale*.07),1,m,10)
  for t in (.44,.70):
   u=x+(ex-x)*t;v=y+(ey-y)*t
   for side in (-1,1):
    z=a+side*.82;w=l*.2*(1-t*.65)
    poly(layer,[(u,v),(u+math.cos(z)*w-math.sin(z)*2,v+math.sin(z)*w+math.cos(z)*2),(u+math.cos(z)*w*1.35,v+math.sin(z)*w*1.35),(u+math.cos(z)*w+math.sin(z)*2,v+math.sin(z)*w-math.cos(z)*2)],m)
# Cloudcream sky, pale diffuse cloud banks. No concept pixels are sampled.
poly('background',[(0,0),(W,0),(W,H),(0,H)],SKY)
for cx,cy,rx,ry in [(240,110,175,38),(705,58,310,68),(1150,112,195,45),(1630,58,250,68),(1810,190,220,41)]:
 for q in range(5):
  ellipse('background',cx+rng.uniform(-rx*.6,rx*.6),cy+rng.uniform(-ry*.5,ry*.5),rx*rng.uniform(.45,.7),ry*rng.uniform(.44,.9),CLOUD,-.08,24)
far_knots=[(0,240),(200,168),(420,235),(675,155),(925,225),(1140,302),(1360,218),(1610,120),(1870,142),(2048,70)]
mid_knots=[(0,290),(180,261),(440,342),(690,256),(930,334),(1160,388),(1400,320),(1620,260),(1830,206),(2048,185)]
farfn=lambda x:profile(far_knots,x,7);midfn=lambda x:profile(mid_knots,x,8)
hill('background',farfn,FAR)
for x in range(20,W-5,27):
 if rng.random()<.85:canopy('background',x,farfn(x)+1,rng.uniform(12,24),1,True)
hill('background',midfn,VIOLET)
for x in range(25,W-8,31):
 if rng.random()<.86:canopy('background',x,midfn(x)+1,rng.uniform(13,24),1,True)
# Two tall asymmetric erosional bodies at the back of the open valley.
near_knots=[(0,88),(140,42),(245,90),(300,202),(410,235),(540,310),(685,402),(820,449),(970,502),(1090,552),(1200,529),(1340,461),(1480,379),(1630,261),(1770,196),(1890,101),(2048,130)]
nearfn=lambda x:profile(near_knots,x,10)
# Warped ribbons in rear rock mass: layered curves fold around gullies rather
# than perfectly parallel contour bands. They remain actual authored cells.
def folded(layer,fn,colors,depth,offset):
 a=planes[layer]
 for gx in range(GW):
  x=(gx+.5)*S; top=fn(x)
  for gy in range(max(0,int(top//S)),GH):
   y=(gy+.5)*S
   if y<top:continue
   delta=y-top
   z=delta+49*math.sin(x/135+delta/180+offset)+15*math.sin(x/67-delta/85)+8*math.cos(delta/52+x/91)
   band=int(z/depth);frac=(z/depth)-band
   local=math.sin(x/91+delta/66)+.5*math.cos(x/37-delta/59)
   # Thin seams run discontinuously; broad material body stays coherent.
   tone=colors[0] if local>-.45 else colors[1]
   if band%4==0 and frac<.24 and local>-.8:tone=colors[2]
   elif band%3==1 and frac<.17:tone=colors[3]
   elif band%5==2 and frac<.4 and math.sin(x/119+band)>.35:tone=colors[2]
   elif delta>170 and local<-.85:tone=colors[3]
   a[gy*GW+gx]=tone
folded('scripted',nearfn,[RED,PLUM,OXIDE,INK],37,.7)
# Broken thin facets clustered on steep exposures; preserve the broad
# smooth folded contours but vary local rock texture and orientation.
def facets(layer,fn,count,colors):
 for j in range(count):
  x=rng.randrange(30,W-30);y=fn(x)+rng.randrange(32,310)
  width=rng.randrange(13,52);height=rng.randrange(9,27)
  drift=(fn(x+16)-fn(x-16))/32
  dx=width*(1 if drift>=0 else -1);dy=height*min(1.3,abs(drift)+.24)
  if y+dy<H-10:
   poly(layer,[(x-width*.55,y-height*.32),(x-width*.10,y-height*.55),(x+dx*.68,y+dy),(x+dx*.31,y+dy+height*.30),(x-width*.37,y+height*.2)],rng.choice(colors))
facets('scripted',nearfn,110,[PLUM,RED,OXIDE,INK])
# Deep natural hollows in rear mass, dark faces/inner scarps.
for x,y,rx,ry,t in [(170,350,90,70,-.36),(360,394,69,79,-.48),(575,520,96,72,.41),(824,623,142,72,.28),(1080,680,94,63,-.14),(1390,592,79,77,.45),(1650,410,58,72,.25),(1930,286,65,72,-.16)]:
 rockpoly('scripted',x,y,rx*.96,ry*.89,OXIDE,t,seed=int(x),facets=13)
 rockpoly('scripted',x+9,y+9,rx*.82,ry*.75,INK,t-.11,seed=int(x)+1,facets=11)
 poly('scripted',[(x-rx*.58,y+ry*.16),(x-rx*.40,y-ry*.26),(x-rx*.24,y-ry*.34),(x-rx*.15,y+ry*.32),(x-rx*.35,y+ry*.62)],PLUM)
# Mineral sill mass emerges at a diagonal but not a straight slab: a
# broad irregular projection aligned with the eastern hillside.
poly('scripted',[(1385,466),(1450,402),(1514,385),(1580,309),(1650,338),(1710,256),(1796,241),(1838,187),(1925,205),(2020,148),(2048,240),(1970,320),(1870,350),(1770,392),(1650,428),(1530,489),(1430,509)],GRAY)
# Rounded pale tors in the east behind the actual ground line.
for x,y,rx,ry,t in [(1460,389,61,92,.12),(1578,334,69,109,.2),(1660,292,60,102,-.13),(1760,227,48,106,.2),(1882,178,57,111,-.18),(1980,241,73,126,.17)]:
 rockpoly('scripted',x,y+ry*.14,rx*1.20,ry,GRAY,t,seed=int(x),facets=12,base=.78)
 rockpoly('scripted',x-8,y-7,rx*.87,ry*.86,PALE,t,seed=int(x)+13,facets=11,base=.8)
 poly('scripted',[(x-rx*.72,y-ry*.39),(x-rx*.22,y-ry*.76),(x+rx*.24,y-ry*.79),(x+rx*.36,y-ry*.28),(x-rx*.37,y-ry*.12)],IVORY)
 poly('scripted',[(x-rx*.62,y-ry*.46),(x-rx*.32,y-ry*.67),(x+rx*.06,y-ry*.67),(x+rx*.28,y-ry*.5),(x-rx*.14,y-ry*.42)],GOLD)
 for j in range(3):
  u=x-rx*.42+j*rx*.36;ribbon('scripted',[(u,y-ry*.55),(u+17,y-ry*.15),(u-9,y+ry*.22),(u+9,y+ry*.75)],3,1,GRAY,14)
# Groves attach to the actual rear slopes and lower curved rims.
rear_count=0
for x in range(20,W-10,25):
 if rng.random()<.83:
  y=nearfn(x)+rng.randrange(0,10);canopy('scripted',x,y,rng.uniform(15,32),1 if x<1380 else -1);rear_count+=1
for x0,y0,x1,y1 in [(15,299,570,539),(285,432,1040,677),(760,595,1390,730),(1320,610,2040,374)]:
 for x in range(x0,x1,27):
  if rng.random()<.72:
   t=(x-x0)/(x1-x0);y=y0+(y1-y0)*t+24*math.sin(t*math.pi*2)+rng.randrange(-10,11)
   ribbon('scripted',[(x-12,y+6),(x-4,y+4),(x+3,y+6),(x+14,y+10)],6,3,MOSS,8)
   canopy('scripted',x,y,rng.uniform(15,29),1 if x<1380 else -1);rear_count+=1
# Actual collision terrain: angular folded slate hillside and uneven hollow.
ground_knots=[(0,538),(95,496),(210,551),(315,621),(435,672),(535,739),(665,804),(760,850),(850,893),(935,948),(1050,969),(1160,957),(1260,921),(1370,857),(1470,788),(1580,735),(1690,684),(1810,619),(1920,562),(2048,518)]
ground=lambda x:profile(ground_knots,x,9)
folded('play',ground,[RED,SLATE,ROCK,INK],31,1.5)
facets('play',ground,150,[SLATE,RED,ROCK,INK])
# Moss on exposed ground only, coherent rim patches rather than boxes.
for gx in range(GW):
 x=(gx+.5)*S;gy=max(0,int(ground(x)//S))
 if math.sin(x*.036)+.57*math.cos(x*.091)>.05:
  for k in range(gy,min(GH,gy+2+int(1.5*(1+math.sin(x*.057))))):
   if planes['play'][k*GW+gx]:planes['play'][k*GW+gx]=GOLD if (gx//9)%3==0 else MOSS
# Three genuine naturally shaped recesses carved in physical Play. Native
# material backing is separately editable rear art; no fabricated platforms.
for x,y,rx,ry,t in [(95,638,52,54,-.4),(302,749,84,63,-.36),(560,878,66,46,.26),(1580,858,60,53,-.45),(1864,746,92,61,-.31)]:
 rockpoly('scripted',x,y,rx*1.10,ry*1.10,INK,t,seed=int(x)+25,facets=12)
 rockpoly('play',x,y,rx,ry,0,t,seed=int(x)+25,facets=12)
for p,w in [([(0,618),(26,625),(59,682),(95,638)],25), ([(258,728),(230,683),(204,635),(200,552)],22), ([(1580,858),(1625,814),(1670,718),(1705,676)],20)]:
 ribbon('scripted',p,w+4,7,INK,20);ribbon('play',p,w,10,0,20)
# Pale rounded physical outcrops rooted deeply inside the eastern mass.
for x,y,rx,ry,t in [(1474,780,43,51,-.1),(1610,715,42,68,.17),(1730,669,46,59,-.17),(1850,595,58,76,.13),(1985,526,50,81,-.1)]:
 rockpoly('play',x,y+ry*.10,rx*1.1,ry,GRAY,t,seed=int(x)+91,facets=11,base=.78)
 rockpoly('play',x-5,y-8,rx*.91,ry*.84,PALE,t,seed=int(x)+36,facets=10,base=.78)
 poly('play',[(x-rx*.66,y-ry*.24),(x-rx*.49,y-ry*.67),(x+rx*.08,y-ry*.78),(x+rx*.27,y-ry*.43),(x-rx*.12,y-ry*.34)],IVORY)
 for j in range(2):
  u=x-rx*.35+j*rx*.64;ribbon('play',[(u,y-ry*.75),(u+13,y-ry*.18),(u-11,y+ry*.29),(u+8,y+ry*.75)],4,2,GRAY,14)
 ellipse('play',x+rx*.22,y-ry*.12,rx*.37,ry*.13,MOSS,-.33,19)
# Actual water filled to y913 only in connected central hollow supported by terrain.
# A flood through empty space under the waterline would fail loudly.
surface=912; start=(surface//S)*GW+1044//S; a=planes['play'];assert a[start]==0
seen={start};q=deque([start])
while q:
 i=q.popleft();y,x=divmod(i,GW)
 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
  if 0<=nx<GW and surface//S<=ny<GH:
   j=ny*GW+nx
   if a[j]==0 and j not in seen:seen.add(j);q.append(j)
assert all(330<i%GW<720 and i//GW<GH-1 for i in seen),(min(i%GW for i in seen),max(i%GW for i in seen))
for i in seen:a[i]=WATER
# Tiny crowns, russet fern clusters and natural channels all rooted visually
# at the current land silhouette. Foliage in rear dressing is not claimed live.
front_count=0
for x in range(15,W-12,20):
 y=ground(x)
 if y>surface-12:continue
 if rng.random()<.83:
  canopy('scripted',x,y+5,rng.uniform(15,34),1 if x<1290 else -1);front_count+=1
 for j in range(2):
  if rng.random()<.73:fern('scripted',x+rng.randrange(-11,11),y+4,rng.uniform(12,22),-1.55+rng.uniform(-.28,.28),RUSSET if j==0 else RUST)
# Narrow static waterfall threads in rear only, intentionally distinct from
# simulation: actual freshwater retained in central Play pool.
for p in [[(408,373),(397,443),(421,523),(449,605)],[(806,550),(774,594),(805,650),(810,733)],[(1163,685),(1184,748),(1175,824),(1150,905)],[(1730,350),(1711,434),(1750,496),(1716,565)],[(1505,560),(1486,652),(1494,715),(1448,788)]]:
 ribbon('effects',p,5,3,WHITE,24)
for x in range(858,1260,14):
 if rng.random()<.62 and 0<=x<W and a[(surface//S)*GW+x//S]==WATER:
  poly('effects',[(x,surface-2),(x+rng.randrange(5,16),surface-2),(x+7,surface+1),(x,surface+1)],WHITE)
# Native editor lights: broad muted sky filtering and subtle hollow accents.
lights=[]
for i,(x,y,c,aim,spread,reach,strength) in enumerate([(730,0,'ffe7c1',92,83,930,1.55),(1250,0,'e9e1ff',95,78,960,1.33),(1980,36,'ffe1c1',120,65,800,1.25),(210,20,'d5c3f7',75,62,700,.85),(1020,785,'94c9d3',90,112,300,.5),(1530,310,'ecd3a7',99,72,375,.45)]):
 lights.append(dict(kind='spot',name=f'Fold-skylight-{i+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=.62,soft=.45,strength=strength,colour=c,pattern='none',scale=1.,drift=0.,length=64.,shadows=False,mounted=False))
def rects(a):
 out=[];prev={}
 for y in range(GH):
  nxt={};x=0
  while x<GW:
   m=a[y*GW+x];start=x;x+=1
   while x<GW and a[y*GW+x]==m:x+=1
   if not m:continue
   k=(start,x,m)
   if k in prev:idx=prev[k];out[idx][3]+=S
   else:idx=len(out);out.append([start*S,y*S,(x-start)*S,S,m])
   nxt[k]=idx
  prev=nxt
 return out
encoded={k:rects(v) for k,v in planes.items() if k!='play'}
raw=bytearray()
for y in range(GH):
 row=b''.join(struct.pack('<HB',m&65535,m>>16)*S for m in a[y*GW:(y+1)*GW]);raw.extend(row*S)
sha=hashlib.sha256(raw).hexdigest();assert len(raw)==W*H*3
assert all(len(v)<32768 for v in encoded.values()),{k:len(v) for k,v in encoded.items()}
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-carmine-fold-r01',title='The Carmine Fold - Windcarved Groves R01',about='Original folded geological valley: actual irregular slate and mineral terrain, recesses and freshwater, rear miniature flattened groves and decorative waterfall threads. No manufactured routes, actors, simulated waterfall or botanical growth claim.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(raw),'sha256':sha},planes=encoded,actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.045,fog=.18,depths={'scripted':0,'effects':.05,'background':.8},lighting=dict(relief=1.,light=1.,shadow=.65,ambient=.42,mirror=.36,foliage=.65,surface=.82,bloom=.13,haze=.28,shafts=.55),lights=lights,structures={'version':1,'defaults':{},'materials':[],'regions':[],'joins':[],'foreground':[]})
(D/'sheet-carmine-fold-r01.play').write_bytes(zlib.compress(raw,9))
(D/'sheet-carmine-fold-r01.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf-8')
receipt={'reference_sha256':'4ed792bd624a237e5b72930d97112c0297741842f75aae229ff7c3eb0b220e48','admitted_schema_commit':'1a0cf79f7e2fdfb38128436b532822f3336f4812','native_raw_sha256':sha,'extent':[W,H],'rectangles':{k:len(v) for k,v in encoded.items()},'play_cells':{str(k):v*S*S for k,v in Counter(a).items()},'lights':len(lights),'concept_pixels_sampled':0,'water_surface_y':surface,'water_cell_count':len(seen)*4,'water_surface_width':sum(1 for x in range(GW) if a[(surface//S)*GW+x]==WATER)*2,'water_bounds':[min(i%GW for i in seen)*2,max(i%GW for i in seen)*2+1,min(i//GW for i in seen)*2,max(i//GW for i in seen)*2+1],'rear_crowns':rear_count,'front_crowns':front_count,'authoring_method':'original deterministic curved terrain, cropped folded strata, tapered branches, independent editable native planes','no_route_claim':True,'native_current_qualification_pending':True}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
# Approximate midpoint swatches from admitted material LUT and finish table,
# unlit diagnostic only; no native simulation/shader claim.
colors={SKY:(234,231,220,255),CLOUD:(226,223,216,255),HAZE:(197,191,175,255),FAR:(92,120,148,255),VIOLET:(112,84,88,255),PLUM:(63,39,82,255),OXIDE:(120,53,44,255),SLATE:(70,83,99,255),ROCK:(90,93,104,255),INK:(40,43,52,255),BASALT:(54,56,61,255),PALE:(197,191,175,255),IVORY:(226,223,216,255),GRAY:(148,150,156,255),MOSS:(37,60,42,255),GOLD:(138,120,68,255),GREEN:(40,71,56,255),BARK:(88,64,51,255),TRUNK:(46,39,38,255),LICHEN:(126,188,176,255),FERN:(72,164,109,255),RUSSET:(185,91,60,255),RUST:(158,106,80,255),TEAL:(24,69,79,255),FARTEAL:(46,115,90,122),WHITE:(140,188,202,235),WATER:(25,78,159,158)}
assert all(m==0 or m in colors for v in planes.values() for m in set(v))
lines=[]
for y in range(GH):
 line=bytearray()
 for x in range(GW):
  i=y*GW+x;r,g,b=19,18,21
  for k in ('background','scripted','effects','play'):
   m=planes[k][i]
   if m:
    rr,gg,bb,alpha=colors[m];r=(r*(255-alpha)+rr*alpha)//255;g=(g*(255-alpha)+gg*alpha)//255;b=(b*(255-alpha)+bb*alpha)//255
  line.extend([r,g,b])
 lines.append(b'\0'+line)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
(D/'palette-diagnostic.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',GW,GH,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(lines),9))+chunk(b'IEND',b''))
print(json.dumps(receipt))
