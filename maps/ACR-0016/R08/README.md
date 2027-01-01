# Silt Crown R08 - Weighed Stock Transfer

A new lower-central machinery bay between the existing asymmetric hopper banks, based on the exact Silt Crown concept image (SHA256 1bce86ae649f7c9fabd5492b44eb59506b895653a020049bc01ec7d2da229a1c). Layered rails, dark glazed vessels, warm trim and tall receiver cabinets reinforce the reference's stacked industrial service galleries. No labels or people in the authored canvas. Exact R07 parent Play SHA256 4efc5d7979b944475ac4935dcc109adecac8595bac6c4d88ed584b49ce916a74; R08 5a068dcab978e409208fcdd70c1219d008ea673491ea2a869fd355d31d4f0efb. All 7,882 new Play cells are in the previously empty x802..1013/y485..670 rectangle. Every other Play byte, existing layers, light and actor definitions remain unchanged (rear/scripted additions within this new bay only).

## A native linked material chain

Two identical 300-cell finite Sand charges sit behind removable authored plates above actual Load Cells. Each separate secondary Salt hopper contains 741 cells of finite stock and a one-cell Trip Bolt outlet. The left sensor connects through a continuous native Synaptech trace to its Trip Bolt. The right is a translated matched fixture with exactly four missing trace cells at x952..955/y571. Both metering plates are independently erased via the ordinary native Paint commit at t50, without advancing time between edits. No second edit releases the Salt, no external script injects product, and no expected outcome is manufactured. The positive native bolt actually releases into Alloy Filings and downstream Salt stock arrives; the equally loaded broken trace does not.

| Tick | Sand near left/right Load Cell | Left bolt / filings | Left Salt upper / receiver | Right bolt / Salt upper / receiver |
|---:|---:|---:|---:|---:|
|0|0 / 0|1 / 0|741 / 0|1 / 741 / 0|
|50|0 / 0|1 / 0|741 / 0|1 / 741 / 0|
|70|0 / 0|1 / 0|741 / 0|1 / 741 / 0|
|100|30 / 30|1 / 0|741 / 0|1 / 741 / 0|
|150|30 / 30|1 / 0|741 / 0|1 / 741 / 0|
|250|30 / 30|0 / 1|685 / 55|1 / 741 / 0|
|400|30 / 30|0 / 1|535 / 205|1 / 741 / 0|
|550|30 / 30|0 / 1|385 / 355|1 / 741 / 0|

The sensor-region count rises before any secondary stock release; at t150 both bolts and upper stock remain intact. By t250 the linked bolt is gone, its Alloy Filings has arrived below, and 55 Salt cells have reached the receiver. Delivered Salt continues rising to 355 by t550. Right bolt and all 741 Salt cells remain intact, with zero receiver Salt or Alloy Filings at every sample. Left counts omit the single in-transit row y571 between the sampled upper and receiver zones: the measured upper+receiver total is 740 at t250–550, not a loss or mass-accounting claim. The supplied map is fictional cell simulation, not actual weighing/industrial engineering.

## Reproduction and qualification

Run make-r08.py against the exact R07 manifest/Play pair in sibling R07. Load the editable manifest/Play or ordinary Workbench Save ZIP. Run witness-r08.gd against the retained Godot 4.7 / Rapier2D 0.35.2 native package on DevRig with the source and isolated output directory as user args. Freemass Water policy, two workers, native DLL SHA256 4986BF6B1E39CE3829ABD5A332409B93E9EAD01B908B827555CDA9BCE8DC6496. Headless native exit 0. The ordinary Save/reopen restores the exact initial sampled state. Ordinary setup JSON SHA256 05a00a4c6fe1bca801da245ab7d188c3766dc865c10b3d3f5772523b5615a6ba, compressed Save ZIP supplied.

The first combined noncontiguous two-plate Paint proposal did not alter either plate despite being accepted by the plan call; the failed native receipt is archived. The corrected witness uses two ordinary contiguous edits and prints confirmation of exactly 80 cells removed for each at the same t50. This distinguishes failed trigger admission from a simulated mechanism failure. No foreground or GPU use, no native Vulkan image, visual approval, actor route test or CI claimed. Prior R06/R07 images remain historical.
