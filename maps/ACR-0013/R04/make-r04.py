"""Hush Vault R04: twin suspension ties and gravity-closing gallery gate."""
from pathlib import Path
import json,zlib,struct,hashlib,sys
R=Path(__file__).resolve().parent; P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent
W,H=2048,1024; sha=lambda b:hashlib.sha256(b).hexdigest()
orig=(P/'sheet-hush-vault-r03.json').read_bytes(); compressed=(P/'sheet-hush-vault-r03.play').read_bytes()
git=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
assert git(orig)=='bf6f5423c48c0931c27c9cb99d8f1b6b740d547d' and git(compressed)=='50905fcff0649642e0cf4b38e854e2109c2fbc0a'
d=json.loads(orig); raw=zlib.decompress(compressed); M=bytearray(raw)
assert d['extent']==[W,H] and sha(raw)==d['play']['sha256']=='1f7100cff47eb6b041bf874f2ea5970b314b96f0a636024e871a2a544154904d'
A=(968,492,1250,626); STEEL,WALL=62,1
f=lambda m,n:m|(n<<16)
SCORE=f(62,6); BRIGHT=f(62,7); WELD=f(62,45); BRASS=f(119,42); COPPER=f(69,48); DARK=f(40,17); SOOT=f(58,1); JADE=f(72,35); AMBER=f(231,25)
def mat(x,y):return struct.unpack_from('<H',M,(y*W+x)*3)[0]
def rect(layer,x,y,w,h,v):
    assert w>0 and h>0 and A[0]<=x<x+w<=A[2] and A[1]<=y<y+h<=A[3],(layer,x,y,w,h)
    if layer=='play':
        b=struct.pack('<HB',v&65535,(v>>16)&255)*w
        assert all(mat(xx,yy)==0 for yy in range(y,y+h) for xx in range(x,x+w))
        for yy in range(y,y+h):
            off=(yy*W+x)*3;M[off:off+len(b)]=b
    else:d['planes'][layer].append([x,y,w,h,v])
def clipped(r):
    x,y,w,h,v=r;x2,y2=x+w,y+h;a,b=max(x,A[0]),max(y,A[1]);c,e=min(x2,A[2]),min(y2,A[3])
    if a>=c or b>=e:return [r]
    return [[l,t,rr-l,bb-t,v] for l,t,rr,bb in [(x,y,x2,b),(x,e,x2,y2),(x,b,a,e),(c,b,x2,e)] if l<rr and t<bb]
for k,rows in d['planes'].items():d['planes'][k]=[piece for old in rows for piece in clipped(old)]
# Real two-sided jambs around an initially open floor-level aperture. Existing
# crown and floor geometry stay byte identical. Only local brackets/jambs added.
S=d['structures']; old_counts={k:len(S[k]) for k in ('regions','joins','foreground')}
def region(i,box):S['regions'].append(dict(id=i,box=list(box),fixed=True))
region('twin-gate-roof-anchor',(1020,480,140,12));region('twin-gate-floor-hardpoint',(1020,626,140,11))
for x in (1042,1126):
    b=(x,510,12,8);rect('play',*b,STEEL);region('twin-gate-bracket-'+str(x),b)
for x in (1026,1144):
    b=(x,554,10,72);rect('play',*b,STEEL);region('twin-gate-jamb-'+str(x),b)
joins=[]
for label,x in [('west',1048),('east',1132)]:
    j=dict(id='twin-gate-'+label,a=[x,486],b=[x,514],ma=STEEL,mb=STEEL,strength=40.)
    S['joins'].append(j);joins.append(j['id'])
front=(1040,530,100,40)
S['foreground'].append(dict(id='twin-gate-panel',box=list(front),material=STEEL,physical=True,joins=joins,mass=1.0))
# Art: architectural recess and differentiated cold-gate guides, amber and
# green inspection equipment. No duplicate visible gate is painted into rear.
rect('background',968,492,282,134,DARK)
for x,w in [(972,48),(1020,140),(1160,86)]:
    rect('background',x,496,w,126,STEEL);rect('background',x+3,499,w-6,120,SOOT)
    for xx in range(x+7,x+w-7,14):rect('background',xx,500,2,117,SCORE)
    rect('scripted',x,496,w,3,BRASS);rect('scripted',x,619,w,3,WELD)
# Vertical columns are rear cladding, with actual jambs visible below.
for x in (1020,1154):
    rect('scripted',x,519,6,104,WELD);rect('scripted',x+1,522,2,99,BRASS)
    for y in (533,551,569,587,605):rect('scripted',x+3,y,3,3,BRIGHT)
for x in (1042,1126):rect('scripted',x,510,12,2,BRIGHT)
for x in (1026,1144):rect('scripted',x,554,10,2,BRIGHT)
# Side panels differ in shape and content; no labels or characters.
rect('scripted',980,511,32,45,WELD);rect('scripted',984,515,24,37,SOOT)
for y in range(520,551,8):rect('scripted',987,y,18,3,BRIGHT)
rect('scripted',978,568,36,45,WELD);rect('scripted',982,572,28,37,JADE);rect('scripted',986,577,2,27,BRIGHT)
rect('scripted',1171,513,64,33,WELD);rect('scripted',1175,517,56,25,SOOT)
for x in range(1180,1230,11):rect('scripted',x,522,4,5,AMBER)
rect('scripted',1177,535,52,2,BRASS)
rect('scripted',1174,554,57,58,WELD);rect('scripted',1178,558,49,50,SOOT)
for y in range(562,607,10):rect('scripted',1183,y,39,3,BRIGHT)
rect('background',982,503,250,4,COPPER);rect('background',1008,507,4,107,COPPER);rect('background',1231,507,4,107,COPPER)
# Exact preserved geometry, old authoring and structural data.
changed=0
for yy in range(H):
    a=yy*W*3
    if A[1]<=yy<A[3]:
        assert M[a:a+A[0]*3]==raw[a:a+A[0]*3] and M[a+A[2]*3:a+W*3]==raw[a+A[2]*3:a+W*3]
        changed+=sum(M[a+xx*3:a+xx*3+3]!=raw[a+xx*3:a+xx*3+3] for xx in range(A[0],A[2]))
    else:assert M[a:a+W*3]==raw[a:a+W*3]
assert changed==2*12*8+2*10*72
assert all(mat(x,y)==0 for x in range(1036,1144) for y in range(529,626))
assert all(mat(x,y)==WALL for x in range(1020,1160) for y in range(626,637))
assert all(mat(x,y)==STEEL for x in (1048,1132) for y in (486,514))
assert all(mat(x,500)==0 for x in (1048,1132))
assert len(d['lights'])==12 and len(S['joins'])==9 and all(S[k][:n]==json.loads(orig)['structures'][k] for k,n in old_counts.items())
assert len({v['id'] for k in old_counts for v in S[k]})==sum(len(S[k]) for k in old_counts)
out=bytes(M);digest=sha(out)
d.update(id='sheet-hush-vault-r04',title='Hush Vault - Twin Suspension Portal R04',about='R03 intact. Middle gallery twin suspension: cut one link at (1048,500) or (1132,500), panel remains attached. Cut both to admit real falling steel panel into lower aperture. Again restores start. Fictional structural mechanics.',play={'bytes':len(out),'sha256':digest})
(R/'sheet-hush-vault-r04.play').write_bytes(zlib.compress(out,9));(R/'sheet-hush-vault-r04.json').write_bytes((json.dumps(d,separators=(',',':'))+'\r\n').encode())
receipt=dict(format='source-static-only',native_qualified=False,parent_json_git=git(orig),parent_play_git=git(compressed),parent_raw=sha(raw),candidate_raw=digest,changed_play_cells=changed,outside_region_byte_identical=True,annex_half_open=list(A),panel=list(front),panel_cells=4000,previous_structures=old_counts,joins=joins,cut_points=[[1048,500],[1132,500]],initial_clear_aperture=[1036,570,108,56],floor=[1020,626,140,11],lights=12)
(R/'receipt-static.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
