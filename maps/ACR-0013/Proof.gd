extends "res://tests/test_workbench_worlds.gd"

# Real Workbench owner test, no patched engine or injected actor controls.
const B = preload("res://scripts/workbench_material_baseline.gd")
const D = preload("res://scripts/depth/workbench_layer_document.gd")
const BASE := Vector2i(944,96)
const EXTENT := Vector2i(2048,1024)
var dest := ""
var row: Dictionary
var tick_events: Array = []
var first_release := -1
var peak_drop := 0.0
var saw_descend := false

func run() -> void:
	root.size = Vector2i(1600,900)
	dest = OS.get_environment("HUSH_VAULT_DIR")
	set_meta("cybersand_feature","shared_workbench")
	check(not dest.is_empty(),"output directory supplied")
	var complete := false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-hush-vault-r01.json")))
	if not parsed is Dictionary:
		failures.append("map metadata not readable")
	else:
		row = parsed
		var raw: PackedByteArray = FileAccess.get_file_as_bytes(dest.path_join("sheet-hush-vault-r01.play")).decompress(int(row.play.bytes),FileAccess.COMPRESSION_DEFLATE)
		var baseline: Dictionary = B.restore_plane(2,EXTENT,raw,row.play.sha256)
		if check(not baseline.has("error"),"verified native schema2 material plane: "+str(baseline.get("error",""))):
			row["baseline"] = baseline; row["cells"] = raw
			if check(change_scene_to_file("res://main.tscn")==OK,"open native shared Workbench"):
				if await ready(false):
					complete = await run_proof()
	check(complete,"Hush Vault proof complete")
	var result := {"checks":checks,"failed":failures,"native_sha256":_native_sha256,"godot":Engine.get_version_info(),"source":OS.get_environment("CYBERSAND_SOURCE_REVISION"),"driver":RenderingServer.get_current_rendering_driver_name(),"receipt":evidence,"events":tick_events,"release_turn":first_release,"peak_y":peak_drop,"descended":saw_descend}
	print("HUSH_RESULT ",JSON.stringify(result))
	var file := FileAccess.open(dest.path_join("native-receipt.json"),FileAccess.WRITE)
	if file != null: file.store_string(JSON.stringify(result,"  "))
	if is_instance_valid(current_scene): current_scene.queue_free()
	await process_frame
	await process_frame
	quit(0 if failures.is_empty() else 1)

func ready(mechanical: bool) -> bool:
	var deadline := Time.get_ticks_msec()+90000
	while Time.get_ticks_msec()<deadline:
		await process_frame
		if not is_instance_valid(current_scene) or not is_instance_valid(current_scene.get("shared_workbench")): continue
		take(current_scene)
		if ui.busy() or ui.applied.is_empty(): continue
		if not mechanical: return true
		if ctl==null or not ctl.active() or not ui.breakable.awake: continue
		if Setup_.extent_of(ui.applied)!=EXTENT: continue
		return true
	return check(false,"native map state timed out / "+str(ui.message if is_instance_valid(ui) else "none"))

func advance_hush(turns: int) -> bool:
	if host.paused and not check(ui.toggle_pause(),"start native turns"): return false
	var end: int = ctl.completed_intervals+turns
	if not await until(func()->bool:return ctl.completed_intervals>=end or not ctl.active(),"native turns "+str(turns)): return false
	if not check(ctl.active() and ctl.fault.is_empty(),"native mechanics healthy / "+ctl.fault): return false
	if not host.paused and not check(ui.toggle_pause(),"pause native completed boundary"): return false
	return check(ctl.settle_for_pause(),"native published boundary")

func bonds() -> Dictionary:
	var ret := {}
	for b: Dictionary in ctl.structures.inspect(BASE+Vector2i(128,121)).get("joins",[]):ret[b.id]=b.duplicate(true)
	return ret

func at(x: int,y: int) -> int:
	return int(ctl.material._world.stored_material_at(BASE.x+x,BASE.y+y))

func snapshot(label: String) -> Dictionary:
	var s := {"name":label,"turn":ctl.completed_intervals,"loose":loose(),"joins":bonds(),"native_bodies":[],"west_cell":at(184,121),"east_cell":at(464,121),"east_floor":at(540,252),"world_left_deck":int(ctl.material._world.stored_material_at(330,626))}
	for body: Dictionary in ctl.material._frame.shards:
		if body.get("has_body",false):s.native_bodies.append([body.id,body.structural,body.position_x,body.position_y,body.vy])
	evidence.append(s)
	print("HUSH "+label+" "+JSON.stringify(s))
	return s

func observe() -> void:
	var ev: Dictionary = ctl.structures.last_event
	if not ev.is_empty() and (tick_events.is_empty() or tick_events[-1]!=ev):tick_events.append(ev.duplicate(true))
	for body: Dictionary in ctl.material._frame.shards:
		if body.get("has_body",false) and int(body.structural)==2560:
			if first_release<0:first_release=ctl.completed_intervals
			peak_drop=maxf(peak_drop,float(body.position_y))
			saw_descend=saw_descend or float(body.position_y)>BASE.y+156

func photo(label: String, pos: Vector2, size: Vector2i) -> void:
	if DisplayServer.get_name()=="headless": return
	ui.workspace_layout.set_collapsed(true)
	ui.set_camera(0)
	ui._set_view(pos,size)
	for i: int in 4: await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(dest.path_join(label+".png"))==OK,"capture "+label)

func run_proof() -> bool:
	var size := Setup_.extent_of(ui.applied)
	var start := Maps.make(row,ui._liquids.bridge.default_liquid_policy())
	var card := row.duplicate()
	for k: String in ["cells","baseline","planes","play"]:card.erase(k)
	# Keep the authored physical choice as an ordinary start card.
	card.start_breakable = false
	start.map=card
	if not check(ui.ensure_strata().load_document(start,false),"admit actual native layered document / "+ui.message):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"document on native canvas"):return false
	ui._name.text="HushVault_R01"
	ui.lighting.suggest(row.lighting)
	if not check(ui.save_setup(),"ordinary layered native Save / "+ui.message):return false
	var saved: Dictionary = D.read_named("HushVault_R01")
	if not check(saved.get("layered",false) and not saved.has("error"),"native layered name reopened / "+str(saved.get("error",""))):return false
	if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==4,"byte exact play + four native joins in named save"):return false
	var material_file: String = ProjectSettings.globalize_path(Setup_._path("HushVault_R01"))
	check(FileAccess.file_exists(material_file),"native save exists")
	var copy_error: int = DirAccess.copy_absolute(material_file,dest.path_join("workbench-HushVault_R01.json"))
	check(copy_error==OK,"preserve editable native save")
	
	if not check(ui.load_setup(),"ordinary native Load / "+ui.message):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"named save is applied"):return false
	if not check(ui.breakable.want(true),"switch native Breakable owner"):return false
	if not await ready(true):return false
	ctl.turn_finished.connect(observe)
	if not await advance_hush(24):return false
	var a := snapshot("intact")
	if not check(a.west_cell==62 and a.east_cell==62 and a.joins.west.active and a.joins.east.active and a.joins.sling.active and a.joins.crane.active and a.loose==0,"two banks stand intact with zero loose bodies"):return false
	await photo("overview",Vector2.ZERO,EXTENT)
	await photo("two-bay-intact",Vector2(BASE),Vector2i(768,432))
	if not check(ctl.structures.cut_at(BASE+Vector2i(128,86),2),"ordinary structure cut hit first authored tie"):return false
	if not await advance_hush(36):return false
	var one := snapshot("one-cut")
	if not check(not one.joins.west.active and one.joins.east.active and one.west_cell==62 and one.east_cell==62 and one.loose==0,"one tie carries actual resonator; adjacent bank intact"):return false
	if not check(ctl.structures.cut_at(BASE+Vector2i(240,86),2),"ordinary structure cut hit final authored tie"):return false
	if not await advance_hush(47):return false
	var two := snapshot("two-cut")
	if not check(not two.joins.east.active and two.west_cell==0 and first_release>=0 and saw_descend and two.east_cell==62 and two.joins.sling.active and two.joins.crane.active and two.east_floor==46 and two.world_left_deck==1,"actual local body descended; adjacent joins/catch and remote corridor unchanged"):return false
	await photo("two-bay-release",Vector2(BASE),Vector2i(768,432))
	if not check(ui.breakable.again(),"Again restores ordinary authored start / "+ui.message):return false
	if not await ready(true):return false
	var reset := snapshot("reset")
	return check(reset.west_cell==62 and reset.east_cell==62 and reset.joins.west.active and reset.joins.east.active and reset.loose==0,"Again restores both weighted bays without loose bodies")

