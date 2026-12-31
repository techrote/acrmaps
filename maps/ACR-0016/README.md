# ACR-0016 · Silt Crown — Settling Galleries · v0.1
First editable CyberSand-native design checkpoint, 31 December 2026. Reference: ACR-0016 concept artwork (side-elevation industrial galleries). This is original material-native geometry, not a raster projection of the concept.

## What is present
- Whole district at 1536 × 768 cells. Left terraced raceways with bounded settleable sand/rust, central offset angular double hopper, lower cistern, east filtration cabinets and independent auxiliary water reservoirs.
- Play contains actual solid ceramic-lined support walls, steel walk decks and water; 3,791 rectangles in three editable rear decorative layers (scripted 2,775, effects 88, background 928), and twelve native placed lights. Rails, utility ladders, pipes and instruments are decorative rear details; the art does not simulate a real industrial water treatment process.
- Physical hoppers are initially sealed by distinct metering plates, not timers. Temporarily erase the upper plate at x770…805/y283…294; after roughly 140 ordinary steps water crosses into the second bowl. Erase the lower plate at x852…887/y473…484 and lower water arrives. "Again"/Load restores the initial authored state. Fixed-support Reactions mode by default. No actors, human representations, routes, painted lettering or numbers.

## Editable assets
- `setup-Silt-Crown-v01.zip` contains the actual Workbench layered authored start as saved by the native Windows application. Extract the contained `setup-Silt-Crown-v01.json` into the Workbench save directory for this engine version, then load Silt-Crown-v01 normally (do not overwrite an existing file).
- `sheet-siltcrown.json` plus `sheet-siltcrown.play` are the ordinary exemplar v2 manifest and DEFLATE native materials/finish plane. In a disposable project checkout, add these to `godot/data/exemplar_maps/` and use Godot's ordinary launch argument `-- --map=sheet-siltcrown`. Native runtime must match the current material ID/appearance catalogue.
- `make.py` reconstructs exact manifest and compressed plane (stdlib Python). `witness.gd` loads the document via the existing Exemplar.make/Strata path, saves with ordinary Workbench Save, steps the true native World, applies only two ordinary Paint edits, observes native material counts, and reopens the original.
- `receipt-vulkan.json` and `receipt-headless.json` are native sample receipts. Cropped PNGs preserve actual native framebuffer pixels and omit Workbench chrome/private paths.

## Witness
Godot 4.7 official (5b4e0cb0f), Rapier2D 0.35.2; source-equivalent CyberSand #1097 candidate de8cf55b6b2c, tree cbd918929778f2fd5059e8dc229a2a671dd3dafe; native DLL SHA256 4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496. Actual DevRig Vulkan Forward+ (GTX 1650 SUPER) and headless native fixed-support freemass/reference results matched exactly, both exited zero. No engine source modification.

| Native checkpoint | Upper water | Middle water | Receiver water | Plate A cells | Plate B cells |
|---|---:|---:|---:|---:|---:|
| initial t0 | 3792 | 0 | 0 | 432 | 432 |
| sealed t50 | 3873 | 0 | 0 | 432 | 432 |
| first cut, t190 | 2311 | 1530 | 0 | 0 | 432 |
| second cut, t360 | 1877 | 1666 | 111 | 0 | 0 |
| reopened t0 | 3792 | 0 | 0 | 432 | 432 |

Counts are material-cell occupancy snapshots from ROI; no volume-conservation or real engineering claim. Reopening matched the initial sample including tick and both plates. Native source plane SHA256 0b1a44bb19bcbec4d8a04170703704b23e9a0f8304b50f2ea0f491637696fe9d. Native saved CYSSTRAT file SHA256 7378d29562b7861f616b3ffbd16da41c9c4876f6fdb341984af0fbae353bb6f.

## Next work / shortcomings
This is an early coherent district and two-stage flow proof, not final Trimap quality. Room fronts still repeat too regularly, backdrop and spill vessels would benefit from more asymmetric shaped material panels, finer stamps, pipe routing, literal traversable cross-room ramps and portal checks. Existing east filter banks are visual fixtures; upcoming work should give them genuine pixel-material interactions, useful valves and a sealed/blocked negative without allowing unrelated early collapse. Breakable localized supports/foreground integration and real actor traversal have NOT been qualified. The water proof uses existing reference freemass mode (not WaveFlow); test other modes only when needed. Keep this exact passed authored baseline when adding new mechanisms.

