from pathlib import Path
import sys,json,zlib,hashlib,struct,collections
R=Path(__file__).resolve().parent;P=Path(sys.argv[1]);W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r16.json').read_bytes();c=(P/'sheet-hush-vault-r16.play').read_bytes()
assert git(j)=='0e385729e4d254e2b64f3afa96ad30c174c8af49' and git(c)=='f7942905079b759f128ada2dae6dfb457820e144'
old=json.loads(j);d=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
assert len(raw)==6291456 and sha(raw)==old['play']['sha256']
A=(654,514,1008,601)
assert all(raw[(y*W+A[0])*3:(y*W+A[2])*3]==bytes((A[2]-A[0])*3) for y in range(A[1],A[3]))
def rect(layer,x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
 if layer=='play':
  b=struct.pack('<HB',m,f)*w
  for yy in range(y,y+h):
   i=(yy*W+x)*3
   assert p[i:i+len(b)]==bytes(len(b));p[i:i+len(b)]=b
 else:d['planes'][layer].append([x,y,w,h,m|(f<<16)])
def clip(rows,zone):
 x0,y0,x1,y1=zone;out=[]
 for x,y,w,h,m in rows:
  a,b=max(x,x0),max(y,y0);c,e=min(x+w,x1),min(y+h,y1)
  if a>=c or b>=e:out.append([x,y,w,h,m]);continue
  for l,t,r,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)]:
   if l<r and t<bb:out.append([l,t,r-l,bb-t,m])
 return out
X=[670,850]
for x in X:
 zone=(x-12,520,x+142,599)
 for layer in ('background','scripted','effects'):d['planes'][layer]=clip(d['planes'][layer],zone)
 def b(layer,xx,y,w,h,m,f=0):rect(layer,x+xx,y,w,h,m,f)
 # Two local fictional material wells, suspended above the original corridor.
 for xx in (0,126):b('play',xx,524,4,70,1)
 b('play',4,524,122,4,1);b('play',4,590,122,4,1)
 b('play',4,552,122,4,76)
 b('play',34,540,62,10,3)
 b('play',34,585,62,5,8)
 # Rear frame shows a distinctly faceted bronze casing and green header.
 for yy in range(520,599):
  inset=max(0,6-min(yy-520,598-yy))
  b('background',-10+inset,yy,150-2*inset,1,58 if yy in (520,598) else 40,1 if yy in (520,598) else 17)
 b('background',10,530,110,20,72,35)
 b('background',10,558,110,30,40,17)
 for yy in (522,595):b('scripted',-7,yy,144,3,62,7)
 for xx in (-9,134):b('scripted',xx,525,3,69,69,48)
 for xx in (-5,130):
  for yy in (528,547,554,575,590):b('scripted',xx,yy,3,3,119,42)
 for xx in (22,55,88):
  b('scripted',xx,520,15,2,119,42)
  b('scripted',xx,596,15,2,62,7)
 b('scripted',8,550,114,2,119,42)
 b('scripted',8,588,114,2,69,48)
rect('background',812,532,26,4,69,48)
rect('background',812,584,26,4,69,48)
for y in (531,583):rect('scripted',821,y,4,6,119,42)
assert all(d[k]==old[k] for k in ('structures','actors','lights','route','rides'))
diff=collections.Counter()
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert A[0]<=x<A[2] and A[1]<=y<A[3] and raw[i:i+3]==bytes(3)
  diff[struct.unpack_from('<H',p,i)[0]]+=1
digest=sha(p)
d.update(id='sheet-hush-vault-r17',title='Hush Vault - Twin Thermal Arrestors R17',about=d['about']+' R17 adds matched fictional coolant arrestor chambers in an empty lower-mid service bay. Remove only the left plate x674..795 y552..555; native water contacts finite Lava stock. The sealed right is a control. No real process claim.',play={'bytes':len(p),'sha256':digest})
(R/'sheet-hush-vault-r17.play').write_bytes(zlib.compress(p,9))
(R/'sheet-hush-vault-r17.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
r=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,changed_play_cells=sum(diff.values()),material_counts=dict(diff),zone=list(A),structures_actors_lights_routes_rides_identical=True,water_stock_each=620,lava_stock_each=310,gates=[[674,552,122,4],[854,552,122,4]],reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
