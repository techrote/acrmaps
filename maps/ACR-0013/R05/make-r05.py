"""R05: native cuttable Play steel fuse and offset catcher; complete R04 preserved."""
import hashlib,json,zlib,struct,sys,math
from pathlib import Path
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent/'R04'
W,H=2048,1024; sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
j=(P/'sheet-hush-vault-r04.json').read_bytes();c=(P/'sheet-hush-vault-r04.play').read_bytes()
assert git(j)=='809d29864d037a7439896c34abf76dac4442ba08' and git(c)=='430233889933ed8acb556f81612539eab45f0509'
d=json.loads(j);raw=zlib.decompress(c);M=bytearray(raw);assert sha(raw)==d['play']['sha256']=='bedbf1ae353ac7212736b1072bfe705fa29a2a6c9b4931c6f9bd168a0802ccc8'
A=(640,147,908,310); S=d['structures']; old={k:len(S[k]) for k in ('regions','joins','foreground')}
f=lambda m,n:m|(n<<16)
STEEL=62;WALL=1;BRIGHT=f(62,7); WELD=f(62,45); SCORE=f(62,6);BRASS=f(119,42);COPPER=f(69,48);DARK=f(40,17);SOOT=f(58,1);JADE=f(72,35);AMBER=f(231,25)
def mat(x,y):return struct.unpack_from('<H',M,(y*W+x)*3)[0]
def rect(layer,x,y,w,h,v):
 assert w>0 and h>0 and A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
 if layer=='play':
  assert all(mat(xx,yy)==0 for yy in range(y,y+h) for xx in range(x,x+w)),(x,y,w,h)
  line=struct.pack('<HB',v&65535,(v>>16)&255)*w
  for yy in range(y,y+h):off=(yy*W+x)*3;M[off:off+len(line)]=line
 else:d['planes'][layer].append([x,y,w,h,v])
def clipped(row):
 x,y,w,h,v=row; a,b=max(x,A[0]),max(y,A[1]); c,e=min(x+w,A[2]),min(y+h,A[3])
 if a>=c or b>=e:return [row]
 return [[l,t,rr-l,bb-t,v] for l,t,rr,bb in [(x,y,x+w,b),(x,e,x+w,y+h),(x,b,a,e),(c,b,x+w,e)] if l<rr and t<bb]
for k,rows in d['planes'].items():d['planes'][k]=[piece for oldrow in rows for piece in clipped(oldrow)]
def region(i,b,fixed=True,**kw):S['regions'].append(dict(id='shear-'+i,box=list(b),fixed=fixed,**kw))
# Native rotor weight and neck continuous in Play, not attached-foreground or artificial join.
roof=(700,136,80,11); foot=(660,310,226,11)
region('roof',roof);region('deck',foot)
crown=(700,147,80,9);rect('play',*crown,STEEL);region('crown',crown)
neck=(730,156,8,28);rect('play',*neck,STEEL)
weight=[(705,184,95,8),(699,192,118,14),(718,206,99,10)]
for box in weight:rect('play',*box,STEEL)
region('cassette',(699,156,118,60),False,strength=10.)
# Offset catch: left shoulder, clear vertical step to lower independent ledge.
upper=(661,252,80,10); lower=(742,286,140,10)
for name,box in [('upper-ledge',upper),('lower-ledge',lower),('upper-leg',(675,262,12,48)),('lower-leg',(864,296,12,14))]:
 rect('play',*box,STEEL);region(name,box,True,impact_threshold=260.)
# Recessed gallery with asymmetric ribs and staggered access platform. Play
# mechanism is exposed; no duplicated silhouette in rear or effects layers.
rect('background',640,148,268,158,DARK)
for x,y,w,h in [(644,152,43,96),(690,152,147,94),(842,160,62,121),(693,267,45,35)]:
 rect('background',x,y,w,h,STEEL);rect('background',x+3,y+3,w-6,h-6,SOOT)
 for xx in range(x+7,x+w-6,13):rect('background',xx,y+5,2,h-10,SCORE)
 rect('scripted',x,y,w,3,BRASS)
# Architectural pipework across the ceiling and asymmetric lower receiving bed.
rect('background',647,151,47,4,COPPER);rect('background',647,155,4,76,COPPER)
rect('background',825,155,72,4,COPPER);rect('background',893,159,4,109,COPPER)
for box in (upper,lower):
 x,y,w,h=box;rect('scripted',x,y,w,2,BRIGHT);rect('scripted',x,y+h-3,w,2,BRASS)
rect('scripted',700,148,80,2,BRIGHT)
# Control panels, split-rear angled baffles adjacent to actual cassette.
rect('scripted',650,161,32,50,WELD);rect('scripted',653,164,26,44,SOOT)
for y in range(168,207,8):rect('scripted',656,y,20,2,BRIGHT)
rect('scripted',848,168,44,34,WELD);rect('scripted',852,172,36,26,JADE)
for x in range(856,885,9):rect('effects',x,174,2,20,BRIGHT)
rect('scripted',848,210,46,40,WELD);rect('scripted',852,214,38,32,SOOT)
for y in range(218,244,7):rect('scripted',856,y,30,2,BRIGHT)
rect('scripted',850,253,40,5,AMBER)
# Stepped platform rails behind the actual lower catch, no physical duplicate.
for x in range(745,856,17):rect('scripted',x,272,2,12,BRASS)
rect('scripted',744,271,111,2,BRASS)
rect('scripted',692,280,42,22,WELD);rect('scripted',696,284,34,14,SOOT)
for x in range(700,728,8):rect('scripted',x,289,4,3,AMBER)
# Existing roof is Wall, assert no changes outside annex and the entire old
# structure catalogue remains unmodified (joins/foreground unchanged).
assert all(mat(x,y)==WALL for y in range(136,147) for x in range(700,780))
assert all(mat(x,y)==WALL for y in range(310,321) for x in range(660,886))
assert all(mat(x,y)==STEEL for y in range(156,184) for x in range(730,738))
assert all(mat(x,y)==0 for y in range(156,184) for x in list(range(721,730))+list(range(738,747)))
changed=0
for yy in range(H):
 i=yy*W*3
 if A[1]<=yy<A[3]:
  assert M[i:i+A[0]*3]==raw[i:i+A[0]*3] and M[i+A[2]*3:i+W*3]==raw[i+A[2]*3:i+W*3]
  changed+=sum(M[i+x*3:i+x*3+3]!=raw[i+x*3:i+x*3+3] for x in range(A[0],A[2]))
 else:assert M[i:i+W*3]==raw[i:i+W*3]
old_d=json.loads(j)
assert all(S[k][:n]==old_d['structures'][k] for k,n in old.items()) and S['joins']==old_d['structures']['joins'] and S['foreground']==old_d['structures']['foreground']
assert len(d['lights'])==12
out=bytes(M);digest=sha(out)
d.update(id='sheet-hush-vault-r05',title='Hush Vault - Shear Cassette R05',about='Upper-left native steel fuse cut at x730..737,y166..171. Real material cassette drops onto offset stepped catch. No added join or foreground rigid body. Again restores. Fictional structure.',play={'bytes':len(out),'sha256':digest})
(R/'sheet-hush-vault-r05.play').write_bytes(zlib.compress(out,9));(R/'sheet-hush-vault-r05.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
q=dict(format='source-static-only',native_qualified=False,parent_json_git=git(j),parent_play_git=git(c),parent_raw=sha(raw),candidate_raw=digest,changed_play_cells=changed,annex_half_open=list(A),outside_region_byte_identical=True,prior_joins_and_foreground_identical=True,old_structures=old,cut_half_open=[730,166,738,172],expected_sever_cells=48,body_design_cells=sum(w*h for x,y,w,h in weight)+8*(184-172),upper_catch=upper,lower_catch=lower)
(R/'receipt-static.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf-8');print(json.dumps(q))

