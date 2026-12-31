extends "res://tests/test_workbench_worlds.gd"

const B=preload("res://scripts/workbench_material_baseline.gd")
const D=preload("res://scripts/depth/workbench_layer_document.gd")
const EXTENT:=Vector2i(2048,1024)
const MASS:=3498
var dest:=""
var row:Dictionary
var births:Dictionary={}
var min_y:=999999.0
var max_y:=-1.0
var max_rot:=0.0
var max_x:=-1.0
var min_x:=999999.0

func run() -> void:
	root.size=Vector2i(1600,900)
	if DisplayServer.get_name()!="headless":root.unfocusable=true
	dest=OS.get_environment("HUSH_VAULT_DIR")
	set_meta("cybersand_feature","shared_workbench")
	var complete:=false
	var parsed:Variant=JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-hush-vault-r05.json")))
	if parsed is Dictionary:
		row=parsed
		var raw:PackedByteArray=FileAccess.get_file_as_bytes(dest.path_join("sheet-hush-vault-r05.play")).decompress(int(row.play.bytes),FileAccess.COMPRESSION_DEFLATE)
		var baseline:Dictionary=B.restore_plane(2,EXTENT,raw,row.play.sha256)
		if check(not baseline.has("error"),"verified native v2 plane"):
			row["baseline"]=baseline
			row["cells"]=raw
			if check(change_scene_to_file("res://main.tscn")==OK,"open native Workbench") and await ready_gallery(false):
				complete=await proof()
	else:
		failures.append("missing R05 metadata")
	check(complete,"R05 actual native material fuse completed")
	var result:={"checks":checks,"failed":failures,"native_sha256":_native_sha256,"source":OS.get_environment("CYBERSAND_SOURCE_REVISION"),"godot":Engine.get_version_info(),"driver":RenderingServer.get_current_rendering_driver_name(),"receipt":evidence}
	print("HUSH_R05_RESULT ",JSON.stringify(result))
	var file:=FileAccess.open(dest.path_join("native-receipt-r05.json"),FileAccess.WRITE)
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

func advance_r05(turns:int) -> bool:
	if host.paused and not check(ui.toggle_pause(),"start native turns"):return false
	var end:int=ctl.completed_intervals+turns
	if not await until(func()->bool:return ctl.completed_intervals>=end or not ctl.active(),"native turns "+str(turns)):return false
	if not check(ctl.active() and ctl.fault.is_empty(),"native mechanics healthy / "+ctl.fault):return false
	if not host.paused and not check(ui.toggle_pause(),"pause native completed boundary"):return false
	return check(ctl.settle_for_pause(),"native published boundary")

func observe() -> void:
	for body:Dictionary in ctl.material._frame.shards:
		if not body.get("has_body",false):continue
		var id:=int(body.id)
		if not births.has(id):births[id]=[ctl.completed_intervals,body.structural,body.position_x,body.position_y]
		if int(body.structural)!=MASS:continue
		min_y=minf(min_y,float(body.position_y))
		max_y=maxf(max_y,float(body.position_y))
		min_x=minf(min_x,float(body.position_x))
		max_x=maxf(max_x,float(body.position_x))
		max_rot=maxf(max_rot,absf(float(body.rotation)))

func at(x:int,y:int)->int:
	return int(ctl.material._world.stored_material_at(x,y))

func count_rect(box:Rect2i,kind:int)->int:
	var n:=0
	for yy in range(box.position.y,box.end.y):
		for xx in range(box.position.x,box.end.x):
			if at(xx,yy)==kind:n+=1
	return n

func bonds()->Dictionary:
	var ret:={}
	for b:Dictionary in ctl.structures.inspect(Vector2i(733,169)).get("joins",[]):ret[b.id]=b.duplicate(true)
	return ret

func snapshot(label:String)->Dictionary:
	var all_bodies:Array=[]
	for body:Dictionary in ctl.material._frame.shards:
		if body.get("has_body",false):all_bodies.append(ctl.material.body_summary(int(body.id)))
	var s:={"name":label,"turn":ctl.completed_intervals,"loose":loose(),"bodies":all_bodies,"births":births.duplicate(true),"min_y":min_y,"max_y":max_y,"max_rot":max_rot,"min_x":min_x,"max_x":max_x,"neck":count_rect(Rect2i(730,156,8,28),62),"cut_band":count_rect(Rect2i(730,166,8,6),62),"cassette":count_rect(Rect2i(699,184,118,32),62),"upper":count_rect(Rect2i(661,252,80,10),62),"lower":count_rect(Rect2i(742,286,140,10),62),"crown":count_rect(Rect2i(700,147,80,9),62),"old_joins":bonds(),"old_gate":ui.foreground.state("twin-gate-panel"),"old_damper":ui.foreground.state("damper-slide"),"old_weak":count_rect(Rect2i(480,810,130,8),46),"old_strong":count_rect(Rect2i(708,832,130,8),46)}
	evidence.append(s)
	print("HUSH_R05 ",JSON.stringify(s))
	return s

func controls(s:Dictionary)->bool:
	return s.old_joins.size()==9 and s.old_joins.values().all(func(b:Dictionary)->bool:return b.active) and s.old_gate.phase=="attached" and s.old_damper.phase=="attached" and s.old_weak==1040 and s.old_strong==1040 and s.upper==800 and s.lower==1400 and s.crown==720

func intact(s:Dictionary)->bool:
	return controls(s) and s.neck==224 and s.cut_band==48 and s.cassette==3402 and s.loose==0

func photo(label:String,pos:Vector2,size:Vector2i)->void:
	if DisplayServer.get_name()=="headless":return
	ui.workspace_layout.set_collapsed(true)
	ui.set_camera(0)
	ui._set_view(pos,size)
	for i:int in 4:await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(dest.path_join(label+".png"))==OK,"capture "+label)

func cut_box(box:Rect2i)->Dictionary:
	var cells:Array[Vector2i]=[]
	for yy in range(box.position.y,box.end.y):
		for xx in range(box.position.x,box.end.x):cells.append(Vector2i(xx,yy))
	return ctl.sever(cells,true)

func proof()->bool:
	var start:=Maps.make(row,ui._liquids.bridge.default_liquid_policy())
	var card:=row.duplicate()
	for k:String in ["cells","baseline","planes","play"]:card.erase(k)
	card.start_breakable=false
	start.map=card
	if not check(ui.ensure_strata().load_document(start,false),"admit native layered document"):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"document on native canvas"):return false
	ui._name.text="HushVault_R05"
	ui.lighting.suggest(row.lighting)
	if not check(ui.save_setup(),"ordinary layered native Save"):return false
	var saved:Dictionary=D.read_named("HushVault_R05")
	if not check(saved.get("layered",false) and not saved.has("error"),"native save read"):return false
	if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==9 and saved.setup.structures.foreground.size()==6,"byte-exact plane and unchanged nine joins/six foreground"):return false
	if not check(ui.load_setup(),"ordinary native Load"):return false
	if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"named save applied"):return false
	if not check(ui.breakable.want(true),"Breakable owner"):return false
	if not await ready_gallery(true):return false
	ctl.turn_finished.connect(observe)
	if not await advance_r05(30):return false
	if not check(intact(snapshot("sealed")),"material fuse supports entire cassette; no spontaneous or prior releases"):return false
	await photo("r05-overview",Vector2.ZERO,EXTENT)
	await photo("r05-intact",Vector2(640,132),Vector2i(268,191))
	var off:=cut_box(Rect2i(744,166,8,6))
	if not check(int(off.get("removed_cells",0))==0,"adjacent off-fuse sever removes no material"):return false
	if not await advance_r05(22):return false
	if not check(intact(snapshot("off-fuse")),"off-fuse cut has no effect"):return false
	var hit:=cut_box(Rect2i(730,166,8,6))
	if not check(int(hit.get("removed_cells",0))==48,"sever 48 actual connected steel cells; no authored tie used"):return false
	if not await advance_r05(22):return false
	var released:=snapshot("released")
	if not check(controls(released) and released.cut_band==0 and released.cassette==0 and released.loose==1 and released.bodies.size()==1,"material-native detached body, prior structures unchanged"):return false
	if not check(int(released.bodies[0].structural)==MASS,"one conserved 3498-cell actual cassette"):return false
	await photo("r05-falling",Vector2(640,132),Vector2i(268,191))
	if not await advance_r05(160):return false
	var caught:=snapshot("caught")
	if not check(controls(caught) and caught.loose==1 and births.size()==1 and caught.bodies[0].structural==MASS,"one native identity and fixed stepped catches"):return false
	if not check(max_y-min_y>15.0 and max_rot>0.05,"actual asymmetrical cassette descends and rotates at offset catcher"):return false
	await photo("r05-tipped",Vector2(640,132),Vector2i(268,191))
	if not check(ui.breakable.again(),"ordinary Again"):return false
	if not await ready_gallery(true):return false
	return check(intact(snapshot("reset")),"Again restores physical material fuse and existing mechanisms")

