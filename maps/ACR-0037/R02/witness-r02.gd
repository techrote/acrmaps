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
var parent_planes:Dictionary={}
var rows:Array=[]
const WET:=Rect2i(670,900,101,112)
const SEALED:=Rect2i(1630,970,101,42)
func tick()->int:return int(host.latest_snapshot.tick_index)
func steps(n:int)->bool:
 for i in n:
  var before:int=tick()
  if not wb.step_once() or not await wait_until(func()->bool:return idle() and tick()>before):return false
 return true
func water_at(a:PackedByteArray,x:int,y:int)->bool:
 var at:=(y*EXT.x+x)*3
 return a[at]==3 and a[at+1]==0
func observe(label:String,shape:Array)->Dictionary:
 var a:PackedByteArray=await bytes_play()
 var prior:PackedByteArray=parent_planes.get(tick(),PackedByteArray())
 if a.size()!=EXT.x*EXT.y*3 or prior.size()!=a.size():return {}
 var wet:=0;var sealed:=0;var count:=0;var parent_count:=0
 var outside_diff:=0;var outside_solid_diff:=0;var boundary_water:=0
 for point in shape:
  wet+=int(water_at(a,720+int(point[0]),990+int(point[1])))
  sealed+=int(water_at(a,1680+int(point[0]),990+int(point[1])))
 for y in range(EXT.y):
  for x in range(EXT.x):
   var i:=(y*EXT.x+x)*3
   var v:=int(a[i])+256*int(a[i+1]);var old:=int(prior[i])+256*int(prior[i+1])
   count+=int(v==3);parent_count+=int(old==3)
   if v==3 and (x<12 or x>=EXT.x-12 or y>=1016):boundary_water+=1
   if not WET.has_point(Vector2i(x,y)) and not SEALED.has_point(Vector2i(x,y)) and (a[i]!=prior[i] or a[i+1]!=prior[i+1] or a[i+2]!=prior[i+2]):
    outside_diff+=1
    if v not in [0,3] or old not in [0,3]:outside_solid_diff+=1
 var row={"label":label,"tick":tick(),"wet_hollow_water":wet,"sealed_hollow_water":sealed,"global_water_cells":count,"matched_parent_water_cells":parent_count,"outside_zone_differences":outside_diff,"outside_non_water_empty_differences":outside_solid_diff,"outer_boundary_water":boundary_water,"actual_plane_sha256":G.digest(a),"matched_parent_plane_sha256":G.digest(prior)}
 rows.append(row);print("THALASSIC_R02_FLOW ",JSON.stringify(row));return row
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
 printerr("THALASSIC_R02_FAIL ",msg);quit(2)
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
 if args.size()<3:fail("arguments");return
 var data:String=args[0];var out:String=args[1];var parent:String=args[2]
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-thalassic-crown-r02.json")))
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-thalassic-crown-r02.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if raw.size()!=EXT.x*EXT.y*3 or G.digest(raw)!=row.play.sha256:fail("source bytes");return
 var old:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(parent.path_join("sheet-thalassic-crown-r01.json")))
 var parent_raw:=FileAccess.get_file_as_bytes(parent.path_join("sheet-thalassic-crown-r01.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if G.digest(parent_raw)!="d3dc52b4e7eba23a7cd98a23f4b7341e07ddd88d6dd8e458787410ec929941c2":fail("exact parent");return
 var old_base:=B.restore_plane(2,EXT,parent_raw,old.play.sha256)
 if old_base.has("error"):fail("parent baseline");return
 old.baseline=old_base
 var parent_bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var parent_doc:=Maps.make(old,parent_bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(parent_doc,false) or not await wait_until(idle):fail("native parent load");return
 var parent_start:PackedByteArray=await bytes_play()
 if parent_start!=parent_raw:fail("parent raw identity");return
 parent_planes[tick()]=parent_start
 for n in [16,32,48]:
  if not await steps(n):fail("matched parent steps");return
  var first:PackedByteArray=await bytes_play()
  if first.size()!=parent_raw.size():fail("matched parent capture");return
  parent_planes[tick()]=first
 print("THALASSIC_R02_MATCHED_PARENT ",parent_planes.keys())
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
 var water_count:=0
 var surface_width:=0
 for at in range(0,initial.size(),3):
  if initial[at]==3 and initial[at+1]==0:water_count+=1
 for x in range(30,2018):
  var at:=(844*EXT.x+x)*3
  if initial[at]==3 and initial[at+1]==0:surface_width+=1
 if water_count!=210304 or surface_width!=1988:fail("native water source count");return
 if initial!=raw or layers.size()!=3:fail("native source identity");return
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
 wb._name.text="Thalassic_Crown_R02"
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var named:Dictionary=Document.read_named("Thalassic_Crown_R02")
 if named.has("error") or not named.get("layered",false) or not named.setup.actors.is_empty() or named.document.presentation.lights.size()!=8 or named.baseline.cells!=raw:fail("saved identity");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Thalassic_Crown_R02"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Thalassic_Crown_R02.json"))!=OK:fail("save copy");return
 var static_receipt:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("receipt-static.json")))
 var shape:Array=static_receipt.cavity_shape_points
 var first:=await observe("initial dry hollows",shape)
 if first.is_empty() or first.wet_hollow_water!=0 or first.sealed_hollow_water!=0 or first.outside_zone_differences!=0 or first.global_water_cells!=210304:fail("initial motion custody");return
 for i in [16,32,48]:
  if not await steps(i):fail("candidate native steps");return
  var record:=await observe("native tide",shape)
  if record.is_empty() or record.sealed_hollow_water!=0 or record.outer_boundary_water!=0 or record.outside_non_water_empty_differences!=0:fail("native sealed/boundary/terrain guard "+str(record));return
 if rows[-1].wet_hollow_water<=0:fail("no real cavity arrival");return
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reopened:PackedByteArray=await bytes_play();var again:=rear()
 var passed:=reopened==raw and again==layers
 for id in IDS:
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:passed=false
 var f:=FileAccess.open(out.path_join("receipt-native.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"native_workers":2,"actual_steps":96,"matched_parent_ticks":parent_planes.keys(),"flow_rows":rows,"native_flow_only_no_mass_claim":true,"source_raw_sha256":G.digest(initial),"full_native_bytes":reopened.size(),"full_play_reopen_exact":reopened==raw,"rear_reopen_exact":again==layers,"rear_base_exact_to_source":true,"rear_sha256":hashes,"rectangles":counts,"native_rectangles_exact":passed,"lights":named.document.presentation.lights.size(),"actors":named.setup.actors.size(),"native_water_cells":water_count,"native_continuous_surface_width":surface_width,"no_route_claim":true},"  "))
 f.close();print("THALASSIC_R02_PASSED ",passed," ",JSON.stringify(counts));host.queue_free();await process_frame;quit(0 if passed else 3)



