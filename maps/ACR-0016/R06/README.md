# Silt Crown R06 - Split Wash Gallery

An editable extension of the upper central service gallery, inspired by the reference's horizontal amber machinery, diagonal terraces and opposing side vessels. The exact R05 Play parent is d1e3f4c88aa9789e3e259f1a84079f6aa1092f98183e3ed448b72b6ea404a40d; R06 raw Play 33f1d7c88f9e7cb5b4313131991e62028a1dfe6cb7657564ae5e8a937358b485. All 2,966 new Play cells occupy previously empty x520..979, y80..156 only; prior rooms, 12 lights and both existing reaction annexes remain intact. No people, labels, actor routes or real-world process claims.

One finite 600-cell water charge is retained above an opposed twin chute with fixed central divider. Its removeable plate at x730..769, y104..107 opens both routes together. The left 100-cell single-layer Gypsum shelf reacts to the delivered Water and creates Paste which falls into its lower catch and admits Water. The equally sized Wall shelf on the right receives the same independently split release but remains solid, blocking its lower catch. The different outcomes are material-owned native simulation, not a scripted effect; the only authored runtime edit removes the central plate. Rear rails, tanks and trim remain the visual context rather than duplicated reactions.

## Reproduction

Run python make-r06.py with the exact R05 manifest/play pair in the sibling R05 directory, then load the editable exemplar or ordinary native Workbench Save ZIP. Run witness-r06.gd in the same retained native Godot 4.7 / Rapier2D 0.35.2 package with R06 source directory and separate output directory. Explicit freemass liquid policy, actual native DLL SHA256 4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496. Ordinary Save native data SHA256 6526107fd3fb3caa2b16fa5bf76b22bc7f4ef171cce328a597ed9d5a0ae41faa.

| Observation | Gypsum left | Paste in lower left | Water lower left | Water upper right | Wall right | Water/Paste lower right |
|---|---:|---:|---:|---:|---:|---:|
| t0 | 100 | 0 | 0 | 0 | 100 | 0/0 |
| t50 sealed | 100 | 0 | 0 | 0 | 100 | 0/0 |
| t150 open | 79 | 21 | 309 | 237 | 100 | 0/0 |
| t350 received | 78 | 22 | 411 | 267 | 100 | 0/0 |
| Save/reopen | 100 | 0 | 0 | 0 | 100 | 0/0 |

Headless exit 0; all native receipt assertions passed with no stderr. The 22 missing Gypsum cells equal 22 Paste cells in lower catch at t350; one shelf partially opens and the other remains entirely closed. Cell counts describe game representation, not actual volume. The initial three-cell model convincingly split both routes and made 70 Paste from 70 Gypsum, but trapped every Paste cell above the shelf and admitted no Water below; that failed receipt remains alongside final result. Thin matched shelves were then authored, not a relaxation of the required positive catch test. Native graphical evidence, if available, is separate.


Actual Vulkan exit 0, receipt matches headless exactly apart from renderer. See VISUAL-RECEIPT.md.
