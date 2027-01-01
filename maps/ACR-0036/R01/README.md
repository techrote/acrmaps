# ACR-0036 - The Sable Orchard · Lanternless Seedfall R01

Native editable CyberSand concept interpretation. The exact inspiration was inspected before independent polygon / curve authoring. No concept pixels are used as the map. The first pass is a deliberately stylized botanical silhouette study: a charcoal-barked arch of two braided trunks, eleven hanging jade or amber/ivory-like seed pods, fern fans, dusk-purple rear foliage, and an irregular rising basalt/moss forest floor. Six warm filtered canopy lights are authored without fixtures.

The Play plane is a real irregular, continuous terrain baseline, while background branches, seed hulls, fronds and highlights occupy separately editable rear layers. No people, lettering, identifiable man-made platforms, industrial props or literal sand. Plant silhouettes are static decorative art, not a claim about living simulation or route completion. The unlit palette diagnostic approximates admitted midpoint swatches and simple alpha blending; it is NOT a Vulkan capture, and the current lighting/depth quality awaits actual visual qualification.

## Evidence

Native Godot 4.7 / Rapier2D 0.35.2 headless, two workers, zero simulation steps. Ordinary layered load, independent rear base-plane material check against source rectangles, ordinary named save and ordinary reopen. All 6,291,456 Play bytes and all three rear base planes matched exactly on reopen. 17,640 background, 22,802 scripted and 1,011 effects rectangles preserved exactly, along with six lights and zero actors. No GUI, GPU or player traversal test in this pass.

## Reproduction

Run `python make-r01.py` to recreate the schema-2 Play and native editable rectangle recipe and unlit palette diagnostic. The supplied compressed named Workbench file can be extracted and used as ordinary named setup in the retained compatible CyberSand editor. The witness is an external opt-in headless SceneTree script; supply the recipe directory and an isolated output/profile directory after Godot's user argument separator. It does not modify engine source.
