from pathlib import Path
import sys,json,zlib,hashlib,struct,collections
R=Path(__file__).parent;P=Path(sys.argv[1]);W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r17.json').read_bytes();c=(P/'sheet-hush-vault-r17.play').read_bytes()
assert git(j)=='34c95e8fb9a4cd456c0bf8bdf5f0614ca588b357' and git(c)=='3daa8a7843d5dadb4f8b2572c77e55430772e367'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c);p=bytearray(raw)
assert sha(raw)==d['play']['sha256'] and len(raw)==6291456
A=(1240,364,1560,456)
assert all(raw[(y*W+A[0])*3:(y*W+A[2])*3]==bytes((A[2]-A[0])*3) for y in range(A[1],A[3]))
def rect(layer,x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3]
 if layer=='play':
  b=struct.pack('<HB',m,f)*w
  for yy in range(y,y+h):
   i=(yy*W+x)*3;assert p[i:i+len(b)]==bytes(len(b));p[i:i+len(b)]=b
 else:d['planes'][layer].append([x,y,w,h,m|(f<<16)])
def clip(rows):
 x0,y0,x1,y1=A;out=[]
 for x,y,w,h,v in rows:
  a,b=max(x,x0),max(y,y0);c,e=min(x+w,x1),min(y+h,y1)
  if a>=c or b>=e:out.append([x,y,w,h,v]);continue
  for l,t,r,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)]:
   if l<r and t<bb:out.append([l,t,r-l,bb-t,v])
 return out
for layer in ('background','scripted','effects'):d['planes'][layer]=clip(d['planes'][layer])
S=d['structures']
def fixed(name,x,y,w,h,m=62):
 rect('play',x,y,w,h,m);S['regions'].append(dict(id=name,box=[x,y,w,h],fixed=True))
for x,side in [(1260,'west'),(1420,'east')]:
 fixed('repair-'+side+'-header',x,369,112,7)
 fixed('repair-'+side+'-shoe',x+17,394,12,7)
 fixed('repair-'+side+'-catch',x,445,112,7,1)
 a=[x+23,372];b=[x+23,397]
 S['joins'].append(dict(id='repair-'+side+'-primary',a=a,b=b,ma=62,mb=62,strength=40.0))
 S['foreground'].append(dict(id='repair-'+side+'-carrier',box=[x+17,408,78,17],material=62,physical=True,joins=['repair-'+side+'-primary'],mass=1.0))
 rect('background',x-8,365,128,89,40,17)
 for xx in (x-5,x+114):rect('scripted',xx,368,3,82,69,48)
 for yy in (367,452):rect('scripted',x-5,yy,122,2,62,7)
 rect('background',x+4,378,104,63,58,1)
 for xx in range(x+8,x+105,9):rect('background',xx,379,2,60,62,6)
 for xx in (x+1,x+109):
  for yy in (377,392,427,443):rect('scripted',xx,yy,4,4,119,42)
 rect('scripted',x+5,379,14,2,119,42)
 rect('scripted',x+93,379,14,2,119,42)
fixed('repair-west-spare-shoe',1330,394,12,7)
S['joins'].append(dict(id='repair-west-spare',a=[1336,372],b=[1336,397],ma=62,mb=62,strength=40.0))
# Spare sockets are distinguished by a jade-coloured bezel in the actual rear strata.
for yy in (391,401):rect('scripted',1328,yy,16,2,72,35)
for xx in (1328,1342):rect('scripted',xx,393,2,8,119,42)
assert all(S[k][:len(old['structures'][k])]==old['structures'][k] for k in ['regions','joins','foreground'])
assert all(d[k]==old[k] for k in ['actors','lights','route','rides'])
counts=collections.Counter()
for i in range(0,len(p),3):
 if p[i:i+3]!=raw[i:i+3]:
  y,x=divmod(i//3,W);assert A[0]<=x<A[2] and A[1]<=y<A[3] and raw[i:i+3]==bytes(3);counts[struct.unpack_from('<H',p,i)[0]]+=1
digest=sha(p)
d.update(id='sheet-hush-vault-r18',title='Hush Vault - Attachment Repair Gallery R18',about=d['about']+' R18 adds a fictional native structural authoring practice bay. A free spare tie can be linked to the west inspection carrier before its primary is cut. The east carrier is independent. Restore the named start to undo live changes.',play={'bytes':len(p),'sha256':digest})
(R/'sheet-hush-vault-r18.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
(R/'sheet-hush-vault-r18.play').write_bytes(zlib.compress(p,9))
r=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=digest,changed_play_cells=sum(counts.values()),material_counts=dict(counts),zone=list(A),prior_structural_entries_retained=True,reference_image_sha256='3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720')
(R/'receipt-static.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

