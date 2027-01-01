extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const EXT:=Vector2i(2048,1024)
const ZONE:=Rect2i(510,806,130,57)
const IDS=["scripted","effects","background"]
var host:Variant
var wb:Variant
var out:String
func _initialize()->void:
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 run.call_deferred()
func idle()->bool:
 return is_instance_valid(host) and host.latest_snapshot!=null and host.latest_snapshot.paused and host.paused and wb!=null and not wb.applied.is_empty() and not wb.busy(true) and not wb.step_pending and not host.simulation_worker.paint_state().busy
func wait_until(pred:Callable,ms:int=45000)->bool:
 var till:=Time.get_ticks_msec()+ms
 while Time.get_ticks_msec()<till:
  if pred.call():return true
  if host!=null and host.simulation_worker.has_failed():break
  await process_frame
 return pred.call()
func fail(msg:String)->void:
 printerr("CATENARY_R06_FAIL ",msg);quit(2)
func bytes_play()->PackedByteArray:
 var q:Dictionary=host.simulation_worker.material_capture_request(int(host.latest_snapshot.render_world_generation),EXT.x*EXT.y*B.STRIDE)
 if not q.get("ok",false):return PackedByteArray()
 var t:=int(q.token)
 if not await wait_until(func()->bool:return not host.simulation_worker.material_capture_poll(t).is_empty()):
  host.simulation_worker.material_capture_cancel(t);return PackedByteArray()
 var r:Dictionary=host.simulation_worker.material_capture_poll(t)
 host.simulation_worker.material_capture_finish(t,false)
 if not r.get("ok",false) or (r.cells as PackedByteArray).size()!=EXT.x*EXT.y*B.STRIDE or G.digest(r.cells)!=r.sha256:return PackedByteArray()
 return r.cells
func rear()->Dictionary:
 var ret:Dictionary={}
 for id in IDS:
  var b:PackedByteArray=wb.ensure_strata().layer_owner.layer_materials(id)
  if b.size()!=EXT.x*EXT.y:return {}
  ret[id]=b
 return ret
func read_raw(folder:String,rev:String)->PackedByteArray:
 return FileAccess.get_file_as_bytes(folder.path_join("sheet-catenary-basilica-"+rev+".play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
func doc_for(folder:String,rev:String,raw:PackedByteArray)->Dictionary:
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-catenary-basilica-"+rev+".json")))
 if not row is Dictionary:return {}
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):return {}
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 return Maps.make(row,bridge.default_liquid_policy())
func layer_change(a:PackedByteArray,b:PackedByteArray)->int:
 if a.size()!=EXT.x*EXT.y or b.size()!=a.size():return -1
 if a.slice(0,EXT.x*ZONE.position.y)!=b.slice(0,EXT.x*ZONE.position.y):return -1
 if a.slice(EXT.x*ZONE.end.y)!=b.slice(EXT.x*ZONE.end.y):return -1
 var changed:=0
 for y in range(ZONE.position.y,ZONE.end.y):
  var i:=y*EXT.x
  if a.slice(i,i+ZONE.position.x)!=b.slice(i,i+ZONE.position.x):return -1
  if a.slice(i+ZONE.end.x,i+EXT.x)!=b.slice(i+ZONE.end.x,i+EXT.x):return -1
  for x in range(ZONE.position.x,ZONE.end.x):
   if a[i+x]!=b[i+x]:changed+=1
 return changed
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<3:fail("arguments");return
 var data:String=args[0];out=args[1];var parent:String=args[2]
 if DisplayServer.get_name()!="headless":fail("headless witness only");return
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("isolated profile required");return
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host;wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial Workbench");return
 var raw:=read_raw(data,"r06");var prior:=read_raw(parent,"r05")
 if raw!=prior or G.digest(raw)!="1c3a182414b3730eba13a0341048614c96c597381af9e96fae0db30a4feb7e88":fail("exact parent Play");return
 var parent_doc:=doc_for(parent,"r05",prior)
 if parent_doc.is_empty() or not wb.ensure_strata().load_document(parent_doc,false) or not await wait_until(idle):fail("ordinary parent layered load");return
 var parent_play:PackedByteArray=await bytes_play()
 var parent_rear:=rear()
 if parent_play!=raw or parent_rear.size()!=3:fail("parent native data");return
 var doc:=doc_for(data,"r06",raw)
 if doc.is_empty() or not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("ordinary candidate layered load");return
 var initial:PackedByteArray=await bytes_play()
 var layers:=rear()
 if initial!=raw or layers.size()!=3:fail("candidate native data");return
 var changes:Dictionary={}
 var hashes:Dictionary={}
 for id in IDS:
  var a:PackedByteArray=parent_rear[id];var b:PackedByteArray=layers[id]
  changes[id]=layer_change(a,b)
  hashes[id]=G.digest(b)
  if changes[id]<0 or (id=="effects" and changes[id]!=0) or (id!="effects" and changes[id]<=0):fail("bounded layer divergence "+id);return
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:fail("actual rectangle identity "+id);return
 var recipe:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-catenary-basilica-r06.json")))
 wb.lighting.suggest(recipe.lighting);wb.workspace_layout.set_collapsed(true)
 wb._name.text="Catenary_Basilica_R06"
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var named:Dictionary=Document.read_named("Catenary_Basilica_R06")
 if named.has("error") or not named.get("layered",false) or named.setup.structures.joins.size()!=2 or named.document.presentation.lights.size()!=12 or not named.setup.actors.is_empty() or named.baseline.cells!=raw:fail("ordinary save identities");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Catenary_Basilica_R06"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Catenary_Basilica_R06.json"))!=OK:fail("copy named save");return
 # Reopen after switching to the actual old parent, so a stale layer cannot pass.
 if not wb.ensure_strata().load_document(parent_doc,false) or not await wait_until(idle):fail("reload parent control");return
 if rear()!=parent_rear:fail("parent restore control");return
 wb._name.text="Catenary_Basilica_R06"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reopened:PackedByteArray=await bytes_play()
 var again:=rear()
 var passed:=reopened==raw and again==layers
 for id in IDS:
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:passed=false
 var f:=FileAccess.open(out.path_join("receipt-native-r06.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"native_workers":2,"actual_steps":0,"source_raw_sha256":G.digest(initial),"full_native_bytes":reopened.size(),"full_play_reopen_exact":reopened==raw,"rear_reopen_exact":again==layers,"bounded_rear_base_changes":changes,"rear_sha256":hashes,"parent_restore_control":true,"preserved_structure_join_count":named.setup.structures.joins.size(),"preserved_lights":named.document.presentation.lights.size(),"actors":named.setup.actors.size(),"native_rectangles_exact":passed,"no_new_route_claim":true},"  "))
 f.close();print("CATENARY_R06_PASSED ",passed," ",JSON.stringify(changes));host.queue_free();await process_frame;quit(0 if passed else 3)
