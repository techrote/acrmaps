# Silt Crown R19 - Cast Sediment Bay Recesses

A restrained architectural pass beneath the eastern return bay adds three offset cast inspection-port rings with bolt-like amber fittings, recessed ribbed wall tiles and vertical cast ribs. These are editable scripted rear material scenery and do not claim to provide playable platforms, collision, actual machinery, or material reactions. The approach is distinct from the previously added gantries and hydraulic cassettes.

3,275 new previously empty scripted rear cells (337 rectangles) occupy the bounded region x1075–1241, y420–522. The exact archived R18 recipe blob df71620f8c0f7a57702354eb644e882cf3800304 and Play blob 307e201663796949fa608426b599c80b5f9ec45e are the verified parent inputs. Existing Play, all prior scripted geometry, other plane arrays, lights, lighting, actors, and route remain unchanged.

Actual Godot 4.7 / Rapier2D 0.35.2 headless on DevRig using isolated local profile and two native workers: full 3,538,944-byte native Play was identical at initialization, after 32 ticks, and after ordinary save/reopen. Four scripted ROI hashes changed, all eight background/effects controls stayed exact, and ordinary reopen restored all twelve hashes. The ordinary editable setup is included. No foreground takeover, Vulkan render, or new visual framebuffer was performed in this revision; graphical appearance still requires separate review.

Rebuild with make-r19.py beside the sibling R18 files. Run witness-r19.gd with the ordinary Workbench project on an isolated user profile.
