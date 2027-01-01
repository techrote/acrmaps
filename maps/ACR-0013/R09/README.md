# Hush Vault R09 — Casting damper wells

A reversible addition to the formerly empty upper-east service chamber of exact R08, preserving R01–R08 as separate archival editions. Its short offset shelves stage a finite stock release into a downstream casting catch. Rear vessel framing, brass indicators and green lower receivers visually distinguish the two wells; the design takes its palette and panel rhythm from the Hush Vault reference. This is a fictional game-material demonstration, not an industrial process specification.

## Operate in the existing Workbench
Open the ordinary named setup from the ZIP. The matching wells each start with 1,332 Cement cells above a 408-cell metering plate. Remove only the left plate at x1634–1735, y202–205. Play or step the native game; the left stock falls through offset shelves. The right plate must remain untouched as the control. Reset by loading the original setup. The cast material continues to cure during Play even when not transported; the sealed control is a transport negative, not a curing negative.

## Native matched witness
| Tick | Left below plate | Left catch y>=251 (Cement / Concrete) | Right below plate | Right plate |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 / 0 | 0 | 408 |
| 8 | 0 | 0 / 0 | 0 | 408 |
| 72 | 1332 | 371 / 0 | 0 | 408 |
| 252 | 1332 | 815 / 0 | 0 | 408 |
| 452 | 1332 | 805 / 104 | 0 | 408 |

At tick452, the left has 144 Concrete cells below the former plate, including 104 in the actual bottom catch; 106 right-side Concrete cells formed entirely upstream. Each well conserves all 1,332 stock cells. Ordinary Save/reopen compares the complete 6,291,456-byte native Play/finish plane equal, not merely a sampled window. R09 changes exactly 7,424 Play cells, all previously empty; structures, actors, lights, routes and rides are untouched. Headless native Rapier2D runtime passed; no Vulkan framebuffer or visual qualification is claimed for R09. Parent R08 reference correspondence was visually inspected, but R09 actual appearance needs an independent lit capture. No player route, speed or generalized chemistry claim.

## Reproduce
Run `python make-r09.py ../R08` using the exact archived parent recipe and plane. Run the included native Workbench witness with the candidate source folder and an isolated output folder/profile. The source and native receipts specify exact hashes. The gate actuation uses ordinary native Workbench edit and simulation steps; it does not substitute a Python solver.
