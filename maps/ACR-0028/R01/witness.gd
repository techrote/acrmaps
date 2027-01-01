extends "res://tests/test_workbench_worlds.gd"
const B=preload("res://scripts/workbench_material_baseline.gd")
const D=preload("res://scripts/depth/workbench_layer_document.gd")
const EXTENT=Vector2i(2048,1024)
var dest: String
var out: String
var row: Dictionary
var observations: Array=[]
var saw_descend=false
var peak_y=0.0
func run()->void:
 root.size=Vector2i(1600,900)
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:
  quit(2)
  return
 dest=args[0]
 out=args[1]
 set_meta("cybersand_feature","shared_workbench")
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 var parsed:Variant=JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-catenary-basilica-r01.json")))
 var complete=false
 if parsed is Dictionary:
  row=parsed
  var raw:=FileAccess.get_file_as_bytes(dest.path_join("sheet-catenary-basilica-r01.play")).decompress(int(row.play.bytes),FileAccess.COMPRESSION_DEFLATE)
  var baseline:Dictionary=B.restore_plane(2,EXTENT,raw,row.play.sha256)
  if check(not baseline.has("error"),"native schema2 restore"):
   row.baseline=baseline
   row.cells=raw
   if check(change_scene_to_file("res://main.tscn")==OK,"native Workbench scene"):
    if await ready(false):complete=await run_proof()
 check(complete,"Catenary R01 witness complete")
 var result:Dictionary={"checks":checks,"failed":failures,"native_sha256":_native_sha256,"godot":Engine.get_version_info(),"source":"de8cf55b6b2c","source_plane_sha256":row.play.sha256,"extent":[2048,1024],"driver":RenderingServer.get_current_rendering_driver_name(),"observations":observations,"descended":saw_descend,"peak_y":peak_y}
 print("CATENARY_RESULT ",JSON.stringify(result))
 var f:=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(result,"  "))
 if is_instance_valid(current_scene):current_scene.queue_free()
 await process_frame
 await process_frame
 quit(0 if complete and failures.is_empty() else 1)
func ready(mechanical:bool)->bool:
 var deadline:=Time.get_ticks_msec()+90000
 while Time.get_ticks_msec()<deadline:
  await process_frame
  if not is_instance_valid(current_scene) or not is_instance_valid(current_scene.get("shared_workbench")):continue
  take(current_scene)
  if ui.busy() or ui.applied.is_empty():continue
  if not mechanical:return true
  if ctl!=null and ctl.active() and ui.breakable.awake and Setup_.extent_of(ui.applied)==EXTENT:return true
 return check(false,"native readiness timed out")
func photo(label:String,pos:Vector2,size:Vector2i)->void:
 if DisplayServer.get_name()=="headless":return
 ui.workspace_layout.set_collapsed(true)
 ui.set_camera(0)
 ui._set_view(pos,size)
 for i:int in 4:await RenderingServer.frame_post_draw
 check(root.get_texture().get_image().save_png(out.path_join(label+".png"))==OK,"capture "+label)
func advance_catenary(n:int)->bool:
 if host.paused and not check(ui.toggle_pause(),"native turns start"):return false
 var target:int=ctl.completed_intervals+n
 if not await until(func()->bool:return ctl.completed_intervals>=target or not ctl.active(),"native turns "+str(n)):return false
 if not check(ctl.active() and ctl.fault.is_empty(),"mechanical owner healthy"):return false
 if not host.paused and not check(ui.toggle_pause(),"native pause"):return false
 return check(ctl.settle_for_pause(),"published paused boundary")
func at(x:int,y:int)->int:return int(ctl.material._world.stored_material_at(x,y))
func bonds()->Dictionary:
 var ret={}
 for b:Dictionary in ctl.structures.inspect(Vector2i(948,224)).get("joins",[]):ret[b.id]=b.duplicate(true)
 return ret
func observe()->void:
 for body:Dictionary in ctl.material._frame.shards:
  if body.get("has_body",false) and int(body.structural)==2850:
   peak_y=maxf(peak_y,float(body.position_y))
   if float(body.position_y)>230:saw_descend=true
func snap(label:String)->Dictionary:
 var s:Dictionary={"label":label,"turn":ctl.completed_intervals,"ties":bonds(),"load":at(1016,228),"catch":at(1020,354),"lower_floor":at(1024,991),"loose":loose()}
 observations.append(s)
 print("CATENARY ",JSON.stringify(s))
 return s
func run_proof()->bool:
 var start:=Maps.make(row,ui._liquids.bridge.default_liquid_policy())
 var card:=row.duplicate()
 for k:String in ["cells","baseline","planes","play"]:card.erase(k)
 card.start_breakable=false
 start.map=card
 if not check(ui.ensure_strata().load_document(start,false),"native layered map admission / "+ui.message):return false
 if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"exact native extent"):return false
 ui._name.text="Catenary_Basilica_R01"
 ui.lighting.suggest(row.lighting)
 if not check(ui.save_setup(),"ordinary layered native save / "+ui.message):return false
 var saved:Dictionary=D.read_named("Catenary_Basilica_R01")
 if not check(saved.get("layered",false) and not saved.has("error"),"normal named native read"):return false
 if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==2,"byte exact play and two native join records"):return false
 var file:String=ProjectSettings.globalize_path(Setup_._path("Catenary_Basilica_R01"))
 if not check(DirAccess.copy_absolute(file,out.path_join("workbench-Catenary_Basilica_R01.json"))==OK,"editable named start preserved"):return false
 await photo("overview",Vector2.ZERO,EXTENT)
 if not check(ui.load_setup(),"ordinary native reopen / "+ui.message):return false
 if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"reopened extent"):return false
 if not check(ui.breakable.want(true),"switch to native Breakable owner"):return false
 if not await ready(true):return false
 ctl.turn_finished.connect(observe)
 if not await advance_catenary(16):return false
 var initial:=snap("held")
 if not check(initial.load==62 and initial.catch==1 and initial.lower_floor==1 and initial.ties.has("TieWest") and initial.ties.has("TieEast") and initial.ties.TieWest.active and initial.ties.TieEast.active and initial.loose==0,"actual two-tie load held independently"):return false
 await photo("tension-held",Vector2(740,32),Vector2i(640,400))
 if not check(ctl.structures.cut_at(Vector2i(948,156),2),"ordinary cut west tie"):return false
 if not await advance_catenary(20):return false
 var one:=snap("west-cut")
 if not check(not one.ties.TieWest.active and one.ties.TieEast.active and one.load==62 and one.loose==0,"one remaining tie retains load"):return false
 if not check(ctl.structures.cut_at(Vector2i(1080,156),2),"ordinary cut east tie"):return false
 if not await advance_catenary(50):return false
 var both:=snap("both-cut")
 if not check(not both.ties.TieEast.active and both.load==0 and saw_descend and both.catch==1 and both.lower_floor==1,"load releases and descends; protected catch and corridor stay in place"):return false
 await photo("tension-released",Vector2(740,32),Vector2i(640,400))
 if not check(ui.breakable.again(),"Again ordinary authored reset"):return false
 if not await ready(true):return false
 var reset:=snap("reset")
 return check(reset.load==62 and reset.ties.TieWest.active and reset.ties.TieEast.active and reset.loose==0,"Again restores both supports and load")

