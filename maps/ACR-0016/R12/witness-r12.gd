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
 printerr("SILT_R12_FAIL ",msg);quit(2)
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
func steps(n:int)->bool:
 for i in n:
  var old:int=host.latest_snapshot.tick_index
  if not wb.step_once() or not await wait_until(func()->bool:return idle() and int(host.latest_snapshot.tick_index)>old):return false
 return true
func counts(a:PackedByteArray)->Dictionary:
 var q:Dictionary={"source":0,"interstage":0,"catch":0,"total":0,"outside":0}
 for y:int in range(160,232):
  for x:int in range(250,476):
   var i:=3*(y*EXT.x+x)
   if (a[i]|(a[i+1]<<8))!=2:continue
   q.total+=1
   if y<190:q.source+=1
   elif x>=295 and y>=199 and y<222:q.catch+=1
   elif y>=190 and x<295:q.interstage+=1
   else:q.outside+=1
 return q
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
 var folder:=data.path_join("R12")
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-siltcrown-r12.json")))
 var raw:=FileAccess.get_file_as_bytes(folder.path_join("sheet-siltcrown-r12.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if not row is Dictionary:fail("recipe");return
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 for arm:String in ["open","closed"]:
  if not wb.ensure_strata().load_document(Maps.make(row,bridge.default_liquid_policy()),false) or not await wait_until(idle):fail("layered load "+arm+" "+str(wb.message));return
  wb._name.text="Silt-Crown-v12"
  wb.lighting.suggest(row.lighting)
  wb.workspace_layout.set_collapsed(true)
  if arm=="open" and not wb.save_setup():fail("ordinary save");return
  var initial:=await bytes_play()
  if initial!=raw:fail("native initial capture");return
  if arm=="closed":
   var p:=PackedInt32Array()
   for y:int in range(183,187):
    for x:int in range(258,300):p.append_array(PackedInt32Array([x,y,58]))
   if not wb.paint_editor.commit_cells(p,"Closed stock-run control") or not await wait_until(idle):fail("control edit");return
  var first:=await bytes_play()
  var samples:Array=[{"tick":0,"counts":counts(first),"sha":G.digest(first)}]
  if arm=="open" and not await picture("R12-overview",Rect2i(0,0,1536,768)):fail("overview");return
  if not await picture(arm+"-ready",Rect2i(228,145,270,108)):fail("ready visual");return
  var last:=0
  for tick:int in [20,60,120,240]:
   if not await steps(tick-last):fail("advance");return
   last=tick
   var state:=await bytes_play()
   var c:=counts(state)
   samples.append({"tick":tick,"counts":c,"sha":G.digest(state)})
   print("SILT_R12_SAMPLE ",arm," ",tick," ",JSON.stringify(c))
  if not await picture(arm+"-final",Rect2i(228,145,270,108)):fail("final visual");return
  if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
  var reset:=await bytes_play()
  if reset!=raw:fail("ordinary reopen differs");return
  rows.append({"arm":arm,"samples":samples,"reopen":G.digest(reset)})
 var positive:Dictionary=rows[0].samples.back().counts
 var negative:Dictionary=rows[1].samples.back().counts
 var passed:bool=positive.catch>20 and negative.catch==0 and positive.total==416 and negative.total==416
 var f:=FileAccess.open(out.path_join("receipt-native-r12.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"rows":rows},"  "))
 f.close();host.queue_free();await process_frame;quit(0 if passed else 3)


