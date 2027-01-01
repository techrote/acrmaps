"""ACR-0028 Catenary Basilica R01 — deterministic native schema-2 material map."""
from pathlib import Path
import hashlib,json,struct,zlib,math,random
from collections import Counter
R=Path(__file__).resolve().parent
W,H=2048,1024
M=bytearray(W*H*3)
planes={k:[] for k in ("background","scripted","effects")}
lights=[]; rng=random.Random(280733)
def finish(m,f=0): return m|(f<<16)
WALL=1; SOOT=finish(58,1); DARK=finish(40,17); STEEL=finish(62,5); SCORE=finish(62,6)
BRIGHT=finish(62,7); WELD=finish(62,45); BRASS=finish(119,42); COPPER=finish(69,48)
PORC=finish(70,59); WHITE=80; AMBER=finish(231,25); GLASS=finish(72,35)
def rect(layer,x,y,w,h,m):
    x,y,w,h=map(int,(x,y,w,h)); x1,y1=max(0,x),max(0,y); x2,y2=min(W,x+w),min(H,y+h)
    if x2<=x1 or y2<=y1:return
    if layer=="play":
        b=struct.pack("<HB",m&65535,(m>>16)&255)*(x2-x1)
        for yy in range(y1,y2):
            a=(yy*W+x1)*3; M[a:a+len(b)]=b
    else:planes[layer].append([x1,y1,x2-x1,y2-y1,m])
def line(layer,a,b,width,m):
    x,y=a; xx,yy=b; n=max(abs(xx-x),abs(yy-y),1)
    step=max(1,width//2)
    for i in range(0,n+step,step):
        k=min(n,i)/n
        rect(layer,round(x+(xx-x)*k)-width//2,round(y+(yy-y)*k)-width//2,width,width,m)
def band(layer,points,width,m):
    for a,b in zip(points,points[1:]):line(layer,a,b,width,m)
def ellipse(layer,cx,cy,rx,ry,m):
    for dy in range(-ry,ry+1,2):
        w=max(1,int(rx*math.sqrt(max(0,1-(dy/ry)**2))))
        rect(layer,cx-w,cy+dy,2*w+1,2,m)
def lamp(label,x,y,color="fff0d8",reach=180,strength=1.65,spread=100):
    rect("scripted",x-19,y-5,38,7,SCORE);rect("effects",x-15,y,30,3,WHITE if color=="fff0d8" else AMBER)
    if len(lights)<12:lights.append(dict(kind="spot",name=label,on=True,at=[x,y+2],aim=90,spread=spread,reach=reach,falloff=.55,soft=.22,strength=strength,colour=color,pattern="none",scale=1.,drift=0.,length=64.,shadows=False,mounted=False))
def lampbody(x,y,amber=False):
    rect("scripted",x-12,y-4,24,6,SCORE);rect("effects",x-10,y,20,3,AMBER if amber else WHITE)
def rail(a,b,y):
    rect("scripted",a,y-19,b-a,2,BRIGHT);rect("scripted",a,y-11,b-a,2,SCORE)
    for x in range(a+7,b-5,30):
        rect("scripted",x,y-19,2,19,BRASS if x%3==0 else SCORE)
def deck(a,b,y,rail_on=True):
    rect("play",a,y,b-a,11,WALL);rect("scripted",a,y-1,b-a,3,BRIGHT)
    rect("scripted",a,y+4,b-a,8,WELD)
    for x in range(a+12,b-8,36):
        rect("scripted",x,y+6,5,3,BRASS)
    if rail_on: rail(a,b,y)
def stair(a,b):
    x,y=a;xx,yy=b; n=max(1,abs(xx-x)//11)
    for i in range(n+1):
        k=i/n; px=round(x+(xx-x)*k); py=round(y+(yy-y)*k)
        rect("play",px-6,py,16,11,WALL)
        rect("scripted",px-6,py,16,3,BRIGHT)
        if i%3==0:rect("scripted",px,py-18,2,19,SCORE)
    line("scripted",(x,y-21),(xx,yy-21),3,BRASS)
    line("scripted",(x,y+13),(xx,yy+13),5,SCORE)
def portal(x,y,w,h):
    # Open play plane: rear lit jamb, floor door cut remains genuine empty space.
    rect("scripted",x-6,y-6,w+12,h+6,WELD);rect("scripted",x,y,w,h,DARK)
    rect("scripted",x-5,y-5,w+10,3,BRIGHT)
    rect("scripted",x-4,y+2,3,h-3,BRASS);rect("scripted",x+w+1,y+2,3,h-3,BRASS)
    rect("effects",x+6,y+3,w-12,3,AMBER)
def wallskin(x,y,w,h):
    rect("scripted",x,y,w,h,STEEL);rect("scripted",x,y,3,h,BRIGHT)
    rect("scripted",x+w-3,y,3,h,SCORE)
    for yy in range(y+18,y+h-5,33):rect("scripted",x+w//2-2,yy,4,4,BRASS)
def room(x,y,w,h,kind):
    rect("background",x,y,w,h,SOOT);rect("background",x+6,y+7,w-12,h-12,DARK)
    rect("scripted",x+4,y+4,w-8,3,SCORE);rect("scripted",x+4,y+h-7,w-8,3,SCORE)
    for xx in range(x+12,x+w-9,30):rect("background",xx,y+10,2,h-20,STEEL)
    if kind=="switch":
        for xx in range(x+15,x+w-27,30):
            rect("scripted",xx,y+h-36,24,22,SCORE);rect("scripted",xx+3,y+h-33,18,5,GLASS);rect("effects",xx+4,y+h-24,3,3,AMBER)
    elif kind=="cabinet":
        for xx in range(x+13,x+w-25,32):
            rect("scripted",xx,y+h-43,24,29,WELD);rect("scripted",xx+3,y+h-40,18,20,STEEL);rect("scripted",xx+17,y+h-32,3,7,BRASS)
    else:
        rect("scripted",x+12,y+h-25,w-24,8,SCORE)
        for xx in range(x+18,x+w-17,20):rect("scripted",xx,y+h-15,12,5,BRASS)
    lampbody(x+w//2,y+8,kind=="switch")
def insulator(cx,cy,h=68):
    rect("scripted",cx-7,cy-7,14,h+14,COPPER)
    for dy in range(0,h,10):
        ellipse("scripted",cx,cy+dy,17,5,SCORE)
        ellipse("scripted",cx,cy+dy-2,15,4,PORC)
        rect("effects",cx-9,cy+dy-3,10,2,WHITE)
    rect("scripted",cx-12,cy+h-2,24,6,BRASS)
def drum(x,base,w=135,h=55):
    # Rear portrayal; physical tension station below separately has actual joints.
    cy=base-h//2; rx=max(15,h//4); ry=h//2
    rect("scripted",x-8,base,w+16,8,WELD)
    ellipse("scripted",x+rx,cy,rx,ry,BRASS)
    rect("scripted",x+rx,cy-ry,w-2*rx,2*ry,DARK)
    for xx in range(x+rx+3,x+w-rx,5):
        line("scripted",(xx,cy-ry+5),(xx+3,cy+ry-5),2,SCORE)
    ellipse("scripted",x+w-rx,cy,rx,ry,BRASS)
    ellipse("scripted",x+w-rx,cy,rx-4,ry-6,STEEL)
    ellipse("scripted",x+w-rx,cy,rx//2,ry//2,DARK)
    ellipse("scripted",x+w-rx,cy,5,7,BRIGHT)
    for a in (x-8,x+w+4):rect("scripted",a,cy-5,18,10,SCORE);rect("scripted",a+3,cy-3,9,4,COPPER)
def cable(a,b,sag,width=11):
    # Physical appearance only. Render relief bands on rear anchors, not fake simulation.
    x,y=a;xx,yy=b;pts=[]
    for i in range(65):
        t=i/64
        pts.append((round(x+(xx-x)*t),round(y+(yy-y)*t+4*sag*t*(1-t))))
    # Efficient continuous section with step ~thickness; the upper lip catches light.
    band("scripted",pts,width+4,SOOT);band("scripted",pts,width,DARK)
    band("scripted",[(u,v-width//3) for u,v in pts],3,SCORE)
# Dark steel hull and dense alternating deep store siding; more depth than flat tiling.
rect("background",0,0,W,H,DARK)
for yy in range(8,H,97):
    for xx in range(10,W,79):
        v=STEEL if rng.randrange(5)==0 else SOOT
        rect("background",xx,yy,73,89,v);rect("background",xx+4,yy+7,65,74,DARK)
        rect("background",xx+4,yy+7,65,2,SCORE)
        if rng.randrange(4)==0:
            rect("background",xx+18,yy+48,3,24,COPPER)
            rect("background",xx+26,yy+63,33,3,STEEL)
for x in [14,92,286,475,674,758,930,1110,1285,1368,1540,1740,1950,2015]:
    rect("background",x,18,8,H-38,SOOT);rect("background",x+2,18,2,H-38,SCORE)
for y in [54,156,267,385,512,634,758,882,972]:
    rect("background",10,y,W-20,5,STEEL)
    for x in range(35,W-35,74):rect("background",x,y+7,32,3,SCORE)
# Upper anchors and structural rear framing.
for x in [690,1340]:
    wallskin(x,15,30,841)
    for yy in range(34,830,144):
        rect("scripted",x-16,yy,61,22,WELD);rect("scripted",x-13,yy+4,55,5,BRASS)
        rect("scripted",x+5,yy+7,18,9,SCORE)
# Sweep huge black catenaries between massive central anchor pylons and side tower.
for i in range(3): cable((780+i*19,48+i*10),(1258+i*12,46+i*8),112+i*19,12)
for i in range(3): cable((708,176+i*18),(1360,188+i*17),135+i*13,12)
for i in range(2): cable((718,346+i*23),(1302,324+i*18),120+i*11,13)
for i in range(2): cable((700,507+i*22),(1352,482+i*20),100+i*12,11)
cable((492,115),(706,165),56,9);cable((1360,170),(1535,167),69,10)
cable((695,740),(941,660),58,9);cable((1130,638),(1348,711),54,10)
# Three dramatically asymmetric circulation forms, built on the actual Play plane.
rect("play",0,0,W,12,WALL);rect("play",0,H-17,W,17,WALL)
rect("play",0,0,12,H,WALL);rect("play",W-12,0,12,H,WALL)
deck(12,2036,991);deck(28,675,883);deck(740,1300,883);deck(1370,2016,883)
# Broad west flights descending into the central shaft. Leave clear intersections.
for a,b,y in [(28,340,190),(60,460,312),(24,550,432),(68,678,553),(30,620,672),(48,690,790)]:
    deck(a,b,y)
stair((328,190),(670,553))
stair((58,553),(24,672));stair((620,672),(688,790))
stair((48,790),(126,883));stair((675,883),(740,941));deck(740,1300,941)
# Opposite, taller east triangular tier with a very different ramp orientation.
for a,b,y in [(1712,2020,115),(1640,2016,230),(1570,2036,345),(1465,1999,463),(1360,2016,584),(1415,2036,704),(1360,1990,810)]:
    deck(a,b,y)
stair((1360,584),(1720,115));stair((1980,463),(2016,584))
stair((1415,704),(1360,810));stair((1990,810),(1940,883))
# Centre smaller A-frame with summit engine shelves and clear lower path.
deck(752,1280,842);deck(820,1205,744);deck(937,1115,634)
stair((744,842),(948,634));stair((1115,634),(1300,842))
# Mid-level crossovers remain uneven, leave open structural load drop bay within x850..1220.
deck(675,833,553);deck(1218,1360,584);stair((1218,584),(1280,553));deck(1280,1460,553)
# lower deck real door cut walls: vertical portal jambs with 76px clear passage to corridor.
for x in (300,714,1310,1740):
    rect("play",x,842,16,60,WALL)
    rect("play",x-8,900,32,8,WALL)
    portal(x-14,913,44,78)
# Rooms and machine nests at varied scale, all rear, no fake solid obstacles.
for yy,limit in [(190,300),(312,410),(432,510),(553,610),(672,560),(790,610)]:
    for x in range(42,limit-105,125):
        room(x,yy-88,112,62,["switch","cabinet","bench"][(x+yy)%3])
    portal(limit-49,yy-62,38,62)
for yy,start in [(115,1740),(230,1660),(345,1590),(463,1480),(584,1390),(704,1440),(810,1390)]:
    for x in range(start,2000-104,118):
        room(x,yy-78,105,55,["cabinet","bench","switch"][(x+yy)%3])
    portal(1957,yy-58,40,58)
for x,y,w,h in [(185,538,160,62),(338,778,190,66),(1500,569,170,75),(1710,569,178,75),(1550,796,150,57),(1000,730,112,39),(850,870,112,39)]:
    drum(x,y,w,h)
for x,y in [(589,120),(621,120),(770,123),(805,123),(1230,120),(1265,120),(1250,445),(1283,445),(976,548),(1010,548),(1824,284),(1857,284),(1890,284),(1620,750),(1653,750)]:
    insulator(x,y,50 if y>400 else 62)
for x,y in [(820,748),(1110,748),(1270,840),(745,840),(1560,870),(390,870),(1090,870)]:
    room(x,y-54,88,45,"bench")
# Actual isolated structural tension load with two independently authored native ties.
# Clear of central rear art; crown above slab, catch below; no unsupported simulated cable claim.
rect("play",846,74,382,18,62);rect("play",922,222,190,15,62)
rect("play",886,350,262,12,WALL)
regions=[dict(id="TensionCrown",box=[846,74,382,18],fixed=True),
         dict(id="TensionLoad",box=[922,222,190,15],fixed=False,strength=10.0),
         dict(id="TensionCatch",box=[886,350,262,12],fixed=True)]
joins=[dict(id="TieWest",a=[948,89],b=[948,224],ma=62,mb=62,strength=40.0),
       dict(id="TieEast",a=[1080,89],b=[1080,224],ma=62,mb=62,strength=40.0)]
for x in (948,1080):
    rect("scripted",x-9,90,18,6,BRASS);rect("scripted",x-2,96,4,126,BRASS)
    rect("scripted",x-10,218,20,5,BRASS)
for x in [908,1126]:
    wallskin(x,322,12,32)
# Strong material contrast around visual load bay, no opaque overlay on actual falling load.
rect("scripted",846,75,382,3,BRIGHT);rect("scripted",886,351,262,3,BRIGHT)
# Twelve strategically spaced natural light pools; additional lamp mesh is rear art.
for i,(x,y,c,r) in enumerate([(102,109,"fff0d8",175),(360,268,"f6bd78",210),(465,482,"fff0d8",180),
 (620,726,"f6bd78",180),(950,100,"fff0d8",240),(1190,100,"fff0d8",220),(1010,446,"f6bd78",225),
 (1010,660,"fff0d8",180),(1750,164,"fff0d8",180),(1600,480,"f6bd78",225),(1815,707,"fff0d8",180),(1370,910,"fff0d8",200)]):
    lamp(f"Pool-{i+1}",x,y,c,r,1.85)
for x in range(72,1984,145):
    lampbody(x,922,x%2==0)
    room(x,939,80,43,"cabinet")
# lower unbroken corridor and fixed boundary; openings provide real clearance.
for x in range(12,2036):
    assert struct.unpack_from("<H",M,3*(990*W+x))[0]==0,(x,990)
for x in range(12,2036):
    assert struct.unpack_from("<H",M,3*(991*W+x))[0]==WALL
B=bytes(M);sha=hashlib.sha256(B).hexdigest()
assert len(planes["scripted"])<32768
doc=dict(format="cybersand-exemplar-map",version=2,id="sheet-catenary-basilica-r01",title="Catenary Basilica - Tensionworks R01",
    about="Traverse three fixed stair stacks; tension load has two authored native ties above a fixed catch. Dark cables, drums and insulators are rear scenery, not simulated cable/winch assemblies.",
    extent=[W,H],looks=2,view=[0,0,W,H],play={"bytes":len(B),"sha256":sha},planes=planes,
    actors=[],route=[],rides=[],keep_walls=[],atmosphere=[],parallax=.045,fog=.12,
    depths={"scripted":0,"effects":.05,"background":.8},
    lighting=dict(relief=1.15,light=1.0,shadow=.72,ambient=.44,mirror=.74,foliage=.5,surface=1.,bloom=.24,haze=.15,shafts=.55),
    lights=lights,structures={"version":1,"defaults":{},"materials":[],"regions":regions,"joins":joins,"foreground":[]})
(R/"sheet-catenary-basilica-r01.play").write_bytes(zlib.compress(B,9))
(R/"sheet-catenary-basilica-r01.json").write_text(json.dumps(doc,separators=(",",":"))+"\n",encoding="utf8")
counts=Counter(struct.unpack_from("<H",B,at)[0] for at in range(0,len(B),3))
receipt=dict(map_sha256=sha,extent=[W,H],bounds_conform=True,continuous_floor={"x":[12,2035],"y":991,"clear_adjacent_y":990},rectangles={k:len(v) for k,v in planes.items()},lights=len(lights),play_counts=dict(counts),reference_sha256="f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7",structures={"regions":3,"joins":2})
(R/"source-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
print(json.dumps(receipt))

