# Silt Crown · R03 — Selective Screen Annex (native causal pass)

31 December 2026. R01 and the published R02 remain untouched. The exact R01 play plane and 819,456 western cells plus all 48 lower corridor rows are preserved byte-for-byte. R03 reworks only the eastern annex, its real gameplay chute and receiver. It retains the reference's industrial settling gallery, stacked gantries, lower service floor and asymmetric vessel arrangement; no actor route or real-world process claims.

## Why R03 exists

The exact published R02 recipe (JSON Git blob `268c898d957b175c340ffa77c4627ecab87b9e91`, play blob `4a41ac8e2164ba0cfb1d2b001e5e2079dc5b7af5`, witness `cd92bdc94a3eb13c6b852fc8eb075211e8ca5902`) refused ordinary native Strata load before tick 0: invalid material rectangle. Actual version-2 finish catalogue audit gave 1,637 incompatible decorative values: 1,618 CopperPipe-47, 17 Glass-35/28/29, 2 Brick-1. Compatible CopperPipe-48, DarkGlass-35/28/29, Brick-8 keep the intended authored looks valid; no play material finish mismatches were found.

The finish-only repair loaded and saved/reopened. Native t390 showed all 1,044 Salt below its screen and all 1,044 Rust retained above the control screen, but both Brine and Verdigris were zero: the 13-degree stepped channel stranded the Salt. The next actual trial steepened the descending chute to one cell down per horizontal cell, removed the blocking drip lip and lowered the pan, yielding 207 Brine at t390 but zero Verdigris at the original distant floor strip. R03 keeps the full 126-cell CopperLaminate witness and places it below the immediate incoming Brine path at x1294..1299/y457..477. Both failures' measured receipts are retained separately, not represented as final map passes.

## Rebuild and physical witness

Run `python -X utf8 R03/make-r03.py` with the exact R01 parent pair in the parent directory. The generator checks the original raw play SHA256, cell equality west of x1067, exact unchanged lower rows, both identical cabinets/screens, the continuous deep channel and bounded layers. The final native plane SHA256 is `20338aaf570c14343920377603eb0faa0d99897649e255b2df7e5a38b89d7553` (compressed bytes may vary with zlib version). Map is editable exemplar-map v2.

Use `witness-r03.gd` in the ordinary native Workbench environment with the R03 source folder and a separate output directory. Erase the identical cabinet plates x1104..1165/y213..216 and x1435..1496/y213..216 after initial sealed observation. No hidden event, source injection or scripted product; the ordinary Paint editor removes only the plate cells, the native material engine advances, and native capture measures actual results. Save/reopen restores the authored start.

| Observation | Salt above / below | Rust above / below | Brine | Laminate / Verdigris | Screens |
|---|---:|---:|---:|---:|---:|
| t0 | 1044 / 0 | 1044 / 0 | 0 | 126 / 0 | 62 + 62 |
| t50 sealed | 1044 / 0 | 1044 / 0 | 0 | 126 / 0 | 62 + 62 |
| t150 both equal plates open | 0 / 1044 | 1044 / 0 | 0 | 126 / 0 | 62 + 62 |
| t390 received | 0 / 952 | 1044 / 0 | 181 | 92 / 34 | 62 + 62 |
| ordinary save/reopen | 1044 / 0 | 1044 / 0 | 0 | 126 / 0 | 62 + 62 |

At t150 the Salt extent reached x1174/y313, while at t390 it reached x1290/y471. Brine spans x1289..1301 and y454..485 at t390. The indicator occupies x1294..1299, beyond the observed Salt extent and within observed Brine extent. All 126 indicator cells remain accounted for, with 34 now Verdigris. This supports the intended SaltScreen → physical chute → Water/Brine → CopperLaminate conversion chain; sampling is at stated ticks, not a full per-cell provenance trace.

Actual isolated DevRig native headless pass, Godot 4.7 stable console SHA256 `d8055fb8c7e7f5010d7439ec69be051554055dae55a265f8647bd7301c34161c`, native DLL `4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496`, Rapier2D 0.35.2. `receipt-native-r03.json` passed with exit 0; no real-world chemistry or industrial performance is represented. Vulkan visual capture is separate and not yet claimed by this native headless receipt.

## Native Vulkan verification

The independent actual Vulkan render reproduced all headless observations exactly. See [visual receipt](VISUAL-RECEIPT.md), [overview](overview-vulkan.png), [annex crop](annex-vulkan.png), and [native Vulkan data](receipt-vulkan.json).
