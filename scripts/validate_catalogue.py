#!/usr/bin/env python3
"""Validate permanent IDs, hashes, native PNG dimensions, metadata and work links.
--sync regenerates the file://-compatible gallery catalogue-data.js from catalogue.json.
"""
import argparse, hashlib, json, re, struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--sync',action='store_true');args=p.parse_args()
data=json.loads((root/'catalogue.json').read_text(encoding='utf-8'))
assert data['schema']==1
rows=data['entries'];ids={r['id'] for r in rows};assert len(ids)==len(rows)
images={}; prom=0
def local(path):
 p=(root/path).resolve()
 assert p.is_relative_to(root.resolve()) and p.is_file(), path
 return p
for row in rows:
 ident=row['id'];assert re.fullmatch(r'ACR-\d{4,}',ident),ident
 assert row['stage'] in ('concept','reference','commissioned','wip','complete')
 assert isinstance(row['tags'],list) and all(isinstance(t,str) and t.strip() for t in row['tags'])
 image=local(row['image']); assert row['image']==f'art/{ident}.png';assert image not in images
 raw=image.read_bytes();sha=hashlib.sha256(raw).hexdigest(); assert sha==row['sha256'],ident
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[12:16]==b'IHDR',ident
 dims=struct.unpack('>II',raw[16:24]);assert dims==(row['width'],row['height']),ident
 assert len(raw)==row['bytes'],ident
 assert row['thumbnail']==f'thumbs/{ident}.webp';thumb=local(row['thumbnail']).read_bytes()
 assert thumb[:4]==b'RIFF' and thumb[8:12]==b'WEBP',ident
 assert all(ref in ids and ref!=ident for ref in row.get('reference_ids',[]))
 if row.get('prompt'):
  assert row['prompt']==f'prompts/{ident}.json';receipt=json.loads(local(row['prompt']).read_text(encoding='utf-8'))
  assert receipt['sha256']==sha and receipt['native_dimensions']==list(dims),ident
  assert receipt['reference_ids']==row.get('reference_ids',[]),ident
  assert isinstance(receipt['prompt'],str) and receipt['prompt'].strip(),ident
  assert not re.search(r'libfile[_-][a-z\d]+|/workspace/|/home/agent/',json.dumps(receipt)),ident
  prom+=1
 for item in row.get('work',[]): assert item.get('label') and local(item['path'])
 images[image]=sha
assert set(images)==set((root/'art').glob('*.png')), 'Uncatalogued art file(s)'
text='// Generated from catalogue.json; run scripts/validate_catalogue.py --sync.\nwindow.ACR_CATALOGUE = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n'
out=root/'catalogue-data.js'
if args.sync:out.write_text(text,encoding='utf-8')
else: assert out.read_text(encoding='utf-8')==text,'Run scripts/validate_catalogue.py --sync'
print(f'PASS: {len(rows)} originals, {prom} prompt receipts, exact native dimensions/hashes, thumbnails and work links')
