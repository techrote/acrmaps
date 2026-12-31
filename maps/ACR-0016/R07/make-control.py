import pathlib,json,zlib,hashlib
R=pathlib.Path(__file__).resolve().parent
C=R.parent/'control'; C.mkdir(exist_ok=True)
p=bytearray(zlib.decompress((R/'sheet-siltcrown-r07.play').read_bytes()))
d=json.loads((R/'sheet-siltcrown-r07.json').read_text(encoding='utf-8'))
for x0 in (1263,1279,1295,1311,1327,1343):
 for y in range(184,196):
  for x in range(x0,x0+8):
   i=3*(y*1536+x)
   assert p[i:i+3]==bytes((9,0,0))
   p[i:i+3]=bytes((1,0,0))
d['play']['sha256']=hashlib.sha256(p).hexdigest()
(C/'sheet-siltcrown-r07.play').write_bytes(zlib.compress(p,9))
(C/'sheet-siltcrown-r07.json').write_text(json.dumps(d))