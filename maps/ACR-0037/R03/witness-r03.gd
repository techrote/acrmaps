extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const EXT:=Vector2i(2048,1024)
const IDS=["scripted","effects","background"]
var host:Variant
var wb:Variant
var rows:Array=[]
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
 printerr("THALASSIC_R03_FAIL ",msg);quit(2)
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
func rear()->Dictionary:
 var ret:Dictionary={}
 for id in IDS:
  var b:PackedByteArray=wb.ensure_strata().layer_owner.layer_materials(id)
  if b.size()!=EXT.x*EXT.y:return {}
  ret[id]=b
 return ret
func mat(a:PackedByteArray,x:int,y:int)->int:
 var i:=(y*EXT.x+x)*3;return int(a[i])+256*int(a[i+1])
func sample(label:String,points:Array)->Dictionary:
 var a:PackedByteArray=await bytes_play()
 if a.size()!=EXT.x*EXT.y*3:return {}
 var row:Dictionary={"label":label,"tick":tick(),"left":{},"right":{},"raw_sha256":G.digest(a)}
 for k in ["left","right"]:
  var center:int=550 if k=="left" else 1450
  var stock:=0;var live:=0;var wood:=0;var material_id_11:=0;var max_y:=0
  for point in points:stock+=int(mat(a,center+int(point[0]),int(point[1]))==7)
  for y in range(452,810):
   for x in range(center-150,center+151):
    var m:=mat(a,x,y)
    if m==193:live+=1;max_y=maxi(y,max_y)
    if m==7:wood+=1
    if m==11:material_id_11+=1
  row[k]={"root_stock":stock,"live":live,"wood":wood,"material_id_11":material_id_11,"max_live_y":max_y}
 rows.append(row);print("THALASSIC_R03_ARM ",JSON.stringify(row));return row
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:fail("arguments");return
 var data:String=args[0];var out:String=args[1]
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if DisplayServer.get_name()!="headless" or not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("isolation");return
 root.size=Vector2i(1440,900);set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host;wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial Workbench");return
 var row:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-thalassic-crown-r03.json")))
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("receipt-static.json")))
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-thalassic-crown-r03.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var base:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if base.has("error"):fail("source baseline");return
 row.baseline=base
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("layered load");return
 var first:PackedByteArray=await bytes_play()
 var layers:=rear()
 if first!=raw or layers.size()!=3:fail("exact initial");return
 wb._name.text="Thalassic_Crown_R03";wb.lighting.suggest(row.lighting)
 if not wb.save_setup():fail("ordinary save");return
 var a:=await sample("initial",spec.root_points)
 if not await steps(128):fail("grow");return
 var b:=await sample("before cut",spec.root_points)
 var edits:=PackedInt32Array()
 for point in spec.root_points:edits.append_array(PackedInt32Array([550+int(point[0]),int(point[1]),0]))
 if not wb.paint_editor.commit_cells(edits,"Remove left native root host") or not await wait_until(idle):fail("root cut");return
 var c:=await sample("direct host edit",spec.root_points)
 if not await steps(128):fail("first post cut");return
 var d:=await sample("post cut 128",spec.root_points)
 if not await steps(128):fail("second post cut");return
 var e:=await sample("post cut 256",spec.root_points)
 wb._name.text="Thalassic_Crown_R03"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reset:PackedByteArray=await bytes_play();var rear_reset:=rear()
 var pass_ok:bool=a.left.live==1 and a.right.live==1 and a.left.root_stock==spec.root_cells_each and a.right.root_stock==spec.root_cells_each and b.left.live>20 and b.right.live>20 and b.left.root_stock==spec.root_cells_each and b.right.root_stock==spec.root_cells_each and c.left.root_stock==0 and c.right.root_stock==spec.root_cells_each and e.left.live==0 and e.right.live>20 and e.right.root_stock==spec.root_cells_each and reset==first and rear_reset==layers
 var f:=FileAccess.open(out.path_join("receipt-native-r03.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":pass_ok,"rows":rows,"source_plane_sha256":G.digest(first),"reopen_sha256":G.digest(reset),"native_bytes":first.size(),"full_reopen_equal":reset==first,"full_rear_reopen_equal":rear_reset==layers,"renderer":DisplayServer.get_name()}, "  "))
 f.close();host.queue_free();await process_frame;quit(0 if pass_ok else 3)

