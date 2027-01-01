from pathlib import Path
from collections import deque,Counter
import json,zlib,struct,hashlib
D=Path(__file__).parent; W,H=2048,1024; GW,GH=W//2,H//2
raw=zlib.decompress((D/'sheet-tempest-spires-r01.play').read_bytes())
assert len(raw)==W*H*3
rows=[raw[y*W*3:(y+1)*W*3] for y in range(H)]
p=[int.from_bytes(rows[y*2][x*6:x*6+2],'little') for y in range(GH) for x in range(GW)]
# Check boundaries and exact 2x2 block identity.
for y in range(GH):
 assert rows[2*y]==rows[2*y+1]
 for x in range(GW):assert rows[y*2][x*6:x*6+3]==rows[y*2][x*6+3:x*6+6]
def flood(seeds,solid):
 seen=bytearray(len(p)); q=deque()
 for i in seeds:
    if bool(p[i])==solid and not seen[i]:
        seen[i]=1;q.append(i)
 while q:
    i=q.popleft(); x=i%GW;y=i//GW
    for j in ([i-1] if x else [])+([i+1] if x<GW-1 else [])+([i-GW] if y else [])+([i+GW] if y<GH-1 else []):
        if not seen[j] and bool(p[j])==solid:
            seen[j]=1;q.append(j)
 return seen
air=flood(range(GW),False)
solid=flood(range((GH-1)*GW,GH*GW),True)
probes={'left_natural_alcove':(402,851),'right_natural_alcove':(1572,783),'middle_open_glen':(920,800)}
observations={n:bool(air[(y//2)*GW+x//2]) for n,(x,y) in probes.items()}
counts=Counter(p)
observations['solid_anchored_cells']=sum(solid)*4
observations['total_solid_cells']=(len(p)-counts[0])*4
observations['isolated_solid_cells']=observations['total_solid_cells']-observations['solid_anchored_cells']
observations['top_connected_air_cells']=sum(air)*4
observations['total_air_cells']=counts[0]*4
assert all(observations[n] for n in probes),observations
assert observations['isolated_solid_cells']==0,observations
observations.update(raw_sha256=hashlib.sha256(raw).hexdigest(),concept_pixels_sampled=0,claim='Static native Play occupancy and top-connected cavity probes; not route or simulation proof.')
(D/'receipt-geometry.json').write_text(json.dumps(observations,indent=2)+'\n')
print(json.dumps(observations))
