from pathlib import Path as P
import hashlib as H,struct,zlib,json,subprocess,sys,base64,zipfile,shutil
from collections import Counter,deque
D=P(__file__).parent
W,Hh=2048,1024
sha=lambda b:H.sha256(b).hexdigest()
names=['sheet-moonbrine-shelf-r01.json','sheet-moonbrine-shelf-r01.play','palette-diagnostic.png','receipt-static.json']
before={n:sha((D/n).read_bytes()) for n in names}
subprocess.run([sys.executable,str(D/'make-r01.py')],check=True)
assert before=={n:sha((D/n).read_bytes()) for n in names}
S=json.loads((D/'receipt-static.json').read_text())
N=json.loads((D/'headless/receipt-native.json').read_text())
doc=json.loads((D/'sheet-moonbrine-shelf-r01.json').read_text())
raw=zlib.decompress((D/'sheet-moonbrine-shelf-r01.play').read_bytes())
assert len(raw)==W*Hh*3
assert sha(raw)==S['native_raw_sha256']==N['source_raw_sha256']==doc['play']['sha256']
assert all(N[k] for k in ['passed','full_play_reopen_exact','rear_reopen_exact','native_rectangles_exact','rear_base_exact_to_source'])
assert N['lights']==8 and N['actors']==0 and N['actual_steps']==0 and N['rectangles']==S['rectangles']
# Independent cell-scale geometry and source liquid check, no unverified physics.
g=[m for m,f in struct.iter_unpack('<HB',raw)]
freq=Counter(g);solid=lambda m:m!=0 and m not in (3,24)
v=bytearray(len(g));q=deque()
for i in range(W*(Hh-1),W*Hh):
 if solid(g[i]):v[i]=1;q.append(i)
while q:
 i=q.popleft();x=i%W
 for j in (i-1 if x>0 else -1,i+1 if x+1<W else -1,i-W,i+W):
  if 0<=j<len(g) and not v[j] and solid(g[j]):v[j]=1;q.append(j)
solid_count=sum(n for m,n in freq.items() if solid(m))
assert sum(v)==solid_count==S['anchored_solid_cells']==945728
assert freq[3]==13124 and freq[24]==6052 and freq[2]==0
wet=[]
for pocket in S['wet_pockets']:
 row=(pocket['level']//2)*2;lo,hi=pocket['range'];mat=pocket['material']
 q=deque(i for i in range(row*W+lo,row*W+hi) if g[i]==mat);v=set(q)
 assert v
 while q:
  i=q.popleft();x=i%W
  for j in (i-1 if x>0 else -1,i+1 if x+1<W else -1,i-W,i+W):
   if row*W<=j<len(g) and j not in v and not solid(g[j]):v.add(j);q.append(j)
 assert not any(i%W in (0,W-1) or i//W==Hh-1 for i in v)
 actual=sum(g[i]==mat for i in v)
 assert actual==pocket['cells'],(actual,pocket)
 wet.append({'range':pocket['range'],'actual_waterline':row,'material':mat,'connected_liquid_cells':actual,'reachable_cells_below_line':len(v),'outer_side_or_bottom_reachable':False})
assert sum(x['connected_liquid_cells'] for x in wet)==freq[3]+freq[24]
for name,rects in doc['planes'].items():
 assert len(rects)<=32768
 assert all(x>=0 and y>=0 and w>0 and h>0 and x+w<=W and y+h<=Hh for x,y,w,h,m in rects)
assert sum(w*h for rr in doc['planes'].values() for x,y,w,h,m in rr)<16*1024*1024
G={'extent':[W,Hh],'actual_raw_sha256':sha(raw),'bottom_anchored_solid_cells':sum(v) if False else solid_count,'isolated_solid_cells':0,'no_sand':True,'liquid_pockets_independent_cell_scale':wet,'literal_raster_embedded':False,'actual_simulation_steps':0,'reproducible_byte_exact':before,'current_main_source_contract':{'material_finish_blob':'6ddbadd9584d448a99515866c1ebd4a421011fbc','baseline_blob':'5f767700b14af637cdb63e39afca6f98bc4c5503','layer_document_blob':'ced0629a0041b774ce0d932a4fb755adb351832a','exemplar_blob':'6c4b9f258e81f5f3889cfbd0f815d6fd2d7a79b9','retained_layer_document_blob':'f8332ff32cc25e9d20950cbb9241ccf68377a670','retained_exemplar_blob':'bf9eff126a60b690603beb56386cba1e7c370ea6','current_main_contract_audit':'Current main accepts Strata legacy v1, v2 Classic, optional optical v3; same max32768 rectangles, extent multiple64, total layout writes cap16M; baseline and finish blobs exact match retained runtime; Maps.make retains extent, planes, actors, route, presentation lights/depth/fog/parallax. No v3 optics used, no #1101. Exact current native runtime not executed.'}}
(D/'receipt-geometry.json').write_text(json.dumps(G,indent=2)+'\n',encoding='utf8')
rawsave=(D/'headless/workbench-Moonbrine_Shelf_R01.json').read_bytes()
assert b'C:/Users/' not in rawsave and b'C:\\Users\\' not in rawsave
with zipfile.ZipFile(D/'setup-Moonbrine_Shelf_R01.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:z.writestr('setup-Moonbrine_Shelf_R01.json',rawsave)
shutil.copyfile(D/'headless/receipt-native.json',D/'receipt-headless.json')
shutil.copyfile(D/'headless/native.log',D/'native-headless.log')
labels={'README.md':'Moonbrine R01 - Editable mineral woodland, release limits and evidence','make-r01.py':'Moonbrine R01 - Reproducible organic polygon and branching-ribbon authoring','sheet-moonbrine-shelf-r01.json':'Moonbrine R01 - Native editable 4-layer recipe and 8 lights','sheet-moonbrine-shelf-r01.play':'Moonbrine R01 - Exact compressed native Play plane','receipt-static.json':'Moonbrine R01 - Authored extent, physical geometry and seep pockets','pack-r01.py':'Moonbrine R01 - Independent cell-scale geometry and deterministic package verification','receipt-geometry.json':'Moonbrine R01 - Independent solid anchoring and connected liquid pockets','witness-r01.gd':'Moonbrine R01 - Native ordinary named save/reopen witness','receipt-headless.json':'Moonbrine R01 - Exact headless native retained-runtime proof','native-headless.log':'Moonbrine R01 - Actual Rapier2D CPU-native log','setup-Moonbrine_Shelf_R01.zip':'Moonbrine R01 - Ordinary editable Workbench native save','palette-diagnostic.png':'Moonbrine R01 - Unlit native-palette diagnostic (not Vulkan)'}
prefix='maps/ACR-0046/R01/'
def item(n):
 b=(D/n).read_bytes();git=H.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();return dict(path=prefix+n,mode='100644',base_blob=None,preimage=None,size=len(b),sha256=sha(b),git_blob_sha=git,blob=git,content_base64=base64.b64encode(b).decode())
gallery=dict(id='ACR-0046',revision='R01',status='wip',title='The Moonbrine Shelf - Indigo Halophyte Forest R01',description='Independent moonlit indigo needle-fan forest, pale weathered mineral shelves, charcoal peat hummocks, root-rich native cross-section, 19 irregular cavities and four real shallow fictional seep pockets. Ordinary editable retained admitted-runtime native headless save/reopen byte exact; unlit palette preview only, current native rendering pending.',raw_sha256=S['native_raw_sha256'],work=[dict(path=prefix+n,label=l) for n,l in labels.items()])
m=dict(repository='techrote/acrmaps',base='45f25ba6e7e362dbd7ce37711be61f21c4d524b8',files=[item(n) for n in labels],gallery_append=gallery,qualification=dict(retained_admitted_headless_native_pass=True,native_save_sha256=sha(rawsave),exact_current_runtime_pending=True,render_pending=True,actual_steps=0,ordinary_reopen_exact=True,rear_source_exact=True,native_dll_sha256='4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496',rapier_dll_sha256='8643a3178a1eb6ff66e298f4792d6b0db0811e0a7b5f6c4c277fc578b1bffd22',engine_sha256='d8055fb8c7e7f5010d7439ec69be051554055dae55a265f8647bd7301c34161c',runtime='Deckwalker III de8cf55b6b2c',rectangles=N['rectangles'],physical_solid_cells=solid_count,palette_diagnostic_only=True,reference_sha256=S['reference_sha256']))
out=D/'R01-git-publication-manifest.json';out.write_text(json.dumps(m,separators=(',',':')),encoding='utf8')
print('manifest',sha(out.read_bytes()),out.stat().st_size,'native save',sha(rawsave),'zip',sha((D/'setup-Moonbrine_Shelf_R01.zip').read_bytes()),'reproducible',before,'wet',wet)

