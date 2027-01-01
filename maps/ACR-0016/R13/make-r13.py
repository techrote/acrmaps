from pathlib import Path
import json,zlib,hashlib,collections,math
D=Path(__file__).resolve().parent
W,H=1536,768
old=json.loads((D.parent/'R12/sheet-siltcrown-r12.json').read_text(encoding='utf8'))
packed=(D.parent/'R12/sheet-siltcrown-r12.play').read_bytes()
raw=zlib.decompress(packed)
sha=lambda v:hashlib.sha256(v).hexdigest()
assert sha(raw)==old['play']['sha256']=='3fe50821279a3f5fdd0a15592f382c0ca6c15abdac0bb5176b1e7b662418aecb'
d=json.loads(json.dumps(old))
zones=[(26,644,450,76),(628,78,270,86)]
new={k:{} for k in old['planes']}
def px(x,y,m,f,layer):
    if not any(a<=x<a+w and b<=y<b+h for a,b,w,h in zones):return
    i=y*W+x
    if raw[3*i:3*i+3]!=bytes(3):return
    new[layer][i]=m|(f<<16)
def rect(x,y,w,h,m,f=0,layer='scripted'):
    for yy in range(y,y+h):
        for xx in range(x,x+w):px(xx,yy,m,f,layer)
def poly(points,m,f=0,layer='scripted'):
    for y in range(min(p[1] for p in points),max(p[1] for p in points)+1):
        yy=y+.5
        xs=[]
        for (a,b),(c,e) in zip(points,points[1:]+points[:1]):
            if (b<=yy<e) or (e<=yy<b):xs.append(a+(c-a)*(yy-b)/(e-b))
        xs.sort()
        for a,b in zip(xs[::2],xs[1::2]):
            for x in range(math.ceil(a-.5),math.ceil(b-.5)):px(x,y,m,f,layer)
def line(x,y,a,b,t,m,f=0,layer='scripted'):
    n=max(abs(a-x),abs(b-y))
    for i in range(n+1):
        u=i/max(n,1)
        rect(round(x+(a-x)*u),round(y+(b-y)*u),t,t,m,f,layer)
def octagon(x,y,w,h,c):
    return [(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)]
def shaft(x,y,w,h):
    # Rear recessed, faceted spindle with overlapping rims. No Play stock or simulated motor.
    poly(octagon(x-4,y-4,w+8,h+8,9),58,1,'background')
    poly(octagon(x,y,w,h,8),62,5,'background')
    poly(octagon(x+3,y+3,w-6,h-6,7),43,50,'background')
    for k in range(x+10,x+w-8,6):
        poly([(k,y+5),(k+3,y+5),(k+3,y+h-6),(k,y+h-6)],62,33,'scripted')
        rect(k,y+6,1,h-12,119,49,'scripted')
    for k in (x+4,x+w-9):
        poly(octagon(k,y+1,5,h-2,2),62,6,'scripted')
        rect(k+1,y+7,2,h-14,62,7,'scripted')
    rect(x-9,y+h//2-3,12,6,62,6)
    rect(x+w-3,y+h//2-3,12,6,62,6)
    rect(x+4,y+h-5,w-8,2,62,7)
    for k in (x+8,x+w-11):
        rect(k,y+h+2,4,4,119,49)
        poly([(k-2,y+h+6),(k+6,y+h+6),(k+9,y+h+10),(k-5,y+h+10)],58,2,'background')
def flange(x,y,w,h):
    poly(octagon(x,y,w,h,5),62,6)
    poly(octagon(x+2,y+2,w-4,h-4,4),58,1)
    poly(octagon(x+4,y+4,w-8,h-8,3),62,33)
    for xx in (x+5,x+w-7):
        rect(xx,y+5,2,2,119,49);rect(xx,y+h-7,2,2,119,49)
# Bottom west maintenance hall: two independent faceted corrugated rotary shells mounted
# under the stepped terraces, a rear hopper and guarded branching stock manifold.
# Clear lower aisle remains exactly the old Play plane and visibly unoccupied.
poly([(31,650),(122,650),(140,660),(231,660),(248,678),(248,707),(31,707)],58,1,'background')
poly([(35,654),(120,654),(138,664),(230,664),(244,680),(244,703),(35,703)],62,5,'background')
shaft(50,662,78,31)
shaft(155,665,65,28)
for x,y,w in [(44,705,88),(149,705,77)]:
    rect(x,y,w,5,62,45);rect(x+5,y+2,w-10,2,62,7)
# Angled large hopper silhouette and separate chute to spindles. V-shaped shadows
# differentiate it from the nearby open R12 physical Sand stock run.
poly([(265,651),(363,651),(390,665),(383,681),(344,701),(301,699),(264,674)],58,1,'background')
poly([(270,655),(360,655),(384,667),(377,678),(342,696),(304,695),(269,673)],62,33,'background')
poly([(276,659),(358,659),(377,667),(370,675),(339,690),(306,690),(274,671)],70,59,'background')
for a,b,c,e in [(272,658,303,693),(307,659,320,693),(352,660,343,690),(371,665,356,681)]:
    line(a,b,c,e,2,62,5,'background')
line(259,651,361,651,4,62,6)
line(361,651,391,666,4,62,6)
line(390,666,345,699,4,62,6)
line(345,699,304,699,4,62,6)
line(304,699,263,674,4,62,6)
line(263,674,259,651,4,62,6)
for k in (269,296,323,349):rect(k,649,5,3,119,49)
# Low feed trunk stepped across bottom with asymmetrical visible structural hangers.
line(225,681,250,681,5,53,47,'background')
line(250,681,250,669,5,53,47,'background')
flange(237,674,13,14)
line(385,679,416,679,6,53,47,'background')
line(416,678,416,655,6,53,47,'background')
line(416,655,449,655,6,53,47,'background')
flange(411,672,15,14)
rect(433,657,17,34,62,45,'background');flange(430,665,23,22)
for x in (29,138,246,399,465):
    rect(x,650,3,63,62,6,'background');rect(x-1,704,8,4,119,49)
rect(28,714,442,3,62,6,'background')
# Upper central metering annulus: twin unequal faceted inspection receivers,
# suspended from the original steel gallery, linked by a visibly separate upper trunk.
# The jade side windows are glass fixtures, not a claimed liquid state.
for x,y,w,h in [(642,92,70,59),(728,104,57,44),(815,92,68,62)]:
    poly(octagon(x-4,y-4,w+8,h+8,12),58,1,'background')
    poly(octagon(x,y,w,h,10),62,33,'background')
    poly(octagon(x+4,y+4,w-8,h-8,8),57,10,'background')
    poly(octagon(x+8,y+8,w-16,h-16,6),62,5,'background')
    for xx in range(x+12,x+w-11,11):
        rect(xx,y+14,6,h-27,72,35,'scripted')
        rect(xx+1,y+15,2,h-29,72,34,'effects')
        rect(xx-1,y+12,8,3,62,6,'scripted')
        rect(xx-1,y+h-14,8,3,119,49,'scripted')
    rect(x+9,y+5,w-18,3,62,7);rect(x+9,y+h-8,w-18,3,62,6)
    for xx in (x+8,x+w-10):
        rect(xx,y+9,3,h-18,62,7)
        rect(xx,y+4,3,3,119,49)
    rect(x+w//2-6,y-12,12,10,53,47,'background')
    flange(x+w//2-9,y-6,18,10)
    rect(x+w//2-6,y+h,12,9,62,45,'background')
# Overhead pipe connections, with deliberate offsets instead of a row of identical boxes.
line(638,85,677,85,4,53,47,'background')
line(677,85,677,80,4,53,47,'background')
line(677,80,847,80,4,53,47,'background')
line(756,80,756,97,4,53,47,'background')
line(847,80,847,88,4,53,47,'background')
flange(750,84,15,12)
for x in (633,803,890):
    rect(x,81,4,71,62,6,'background')
    line(x,146,x+6,153,3,62,7,'background')
# Only new rear descriptors are flattened to compact, nonoverlapping same-value
# rectangles. Prior listed rectangles remain byte-for-value and in input order.
for layer,ras in new.items():
    active={}; rows=[]
    for y in range(H+1):
        rs=[];x=0
        while x<W:
            v=ras.get(y*W+x)
            if v is None:x+=1;continue
            a=x;x+=1
            while x<W and ras.get(y*W+x)==v:x+=1
            rs.append((a,x,v))
        for r in list(active):
            if r not in rs:
                top=active.pop(r);rows.append([r[0],top,r[1]-r[0],y-top,r[2]])
        for r in rs:
            if r not in active:active[r]=y
    assert not active
    d['planes'][layer]+=rows
    assert d['planes'][layer][:len(old['planes'][layer])]==old['planes'][layer]
d['id']='sheet-siltcrown-r13';d['title']='Silt Crown - Spindle and Inspection Galleries R13'
d['about']+=' R13: faceted rotary shells, nonphysical rear hopper casing, joined brass manifold and jade glass inspection receivers. Their architecture is editable rear material, not an asserted operating machine, liquid, or new Play obstacle.'
assert all(d[k]==old[k] for k in ['play','actors','route','lights','lighting','looks','extent','rides'])
assert all(raw[i*3:i*3+3]==bytes(3) for r in new.values() for i in r)
(D/'sheet-siltcrown-r13.play').write_bytes(packed)
(D/'sheet-siltcrown-r13.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
receipt={'parent_raw_sha256':sha(raw),'candidate_raw_sha256':sha(raw),'compressed_play_exact':True,'play_cells_changed':0,'zones':zones,'prior_layer_rectangles_preserved':True,'added_layer_rectangles':{k:len(d['planes'][k])-len(old['planes'][k]) for k in new},'unique_rear_cells_authored':{k:len(v) for k,v in new.items()},'all_new_rear_cells_over_exact_empty_play':True,'actor_route_lights_unchanged':True,'native_qualified':False,'vulkan_qualified':False,'reference_image_sha256':'1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c'}
(D/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
print(receipt)

