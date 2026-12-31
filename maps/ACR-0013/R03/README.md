# Hush Vault — Damper Gallery R03

Independent editable revision of ACR-0013/R02; no edits to R01 or R02. The reference has tightly offset floor levels, suspended acoustic assemblies, heavy steel in clear tall bays, and an amber/steel industrial palette. This revision rebuilds the lower-right rectangular room band only. The old left weight annex and all upper hoists are preserved. New stepped landings, open buttress portal, layered rear chamber frames, copper runs, ribbed machinery and rounded inspection tanks distinguish the right rooms. There are no people, labels painted in the map, or fake duplicate weights.

## Native fictional game mechanic

The new central lower-right bay uses a different native mechanism from R02. A single join between two **fixed Play steel brackets** holds a physical foreground damper shutter in a clear, initially empty Play region. In Workbench, enable Breakable, then use Cut at the midpoint (1270,676) of the authored bracket join. It retires the foreground shutter into the actual native material owner as a single 130×12-cell steel rectangle. Two fixed lower receiving ledges leave an 82-cell gap; the panel descends into the cradle. A neighboring fixed inspection plate remains held, and all old R02 weights/catches/joins remain untouched. The off-link point (1248,676) is an empty matched negative. Repeat Cut or direct release should refuse after admission. Again returns the initial map.

The damper is a **fictional game structural mechanism**, not a real engineering model. Its span does not qualify actor traversal; no actors or routes were authored/tested.

## Editable source and reconstruction

Run `python make-r03.py [path-to-R02]`; without an argument it finds the sibling R02 archive (or an R02 pair placed beside the generator). It verifies the exact R02 decompressed plane before editing. Output is native v2 `sheet-hush-vault-r03.json`, `sheet-hush-vault-r03.play` and the static receipt. Native Play remains byte-identical outside the half-open rectangle [940,640,1800,938), preserving 1,840,872 cells. All authored planes remain independently editable; 12-light cap retained, seven actual joins.

Place both map files and `witness-r03.gd` in an isolated native map workspace, set HUSH_VAULT_DIR to it, and run a matching CyberSand Godot console project using `--headless --path <godot-project> --script <absolute-witness-path>`. The native proof pins the existing R02 engine identity, not a new mainline build. Ordinary Workbench Save/Load, intact/off-link, actual foreground release and receipt, duplicate refusal, old regional controls, final native sleep and Again are exercised. See native-qualification.md for actual results and visual limitations.
