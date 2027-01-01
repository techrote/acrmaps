# ACR-0028 · Catenary Basilica — Tensionworks R01

First independently editable native checkpoint, 1 January 2027. Approved concept image SHA-256 `f3422d8d2c5233299137de66211886cacf8c588c9572455dcac0da645ccb5df7` was inspected at actual resolution. The image's three asymmetrical triangular circulation stacks, dark sagging cable sweeps, vertical insulator towers, bronze machine bases, winding drums and continuous lower galleries informed a new **2048 × 1024** material-native layout, not a raster projection.

## What is real

- Physical Play floor and connected flights, suspended steel load and fixed catch. Lower corridor has continuous Wall at y991 across x12–2035, with Empty immediately above; real cut-through space below the higher load-bearing door headers. No actors, authored routes, people, text, or simulated real-world machinery. Actual actor traversability has not been playtested.
- Three editable rear layers: 27,914 scripted, 1,623 background and 250 effects rectangles; twelve native authored lights. Cable bundles, drums, insulators, room cabinets and railings are rear details, not actual Cableworks ropes or active powered winches. Native structural release may tear nearby backdrop material into the visible pseudo-3D falling shard.
- A 190 × 15 steel load (2,850 cells) in the upper centre, joined by two actual native ties to a fixed crown at x846–1227, y74–91; fixed catch x886–1147/y350–361 and independent bottom corridor. Native Breakable mode, cut the west tie midpoint x948/y156, then east x1080/y156. Again restores original. No full impact/rest or remote traversal claim.

## Native verification

Ordinary Workbench layered load, named Save and Load preserve byte-exact 6,291,456-byte material plane and two actual join records. The archived start from headless and actual Vulkan runs is byte-identical (native save SHA-256 `4fd00f0198908165e7996ab69c48783ceab4dcd591f1c05728e95d2d0fba38f9`). Godot 4.7 stable 5b4e0cb0f / Rapier2D 0.35.2, matching retained Deckwalker III candidate de8cf55b6b2c (#1097) DLL `4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496`; not independently rebuilt current main. Both runs exited zero. Native captured intervals can overshoot requested target by a turn, so report actual ticks.

| Observation | Headless | Vulkan | Native outcome |
| --- | ---: | ---: | --- |
| Untouched hold | 16 | 17 | Both joints active, 0 loose, slab and corridor intact |
| West cut | 36 | 38 | West retired; east stays active with load rising 4710 → 9321.874, 0 loose |
| East cut | 86 | 89 | Both ties retired; original load footprint empty, one loose body, descent y271.9 / 274.0, catch and low corridor unchanged |
| Again | 0 | 0 | Slab and both supports restored, 0 loose |

29/29 CPU headless checks; 32/32 Vulkan Forward+ isolated unswitched desktop GTX 1650 SUPER checks (three additional actual framebuffer captures). Capture crops omit private paths/UI. The images show coherent broad cable silhouettes, three stair stacks and distinct winding bays; lighting is darker and the far wall more uniform than the reference. Next pass should enrich density of warm signage-free light pools, independent tension/winding opportunities and lane/window geometry, not repeat the same two-cut proof unmodified.

## Editable files

- `setup-Catenary_Basilica_R01.zip`: exact native named Workbench start; extract the inner setup file only into an appropriate compatible Workbench saves folder, do not overwrite another authored start.
- `sheet-catenary-basilica-r01.json` and `.play`: ordinary v2 exemplar manifest and DEFLATE 3-byte material/finish plane.
- `make.py`: standard-library deterministic source recipe. `witness.gd`: isolated original Workbench authoring, save/reopen and bounded native structural witness. No engine changes or active route injection.
- Source and native/Vulkan/visual receipts preserve exact identities, bounds, observed mechanism and limitations. 
