"""R05 adds two independently releasable enclosed Rust ballast magazines."""
from pathlib import Path
from collections import Counter
import json,zlib,hashlib,struct,sys
D=Path(__file__).parent
W,H=2048,1024
P=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'R04'
sha=lambda b:hashlib.sha256(b).hexdigest()
parent=P/'sheet-catenary-basilica-r04.json'
assert sha(parent.read_bytes())=='510fa523db7fd236dac155b80c65cc3846dabd96fe668335ba08ea71d72cc0fd'
old=json.loads(parent.read_text(encoding='utf8'))
row=json.loads(parent.read_text(encoding='utf8'))
compressed=(P/'sheet-catenary-basilica-r04.play').read_bytes()
assert sha(compressed)=='c8be308f3416cf29de0728348ad505d715d4e8ee301a745c57064de45b3b14e7'
raw=zlib.decompress(compressed)
assert len(raw)==W*H*3 and sha(raw)==old['play']['sha256']=='03d804408e81b002bb2a5852abf786c0f4dfe6b362c6ec42a8d9877514d78109'
a=bytearray(raw); zone=(530,190,680,310)
assert all(raw[3*(y*W+x):3*(y*W+x)+3]==bytes(3) for y in range(zone[1],zone[3]) for x in range(zone[0],zone[2]))
def box(x,y,w,h,m,f=0,layer=None):
    assert zone[0]<=x<x+w<=zone[2] and zone[1]<=y<y+h<=zone[3]
    if layer:
        row['planes'][layer].append([x,y,w,h,m+(f<<16)]);return
    v=struct.pack('<HB',m,f)*w
    for yy in range(y,y+h):
        i=3*(yy*W+x); assert a[i:i+len(v)]==bytes(len(v))
        a[i:i+len(v)]=v
for x,stock_h in [(538,12),(610,10)]:
    # Wall casing, wide independent removable native ID76 gate; enclosed lower catch.
    box(x,196,62,4,1);box(x,200,4,102,1);box(x+58,200,4,102,1);box(x,302,62,4,1)
    box(x+4,238,54,4,76)
    box(x+16,232-stock_h,30,stock_h,29)
    # Native rear material trim supports the two visible machines, without changing Play.
    def rear(l,t,w,h,m,f):box(x+l,196+t,w,h,m,f,'scripted')
    rear(-4,-4,70,4,62,7);rear(-4,0,4,110,62,6);rear(62,0,4,110,62,6)
    rear(-4,110,70,4,62,5)
    rear(4,4,54,34,40,17);rear(4,46,54,60,58,1)
    rear(6,3,50,3,119,42);rear(6,105,50,3,69,48)
    # Deliberately warm horizontal gate bezel remains visible via rear, not a fictitious moving part.
    rear(4,39,54,3,69,48);rear(4,46,54,2,62,7)
    for i in [12,31,48]:
        rear(i,52,3,49,62,6);rear(i+1,55,1,37,62,5)
    for l,t in [(5,5),(54,5),(5,103),(54,103)]:
        rear(l,t,3,3,119,42)
    rear(9,9,44,2,62,7)
p=row['planes']
assert len(p['scripted'])<=32768 and p['scripted'][:len(old['planes']['scripted'])]==old['planes']['scripted']
assert all(p[k]==old['planes'][k] for k in p if k!='scripted')
assert all(old[k]==row[k] for k in old if k not in ['planes','play'])
changed=Counter()
for i in range(0,len(a),3):
    if a[i:i+3]==raw[i:i+3]:continue
    x=(i//3)%W;y=(i//3)//W
    assert zone[0]<=x<zone[2] and zone[1]<=y<zone[3] and raw[i:i+3]==bytes(3)
    changed[a[i]+256*a[i+1]]+=1
assert changed[29]==660 and changed[76]==432
row.update(id='sheet-catenary-basilica-r05',title='Catenary Basilica - Tensionworks R05: Twin Ballast Magazines',about='Two independent finite Rust charges in sealed wall magazines within the upper west service shaft. Remove either native ID76 gate via ordinary Erase to drop that charge into its own enclosed receiver. No automatic winch or gravity counterweight coupling is claimed. All previous Play cells, structure joins, lighting and unrelated rear planes are retained.')
row['play']={'bytes':len(a),'sha256':sha(a)}
out=D/'sheet-catenary-basilica-r05.json'
out.write_text(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
(D/'sheet-catenary-basilica-r05.play').write_bytes(zlib.compress(a,9))
rep=dict(parent_archive='043de87712ee0c2f40069e7bd23cf46f9fa9e913',parent_recipe_blob='0b5c1b81675629ec64565351e630cdc6e60e220e',parent_play_blob='c464a90dcef9337d6db0fbd2255831c8b29ef9e2',parent_recipe_sha256=sha(parent.read_bytes()),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(a),candidate_recipe_sha256=sha(out.read_bytes()),zone=zone,changed_play_cells=sum(changed.values()),material_counts=dict(changed),outside_zone_exact=True,all_original_play_cells_preserved=True,added_scripted_rectangles=len(p['scripted'])-len(old['planes']['scripted']),background_effects_exact=True,all_old_records_preserved=True,gates=[[542,238,54,4],[614,238,54,4]],charges=[360,300],concept_sha256='f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7')
(D/'receipt-static.json').write_text(json.dumps(rep,indent=2)+'\n',encoding='utf8')
print(json.dumps(rep))

