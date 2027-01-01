# The Thalassic Crown R02 - Basalt Tide Hollows

The exact original ACR-0037 marine-fantasy concept (SHA-256 cbfd1e8c747f3934df8370c5be683f6219b71ba4f5261f3f1ac8485a9daf0e02) was visually inspected. The reference's low continuous pool, naturally fractured submerged basalt and organic filaments motivate two scalloped seabed hollows. A narrow curved natural fault opens only the west hollow to the original native pool; an identically shaped eastern hollow remains physically enclosed. No construction, platform, gate, people, literal sand, new decoration or industrial motif added.

The exact R01 Play plane changes only 4,812 old basalt/rock cells to Empty in the two bounded seabed zones. Both hollow interiors contain 2,102 native cells; bottom/side rock boundaries remain closed. Every one of the original 210,304 authored Water cells is retained at the start and the surface spans 1,988 cells. All previous rear material rectangles, eight lights, other nonvisual fields and absence of actors remain exact. No reference pixels are sampled or embedded.

## First actual native motion proof

Open the included ordinary editable Workbench setup and press Play/step in the retained freemass_v1 configuration. No paint intervention or script-driven fluid animation is needed: the west natural fault already connects the native Water to the dry hollow, and gravity-driven native flow reaches it. The sealed eastern twin is a matched geometric negative. Reopen the named original setup to reset.

| Actual tick | West hollow Water | Sealed east Water | Global R02 Water cells | Outside-zone differences vs exact R01 |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 210,304 | 0 |
| 16 | 0 | 0 | 210,366 | 362 |
| 48 | 179 | 0 | 210,363 | 696 |
| 96 | 575 | 0 | 210,381 | 1,073 |

The exact R01 parent remains byte-identical at the same 0/16/48/96 ticks with 210,304 Water. In R02 all outside-zone differences are exclusively Water/Empty, zero other terrain or finish changes, and no Water enters the outer side/bottom guard. Native occupied-cell counts are not conserved mass or fluid volume measurements; the 575 native Water cells are partial filling, not a claim the 2,102-cell hollow equilibrated.

Actual isolated native Godot 4.7 / Rapier2D 0.35.2 headless, two workers. Full native ordinary Save/reopen restores all 6,291,456 Play/finish bytes, every rear material plane and native canonical rectangle list; source/reopen SHA-256 6dc03a15db607ace7f803d204d452ed46f35376aec1aec4c54d9e98fe74615d7. Regenerate with python make-r02.py ../R01. Native lit appearance, swimming, living gameplay and human play remain untested; no GPU/foreground use or graphical claim.
