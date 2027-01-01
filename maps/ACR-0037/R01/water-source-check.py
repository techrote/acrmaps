from pathlib import Path
from collections import deque
import json,zlib,struct
p=Path(__file__).parent
raw=zlib.decompress((p/'sheet-thalassic-crown-r01.play').read_bytes())
W,H=2048,1024
grid=raw[::3]
water={y*W+x for y in range(844,H) for x in range(W) if grid[y*W+x]==3}
q=deque([844*W+30]);seen={q[0]}
while q:
    i=q.popleft()
    for j in (i-1,i+1,i-W,i+W):
        if j in water and j not in seen and abs(i%W-j%W)<2:
            seen.add(j);q.append(j)
print("CONNECTED",len(seen),"TOTAL",len(water),"ISOLATED",len(water-seen)); assert len(seen)==len(water)==210304
assert all(grid[y*W] not in (0,3) and grid[y*W+W-1] not in (0,3) for y in range(844,H))
assert all(grid[(H-1)*W+x] not in (0,3) for x in range(W))
assert not any(v==3 for v in grid[:844*W])
print('PASS: validated connected main basin and sealed side/bottom start')
(p/'water-source-boundary.json').write_text(json.dumps(dict(connected_water_cells=len(seen),all_authored_water_connected=(seen==water),isolated_water_cells=len(water-seen),no_water_above_surface=True,closed_side_and_bottom_start=True,simulation_steps=0),indent=2))


