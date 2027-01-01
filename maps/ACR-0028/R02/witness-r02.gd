extends "res://tests/test_workbench_worlds.gd"
const B=preload("res://scripts/workbench_material_baseline.gd")
const D=preload("res://scripts/depth/workbench_layer_document.gd")
const EXTENT=Vector2i(2048,1024)
class SpanHost extends "res://scripts/main.gd":
 var drive=false
 var accepted=0
 func _publish_workbench_keyboard()->void:
  if not drive or paused or physical_actor_session==null or shared_workbench==null:return
  var action:Dictionary={"move":Vector2.RIGHT,"aim":Vector2.RIGHT,"effort":1.0,"trim":0.0,"primary":false,"secondary":false,"auxiliary":false}
  if physical_actor_session.submit_workbench_action(shared_workbench.pilot_id(),action,{"q":false,"e":false,"s":false,"boost":false},false): accepted+=1
var dest:String
var out:String
var row:Dictionary
var receipts:Array=[]
func run()->void:
 root.size=Vector2i(1600,900)
 var args=OS.get_cmdline_user_args()
 dest=args[0];out=args[1]
 set_meta("cybersand_feature","shared_workbench")
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 var complete=false
 host=load("res://main.tscn").instantiate()
 host.set_script(SpanHost)
 root.add_child(host)
 current_scene=host
 if await ready():complete=await proof()
 check(complete,"R02 proof complete")
 var result:Dictionary={"checks":checks,"failed":failures,"source":"de8cf55b6b2c","dll_sha256":_native_sha256,"driver":RenderingServer.get_current_rendering_driver_name(),"godot":Engine.get_version_info(),"observations":receipts}
 print("SPAN_RESULT ",JSON.stringify(result))
 var f=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(result,"  "))
 if is_instance_valid(current_scene):current_scene.queue_free()
 await process_frame
 await process_frame
 quit(0 if complete and failures.is_empty() else 1)
func ready()->bool:
 var deadline=Time.get_ticks_msec()+90000
 while Time.get_ticks_msec()<deadline:
  await process_frame
  if is_instance_valid(current_scene) and is_instance_valid(current_scene.get("shared_workbench")):
   take(current_scene)
   if not ui.busy() and not ui.applied.is_empty():return true
 return check(false,"native readiness timeout")
func parse(rev:String)->Dictionary:
 var p="sheet-catenary-basilica-"+rev
 var d:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(dest.path_join(p+".json")))
 var bytes=FileAccess.get_file_as_bytes(dest.path_join(p+".play")).decompress(int(d.play.bytes),FileAccess.COMPRESSION_DEFLATE)
 d.baseline=B.restore_plane(2,EXTENT,bytes,d.play.sha256)
 d.cells=bytes
 return d
func install(rev:String,with_actor:bool)->bool:
 row=parse(rev)
 if not check(not row.baseline.has("error"),"native schema2 "+rev):return false
 if with_actor:row.actors=[{"model":"acrobat","x":785,"y":536}]
 var start=Maps.make(row,ui._liquids.bridge.default_liquid_policy())
 var card=row.duplicate()
 for key:String in ["cells","baseline","planes","play"]:card.erase(key)
 card.start_breakable=false
 start.map=card
 if not check(ui.ensure_strata().load_document(start,false),"native layered map admission "+rev+" "+ui.message):return false
 if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXTENT,"exact native extent"):return false
 return await ready()
func photo(label:String,pos:Vector2,size:Vector2i)->void:
 if DisplayServer.get_name()=="headless":return
 ui.workspace_layout.set_collapsed(true);ui.set_camera(0);ui._set_view(pos,size)
 for i:int in 4:await RenderingServer.frame_post_draw
 check(root.get_texture().get_image().save_png(out.path_join(label+".png"))==OK,"capture "+label)
func proof()->bool:
 if not await install("r02",false):return false
 ui._name.text="Catenary_Basilica_R02"
 ui.lighting.suggest(row.lighting)
 if not check(ui.save_setup(),"ordinary layered native save "+ui.message):return false
 var saved:Dictionary=D.read_named("Catenary_Basilica_R02")
 if not check(saved.get("layered",false) and not saved.has("error"),"normal named native read"):return false
 if not check(saved.baseline.sha256==row.play.sha256 and saved.baseline.cells==row.cells and saved.setup.actors.is_empty() and saved.setup.structures.joins.size()==2,"byte exact native Play, no authored route or actors, unchanged ties"):return false
 var doc:Dictionary=saved.document
 if not check(doc.presentation.lights.size()==12,"12 authored real lights"):return false
 var file:String=ProjectSettings.globalize_path(Setup_._path("Catenary_Basilica_R02"))
 if not check(DirAccess.copy_absolute(file,out.path_join("workbench-Catenary_Basilica_R02.json"))==OK,"editable named start preserved"):return false
 if not check(ui.load_setup(),"ordinary native reopen"):return false
 if not await ready():return false
 await photo("overview",Vector2.ZERO,EXTENT)
 await photo("inspection-span",Vector2(664,398),Vector2i(790,340))
 # Only one local geometry witness with a temporary native actor, not an authored route.
 # Separate parent control with same source and input must fall through the missing bridge.
 if DisplayServer.get_name()!="headless":return true
 for rev:String in ["r01","r02"]:
  if not await install(rev,true):return false
  if not check(ui.select_instance(1) and ui.pilot_instance(1),"temporary native acrobat pilot "+rev):return false
  if not await until(func()->bool:return host.physical_actor_session!=null,"native actor session"):return false
  var t0:int=host.physical_actor_session.tick
  host.drive=true
  if not check(ui.toggle_pause(),"resume actor fixture"):return false
  var p=Vector2.ZERO;var max_x=0.0;var max_y=0.0;var high_cross=false;var trace:Array=[];var last=-1
  var deadline=Time.get_ticks_msec()+80000
  while Time.get_ticks_msec()<deadline:
   await process_frame
   var t:int=host.physical_actor_session.tick-t0
   if t==last:continue
   last=t
   var state:Dictionary=ui.body_state(1)
   if state.is_empty():continue
   p=state.position
   max_x=maxf(max_x,p.x);max_y=maxf(max_y,p.y)
   if t%30==0:trace.append([t,p.x,p.y])
   if p.x>1250 and p.y<554:high_cross=true;break
   if p.y>595 or t>480:break
  host.drive=false
  var accepted:int=host.accepted
  if not host.paused:ui.toggle_pause()
  if not await ready():return false
  var receipt={"revision":rev,"end":[p.x,p.y],"tick":last,"max_x":max_x,"max_y":max_y,"high_cross":high_cross,"accepted_commands":accepted,"samples":trace}
  receipts.append(receipt)
  print("SPAN_ACTOR ",JSON.stringify(receipt))
  if not check(accepted>4 and (high_cross if rev=="r02" else not high_cross and max_y>595),"matched actual actor contrast "+rev):return false
 return true
