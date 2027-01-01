# ACR-0013 - Hush Vault, Connected Damper Galleries R08

A rear-only, visually connected refinement of the existing Hush Vault. In the original side-elevation concept, the large damper banks are framed with diagonal braces, Gold/Copper conduits, repeated angled plates, dark recessed portals and a dense network of narrow service aisles. R08 uses the same native material language to attach the previously floating visual motifs into readable architectural assemblies. It adds a continuous upper-west chevron-bank overhead utility duct, short bracket supports at selected catwalk ends, a stepped inspection recess and pipe return in the lower-west sorption-well gap, two seated well shoulders, and a connected lower-east gallery conduit. The near trim is behind Play; these ducts and brackets are decorative and intentionally not simulated supports, signals or piping.

All R07 native playable material/finish cells, all previously authored rear rectangle prefixes, effects, actors, structures, lights, routes and rides remain exact. New trim is restricted to previously unoccupied scripted/effect/Play coordinates. Background append: 2,282 compacted rectangles, 28,016 cells; near scripted append: 519 rectangles, 3,583 cells. Ambient 0.54 -> 0.50, shadows 0.78 -> 0.82, haze 0.20 -> 0.16 and shafts 0.80 -> 0.83 are purely visual preset changes. Original reference SHA256 3a241bcd89a22b2b21043be3c2143dedd133c6172013290cd199b9e2bdff9720. Retain the original ACR artwork and every R01-R07 revision.

## Edit or play

Run make-r08.py against the exact R07 parent directory (the source checks both Git blob hashes). The native v2 JSON/.play pair is the editable authored source. The ordinary Workbench saved start is included in setup-HushVault-v08.zip (one named Workbench file). R07's actual Oil/Aerogel sorption pair and sealed control remain physically untouched. R08 does not re-test the t350 sorption endpoint or introduce any new machinery. The intended near-room visual emphasis is the pre-existing physical gates and islands, not the rear conduit graphics.

## Native qualification

Actual Godot 4.7 stable, Rapier2D 0.35.2 and retained native DLL SHA256 4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496. Explicit ordinary freemass_v1 path. The same matched fixture was executed twice independently: native headless and real Vulkan 1.4.351 Forward+ on NVIDIA GeForce GTX 1650 SUPER, in a separate nonforeground desktop. Both processes exit 0.

| Arm | Complete native Play/finish at start | Native t32 | Ordinary save/reopen |
|---|---|---|---|
| R07 headless + Vulkan | 07b0c44d... | 5476e0ac... | 07b0c44d... |
| R08 headless + Vulkan | 07b0c44d... | 5476e0ac... | 07b0c44d... |

All 6,291,456 native Play/finish bytes were compared directly within both paired runs; the 32 steps are actual simulation ticks. Both R08 ordinary named saves are byte-identical (SHA256 6f0f019710bce14556fb72395e9649ef978d9f436cfddf26f862fd9b31c5ccd0). The exact setup is contained in the zip; both raw native receipts and the source static receipt are included. No cross-version physics inference beyond this exact bounded witness is made.

## Native appearance

Matched actual framebuffer crops at map overview, centre and the lower-west wells use identical camera coordinates. Both R07 and R08 captures were inspected. New overhead linked ducts, diagonal braces and the stepped between-well recess help the hardware appear connected to its deck rather than like floating swatches. The close-up retains both recognizable hazard-striped gates, sorbent islands and distinct receiver windows. Some rear pipes disappear behind existing authored foreground imagery, as intended; R08 is a modest visual improvement, not a full graphic makeover or a structural load test. The public overview JPEG is a compressed derivative of the original native framebuffer PNG, not a new render; matched lower-room PNGs are exact original cropped native frames. All six original capture hashes are recorded. No actor, human playthrough, live structural loading, extended t350 reaction replay, performance or generalized wave solver claim. Next useful milestone is varied, bounded interactive room composition or another legibility refinement of a distinct region, not another duplicate paired-well proof.
