# Silt Crown R14 – Communicating Inspection Vessels

The Silt Crown concept's eastern top floor contains unequal jade inspection tanks and densely fitted piping. R14 fills an empty upper-east gallery with two connected native editable liquid vessels. It complements the R13 west spindles and central glass receiver housings instead of repeating the previous sorption, reaction, gate and granular transfer trials. The ceramic-lined left vessel begins with Water over a finite Oil stock; a low, visibly connected channel leads to an initially empty offset receiver. The amber manifold and mixing cabinets are native editable rear materials, not asserted operating machinery. No actors or labels, real-world process design, fake flow, ignition or teleports.

Exactly 4,950 new nonzero Play cells lie in previously empty x1080..1479 / y20..87 cells, with 840 Water and 700 Oil initially. Every nonzero prior Play byte, prior rear strata rectangles, lights, lighting, actor and route definitions preserved. R01–R13 map archives remain independently editable. The only closed arm change is an ordinary test-only 4 x 11 ceramic closure inside the empty transfer channel.

## Native game observations

Godot 4.7, actual Rapier2D 0.35.2, freemass game Water, two workers. Full 3,538,944-byte authored initial plane matched native capture and ordinary save/reopen exactly. The game-native finite Oil follows the low outlet, while sampled Water stays out of the far receiver. This is an empirical separation behavior for this exact authored geometry and game solver, not a claim about real liquid density, mass, or a universal sorting law.

| Tick | Open Oil right | Open Oil channel | Water right | Closed Oil right |
|---:|---:|---:|---:|---:|
|0|0|0|0|0|
|20|0|20|0|0|
|80|271|395|0|0|
|160|511|185|0|0|
|320|525|175|0|0|

All 700 Oil cells are accounted for in both arms at every sample. Occupied Water cell count varies under the active freemass solver (open 840 initially, 877 at t320; closed 843 at t320); these are not water mass counts. No exact conservation claim is made for Water. At t320 the closed arm retains 519 Oil left, 181 Oil in the channel before the closure, none right. The authored map is the open arm with no scripted transfer and no trigger required: ordinary Play.

Exact parent raw SHA256 `3fe50821279a3f5fdd0a15592f382c0ca6c15abdac0bb5176b1e7b662418aecb`; R14 `8c41bc2187dc1110f37b1a1fe2748b4e5c99837de5f01aa1e196bb11d7c1ae22`. Reference image SHA256 `1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c`.

The actual isolated DevRig Vulkan Forward+ and native headless receipts match at each sampled full Play hash and ordinary save bytes. Both ordinary native save and editable source recipe are supplied. The same-camera crop shows the Oil stock moving through the open low channel into the receiver; the dark Oil is subtler than the blue Water and amber structural fittings. The closure retains the source. Native footage is uncomposited. No player traversal or new route proof was attempted.

To reproduce, run make-r14.py beside the exact sibling R13 JSON/Play pair. Use the native Workbench setup ZIP or editable R14 exemplar JSON/Play. The witness takes their parent folder and a separate isolated output directory.

