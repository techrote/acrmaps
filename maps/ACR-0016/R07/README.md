# Silt Crown R07 - Vapor Return Gallery

This addition fills a previously empty eastern pocket using the reference's asymmetric upper vessels and tall service conduits. Exact parent R06 and earlier rooms remain unchanged outside x1195..1415, y164..326. 8,082 additional actual Play cells. Native editable source, no people, no labels, no real-world process claims.

One removable fictional metering plate at x1205..1248 y262..265 opens a finite water header. Water enters a lower chamber, and native steam subsequently rises through apertures to a high cold bank and return shelf. A dry sealed adjacent ice rack provides a simultaneous isolation control. The highest initial Water cells are y237; new Water in the high return region y197..222 cannot be the direct gravity-fed charge. The upper cold stock grows by 18 cells. No scripted reaction products are painted.

| Tick | Lower Steam | Upper Steam | High-return Water | Working Ice | Sealed dry Ice |
|---:|---:|---:|---:|---:|---:|
|0|0|0|0|576|576|
|50|0|0|0|576|576|
|70|0|0|0|576|576|
|100|0|0|0|576|576|
|150|155|0|0|576|576|
|250|299|41|0|576|576|
|400|262|56|20|585|576|
|550|96|27|24|594|576|

Native Godot 4.7 / Rapier2D 0.35.2, headless Freemass policy, two workers, native DLL SHA256 4986BF6B1E39CE3829ABD5A332409B93E9EAD01B908B827555CDA9BCE8DC6496. Exact Save/reopen returns initial sampled state. Ordinary Workbench Save JSON SHA256 0d38add6705ff35e869c3a0680d5bbacc43d8023620b42b6166d35bfc1136491. First failed witness preserved: its guessed Stone result never occurred, and header count moved while sealed. Corrected witness asserts observed native vapor rise, later upper return, changed cold stock, lower Lava decline, no initial leakage, dry control unchanged and exact reopen. Headless rerun exit 0.

Matched no-cold counterfactual replaces exactly 576 working Ice cells with Wall, no geometry changes. That native run produced maximum 38 high-return Water cells vs 24 in the candidate; maximum upper Steam 99 vs 56. Consequently no claim is made that Ice alone causes condensation; the observed native return is genuine and the cold bank additionally gains Ice. Counts are native game cells, not thermodynamic quantities.

Reproduce by running make-r07.py with the exact parent R06 manifest/play in sibling R06; make-control.py derives the no-cold counterpart in sibling control. Load editable sources or ordinary Workbench Save. Run witness-r07.gd against retained package, passing source and isolated output directory as user arguments; append noice for the matched variant.

No foreground or GPU use authorized on DevRig this run. No fresh Vulkan image, visual qualification, interactive player test, or integrated CI claimed. Previous R06 gallery images remain historical—not representations of R07.
