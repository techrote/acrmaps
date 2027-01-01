# Silt Crown R17 - Suspended Sampling Gantry

R17 adds scenery-only rear architecture in the eastern service bay. An overhead trussed rail, flanged end stanchions, carriage rollers, paired suspension lines and an open sampling basket create an industrial visual link without pretending to add crane mechanics, a new route, or physical support.

Exactly 6,558 previously unused scripted rear cells in 366 rectangles were added inside the bounded service bay. Prior scripted cells and all nonempty Play are protected from edits; compressed R16 Play is byte-identical. All other layer arrays, lights, actors, rides, route and water settings remain intact. No new reaction is asserted.

Native Godot 4.7 / Rapier2D 0.35.2 headless matched R16 and R17 in isolated profiles on DevRig. Both loaded the full 3,538,944 bytes, advanced 32 native ticks to exactly identical Play hashes, and ordinary save/reopen restored the entire Play plane and all 12 sampled rear rectangles exactly. All four target scripted ROI hashes differed, while all eight matched background/effects samples stayed identical. R16 control and R17 therefore differ visually only during this matched qualification. No claim of newly demonstrated R16 reaction or player traversal.

Exact parent R16 publication at acrmaps 1005838a with JSON blob 4d7a5c6f and compressed Play blob 307e2016. Rebuild from exact sibling R16 files with make-r17.py; run witness-r17.gd in native Workbench with parent directory and isolated user profile output directory. Editable ordinary setup archive included.
