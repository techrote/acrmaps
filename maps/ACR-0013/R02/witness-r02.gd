extends "res://tests/test_workbench_worlds.gd"

# Unrun acceptance witness for R02. Must use actual native Workbench owner.
const B = preload("res://scripts/workbench_material_baseline.gd")
const D = preload("res://scripts/depth/workbench_layer_document.gd")
const EXTENT := Vector2i(2048,1024)
const MASS_CELLS := 2756
var dest := ""
var row: Dictionary
var births := {}
var events: Array = []
var target_x := 545
var lowest_y := 0.0
var saw_mass := false
var first_mass_y := -1.0

func run() -> void:
	root.size = Vector2i(1600,900)
	dest = OS.get_environment("HUSH_VAULT_DIR")
	set_meta("cybersand_feature","shared_workbench")
	var complete := false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-hush-vault-r02.json")))
	if parsed is Dictionary:
		row = parsed
		var raw: PackedByteArray = FileAccess.get_file_as_bytes(dest.path_join("sheet-hush-vault-r02.play")).decompress(int(row.play.bytes),FileAccess.COMPRESSION_DEFLATE)
		var baseline: Dictionary = B.restore_plane(2,EXTENT,raw,row.play.sha256)
		if check(not baseline.has("error"),"verified native v2 plane"):
			row["baseline"] = baseline
			row["cells"] = raw
			if check(change_scene_to_file("res://main.tscn")==OK,"open native Workbench") and await ready_annex(false):
				complete = await proof()
	else:
		failures.append("missing R02 metadata")
	check(complete,"R02 linked impact proof complete")
	var result := {"checks":checks,"failed":failures,"native_sha256":_native_sha256,"source":OS.get_environment("CYBERSAND_SOURCE_REVISION"),"godot":Engine.get_version_info(),"driver":RenderingServer.get_current_rendering_driver_name(),"receipt":evidence,"events":events}
	print("HUSH_R02_RESULT ",JSON.stringify(result))
	var file := FileAccess.open(dest.path_join("native-receipt-r02.json"),FileAccess.WRITE)
	if file != null: file.store_string(JSON.stringify(result,"  "))
	if is_instance_valid(current_scene): current_scene.queue_free()
	await process_frame
	await process_frame
	quit(0 if failures.is_empty() else 1)

func ready_annex(mechanical: bool) -> bool:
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
	return check(false,"native map state timed out")

func advance_annex(turns: int) -> bool:
	if host.paused and not check(ui.toggle_pause(),"start native turns"): return false
	var end: int = ctl.completed_intervals+turns
	if not await until(func()->bool:return ctl.completed_intervals>=end or not ctl.active(),"native turns "+str(turns)): return false
	if not check(ctl.active() and ctl.fault.is_empty(),"native mechanics healthy / "+ctl.fault): return false
	if not host.paused and not check(ui.toggle_pause(),"pause native completed boundary"): return false
	return check(ctl.settle_for_pause(),"native published boundary")

func observe() -> void:
	var ev: Dictionary = ctl.structures.last_event
	if not ev.is_empty() and (events.is_empty() or events[-1]!=ev): events.append(ev.duplicate(true))
	for body: Dictionary in ctl.material._frame.shards:
		if not body.get("has_body",false): continue
		var id := int(body.id)
		if not births.has(id):
			births[id] = [ctl.completed_intervals,body.structural,body.position_x,body.position_y]
		if int(body.structural)==MASS_CELLS and absf(float(body.position_x)-target_x)<100.0:
			if not saw_mass: first_mass_y = float(body.position_y)
			saw_mass = true
			lowest_y = maxf(lowest_y,float(body.position_y))

func at(x: int,y: int) -> int:
	return int(ctl.material._world.stored_material_at(x,y))

func count_catch(x: int,y: int) -> int:
	var n := 0
	for yy in range(y,y+8):
		for xx in range(x,x+130):
			if at(xx,yy)==46: n+=1
	return n

func bonds() -> Dictionary:
	var ret := {}
	for b: Dictionary in ctl.structures.inspect(Vector2i(545,686)).get("joins",[]): ret[b.id]=b.duplicate(true)
	return ret

func snapshot(label: String) -> Dictionary:
	var s := {"name":label,"turn":ctl.completed_intervals,"loose":loose(),"joins":bonds(),"births":births.duplicate(true),"saw_mass":saw_mass,"lowest_y":lowest_y,"first_mass_y":first_mass_y,"west_cell":at(545,686),"east_cell":at(773,708),"weak_catch":count_catch(480,810),"strong_catch":count_catch(708,832),"lower_floor":at(620,916),"upper_weight":at(1128,217),"west_vane":ui.foreground.state("screen-drop-vane"),"east_vane":ui.foreground.state("held-reference-vane")}
	evidence.append(s)
	print("HUSH_R02 ",JSON.stringify(s))
	return s

func intact(s: Dictionary) -> bool:
	return s.loose==0 and s.west_cell==62 and s.east_cell==62 and s.weak_catch==1040 and s.strong_catch==1040 and s.joins["screen-drop-join"].active and s.joins["held-reference-join"].active and s.joins.west.active and s.joins.east.active and s.joins.sling.active and s.joins.crane.active and s.lower_floor==1 and s.upper_weight==62

func photo(label: String,pos: Vector2,size: Vector2i) -> void:
	if DisplayServer.get_name()=="headless": return
	ui.workspace_layout.set_collapsed(true)
	ui.set_camera(0)
	ui._set_view(pos,size)
	for i: int in 4: await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(dest.path_join(label+".png"))==OK,"capture "+label)

func reset_annex() -> bool:
	if not check(ui.breakable.again(),"ordinary Again"): return false
	if not await ready_annex(true): return false
	births.clear()
	saw_mass=false
	lowest_y=0.0
	first_mass_y=-1.0
	if not ctl.turn_finished.is_connected(observe): ctl.turn_finished.connect(observe)
	return check(intact(snapshot("reset")),"Again restores isolated weights and catch floors")

func proof() -> bool:
	var start := Maps.make(row,ui._liquids.bridge.default_liquid_policy())
	var card := row.duplicate()
	for k: String in ["cells","baseline","planes","play"]: card.erase(k)
	card.start_breakable=false
	start.map=card
	if not check(ui.ensure_strata().load_document(start,false),"admit actual native layered document"): return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"document on native canvas"): return false
	ui._name.text="HushVault_R02"
	ui.lighting.suggest(row.lighting)
	if not check(ui.save_setup(),"ordinary layered native Save"):return false
	var saved: Dictionary=D.read_named("HushVault_R02")
	if not check(saved.get("layered",false) and not saved.has("error"),"native save read"):return false
	if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==6,"byte-exact plane and six native joins"):return false
	if not check(ui.load_setup(),"ordinary native Load"):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"named save applied"):return false
	if not check(ui.breakable.want(true),"Breakable owner"):return false
	if not await ready_annex(true):return false
	ctl.turn_finished.connect(observe)
	if not await advance_annex(24):return false
	if not check(intact(snapshot("sealed")),"untriggered both weights and all upper hoists intact"):return false
	await photo("r02-overview",Vector2.ZERO,EXTENT)
	await photo("r02-intact-annex",Vector2(240,620),Vector2i(700,394))
	if not check(ctl.structures.cut_at(Vector2i(545,663),2),"cut one authored lower join"):return false
	if not await advance_annex(40):return false
	var release := snapshot("weak-release")
	if not check(not release.joins["screen-drop-join"].active and release.joins["held-reference-join"].active and release.west_cell==0 and release.east_cell==62 and saw_mass and lowest_y-first_mass_y>8.0,"actual 2756-cell falling mass, isolated reference"):return false
	if not check(release.west_vane.phase in ["cosmetic","gone"],"native linked foreground vane retires"):return false
	if not await advance_annex(160):return false
	var impact := snapshot("weak-impact")
	if not check(impact.weak_catch<1040 and impact.strong_catch==1040 and impact.lower_floor==1 and impact.upper_weight==62 and impact.joins.west.active and impact.joins.east.active and impact.joins.sling.active and impact.joins.crane.active,"weak catch locally loses material; untouched regional controls"):return false
	await photo("r02-weak-impact",Vector2(240,620),Vector2i(700,394))
	if not await reset_annex():return false
	target_x=773
	# Independently cut reference after Again; same body and drop length, stronger authored catch.
	if not check(ctl.structures.cut_at(Vector2i(773,685),2),"cut strong reference join after reset"):return false
	if not await advance_annex(40):return false
	var reference := snapshot("strong-release")
	if not check(saw_mass and lowest_y-first_mass_y>8.0 and reference.east_cell==0 and reference.west_cell==62 and not reference.joins["held-reference-join"].active and reference.joins["screen-drop-join"].active,"matched physical weight releases, weak bay untouched"):return false
	if not await advance_annex(160):return false
	var caught := snapshot("strong-impact")
	if not check(caught.strong_catch==1040 and caught.weak_catch==1040 and caught.lower_floor==1 and caught.upper_weight==62 and caught.joins.west.active and caught.joins.east.active,"strong catch retains actual timber, upper supports unchanged"):return false
	await photo("r02-strong-impact",Vector2(240,620),Vector2i(700,394))
	return await reset_annex()
