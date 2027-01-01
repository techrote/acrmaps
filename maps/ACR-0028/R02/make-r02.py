"""R02: exact R01 parent; playable central inspection span; original depth/lighting dress."""
from pathlib import Path
import json,zlib,struct,hashlib,math
D=Path(__file__).parent; W,H=2048,1024
parent=D/"sheet-catenary-basilica-r01.json"
row=json.loads(parent.read_text(encoding="utf8"))
raw=zlib.decompress((D/"sheet-catenary-basilica-r01.play").read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)==row["play"]["sha256"]=="162436463a3d5b1e90ad6e723aae5228d9be49b65cffb38a866a9741c708bc94"
M=bytearray(raw); P=row["planes"]; before={k:len(v) for k,v in P.items()}
def f(m,n=0):return m+(n<<16)
DARK=f(40,17); SOOT=f(58,1); STEEL=f(62,5); SCORE=f(62,6); BRIGHT=f(62,7); WELD=f(62,45); COPPER=f(69,48); BRASS=f(119,42); AMBER=f(231,25); WHITE=80
def r(layer,x,y,w,h,m):
    assert 0<=x<x+w<=W and 0<=y<y+h<=H
    P[layer].append([x,y,w,h,m])
def line(layer,a,b,m,th=2):
    x,y=a;u,v=b;n=max(abs(u-x),abs(v-y),1)
    for i in range(0,n+1,max(1,th)):
        r(layer,round(x+(u-x)*i/n),round(y+(v-y)*i/n),th,th,m)
def play(x,y,w,h):
    n=0
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            off=(yy*W+xx)*3
            if M[off:off+3]==b"\0\0\0":
                M[off:off+3]=struct.pack("<HB",1,0);n+=1
            else: assert struct.unpack_from("<H",M,off)[0] in (1,62)
    return n
# Connect lower central flight to east crossover, all existing Play cells remain byte-exact.
changed=play(833,553,447,11)
assert changed>4000
# Floor clearance all the way across, no actual obstacles in head-height along new span.
for x in range(820,1370):
    assert struct.unpack_from("<H",M,(553*W+x)*3)[0] in (1,62),x
    for y in range(535,553):assert M[(y*W+x)*3:(y*W+x)*3+3]==b"\0\0\0",(x,y)
r("scripted",833,552,447,3,BRIGHT);r("scripted",833,556,447,6,WELD)
r("scripted",833,532,447,2,BRIGHT);r("scripted",833,541,447,2,SCORE)
r("scripted",833,567,447,5,SCORE);r("scripted",833,581,447,3,BRASS)
for x in range(833,1278,25):
    r("scripted",x,532,2,22,BRASS)
    r("scripted",x,564,4,6,STEEL)
    if x+23<1280:line("scripted",(x,569),(x+23,580),SCORE,2)
    if x+22<1280:line("scripted",(x,580),(x+22,569),BRASS,1)
# True far-background depth: three shadowed vertical machinery recesses, staggered rib texture.
for x,y,w,h in [(745,395,145,128),(1140,385,148,130),(139,195,132,91),(1785,353,143,89),(82,808,130,61),(1470,720,102,72)]:
    r("background",x,y,w,h,SOOT);r("background",x+4,y+4,w-8,h-8,DARK)
    r("background",x+4,y+4,w-8,3,SCORE);r("background",x+w-6,y+4,2,h-8,SCORE)
    for xx in range(x+14,x+w-10,19):
        r("background",xx,y+10,3,h-22,STEEL)
        r("background",xx+4,y+28,2,h-38,COPPER)
    r("background",x+9,y+h-13,w-18,4,SCORE)
# recessed pipe-column joints and amber close light bars, all noncolliding.
for x,y0,y1 in [(43,35,854),(2010,28,845),(693,94,488),(1353,115,485)]:
    r("scripted",x-7,y0,14,y1-y0,SOOT);r("scripted",x-4,y0,8,y1-y0,COPPER)
    r("scripted",x-2,y0,2,y1-y0,BRASS)
    for y in range(y0+21,y1-10,74):
        r("scripted",x-8,y,16,7,SCORE);r("scripted",x-6,y+1,12,2,BRIGHT)
# Add recessed window edge material and warm/white practical bars across tour route.
for x,y,w in [(132,172,46),(251,292,38),(430,409,38),(240,525,74),(476,652,54),(407,767,56),
              (1828,99,48),(1780,215,54),(1833,322,45),(1650,447,56),(1738,566,58),(1903,684,50),
              (1605,793,47),(858,722,48),(1013,614,52),(1150,824,60),(869,921,40),(1516,921,56)]:
    r("scripted",x-4,y-6,w+8,9,SCORE);r("scripted",x-2,y-4,w+4,4,BRIGHT)
    r("effects",x,y,w,3,WHITE if x%3==0 else AMBER)
# Existing 12 spots repositioned and widened into brighter architectural pools, with deliberate warm/white hierarchy.
poses=[(135,108,"fff0d8",205,2.45,125,87),(368,245,"ffbb67",215,2.60,128,95),(470,428,"fff0d8",204,2.25,130,92),
       (490,652,"ffb45f",235,2.50,125,82),(918,98,"fff0d8",240,2.35,115,72),(1200,97,"ffcd8d",230,2.4,115,108),
       (1000,490,"ffc17a",270,2.65,130,90),(1014,660,"fff0d8",220,2.6,120,90),(1790,151,"fff0d8",210,2.4,120,95),
       (1580,465,"ffb066",265,2.7,130,78),(1815,694,"fff0d8",235,2.55,125,96),(1360,906,"ffddbd",240,2.4,125,92)]
for lamp,(x,y,c,reach,strength,spread,aim) in zip(row["lights"],poses):
    lamp.update(at=[x,y],colour=c,reach=reach,strength=strength,spread=spread,aim=aim,falloff=.44,soft=.32)
row["lighting"].update(ambient=.69,relief=1.6,light=1.2,shadow=.86,bloom=.32,haze=.14,shafts=.72)
row["parallax"]=.075;row["fog"]=.16;row["depths"].update(background=.94,effects=.035)
row.update(id="sheet-catenary-basilica-r02",title="Catenary Basilica - Tensionworks R02: Central Inspection Span",
           about="New continuous centre inspection catwalk physically connects opposing stair stacks at y553, while all parent Play materials and upper native ties stay intact. Recessed machinery bays, warm directional practical pools and contrasted rail edges improve depth legibility. Rear cables and drums remain scenery.")
row["play"]["sha256"]=sha(M)
assert len(P["scripted"])<32768
assert all(raw[i:i+3]==M[i:i+3] or raw[i:i+3]==b"\0\0\0" for i in range(0,len(raw),3))
(D/"sheet-catenary-basilica-r02.play").write_bytes(zlib.compress(M,9))
(D/"sheet-catenary-basilica-r02.json").write_text(json.dumps(row,separators=(",",":"))+"\n",encoding="utf8")
s=dict(base="1005838aadcd18619e928036b93ce5f815e13510",parent_raw_sha256=sha(raw),raw_sha256=sha(M),changed_cells=changed,source_bounds=[833,553,447,11],all_changes_empty_to_wall=True,bridge_contiguous_at_y553=True,head_clearance_y535_552=True,structure_records_unchanged=True,rectangles_before=before,rectangles_after={k:len(v) for k,v in P.items()},directional_light_count=len(row["lights"]),extent=[W,H],concept_sha256="f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7")
(D/"receipt-static.json").write_text(json.dumps(s,indent=2)+"\n",encoding="utf8")
print(json.dumps(s))
