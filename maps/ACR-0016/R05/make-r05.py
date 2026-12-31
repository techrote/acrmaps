import pathlib,json,zlib,hashlib,collections
HERE=pathlib.Path(__file__).resolve().parent; PARENT=HERE.parent/'R04'; W,H=1536,768
raw=zlib.decompress((PARENT/'sheet-siltcrown-r04.play').read_bytes())
d=json.loads((PARENT/'sheet-siltcrown-r04.json').read_text(encoding='utf-8'))
assert hashlib.sha256(raw).hexdigest()==d['play']['sha256']=='75ca3e1467a37d316f9ef4cde7661937d7d123d004683739c9cbebebea0b4e6f'
p=bytearray(raw); zone=(518,523,264,187)
x,y,w,h=zone
assert all(raw[3*(yy*W+xx):3*(yy*W+xx)+3]==bytes(3) for yy in range(y,y+h) for xx in range(x,x+w))
def box(x,y,w,h,m,f=0,layer=None):
 v=m|(f<<16); assert 0<=x<x+w<=W and 0<=y<y+h<=H
 if layer:d['planes'][layer].append([x,y,w,h,v]);return
 assert 518<=x<x+w<=782 and 523<=y<y+h<=710
 s=bytes((v&255,(v>>8)&255,(v>>16)&255))*w
 for yy in range(y,y+h):p[3*(yy*W+x):3*(yy*W+x+w)]=s
# One asymmetrical elevated water charge. Its removable plate alone connects the circuit.
box(548,531,6,38,58,2);box(616,531,6,38,58,2)
box(548,531,74,5,58,2);box(554,565,62,4,76)
box(557,540,56,20,3)
# Two descending repair shelves reduce flat travel and leave the outermost stock over the spill edge.
box(530,569,6,43,58,2)
teeth=[]
for xx,yy,ww in [(536,588,40),(576,604,40)]:
 box(xx,yy,ww,6,31)
 for tx in range(xx+2,xx+ww,4):
  box(tx,yy,1,1,0);box(tx,yy-1,1,1,307);teeth.append((tx,yy))
# Short stepped chute with an ordinary ceramic tread; the receiving basin carries the wash strip.
treads=[(616,612,14),(630,620,14),(644,628,14),(658,636,14)]
for xx,yy,ww in treads:
 box(xx,yy,ww,6,31);box(xx,yy-1,ww,1,70)
# Broad lower basin receives the entire right-hand spill. It does not touch the dry spare rack.
box(610,646,6,50,58,2);box(765,648,6,48,58,2);box(610,690,161,6,58,2);box(620,688,130,2,245)
# Dry comparator in its own enclosure away from the falling stream and basin.
box(531,637,5,48,58,2);box(601,637,5,48,58,2);box(531,637,75,5,58,2);box(531,680,75,5,58,2)
box(537,657,62,5,31)
dry_teeth=list(range(543,592,4))
for xx in dry_teeth:box(xx,657,1,1,0);box(xx,656,1,1,307)
box(542,669,50,1,245);box(542,670,50,4,31)
# Anchored-looking rear service ribs, thin copper line and lower braces (decorative only).
box(522,523,92,4,62,7,'scripted');box(522,527,4,84,62,6,'scripted')
box(610,535,5,51,62,6,'scripted');box(614,536,25,4,119,49,'scripted')
box(520,609,120,3,69,48,'scripted');box(529,628,81,3,62,7,'scripted')
box(527,632,3,57,62,6,'scripted');box(608,632,3,57,62,6,'scripted')
for xx,yy,ww in treads:
 box(xx+1,yy+7,ww-2,2,69,48,'scripted')
box(699,645,61,42,72,35,'background');box(700,644,60,3,62,7,'scripted')
box(697,696,67,3,62,7,'scripted');box(774,645,3,55,69,48,'scripted')
changed=[]; by_material=collections.Counter()
for yy in range(H):
 for xx in range(W):
  i=3*(yy*W+xx)
  if p[i:i+3]!=raw[i:i+3]:
   assert 518<=xx<782 and 523<=yy<710;changed.append((xx,yy));by_material[p[i]|p[i+1]<<8]+=1
sha=hashlib.sha256(p).hexdigest();d.update(id='sheet-siltcrown-r05',title='Silt Crown - Repair Cascade Gallery R05',about=d['about']+' Central lower repair gallery: remove one metering plate at x554..615, y565..568. Water visits the preformed teeth in the working cast bed and passes down the ceramic stair to the SaltPlaster wash strip in the receiver. Dry spare stock remains enclosed. Fictional native material experiment.')
d['play']={'bytes':len(p),'sha256':sha}
(HERE/'sheet-siltcrown-r05.play').write_bytes(zlib.compress(p,9));(HERE/'sheet-siltcrown-r05.json').write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
(HERE/'receipt-static.json').write_text(json.dumps({'parent':hashlib.sha256(raw).hexdigest(),'candidate':sha,'changed_play_cells':len(changed),'outside_zone_byte_equal':True,'zone':zone,'initial_water_cells':1120,'repair_teeth':len(teeth),'dry_teeth':len(dry_teeth),'wet_plaster_cells':260,'dry_plaster_cells':50,'materials_changed':dict(by_material),'native_qualified':False},indent=2)+'\n')
print(sha,len(changed),dict(by_material))
