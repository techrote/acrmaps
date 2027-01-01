# Catenary Basilica — Tensionworks R05: Twin Ballast Magazines

Independent finite Rust release in the previously empty upper west service shaft, complementing the original tension load rather than duplicating that mechanism. The owner-approved concept image and the R04 native overall image were inspected: small paired equipment bays and dark copper-trimmed industrial cabinets are consistent with the concept. No new R05 Vulkan framebuffer is claimed.

Two physically separate 62-cell-wide Wall casings have enclosed lower receivers, warm rear trim and one four-cell-high removable native material (ID76) gate each. In ordinary Paint, erase the gate at x542..595, y238..241 to release the left 360-cell charge; independently erase x614..667, y238..241 for the right 300-cell charge. This is a bounded gameplay material release, not an automatic winch, counterweight force transfer or a new route.

Exactly 3,716 previously empty Play cells are added within x530..679, y190..309 (2,624 Wall, 660 Rust, 432 gate). All original Play cells are preserved byte-for-byte. 42 additional editable Scripted rear rectangles dress the casings; all prior Scripted records, Background, Effects, two native structure joins, twelve lights and no authored actors are retained. The previous native traversal and tension proofs remain separate.

## Native headless qualification

On the retained Godot 4.7 / Rapier2D 0.35.2 evaluator, two native workers, actual ordinary layered load, ordinary named save, native simulation steps, ordinary Paint edits and ordinary reopen:

| Tick | Gate cells L/R | Rust received L/R | Total Rust L/R |
|---:|---|---|---|
| 0 | 216/216 | 0/0 | 360/300 |
| 32, both sealed | 216/216 | 0/0 | 360/300 |
| 112, only left opened | 0/216 | 360/0 | 360/300 |
| 192, both opened | 0/0 | 360/300 | 360/300 |

Every observation retained all Wall cells and every byte outside the authorized edit region; no charge loss, crossover or unexpected material. Ordinary reopen restores all 6,291,456 native Play bytes and all rear material layers exactly. Exact candidate raw SHA256 1c3a182414b3730eba13a0341048614c96c597381af9e96fae0db30a4feb7e88. No graphical capture, actor traversal or arbitrary sequencing beyond this exact witnessed series is claimed.

## Editable source

Open the ordinary named save from `setup-Catenary_Basilica_R05.zip` (extract its single JSON into a compatible Workbench save location, under the matching name without overwriting an unrelated save). `python R05/make-r05.py R04` regenerates the exact authored source from the adjacent immutable R04 files; the parent recipe and compressed Play are hash-pinned. `witness-r05.gd` is the isolated headless native validation script, not a gameplay macro. See the static and native receipts.
