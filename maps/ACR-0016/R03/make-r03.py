import json, hashlib, zlib, pathlib, math, collections
# R03 additive fix: reconstruct exact R01, preserve the R02 cabinet controls, repair finish compatibility and steepen the observed stalled chute.
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
W,H=1536,768
M={'empty':0,'wall':58,'steel':62,'tile':70,'dark_glass':72,'glass':72,'paint':63,'brass':119,'copper':53,'rust':29,'water':3,'salt':23,'screen':272,'laminate':267,'gate':76,'brick':57,'pipes':68,'grating':66,'copper_pipe':69}
p0=zlib.decompress((ROOT/'sheet-siltcrown.play').read_bytes())
doc0=json.loads((ROOT/'sheet-siltcrown.json').read_text())
assert hashlib.sha256(p0).hexdigest()=='0b1a44bb19bcbec4d8a04170703704b23e9a0f8304b50f2ea0f491637696fe9d'
assert doc0['play']['sha256']==hashlib.sha256(p0).hexdigest()
p=bytearray(p0); doc=json.loads(json.dumps(doc0))
L=1067; R=1510
planes=doc['planes']
# Keep the original entire west/central proof and hull. Clip decorative stock only
# within the east annex, preserving all original extents west of its seam.
for key,rows in planes.items():
    keep=[]
    for x,y,w,h,v in rows:
        if x+w<=L or x>=R or y>=720 or y+h<=14:
            keep.append([x,y,w,h,v]); continue
        if x<L: keep.append([x,y,L-x,h,v])
        if x+w>R: keep.append([R,y,x+w-R,h,v])
        xx=max(x,L); ww=min(x+w,R)-xx
        if y<14: keep.append([xx,y,ww,14-y,v])
        if y+h>720: keep.append([xx,720,ww,y+h-720,v])
    planes[key]=keep
def rect(x,y,w,h,k,f=0,layer=None):
    assert 0<=x<x+w<=W and 0<=y<y+h<=H,(x,y,w,h,k)
    v=M.get(k,k) | f<<16
    if layer: planes[layer].append([x,y,w,h,v]); return
    s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
    for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
def line(x0,y0,x1,y1,t,k,f=0,layer=None):
    # Closed rectangular stair band, consistent with R01 authoring convention.
    n=max(abs(x1-x0),abs(y1-y0))
    assert n
    if abs(x1-x0)>=abs(y1-y0):
        if x1<x0:x0,y0,x1,y1=x1,y1,x0,y0
        for x in range(x0,x1+1):rect(x,round(y0+(y1-y0)*(x-x0)/(x1-x0)),1,t,k,f,layer)
    else:
        if y1<y0:x0,y0,x1,y1=x1,y1,x0,y0
        for y in range(y0,y1+1):rect(round(x0+(x1-x0)*(y-y0)/(y1-y0)),y,t,1,k,f,layer)
def panel(x,y,w,h,k='steel',f=5):
    rect(x,y,w,h,'wall',1,'background')
    rect(x+4,y+4,w-8,h-8,k,f,'background')
    rect(x+4,y+4,w-8,3,'steel',6,'scripted')
    rect(x+4,y+h-7,w-8,3,'steel',7,'scripted')
    for xx in range(x+11,x+w-10,25):rect(xx,y+9,2,h-18,'steel',33,'background')
def rail(x,y,w):
    rect(x,y-11,w,2,'steel',7,'scripted')
    for xx in range(x,x+w,20):rect(xx,y-11,2,11,'steel',6,'scripted')
def deck(x,y,w):
    rect(x,y,w,4,'steel',44);rect(x,y+4,w,7,'wall',2);rail(x,y,w)
    for xx in range(x+8,x+w-4,30):rect(xx,y+11,5,5,'brass',49,'scripted')
def pipe(x0,y0,x1,y1):
    line(x0,y0,x1,y1,9,'copper_pipe',48,'scripted')
    line(x0+1,y0+1,x1+1,y1+1,3,'steel',6,'scripted')
def lamps(x,y,colour,reach,strength):
    rect(x-7,y-4,14,3,'steel',7,'scripted')
    rect(x-5,y-2,10,3,'glass',28 if colour=='ffdcae' else 29,'effects')
    return dict(kind='spot',name='Annex light',on=True,at=[x,y],aim=90,spread=72,reach=reach,falloff=.55,soft=.30,strength=strength,colour=colour,pattern='none',scale=1.,drift=0.,length=64.,shadows=True,mounted=False)
# Clear only eastern three-dimensional play footprint; reset shell and new stepped world.
rect(L,14,R-L,706,'empty')
rect(L,14,R-L,706,'wall',1,'background')
# Deep ribs with irregular room-sized panels rather than uniform repeated modules.
for x,w in [(1072,9),(1172,5),(1260,10),(1400,6),(1500,7)]:
    rect(x,20,w,690,'steel',5,'background')
    for y in range(42,695,83):rect(x-3,y,w+6,6,'steel',7,'scripted')
panel(1077,23,189,111);panel(1275,23,216,145,'brick',8)
panel(1079,147,319,244);panel(1409,147,91,246)
panel(1082,404,142,132,'brick',8);panel(1235,404,265,146)
panel(1082,551,418,153,'steel',33)
# Roof gantry arch: stepped ceiling profile, two service balconies and a slanted bridge.
deck(1077,93,110);deck(1200,123,116);deck(1355,92,145)
line(1190,92,1200,123,7,'wall',2)
line(1317,123,1354,92,7,'wall',2)
for x,y,w in [(1088,40,83),(1211,77,90),(1373,40,106)]:
    rect(x,y,w,33,'steel',45,'scripted')
    rect(x+6,y+5,w-12,4,'brass',49,'scripted')
    for xx in range(x+14,x+w-8,19):rect(xx,y+13,6,14,'glass',35,'effects')
# Positive single-trigger cabinet / actual SaltScreen; the outlet must be empty.
# Matched negative compartment to east with Rust, not an authored second filter outcome.
for x,stock in [(1097,'salt'),(1428,'rust')]:
    rect(x,172,7,73,'wall',2);rect(x+69,172,7,73,'wall',2)
    rect(x+7,213,62,4,'gate');rect(x+7,243,62,1,'screen')
    rect(x+9,193,58,18,stock)
    rect(x,167,76,4,'steel',7,'scripted')
    rect(x+2,176,72,10,'steel',45,'scripted')
    for xx in range(x+10,x+67,13):rect(xx,178,5,6,'brass',49,'scripted')
    rect(x-5,217,5,27,'steel',6,'scripted');rect(x+76,217,5,27,'steel',6,'scripted')
# Real lateral transfer: source falls first, then powder runs down a continuous
# stair-banded ceramic-lined slope toward a separate receiving water pan.
rect(1090,245,9,63,'wall',2)
line(1097,252,1288,443,8,'wall',2)
line(1097,250,1288,441,3,'tile',59)
# Rigid drip edge ends with a vertical drop; net x distance > 150 from source.
rect(1280,455,9,44,'wall',2) # lower wall below open drip; no horizontal lip to strand grains
rect(1398,429,9,70,'wall',2);rect(1280,490,127,9,'wall',2)
rect(1289,486,109,4,'tile',59)
rect(1303,455,93,29,'water')
# Brine indicator material physically converts when brine contacts, not UI script.
rect(1294,457,6,21,'laminate')
rect(1287,428,110,4,'steel',7,'scripted')
# Narrow negative outlet enclosed and dry; no possible cross-stream from positive pan.
rect(1422,244,7,103,'wall',2);rect(1501,244,7,103,'wall',2)
rect(1422,342,86,9,'wall',2);rect(1430,337,70,5,'tile',59)
# Removable gate seams, exterior side walls, viewing cabinet divisions all rear-only.
for x,y,w,h in [(1090,246,94,52),(1282,429,122,69),(1420,245,88,106)]:
    rect(x,y,w,h,'dark_glass',35,'effects')
    rect(x,y,w,4,'steel',6,'scripted')
    for xx in range(x+9,x+w-7,24):rect(xx,y+7,3,h-11,'steel',6,'scripted')
# A distinctive cross-braced transfer gantry under sloped channel, room access below.
for x,y in [(1135,295),(1185,345),(1235,395)]:
    line(x,y,x-21,y+66,4,'steel',6,'scripted')
    line(x,y,x+24,y+62,4,'steel',7,'scripted')
    rect(x-22,y+63,49,4,'brass',49,'scripted')
# Real adjacent floor profiles but open through-paths (not a certified actor route).
deck(1074,402,149);deck(1251,507,156);deck(1422,393,80)
line(1223,403,1251,507,8,'wall',2)
line(1407,507,1422,393,8,'wall',2)
deck(1076,536,203);deck(1334,563,166)
line(1278,535,1333,563,8,'wall',2)
deck(1111,653,295)
# Distinct lower compressor/cache chamber: varied equipment, pipes and arches.
for x,y,w,h in [(1101,445,70,52),(1183,470,30,37),(1253,515,69,20),(1405,451,78,73),(1091,566,112,54),(1222,573,66,55),(1330,589,143,55)]:
    rect(x,y,w,h,'steel',45,'scripted')
    rect(x+6,y+6,w-12,h-12,'dark_glass',35,'background')
    rect(x+5,y+h-8,w-10,4,'brass',49,'scripted')
    for yy in range(y+12,y+h-12,11):rect(x+8,yy,w-16,3,'steel',6,'scripted')
for a in [(1080,38,1080,145),(1080,145,1219,145),(1219,145,1219,189),
          (1396,119,1396,424),(1396,424,1318,424),(1308,501,1308,532),
          (1092,553,1490,553),(1490,553,1490,684),(1087,677,1502,677)]:
    pipe(*a)
# A grounded common lower service corridor remains untouched from R01 at y726.
# Keep exact central/west lamp settings. Three new annex lamps replace original east lamps.
lights=[x for x in doc['lights'] if x['at'][0]<L]
assert len(lights)<=12
for x,y,c,r,s in [(1175,154,'ffdcae',188,1.15),(1350,326,'c4ffe8',155,1.55),(1457,438,'ffdcae',167,1.25),(1240,567,'ffdcae',195,1.0)]:
    if len(lights)<12:lights.append(lamps(x,y,c,r,s))
doc['lights']=lights
doc.update(id='sheet-siltcrown-r03',title='Silt Crown — Selective Screen Annex R03',about='Keep original central two-stage bowl. Remove both upper cabinet metering plates at y213–216: salt is intended to pass its SaltScreen and travel down the steepened lateral chute into Water; the Rust control must be retained above the same screen. R02 native selective screen passed after finish repair but its shallow chute stalled; R03 deep stepped chute and open drip are the corrective candidate.')
doc['play']={'bytes':len(p),'sha256':hashlib.sha256(p).hexdigest()}
assert len(p)==W*H*3 and len(lights)<=12
# Every west cell and original lower service corridor is identical. No side bypasses in cabinet.
for yy in range(H):
    i=3*yy*W
    assert p[i:i+3*L]==p0[i:i+3*L]
    if yy>=720:assert p[i:i+3*W]==p0[i:i+3*W]
def at(x,y):return p[3*(y*W+x)] | p[3*(y*W+x)+1]<<8
for x in (1097,1428):
    for xx in range(x+7,x+69):
        assert at(xx,213)==76 and at(xx,243)==272 and at(xx,244)==0
    assert at(x+5,243)==58 and at(x+69,243)==58
assert at(1107,195)==23 and at(1438,195)==29 and at(1360,460)==3 and at(1296,465)==267
# Every row of the lateral slope has solid overlapping support. No native stepping asserted.
assert all(at(x,252+(x-1097)+5)==58 for x in range(1097,1288))
assert all(at(x,330)==0 for x in range(1430,1501))
for rows in planes.values():
    for x,y,w,h,v in rows: assert 0<=x<x+w<=W and 0<=y<y+h<=H
(HERE/'sheet-siltcrown-r03.play').write_bytes(zlib.compress(p,9))
(HERE/'sheet-siltcrown-r03.json').write_bytes((json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf-8'))
receipt={'format':'source-static-geometry-only','native_qualified':False,'r01_plane_sha256':hashlib.sha256(p0).hexdigest(),'r03_plane_sha256':doc['play']['sha256'],'extent':[W,H],'west_cells_exact':L*H,'lower_rows_exact':H-720,'planes':{k:len(v) for k,v in planes.items()},'lights':len(lights),'cabinet_screen_width':62,'checks':['west and floor unchanged','two 62-cell screens and gates exact; open outlet below each','cabinet side walls','salt and rust stock identities','Water and CopperLaminate receiver seed','slope solid overlap','negative pan dry','all layer rectangles bounded'],'pending':['ordinary native workbench load and save/reopen','sealed t50','open equal gates; Rust no downstream transfer; salt lateral receiver Brine and Verdigris counts','actual Vulkan overview']}
(HERE/'receipt-static.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode('utf-8'))
print(json.dumps(receipt,sort_keys=True))

