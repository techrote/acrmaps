# Silt Crown native authored map, v0.1. No engine mutation.
import json,hashlib,zlib,pathlib,random,math
D=pathlib.Path(__file__).parent
W,H=1536,768
P=bytearray(W*H*3)
REAR={x:[] for x in ('scripted','effects','background')}
C={'wall':58,'steel':62,'porcelain':70,'glass':72,'sand':2,'water':3,'rust':29,'release':76,'paint':63,'brass':119,'brick':57,'copper':53,'aluminium':114}
def val(k,f=0):return C.get(k,k) | f<<16
def rect(x,y,w,h,k,f=0,layer=None):
    assert 0<=x<x+w<=W and 0<=y<y+h<=H,(x,y,w,h)
    v=val(k,f)
    if layer:
        REAR[layer].append([x,y,w,h,v]);return
    row=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
    for yy in range(y,y+h):P[3*(yy*W+x):3*(yy*W+x+w)]=row
def line(x0,y0,x1,y1,t,k,f=0,layer=None):
    # same continuous actual material band as stepping rows with no gaps.
    if abs(x1-x0)>=abs(y1-y0):
        if x1<x0:x0,y0,x1,y1=x1,y1,x0,y0
        last=x0; old=y0
        for x in range(x0,x1+2):
            y=round(y0+(y1-y0)*(x-x0)/max(1,x1-x0)) if x<=x1 else -1
            if y!=old:
                rect(last,old,x-last,t,k,f,layer)
                last,old=x,y
    else:
        if y1<y0:x0,y0,x1,y1=x1,y1,x0,y0
        last=y0;old=x0
        for y in range(y0,y1+2):
            x=round(x0+(x1-x0)*(y-y0)/max(1,y1-y0)) if y<=y1 else -1
            if x!=old:
                rect(old,last,t,y-last,k,f,layer);last,old=y,x
def trim(x,y,w,h):
    rect(x,y,w,5,'steel',6);rect(x,y+5,w,5,'steel',5)
    if h>14:rect(x,y+h-6,w,6,'steel',7,'scripted')
    for i in range(x+20,x+w-5,35):rect(i,y+9,3,max(1,h-12),'brass',49,'scripted')
def rail(x,y,w):
    rect(x,y-10,w,2,'steel',7,'scripted')
    for i in range(x,x+w,18):rect(i,y-10,2,10,'steel',6,'scripted')
def deck(x,y,w):
    rect(x,y,w,5,'steel',44);rect(x,y+5,w,5,'wall',1);rail(x,y,w)
def room(x,y,w,h,kind):
    rect(x,y,w,h,'wall',1,'background')
    rect(x+3,y+3,w-6,h-7,'steel',5,'background')
    rect(x+7,y+7,w-14,3,'steel',6,'scripted')
    rect(x+7,y+h-8,w-14,3,'steel',6,'scripted')
    rect(x+7,y+9,3,h-17,'steel',7,'scripted');rect(x+w-10,y+9,3,h-17,'steel',7,'scripted')
    for xx in range(x+17,x+w-17,28):
        rect(xx,y+13,2,h-25,'wall',1,'background')
        rect(xx+2,y+15,3,h-29,'steel',33,'background')
    if kind=='control':
        rect(x+13,y+h-26,w-26,11,'paint',43,'scripted')
        for xx in range(x+17,x+w-22,14):rect(xx,y+h-44,8,15,'glass',28,'scripted')
    if kind=='store':
        for xx in range(x+14,x+w-24,24):
            rect(xx,y+h-45,17,32,'paint',20,'scripted')
            rect(xx+3,y+h-42,11,4,'steel',6,'scripted')
    if kind=='filter':
        for xx in range(x+14,x+w-18,19):
            rect(xx,y+16,12,h-30,'glass',35,'scripted');rect(xx+2,y+18,3,h-34,'glass',34,'effects')
            rect(xx-2,y+13,16,5,'steel',6,'scripted');rect(xx-2,y+h-15,16,5,'brass',49,'scripted')
lights=[]
def lamp(x,y,color='ffdcae',reach=125,strength=1.25,aim=90,spread=55):
    rect(x-7,y-5,14,3,'steel',7,'scripted');rect(x-5,y-2,10,3,'glass',28 if color=='ffdcae' else 29,'effects')
    lights.append(dict(kind='spot',name=f'Bay light {len(lights)+1}',on=True,at=[x,y],aim=aim,spread=spread,reach=reach,falloff=0.55,soft=0.30,strength=strength,colour=color,pattern='none',scale=1.,drift=0.,length=64.,shadows=True,mounted=False))
# Foundational hull, visualized as deep ribs, framed shaft and lower traversal.
rect(0,0,W,H,'wall',1,'background')
rect(8,12,W-16,H-24,'steel',5,'background')
for x in range(14,W-40,48):
    rect(x,12,4,H-24,'wall',1,'background')
    rect(x+5,12,3,H-24,'steel',6,'background')
    for y in range(30,H-25,58):rect(x+10,y,25,3,'steel',5,'background')
for x in [12,494,1056,1512]:
    rect(x,16,12,700,'steel',5,'scripted');rect(x+12,18,3,696,'steel',6,'scripted')
    for y in range(28,708,66):rect(x-4,y,22,7,'steel',7,'scripted')
rect(0,0,W,12,'wall',1);rect(0,H-14,W,14,'wall',1)
rect(0,0,10,H,'wall',1);rect(W-10,0,10,H,'wall',1)
deck(10,726,W-20)
# Left: terraced sediment raceway panels, real bounded trays. Alternating room widths and cross-over service paths.
for i in range(5):
    y=50+i*125
    # upper wall machinery and the distinct tracks dropping east in sloped trays
    room(25,y,104,51,'store' if i%2 else 'control')
    room(136,y+5,117,47,'control' if i%2 else 'filter')
    room(260,y+12,94,53,'store')
    room(374,y+33,100,50,'control')
    # physical shallow reservoir, angular channel with sealed far end
    line(22,y+63,248,y+63,8,'wall',2);line(249,y+63,392,y+93,8,'wall',2)
    line(23,y+60,248,y+60,3,'porcelain',59);line(249,y+60,392,y+90,3,'porcelain',59)
    rect(19,y+42,7,23,'wall',2);rect(391,y+76,8,25,'wall',2)
    # settleable rust/sand separately so they do not leak into walkways
    rect(30,y+54,60,5,'sand');rect(151,y+54,43,5,'rust')
    for x in range(29,240,37):
        rect(x,y+71,4,8,'steel',6,'scripted')
    for x in range(250,390,24):
        yy=y+72+round((x-249)*30/143)
        line(x,yy,x+18,yy+8,3,'steel',6,'scripted')
    deck(402,y+96,79)
    # rear stair between service balconies remains ornamental, play main support below.
    if i<4:
        line(405,y+109,475,y+173,4,'steel',7,'scripted')
        line(405,y+99,475,y+163,2,'steel',6,'scripted')
    lamp(75,y+12,reach=90,strength=.95);lamp(417,y+48,reach=130,strength=1.0)
# Central: three offset ceramic hopper superstructures. Actual water cascade: upper sealed, lower sealed, bottom dry.
# The dark shells are noninteractive anchored rear plate; actual lips and gates are play material.
deck(505,62,520)
room(518,78,103,85,'control');room(904,76,130,85,'store')
def ceramic_bowl(left,top,right,throat_left,throat_right,floor,plug):
    # thick exterior shell + fins on near rear, interior 12px Hard wall steel-backed bands.
    line(left,top,throat_left-12,floor-2,17,'steel',45,'scripted')
    line(right,top,throat_right,floor-2,17,'steel',45,'scripted')
    line(left,top,throat_left-12,floor-2,10,'wall',2)
    line(right,top,throat_right,floor-2,10,'wall',2)
    # lining on interior walls (same continuous supported solid)
    line(left+10,top+2,throat_left-5,floor-9,3,'porcelain',59)
    line(right-3,top+2,throat_right-1,floor-9,3,'porcelain',59)
    rect(throat_left-12,floor-2,12,12,'wall',2)
    rect(throat_right,floor-2,12,12,'wall',2)
    rect(throat_left,floor-2,throat_right-throat_left,12,'release' if plug else 'wall')
    # sturdy left/right standing lips attached to hull, support fins.
    rect(left-24,top-6,41,8,'steel',44);rect(right-8,top-6,46,8,'steel',44)
    for y in range(top+15,floor-14,18):
        k=(y-top)/max(1,floor-top)
        x=int(left+(throat_left-12-left)*k)
        rect(x-12,y,7,2,'brass',49,'scripted')
        x2=int(right+(throat_right-right)*k)
        rect(x2+12,y,7,2,'brass',49,'scripted')
# Reinforced rear apron and angular tile plating: supports read as thick asymmetric hopper bodies.
def apron(left,top,right,tl,tr,floor):
    for yy in range(top+9,floor+24,3):
        f=min(1,(yy-top)/max(1,floor-top))
        a=round(left+(tl-20-left)*f)
        b=round(right+(tr+17-right)*f)
        # Only deep backdrop; preserve actual fluid geometry and clear path. Thick mottled rim bands.
        rect(a-13,yy,13,3,'steel',45,'scripted')
        rect(b,yy,17,3,'steel',45,'scripted')
        if b-a>70:
            rect(a+14,yy,b-a-28,3,'wall',2,'background')
            if yy%27==0:
                rect(a+18,yy,b-a-36,2,'steel',5,'scripted')
    # gussets and mechanical strengthening under the throat
    rect(tl-23,floor+11,tr-tl+46,10,'steel',45,'scripted')
    rect(tl-16,floor+21,tr-tl+32,5,'brass',49,'scripted')
apron(593,177,1000,770,806,285)
apron(666,344,1030,852,888,475)
# left x586 and right x1002, narrowing to throat x760..798.
ceramic_bowl(593,177,1000,770,806,285,True)
# dry charge above first (water + rust settling display only adjacent independent left trays)
rect(711,202,158,24,'water')
# second cup offset right: same x throat as upper after fall, narrower; bottom gate x852..888
ceramic_bowl(666,344,1030,852,888,475,True)
# bottom receiver rectangular filter-clearing reservoir, physical glass viewing walls with hard bottom.
rect(790,558,12,126,'wall',2);rect(1014,558,12,126,'wall',2);rect(790,676,236,12,'wall',2)
rect(802,671,212,5,'porcelain',59)
# receiver level sensors shown as authored inert brass and glass rear gauge, no fake reaction claim
rect(807,565,201,104,'glass',35,'effects')
for x in range(820,1004,24):rect(x,568,3,96,'steel',6,'scripted')
rect(800,555,220,4,'steel',7,'scripted');rail(790,555,236)
deck(506,307,151);deck(1017,307,34);deck(507,508,190);deck(1035,510,22)
room(520,321,128,170,'filter');room(518,527,160,170,'control')
lamp(790,167,reach=200,strength=2.0);lamp(863,331,reach=185,strength=1.75)
lamp(910,552,'c4ffe8',175,1.75)
lamp(565,330,reach=140,strength=1.2);lamp(565,541,reach=130,strength=1.0)
# right: tightly packed filter cells and auxiliary tanks. All stable material, no painted faux liquid.
for i,y in enumerate([39,174,317,454,596]):
    x=1082
    room(x,y+8,156,82,'filter')
    room(x+168,y,119,90,'store' if i%2 else 'control')
    room(x+301,y+16,117,70,'control')
    deck(1070,y+106,447)
    # Jaded water tank at end of selective bays with actual liquid isolated.
    if i in (0,2,4):
        tx=1377; ty=y+37
        rect(tx,ty,5,49,'wall',2);rect(tx+95,ty,5,49,'wall',2);rect(tx,ty+44,100,5,'wall',2)
        rect(tx+6,ty+20,88,22,'water')
        rect(tx+5,ty,90,44,'glass',35,'effects')
        rect(tx+4,ty-3,92,3,'steel',7,'scripted')
        lamp(tx+38,y+27,'c4ffe8',124,.9)
    lamp(1116,y+16,'c4ffe8',120,1.15)
    lamp(1305,y+12,reach=120,strength=.97)
# Distinct utility elements, steel bracing, ladder shafts and pipe routes between bays.
for x,y,w,h in [(29,120,126,40),(28,370,111,37),(266,459,111,40),(1090,126,128,34),(1261,260,91,42),(1396,404,83,45),(1077,563,100,27),(532,216,61,69),(952,512,75,28)]:
    rect(x,y,w,h,'steel',5,'background')
    rect(x+4,y+4,w-8,5,'steel',33,'scripted')
    rect(x+6,y+h-10,w-12,4,'steel',6,'scripted')
    for xx in range(x+11,x+w-8,20):
        rect(xx,y+11,6,max(2,h-22),'brass',49,'scripted')
for x in [115,337,467,1090,1355,1490]:
    for y in range(142,674,125):
        rect(x,y,5,34,'steel',6,'scripted')
        rect(x+9,y,4,34,'steel',6,'scripted')
        for yy in range(y+2,y+34,7):rect(x+2,yy,9,2,'steel',7,'scripted')
for y in [152,274,399,524,649]:
    rect(15,y,16,38,'steel',33,'scripted')
    rect(480,y-6,10,45,'steel',33,'scripted')
    rect(1056,y+1,7,35,'steel',33,'scripted')
    rect(1510,y+8,7,32,'copper',47,'scripted')
    rect(21,y+35,91,5,'steel',33,'scripted')
    rect(1431,y+36,81,5,'steel',33,'scripted')
for x,y in [(795,304),(876,494),(888,533)]:
    rect(x-15,y,30,6,'steel',44,'scripted')
    rect(x-12,y+7,24,21,'steel',33,'scripted')
    rect(x-16,y+5,5,25,'brass',49,'scripted')
    rect(x+11,y+5,5,25,'brass',49,'scripted')
# bottom service hallway, traversable entire width over structural foundation; non-colliding rear rails and pipes.
for x in range(20,1450,120):
    rect(x,693,80,12,'steel',5,'background');rect(x+4,695,72,3,'steel',33,'scripted')
    rect(x+12,709,56,5,'steel',7,'scripted')
# Continuous lower deck is player-observable, no authored people/route.
lights=[lights[i] for i in (0,3,5,9,10,11,12,14,15,19,23,27)] # native light fixture limit is 12
doc=dict(format='cybersand-exemplar-map',version=2,id='sheet-siltcrown',title='Silt Crown - Settling Galleries',about='Use Paint to remove the two separate throat plates; upper water crosses the dry middle bowl only after the first release, then falls to the lower cistern after the second. Reactions fixed-support default.',extent=[W,H],looks=2,view=[0,0,W,H],play={'bytes':len(P),'sha256':hashlib.sha256(P).hexdigest()},actors=[],route=[],fog=.22,parallax=.1,planes=REAR,atmosphere=[],lighting={'relief':1.0,'light':1.0,'shadow':.8,'ambient':.38,'mirror':.75,'foliage':.5,'surface':1.0,'bloom':.26,'haze':.2,'shafts':.7},rides=[],keep_walls=[],lights=lights)
(D/'sheet-siltcrown.play').write_bytes(zlib.compress(P,9));(D/'sheet-siltcrown.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf-8')
print(doc['play'],{k:len(v) for k,v in REAR.items()},len(lights))

