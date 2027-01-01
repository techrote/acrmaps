extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const EXT:=Vector2i(2048,1024)
var host:Variant
var wb:Variant
var out:String
var data:String
var render:bool
var rows:Array=[]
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
 printerr("CATENARY_R03_FAIL ",msg);quit(2)
func tick()->int:return int(host.latest_snapshot.tick_index)
func steps(n:int)->bool:
 for i in n:
  var before:int=tick()
  if not wb.step_once() or not await wait_until(func()->bool:return idle() and tick()>before):return false
 return true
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
func picture(name:String,view:Rect2i)->bool:
 if not render:return true
 wb.set_camera(0)
 wb._set_view(Vector2(view.position),view.size)
 for i in 5:
  await process_frame
  await RenderingServer.frame_post_draw
 var im:=root.get_texture().get_image()
 if im==null or im.is_empty():return false
 var content:Rect2=host.view_content_rect()
 var xf:Transform2D=host._world_view_screen_transform()
 var a:=xf*content.position;var b:=xf*content.end
 var crop:=Rect2i(Vector2i(a.round()),Vector2i((b-a).round())).intersection(Rect2i(Vector2i.ZERO,im.get_size()))
 return crop.has_area() and im.get_region(crop).save_png(out.path_join(name+".png"))==OK
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const IDS=["scripted","effects","background"]
const ZONES=[[640,210,761,301],[1285,219,1406,310],[640,376,761,467],[1285,391,1406,482]]
var records:Dictionary={}
func load_recipe(folder:String,revision:String)->Dictionary:
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-catenary-basilica-"+revision+".json")))
 if not row is Dictionary:return {}
 var raw:=FileAccess.get_file_as_bytes(folder.path_join("sheet-catenary-basilica-"+revision+".play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):return {}
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var rec:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(rec,false) or not await wait_until(idle):return {}
 return {"source":row,"raw":raw,"document":rec.document}
func layers()->Dictionary:
 var result:Dictionary={}
 for id in IDS:
  var owner:Variant=wb.ensure_strata().layer_owner
  var a:PackedByteArray=owner.layer_materials(id)
  if a.size()!=EXT.x*EXT.y:return {}
  result[id]=a
 return result
func validate_document(expected:Dictionary)->bool:
 var actual:Dictionary=wb.ensure_strata().document()
 for id in IDS:
  if Document.plane(actual,id).rectangles!=Document.plane(expected,id).rectangles:return false
 return true
func compare_layers(before:Dictionary,after:Dictionary)->Dictionary:
 var result:Dictionary={}
 var expected:Dictionary={"scripted":30136,"effects":0,"background":0}
 for id in IDS:
  var a:PackedByteArray=before[id]
  var b:PackedByteArray=after[id]
  var count:=0
  var hits:Array=[0,0,0,0]
  for i in a.size():
   if a[i]==b[i]:continue
   var x:=i%EXT.x
   var y:=i/EXT.x
   var located:=false
   for k in ZONES.size():
    var z:Array=ZONES[k]
    if x>=z[0] and x<z[2] and y>=z[1] and y<z[3]:
     hits[k]+=1;located=true;break
   if not located:return {}
   count+=1
  if count!=expected[id]:return {}
  result[id]={"parent_sha256":G.digest(a),"candidate_sha256":G.digest(b),"actual_native_material_id_changes":count,"by_corner":hits}
 return result

func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<3:fail("arguments");return
 data=args[0];out=args[1];var parent:String=args[2];render=DisplayServer.get_name()!="headless"
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("Isolated profile required");return
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host
 wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial Workbench");return
 var p:Dictionary=await load_recipe(parent,"r02")
 if p.is_empty():fail("R02 load");return
 var play_parent:PackedByteArray=await bytes_play()
 var rear_parent:Dictionary=layers()
 if rear_parent.is_empty() or play_parent!=p.raw or not validate_document(p.document):fail("R02 native identity");return
 wb.lighting.suggest(p.source.lighting);wb.workspace_layout.set_collapsed(true)
 if not await picture("parent-detail",Rect2i(600,180,830,330)):fail("parent frame");return
 var q:Dictionary=await load_recipe(data,"r03")
 if q.is_empty():fail("R03 load");return
 var play_candidate:PackedByteArray=await bytes_play()
 var rear_candidate:Dictionary=layers()
 if rear_candidate.is_empty() or play_candidate!=q.raw or play_candidate!=play_parent or not validate_document(q.document):fail("R03 native identity");return
 var diff:Dictionary=compare_layers(rear_parent,rear_candidate)
 if diff.is_empty():fail("native rear changes escaped verified donor zones or differ from expected");return
 wb._name.text="Catenary_Basilica_R03";wb.lighting.suggest(q.source.lighting);wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var named:Dictionary=Document.read_named("Catenary_Basilica_R03")
 if named.has("error") or not named.get("layered",false) or named.setup.structures.joins.size()!=2 or named.document.presentation.lights.size()!=12 or not named.setup.actors.is_empty():fail("saved actors, ties and lights");return
 if named.baseline.cells!=play_parent:fail("saved exact Play");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Catenary_Basilica_R03"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Catenary_Basilica_R03.json"))!=OK:fail("copy native save");return
 if not await picture("overview",Rect2i(0,0,2048,1024)) or not await picture("detail",Rect2i(600,180,830,330)) or not await picture("mid-detail",Rect2i(610,175,190,330)):fail("candidate frames");return
 wb._name.text="Catenary_Basilica_R03"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reset:PackedByteArray=await bytes_play()
 var rear_reset:Dictionary=layers()
 var passed:bool=reset==play_parent and rear_reset==rear_candidate and validate_document(q.document)
 for id in IDS:diff[id]["reopen_sha256"]=G.digest(rear_reset.get(id,PackedByteArray()))
 var f:=FileAccess.open(out.path_join("receipt-native-r03.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"parent_play_sha256":G.digest(play_parent),"candidate_play_sha256":G.digest(play_candidate),"reopen_sha256":G.digest(reset),"native_bytes":reset.size(),"full_play_reopen_equal":reset==play_parent,"all_rear_native_materials_reopen_equal":rear_reset==rear_candidate,"layer_receipts":diff,"full_play_preserved":true,"no_physics_step":true}, "  "))
 f.close();print("CATENARY_R03_REPORT ",JSON.stringify(diff));host.queue_free();await process_frame;quit(0 if passed else 3)


