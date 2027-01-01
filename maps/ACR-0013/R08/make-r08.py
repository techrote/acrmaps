"""R08 rear-only connected service gallery refinement. Requires exact R07."""
import collections, hashlib, json, math, sys, zlib, struct, shutil
from pathlib import Path
W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
R=Path(__file__).resolve().parent
P=Path(sys.argv[1]) if len(sys.argv)>1 else R.parent/"R07"
j=(P/"sheet-hush-vault-r07.json").read_bytes()
c=(P/"sheet-hush-vault-r07.play").read_bytes()
assert git(j)=="e50ccd83a4e353d65f2aa8875393491772f7783a" and git(c)=="afbd662cbfe7831b82df52b59afd5551f62330f7"
d=json.loads(j); raw=zlib.decompress(c); assert sha(raw)==d["play"]["sha256"]
old=json.loads(j)
v=lambda m,f:m|(f<<16)
DARK=v(40,17); SOOT=v(58,1); STEEL=v(62,5); BRIGHT=v(62,7); SCORE=v(62,6); WELD=v(62,45); BRASS=v(119,42); COPPER=v(69,48); JADE=v(72,35); AMBER=v(231,25)
# New motifs are composed once on overlays, excluding all authoritative Play and
# existing scripted/effects cells, then compacted into exact native rectangles.
occupied=bytearray(W*H)
for i in range(W*H):
 if raw[3*i] or raw[3*i+1]:occupied[i]=1
for layer in ("scripted","effects"):
 for x,y,w,h,m in old["planes"][layer]:
  for yy in range(y,y+h):occupied[yy*W+x:yy*W+x+w]=b"\x01"*w
paint={"background":{},"scripted":{}}
def rect(layer,x,y,w,h,m):
 x,y,w,h=map(int,(x,y,w,h))
 assert w>0 and h>0 and 0<=x<x+w<=W and 0<=y<y+h<=H
 q=paint[layer]
 for yy in range(y,y+h):
  for xx in range(x,x+w):
   i=yy*W+xx
   if not occupied[i]: q[i]=m
def line(layer,a,b,t,m):
 x,y=a;u,w=b
 n=max(abs(x-u),abs(y-w),1)
 for k in range(n+1):
  xx=round(x+(u-x)*k/n); yy=round(y+(w-y)*k/n)
  rect(layer,xx-t//2,yy-t//2,t,t,m)
def rim_pipe(points,thickness):
 for a,b in zip(points,points[1:]):
  line("background",a,b,thickness,SOOT)
  line("background",a,b,thickness-4,COPPER)
  line("background",a,b,thickness-8,SCORE)
  a2=(a[0]-3,a[1]-3);b2=(b[0]-3,b[1]-3)
  line("background",a2,b2,2,BRIGHT)
 for x,y in points[1:-1]:
  rect("scripted",x-3,y-6,6,12,BRASS)
def clamp(x,y,w=16,h=10):
 rect("background",x,y,w,h,WELD)
 rect("scripted",x,y,w,2,BRIGHT)
 for xx in (x+2,x+w-4):rect("scripted",xx,y+3,2,h-5,BRASS)
# Left sorption assembly: a single connected rear utility run and short repeated
# hangers seat the two separated wells; open service pocket remains between them.
rim_pipe([(263,503),(263,492),(397,492),(411,506),(411,521),(455,521),(455,494),(583,494),(602,513),(602,580),(626,604)],12)
for x in (263,411,455,602):clamp(x-8,533,16,12)
for x in (281,471):
 # Rear-only torqued support shoulders, visible outside the preserved tanks.
 line("background",(x-13,595),(x+2,609),10,SOOT)
 line("background",(x-13,595),(x+2,609),5,STEEL)
 line("scripted",(x-13,595),(x+2,609),2,BRASS)
 line("background",(x+123,595),(x+108,609),10,SOOT)
 line("background",(x+123,595),(x+108,609),5,STEEL)
 line("scripted",(x+123,595),(x+108,609),2,BRASS)
# Odd-width stepped inspection portal in the middle of the twin wells.
# No near trim masks the playable window or either physical gate.
for a,b in [((420,533),(431,523)),((431,523),(443,523)),((443,523),(453,533)),((420,533),(420,591)),((453,533),(453,591)),((420,591),(453,591))]:
 line("background",a,b,9,WELD);line("scripted",a,b,2,BRIGHT)
rect("background",426,543,21,41,SOOT)
for y in range(548,580,6):rect("background",429,y,15,2,SCORE)
rect("scripted",431,525,11,2,AMBER)
# Overhead curved conduits tie the upper-west chevron array into its service aisles.
rim_pipe([(310,154),(310,166),(333,188),(837,188),(858,167),(858,153)],14)
for x in (365,479,600,726,820):clamp(x,171,20,12)
# Distinct triangular stiffeners at catwalk ends instead of uniform solid swatches.
for x,y,sgn in [(236,135,1),(928,135,-1),(231,309,1),(918,309,-1),(1730,476,1),(1778,626,-1),(856,790,1),(1421,944,-1)]:
 for a,b in [((x,y+12),(x+sgn*22,y+39)),((x+sgn*22,y+39),(x+sgn*40,y+12))]:
  line("background",a,b,10,SOOT);line("background",a,b,5,STEEL);line("scripted",a,b,2,BRIGHT)
 rect("scripted",min(x,x+sgn*40),y+11,40,3,BRASS)
# Long eastern gallery overhead return: visually connecting the asymmetric
# room groups without introducing actual pipe or structural machinery.
rim_pipe([(1030,813),(1030,835),(1042,846),(1366,846),(1380,833),(1640,833),(1662,853),(1662,874)],12)
for x,y in [(1055,838),(1214,838),(1377,826),(1526,826),(1635,826)]:
 clamp(x,y)
# Compacted runs: no overlap in appended layer; exact tuples deterministic.
def compact(byrow):
 result=[];active={}
 for y in range(H):
  cols=sorted(byrow.get(y,[]))
  runs=[];s=e=None;z=None
  for x,m in cols:
   if e is not None and x==e and m==z:e+=1
   else:
    if s is not None:runs.append((s,e-s,z))
    s,e,z=x,x+1,m
  if s is not None:runs.append((s,e-s,z))
  nxt={}
  for k in runs:
   if k in active:
    row=active[k];row[3]+=1
   else:
    row=[k[0],y,k[1],1,k[2]];result.append(row)
   nxt[k]=row
  active=nxt
 return result
stats={}
for layer,q in paint.items():
 byrow=collections.defaultdict(list)
 for i,m in q.items():byrow[i//W].append((i%W,m))
 rows=compact(byrow)
 assert sum(r[2]*r[3] for r in rows)==len(q)
 d["planes"][layer]+=rows
 assert d["planes"][layer][:len(old["planes"][layer])]==old["planes"][layer]
 stats[layer]={"added_rectangles":len(rows),"added_cells":len(q)}
# No gameplay changes, including all existing lights (physical arrays exact).
d["lighting"].update(ambient=.50,shadow=.82,haze=.16,shafts=.83)
d.update(id="sheet-hush-vault-r08",title="Hush Vault - Connected Damper Galleries R08",about=d["about"]+" R08 adds rear-only connected utility routes, seating collars, asymmetric inspection trim and diagonal supports. No Play, structures, lights or other mechanical-state changes.")
for k in ("structures","actors","lights","play","extent","rides","route"):assert d[k]==old[k]
assert d["planes"]["effects"]==old["planes"]["effects"]
assert all(not occupied[i] for q in paint.values() for i in q)
(R/"sheet-hush-vault-r08.json").write_bytes((json.dumps(d,separators=(",",":"))+"\n").encode())
(R/"sheet-hush-vault-r08.play").write_bytes(c)
receipt=dict(format="source-static-only",parent_json_git=git(j),parent_play_git=git(c),play_sha256=sha(raw),zero_play_changes=True,existing_rear_prefix_preserved=True,physical_arrays_exact=True,stats=stats,old_lighting=old["lighting"],new_lighting=d["lighting"],reference_sha256="3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720")
(R/"receipt-static.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps(receipt))
