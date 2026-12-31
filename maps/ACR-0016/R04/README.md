# Silt Crown R04 - Sorbent Service Gallery

Add two playable, initially sealed finite reservoirs and a lower gallery beside the prior R03 selective-screen receiving annex. All 7,304 changed play cells are in two previously empty 94x74 windows: x1100..1193 and x1360..1453, y575..648. All other R03 play cells byte-identical, including original east screen chain, west chambers and lower service level. Rear visual additions comprise an asymmetric lower compressor cache with warm fittings, cyan glass and copper routing. No new actor/route claims.

## Editable source and native physical receipt

Run `python -X utf8 R04/make-r04.py` with exact R03 pair in sibling folder. Parent raw SHA256 `20338aaf570c14343920377603eb0faa0d99897649e255b2df7e5a38b89d7553`, R04 raw SHA256 `75ca3e1467a37d316f9ef4cde7661937d7d123d004683739c9cbebebea0b4e6f`. Use the normal native Workbench and `witness-r04.gd`. Both reservoirs begin with 960 Oil or Water cells, 328 gate cells and 984 Aerogel cells. At t50 sealed both retain intact pads, no fluid detected below. Remove the two four-cell-high metering plates x1106..1187 and x1366..1447, y602..605. Only these cells are erased via normal Paint; native material behavior owns later events.

| tick | oil chamber Aerogel | Resin | Cured Resin | water chamber Aerogel | water below |
|---|---:|---:|---:|---:|---:|
| 0 | 984 | 0 | 0 | 984 | 0 |
| 50 sealed | 984 | 0 | 0 | 984 | 0 |
| 150 open | 984 | 0 | 0 | 984 | 1003 |
| 350 | 24 | 6 | 954 | 984 | 1010 |
| native save/reopen | 984 | 0 | 0 | 984 | 0 |

At t350 the full 960 converted sorbent cells match the initial authored oil count; residue is 24 Aerogel, with no Oil detected in the chamber at this sample. Water chamber remains entirely Aerogel, no Resin/Cured Resin. Water cell counts reflect native liquid representation and are not a mass/volume or chemical-quantity claim. The oil-side pad visibly changes from pale sorbent to amber solid stock. No replicated screen reaction or authored product injection. Ordinary Save and reopen return exact original sampled state.

Native isolated DevRig Godot 4.7 stable, Rapier2D 0.35.2, same retained runtime as R03. Explicit freemass liquid policy. Receipt passed with exit 0. Visual evidence separate if GPU lease permits. All material interactions are fictional game mechanics, not real chemistry or industrial processes.
