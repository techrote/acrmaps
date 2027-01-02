extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const Finish=preload("res://scripts/material_finish.gd")
const EXT:=Vector2i(2048,1024)
const IDS=["scripted","effects","background"]
var host:Variant
var wb:Variant
func _initialize()->void:
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 run.call_deferred()
func idle()->bool:
 return is_instance_valid(host) and host.latest_snapshot!=null and host.latest_snapshot.paused and host.paused and wb!=null and not wb.applied.is_empty() and not wb.busy(true) and not wb.step_pending and not host.simulation_worker.paint_state().busy
func wait_until(pred:Callable,ms:int=90000)->bool:
 var till:=Time.get_ticks_msec()+ms
 while Time.get_ticks_msec()<till:
  if pred.call():return true
  if host!=null and host.simulation_worker.has_failed():break
  await process_frame
 return pred.call()
func fail(msg:String)->void:
 printerr("CARMINE_ANCESTOR_R01_FAIL ",msg);quit(2)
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
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:fail("arguments");return
 var data:String=args[0];var out:String=args[1]
 if DisplayServer.get_name()!="headless":fail("headless witness only");return
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("isolation");return
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host;wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial workbench");return
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-carmine-fold-r01.json")))
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-carmine-fold-r01.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if raw.size()!=EXT.x*EXT.y*3 or G.digest(raw)!=row.play.sha256:fail("source bytes");return
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail("baseline");return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 var counts:Dictionary={}
 for id in IDS:
  var expected:Array=row.planes[id].map(func(r:Array)->Array:return Array(PackedInt32Array(r)))
  for rect in expected:
   if not Finish.valid_value(int(rect[4])):fail("finish "+id);return
  if Document.plane(doc.document,id).rectangles!=expected:fail("canonical lost rectangles "+id);return
  counts[id]=expected.size()
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("native layered load");return
 var initial:PackedByteArray=await bytes_play()
 var layers:=rear()
 if initial!=raw or layers.size()!=3:fail("native source identity");return
 var observed:=0
 var native_surface:=0
 for at in range(0,initial.size(),3):
  if initial[at]==3 and initial[at+1]==0:observed+=1
 for x in range(EXT.x):
  var at:=(912*EXT.x+x)*3
  if initial[at]==3 and initial[at+1]==0:native_surface+=1
 if observed!=15236 or native_surface!=362:fail("native water identity");return

 var hashes:Dictionary={}
 for id in IDS:
  var b:PackedByteArray=layers[id]
  var expected:=PackedByteArray()
  expected.resize(EXT.x*EXT.y)
  for rect in row.planes[id]:
   var patch:=PackedByteArray()
   patch.resize(int(rect[2]));patch.fill(int(rect[4])&255)
   for y in range(int(rect[1]),int(rect[1])+int(rect[3])):
    var at:=y*EXT.x+int(rect[0])
    for x in range(patch.size()):expected[at+x]=patch[x]
  if b!=expected:fail("source rear exact "+id);return
  hashes[id]=G.digest(b)
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:fail("loaded authored identity "+id);return
 wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true)
 wb._name.text="Carmine_Fold_R01"
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var named:Dictionary=Document.read_named("Carmine_Fold_R01")
 if named.has("error") or not named.get("layered",false) or not named.setup.actors.is_empty() or named.document.presentation.lights.size()!=6 or named.baseline.cells!=raw:fail("saved identity");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Carmine_Fold_R01"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Carmine_Fold_R01.json"))!=OK:fail("save copy");return
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reopened:PackedByteArray=await bytes_play();var again:=rear()
 var passed:=reopened==raw and again==layers
 for id in IDS:
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:passed=false
 var f:=FileAccess.open(out.path_join("receipt-native.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"runtime_source":"122e011916072f9d6ba2db3342da888a02a69f45","current_admitted_source":"1a0cf79f7e2fdfb38128436b532822f3336f4812","native_current_qualification_pending":true,"native_water_cells":observed,"native_water_surface_width":native_surface,"renderer":DisplayServer.get_name(),"native_workers":2,"actual_steps":0,"source_raw_sha256":G.digest(initial),"full_native_bytes":reopened.size(),"full_play_reopen_exact":reopened==raw,"rear_reopen_exact":again==layers,"rear_base_exact_to_source":true,"rear_sha256":hashes,"rectangles":counts,"native_rectangles_exact":passed,"lights":named.document.presentation.lights.size(),"actors":named.setup.actors.size(),"no_route_claim":true},"  "))
 f.close();print("CARMINE_ANCESTOR_R01_PASSED ",passed," ",JSON.stringify(counts));host.queue_free();await process_frame;quit(0 if passed else 3)

