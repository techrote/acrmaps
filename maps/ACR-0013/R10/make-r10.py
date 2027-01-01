from pathlib import Path
import hashlib,json,zlib,struct,sys,collections,shutil
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]);W,H=2048,1024
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r09.json').read_bytes(); c=(P/'sheet-hush-vault-r09.play').read_bytes()
assert git(j)=='d32ecf8e8404a48bfb0411e1777594df9d9fe038' and git(c)=='e0c09d2c02cd3f72ac6349f6a43dc41deda03ec3'
d=json.loads(j);old=json.loads(j);raw=zlib.decompress(c)
assert sha(raw)==d['play']['sha256']
# top central hall: exact playable collision left intact; rear depth only.
A=(925,33,1705,120)
def rect(layer,x,y,w,h,m,f=0):
 assert A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(x,y,w,h)
 d['planes'][layer].append([x,y,w,h,m|(f<<16)])
# Brass roof line, repeated dark housings and inset bright metal sides.
for x0 in (950,1200,1450):
 rect('background',x0,35,194,78,40,17)
 rect('background',x0,35,194,4,62,7)
 rect('background',x0,109,194,3,58,1)
 for x in (x0+1,x0+191):
  rect('background',x,39,3,70,69,48)
 for cx in (x0+33,x0+97,x0+161):
  # Shape families from the reference: three pear pendants, three staggered discs,
  # three short copper spring stacks. Keep each silhouette above the native beam.
  rect('scripted',cx-2,39,4,10,69,48)
  if x0==950:
   rect('scripted',cx-8,48,16,3,62,7)
   for yy in range(51,89):
    t=(yy-51)/37
    w=max(3,round(25*(t**0.8)*(1-t**4)**.45))
    rect('background',cx-w,yy,2*w+1,1,58,1)
    if w>3:
     rect('scripted',cx-w+1,yy,3,1,69,48)
     rect('scripted',cx+w-3,yy,3,1,62,7)
     if 65<=yy<=80:rect('scripted',cx-3,yy,6,1,72,35)
   rect('scripted',cx-14,89,28,3,62,7)
  elif x0==1200:
   drop=(cx-x0-33)//32
   top=50+drop*4
   rect('scripted',cx-3,48,6,top-42,69,48)
   for yy,ww in ((top+7,14),(top+12,19),(top+18,20),(top+24,16)):
    rect('scripted',cx-ww,yy,ww*2+1,4,58,1)
    rect('scripted',cx-ww+2,yy,ww*2-3,2,69,48)
    rect('scripted',cx-ww+3,yy+4,ww*2-5,2,62,7)
   rect('scripted',cx-12,top+30,24,3,69,48)
  else:
   rect('scripted',cx-16,50,32,5,69,48)
   rect('background',cx-5,55,10,29,58,1)
   for yy in range(56,84,6):
    rect('scripted',cx-17,yy,34,3,62,7)
    rect('scripted',cx-14,yy+3,28,2,69,48)
   rect('scripted',cx-19,85,38,5,58,1)
   rect('scripted',cx-18,85,36,2,69,48)
 # side ribs and frame connectors, rear-only
 for x in (x0+4,x0+62,x0+126,x0+186):rect('background',x,39,2,69,58,1)
 for x in (x0+4,x0+187):
  for y in (43,104):rect('scripted',x,y,3,3,119,42)
# top common conduit and capped back-panel bridge pipes, beyond moving actors
rect('background',929,34,769,3,69,48)
for x in (1150,1400,1650):
 rect('background',x,39,3,49,62,7)
 rect('background',x,85,25,3,62,7)
 rect('scripted',x+24,82,4,9,69,48)
for k in ('structures','actors','lights','route','rides','play'):assert d[k]==old[k]
d.update(id='sheet-hush-vault-r10',title='Hush Vault - Hanging Resonator Gallery R10',about=d['about']+' R10 adds overhead pear resonators, staggered counterweights and copper spring banks in native non-colliding background and scripted planes, inspired by the original cutaway, with exact R09 Play bytes unchanged. Decorative machinery, not a working process.')
(R/'sheet-hush-vault-r10.play').write_bytes(c)
(R/'sheet-hush-vault-r10.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
r=dict(parent_json_git=git(j),parent_play_git=git(c),parent_raw_sha256=sha(raw),candidate_raw_sha256=sha(raw),play_byte_identical=True,changed_play_cells=0,zone=list(A),added_rows={k:len(d['planes'][k])-len(old['planes'][k]) for k in d['planes']},structures_actors_lights_routes_rides_identical=True,native_qualified=False)
(R/'receipt-static.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

