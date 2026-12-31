extends "res://tests/test_workbench_worlds.gd"

const B=preload("res://scripts/workbench_material_baseline.gd")
const D=preload("res://scripts/depth/workbench_layer_document.gd")
const EXTENT:=Vector2i(2048,1024)
const SHUTTER_CELLS:=4000
var dest:=""
var row:Dictionary
var events:Array=[]
var seen_ids:Dictionary={}
var first_y:=-1.0
var lowest_y:=-1.0

func run() -> void:
	root.size=Vector2i(1600,900)
	if DisplayServer.get_name()!="headless": root.unfocusable=true
	dest=OS.get_environment("HUSH_VAULT_DIR")
	set_meta("cybersand_feature","shared_workbench")
	var complete:=false
	var parsed:Variant=JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-hush-vault-r04.json")))
	if parsed is Dictionary:
		row=parsed
		var raw:PackedByteArray=FileAccess.get_file_as_bytes(dest.path_join("sheet-hush-vault-r04.play")).decompress(int(row.play.bytes),FileAccess.COMPRESSION_DEFLATE)
		var baseline:Dictionary=B.restore_plane(2,EXTENT,raw,row.play.sha256)
		if check(not baseline.has("error"),"verified native v2 plane"):
			row["baseline"]=baseline
			row["cells"]=raw
			if check(change_scene_to_file("res://main.tscn")==OK,"open native Workbench") and await ready_gallery(false):
				complete=await proof()
	else:
		failures.append("missing R04 metadata")
	check(complete,"R04 actual linked foreground proof complete")
	var result:={"checks":checks,"failed":failures,"native_sha256":_native_sha256,"source":OS.get_environment("CYBERSAND_SOURCE_REVISION"),"godot":Engine.get_version_info(),"driver":RenderingServer.get_current_rendering_driver_name(),"receipt":evidence,"events":events}
	print("HUSH_R04_RESULT ",JSON.stringify(result))
	var file:=FileAccess.open(dest.path_join("native-receipt-r04.json"),FileAccess.WRITE)
	if file!=null:file.store_string(JSON.stringify(result,"  "))
	if is_instance_valid(current_scene):current_scene.queue_free()
	await process_frame
	await process_frame
	quit(0 if failures.is_empty() else 1)

func ready_gallery(mechanical:bool) -> bool:
	var deadline:=Time.get_ticks_msec()+90000
	while Time.get_ticks_msec()<deadline:
		await process_frame
		if not is_instance_valid(current_scene) or not is_instance_valid(current_scene.get("shared_workbench")):continue
		take(current_scene)
		if ui.busy() or ui.applied.is_empty():continue
		if not mechanical:return true
		if ctl==null or not ctl.active() or not ui.breakable.awake:continue
		if Setup_.extent_of(ui.applied)!=EXTENT:continue
		return true
	return check(false,"native map state timed out")

func advance_gallery(turns:int) -> bool:
	if host.paused and not check(ui.toggle_pause(),"start native turns"):return false
	var end:int=ctl.completed_intervals+turns
	if not await until(func()->bool:return ctl.completed_intervals>=end or not ctl.active(),"native turns "+str(turns)):return false
	if not check(ctl.active() and ctl.fault.is_empty(),"native mechanics healthy / "+ctl.fault):return false
	if not host.paused and not check(ui.toggle_pause(),"pause native completed boundary"):return false
	return check(ctl.settle_for_pause(),"native published boundary")

func observe() -> void:
	var ev:Dictionary=ctl.structures.last_event
	if not ev.is_empty() and (events.is_empty() or events[-1]!=ev):events.append(ev.duplicate(true))
	var state:Dictionary=ui.foreground.state("twin-gate-panel")
	var id:=int(state.get("body_id",0))
	if id<=0:return
	var actual:Dictionary=ctl.material.body_summary(id)
	if actual.is_empty():return
	seen_ids[id]=actual.generation
	if first_y<0:first_y=float(actual.position_y)
	lowest_y=maxf(lowest_y,float(actual.position_y))

func at(x:int,y:int) -> int:
	return int(ctl.material._world.stored_material_at(x,y))
func count_rect(box:Rect2i,kind:int) -> int:
	var n:=0
	for yy in range(box.position.y,box.end.y):
		for xx in range(box.position.x,box.end.x):
			if at(xx,yy)==kind:n+=1
	return n

func bonds() -> Dictionary:
	var ret:={}
	for b:Dictionary in ctl.structures.inspect(Vector2i(1048,500)).get("joins",[]):ret[b.id]=b.duplicate(true)
	return ret

func snapshot(label:String) -> Dictionary:
	var state:Dictionary=ui.foreground.state("twin-gate-panel")
	var id:=int(state.get("body_id",0))
	var s:={"name":label,"turn":ctl.completed_intervals,"loose":loose(),"joins":bonds(),"front":state,"actual":ctl.material.body_summary(id) if id>0 else {},"seen":seen_ids.duplicate(true),"first_y":first_y,"lowest_y":lowest_y,"roof":count_rect(Rect2i(1020,480,140,12),62),"roof_other":count_rect(Rect2i(1020,480,140,12),77),"floor":count_rect(Rect2i(1020,626,140,11),1),"west_jamb":count_rect(Rect2i(1026,554,10,72),62),"east_jamb":count_rect(Rect2i(1144,554,10,72),62),"aperture":count_rect(Rect2i(1036,570,108,56),0),"bracket_west":at(1048,514),"bracket_east":at(1132,514),"old_damper":ui.foreground.state("damper-slide"),"old_fixed_plate":count_rect(Rect2i(1622,727,130,12),62),"old_weak":count_rect(Rect2i(480,810,130,8),46),"old_strong":count_rect(Rect2i(708,832,130,8),46)}
	evidence.append(s)
	print("HUSH_R04 ",JSON.stringify(s))
	return s

func controls(s:Dictionary) -> bool:
	return s.roof==1548 and s.roof_other==132 and s.floor==1540 and s.west_jamb==720 and s.east_jamb==720 and s.aperture==6048 and s.bracket_west==62 and s.bracket_east==62 and s.old_damper.phase=="attached" and s.old_fixed_plate==1560 and s.old_weak==1040 and s.old_strong==1040 and s.joins.west.active and s.joins.east.active and s.joins.sling.active and s.joins.crane.active and s.joins["screen-drop-join"].active and s.joins["held-reference-join"].active and s.joins["damper-shutter-link"].active

func intact(s:Dictionary) -> bool:
	return controls(s) and s.loose==0 and s.front.phase=="attached" and s.front.body_id==0 and s.joins["twin-gate-west"].active and s.joins["twin-gate-east"].active

func half_held(s:Dictionary,west_first:bool) -> bool:
	return controls(s) and s.loose==0 and s.front.phase=="attached" and s.front.body_id==0 and s.joins["twin-gate-west"].active!=west_first and s.joins["twin-gate-east"].active==west_first

func photo(label:String,pos:Vector2,size:Vector2i) -> void:
	if DisplayServer.get_name()=="headless":return
	ui.workspace_layout.set_collapsed(true)
	ui.set_camera(0)
	ui._set_view(pos,size)
	for i:int in 4:await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(dest.path_join(label+".png"))==OK,"capture "+label)

func proof() -> bool:
	var start:=Maps.make(row,ui._liquids.bridge.default_liquid_policy())
	var card:=row.duplicate()
	for k:String in ["cells","baseline","planes","play"]:card.erase(k)
	card.start_breakable=false
	start.map=card
	if not check(ui.ensure_strata().load_document(start,false),"admit actual native layered document"):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"document on native canvas"):return false
	ui._name.text="HushVault_R04"
	ui.lighting.suggest(row.lighting)
	if not check(ui.save_setup(),"ordinary layered native Save"):return false
	var saved:Dictionary=D.read_named("HushVault_R04")
	if not check(saved.get("layered",false) and not saved.has("error"),"native save read"):return false
	if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==9,"byte-exact plane and nine native joins"):return false
	if not check(ui.load_setup(),"ordinary native Load"):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"named save applied"):return false
	if not check(ui.breakable.want(true),"Breakable owner"):return false
	if not await ready_gallery(true):return false
	ctl.turn_finished.connect(observe)
	if not await advance_gallery(20):return false
	if not check(intact(snapshot("sealed")),"both independent ties hold the gate; all earlier structures intact"):return false
	await photo("r04-overview",Vector2.ZERO,EXTENT)
	await photo("r04-open-portal",Vector2(968,465),Vector2i(282,174))
	if not check(not ctl.structures.cut_at(Vector2i(1090,500),2),"off-link cut refused"):return false
	if not check(ctl.structures.cut_at(Vector2i(1048,500),2),"cut west tie only"):return false
	if not await advance_gallery(28):return false
	if not check(half_held(snapshot("west removed"),true),"one tie still holds: no native moving body"):return false
	if not check(not ctl.structures.cut_at(Vector2i(1048,500),2),"duplicate first tie cut refused"):return false
	await photo("r04-half-held",Vector2(968,465),Vector2i(282,174))
	if not check(ctl.structures.cut_at(Vector2i(1132,500),2),"cut remaining east tie"):return false
	if not await advance_gallery(22):return false
	var release:=snapshot("release")
	if not check(release.front.phase=="physical" and release.front.body_id>0 and release.actual.get("structural",0)==SHUTTER_CELLS and not release.joins["twin-gate-west"].active and not release.joins["twin-gate-east"].active,"native physical portal panel admitted exactly once after second tie"):return false
	if not check(controls(release) and release.loose==1 and lowest_y-first_y>4.0,"actual gate descending; old controls and hardpoints unchanged"):return false
	if not check(not ctl.structures.cut_at(Vector2i(1132,500),2) and not ctl.structures.release("twin-gate-panel"),"duplicate final cut/release refused"):return false
	if not await advance_gallery(170):return false
	var caught:=snapshot("closed")
	if not check(controls(caught) and caught.loose==1 and caught.actual.get("structural",0)==SHUTTER_CELLS and seen_ids.size()==1 and caught.front.body_id==release.front.body_id,"one conserved native gate; fixed side supports and floor unchanged"):return false
	if not check(float(caught.actual.get("position_y",-1))>576.0 and float(caught.actual.get("position_y",999))<590.0 and absf(float(caught.actual.get("position_x",-999))-1040.0)<5.0 and absf(float(caught.actual.get("rotation",99.0)))<0.10,"actual panel spans the floor-level aperture rather than falling through"):return false
	if not check(caught.actual.get("sleeping",false) and absf(float(caught.actual.get("vx",999)))<0.01 and absf(float(caught.actual.get("vy",999)))<0.01,"native gate rests asleep and stationary"):return false
	await photo("r04-closed-portal",Vector2(968,465),Vector2i(282,174))
	if not check(ui.breakable.again(),"ordinary Again"):return false
	if not await ready_gallery(true):return false
	seen_ids.clear();first_y=-1.0;lowest_y=-1.0
	if not check(intact(snapshot("reset")),"Again restores both supports and no loose body"):return false
	if not check(ctl.structures.cut_at(Vector2i(1132,500),2),"reverse-order first east cut"):return false
	if not await advance_gallery(28):return false
	if not check(half_held(snapshot("east removed"),false),"either support alone holds gate; reverse-order control"):return false
	if not check(ui.breakable.again(),"ordinary Again after reverse-order control"):return false
	if not await ready_gallery(true):return false
	return check(intact(snapshot("final reset")),"final restored gate and prior structures intact")