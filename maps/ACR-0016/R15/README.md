# Silt Crown R15 – Bowl Service Galleries

R15 focuses on the visual coherence of the concept's central settling bowls.
A new railed maintenance bridge under the upper bowl now visually connects
its flanking service galleries, with angular support brackets, short steel
stair ribbons and amber fixture marks. The lower catch has a second
switchback inspection gantry in the formerly empty western flank; a
continuous copper-toned flanged riser links the upper and lower service
levels on the eastern side. These are native editable rear scripted
materials. They are **not** physical player platforms, functioning machinery,
additional liquid stock or a new simulation mechanism.

The actual same-camera native Vulkan crops show the former visually
disconnected spaces now connected by handrails, cross-braces and staggered
stairs. The upper gallery is intentionally behind the physical vessel; its
spigot/fittings and the bowl volume remain visible. The lower gallery
provides local detail without repainting the two jade receiver fronts.
All prior nonempty Play and scripted pixels were locked out by the authoring
recipe; 14,873 previously unoccupied scripted cells were added in 1,102
merged rectangles. All previous rear rectangle arrays are byte-preserved
as prefixes; existing lights, routes, actors, atmosphere and physics inputs
are unchanged. No new route, actor, material reaction, or traversal assertion.

## Native qualification

Exact parent R14 catalogue on acrmaps main
`43b91856d8366212b15e5ff630fee52365800892`.
Exact R14 compressed Play blob `0130de4854388bf60c038cad313fa0a856bead6f`;
exact JSON blob `228e3e467412a8920be2e25596bc8bc67cf04d45` (native CRLF bytes).
The compressed Play stream is byte-identical to R14, and the decoded
3,538,944 bytes hash to
`8c41bc2187dc1110f37b1a1fe2748b4e5c99837de5f01aa1e196bb11d7c1ae22`.

Actual native Godot 4.7.0 / Rapier2D 0.35.2, native DLL SHA-256
`4986bf6b1e39ce3829abd5a332409b93e9ead01b908b827555cda9bce8dc6496`,
two native workers. R14 and R15 each load, save, advance precisely 32
native ticks, and reopen. Both initial and reopened entire Play planes
match the authored bytes; both t32 planes match each other exactly
(`bdf6d95b4343ffb3d90ce8e91fa198bceb5bb1b2d595272dd3f4f989172ee35c`).
All four targeted 64×64 scripted rear sample hashes differ, while the
other eight background/effects hashes are exact across revisions.
All 12 rear hashes match on ordinary save/reopen in both revisions.
This is matched limited-tick preservation, not a new R14 reaction claim.

Independent isolated Vulkan Forward+ witness on actual GTX 1650 SUPER
produced the same native sample receipts and ordinary saved bytes; both
matched comparison views (overview, upper bridge and lower service
gallery) are actual uncomposited native framebuffer crops. The GPU
capture used its bounded mutex and separate unswitched desktop, not owner
foreground. All R01–R14 archives remain intact.

Reproduce from exact sibling R14 JSON/Play, run make-r15.py, then the
native witness with R14/R15 parent and separate isolated profile. The
editable Workbench save is included. See individual receipts for hashes.
