# Hush Vault R17 - Twin Thermal Arrestors

Two suspended coolant arrestor wells in a previously empty lower-mid service chamber evoke the concept art's bronze-ringed teal damping reservoirs and localized dark mechanism housings. New facet casing, metallic collars, dark inset panels and linking rear pipe trim are editable native strata. The original ACR-0013 image and all R01-R16 editions are retained. The Play change is 5,908 additive cells within [654,514,1008,601); all outside Play and other nonvisual fields remain byte-identical. No new actors, lights, structural joins, scripted simulation or route change.

Open the included ordinary Workbench setup and select the existing freemass_v1 liquid mode. Remove only the left horizontal plate (x674..795, y552..555). Play or step the fictional material simulation to send the finite upper Water stock onto the lower native Lava stock. The adjacent right well remains sealed. Reopen the same named original setup to reset. This is a local game-material demonstration, not real industrial equipment or chemistry.

## Actual native causal receipt

| Tick | Left lower Water | Left Lava / Lava Crust | Left Steam | Right Lava / Crust | Right lower water / Steam |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 310 / 0 | 0 | 310 / 0 | 0 / 0 |
| 8 sealed | 0 | 310 / 0 | 0 | 310 / 0 | 0 / 0 |
| 32 | 640 | 310 / 0 | 0 | 310 / 0 | 0 / 0 |
| 96 | 453 | 94 / 216 | 231 | 310 / 0 | 0 / 0 |

Both start with 620 Water and 488 native gate cells. The left gate is completely removed; the right retains all 488 cells. Native Water occupancy counts are not conserved mass units. The matched sealed control retains the original 310 Lava, zero Crust and zero Steam. All 6,291,456 Play/finish bytes of the ordinary Workbench start are recovered exactly after Save/Load (SHA-256 21a8707cebb924136ff46360dc2b39f83260ca01b0835cfa5092bff3b0175e2b).

Reproduce via python make-r17.py ../R16. Source decorative raster audit proves all changes are local: Background 22,820 packed/material cells, Scripted 14,309 packed /14,036 material-ID changes, Effects 18. The counts are source raster checks, not independent native material/finish readback. Actual isolated Godot4.7/Rapier0.35.2 headless witness includes ordinary Save, one local paint intervention, native steps and reset; no graphical or human play claim, native Vulkan capture pending.
