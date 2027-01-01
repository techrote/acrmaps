extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const EXT:=Vector2i(1536,768)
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
 printerr("SILT_R19_FAIL ",msg);quit(2)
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
func rear()->Array:
 var result:Array=[]
 for layer in ["scripted","background","effects"]:
  for roi in [Rect2i(1074,430,64,64),Rect2i(1130,418,64,64),Rect2i(1182,428,64,64),Rect2i(1180,470,64,64)]:
   var x:Dictionary=wb.strata.layer_owner.capture_region(layer,roi)
   var a:PackedInt32Array=x.get("materials",PackedInt32Array())
   if a.size()!=4096:return []
   result.append(G.digest(a.to_byte_array()))
 return result
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:fail("arguments");return
 data=args[0];out=args[1];render=DisplayServer.get_name()!="headless"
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
 var prior0:=PackedByteArray()
 var prior32:=PackedByteArray()
 var prior_rear:Array=[]
 for revision:String in ["18","19"]:
  var folder:=data.path_join("R"+revision)
  var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-siltcrown-r"+revision+".json")))
  if not row is Dictionary:fail("recipe");return
  var raw:=FileAccess.get_file_as_bytes(folder.path_join("sheet-siltcrown-r"+revision+".play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
  var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
  if baseline.has("error"):fail(str(baseline));return
  row.baseline=baseline
  var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
  if bridge==null:fail("bridge");return
  var doc:=Maps.make(row,bridge.default_liquid_policy())
  if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("layered load R"+revision+" "+str(wb.message));return
  wb._name.text="Silt-Crown-v"+revision
  wb.lighting.suggest(row.lighting)
  wb.workspace_layout.set_collapsed(true)
  if not wb.save_setup():fail("ordinary save "+str(wb.message));return
  var initial:PackedByteArray=await bytes_play()
  var rear0:=rear()
  if initial!=raw or rear0.size()!=12:fail("full native Play or rear readback");return
  # Both same-camera views are native framebuffer crops, no overlays.
  if not await picture("R"+revision+"-overview",Rect2i(0,0,1536,768)):fail("overview");return
  if not await picture("R"+revision+"-terrace-return",Rect2i(1074,418,169,107)):fail("centre");return
  if not await picture("R"+revision+"-inspection-bypass",Rect2i(1074,418,169,107)):fail("lower");return
  var start_tick:int=host.latest_snapshot.tick_index
  for i in 32:
   var old:int=host.latest_snapshot.tick_index
   if not wb.step_once() or not await wait_until(func()->bool:return idle() and int(host.latest_snapshot.tick_index)>old):fail("step "+str(i));return
  var after:PackedByteArray=await bytes_play()
  if after.is_empty() or host.latest_snapshot.tick_index-start_tick!=32:fail("native step readback");return
  if revision=="18":prior0=initial;prior32=after;prior_rear=rear0
  elif initial!=prior0 or after!=prior32 or (rear0[0]==prior_rear[0] or rear0[1]==prior_rear[1] or rear0[2]==prior_rear[2] or rear0[3]==prior_rear[3]) or rear0.slice(4,12)!=prior_rear.slice(4,12):fail("rear/lighting qualification altered native authoritative Play");return
  wb._name.text="Silt-Crown-v"+revision
  if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
  var reset:PackedByteArray=await bytes_play()
  if reset!=initial or rear()!=rear0:fail("ordinary reopen changed Play or rear");return
  var layer_count:int=4096
  rows.append({"revision":revision,"play0":G.digest(initial),"play32":G.digest(after),"reopen":G.digest(reset),"tick_delta":32,"native_bytes":initial.size(),"rear_sample_cells":layer_count,"rear_hashes":rear0,"rear_reopen_exact":true,"full_play_matches":true})
  print("SILT_R19_ARM ",JSON.stringify(rows.back()))
 var f:=FileAccess.open(out.path_join("receipt-native-r19.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":true,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"rows":rows},"  "))
 f.close();host.queue_free();await process_frame;quit(0)


