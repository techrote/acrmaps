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
 printerr("SILT_R14_FAIL ",msg);quit(2)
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
 var q:Dictionary={"water_left":0,"water_right":0,"water_channel":0,"oil_left":0,"oil_right":0,"oil_channel":0,"water_total":0,"oil_total":0,"water_y_sum":0,"oil_y_sum":0}
 for y:int in range(20,88):
  for x:int in range(1080,1480):
   var i:=3*(y*EXT.x+x)
   var m:int=a[i]|(a[i+1]<<8)
   if m!=3 and m!=16:continue
   var k:String="water" if m==3 else "oil"
   q[k+"_total"]+=1
   q[k+"_y_sum"]+=y
   if x<1215:q[k+"_left"]+=1
   elif x>=1266:q[k+"_right"]+=1
   else:q[k+"_channel"]+=1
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
 var folder:=data.path_join("R14")
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-siltcrown-r14.json")))
 var raw:=FileAccess.get_file_as_bytes(folder.path_join("sheet-siltcrown-r14.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if not row is Dictionary:fail("recipe");return
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 for arm:String in ["open","closed"]:
  if not wb.ensure_strata().load_document(Maps.make(row,bridge.default_liquid_policy()),false) or not await wait_until(idle):fail("layered load "+arm+" "+str(wb.message));return
  wb._name.text="Silt-Crown-v14"
  wb.lighting.suggest(row.lighting)
  wb.workspace_layout.set_collapsed(true)
  if arm=="open" and not wb.save_setup():fail("ordinary save");return
  var initial:=await bytes_play()
  if initial!=raw:fail("native initial capture");return
  if arm=="closed":
   var p:=PackedInt32Array()
   for y:int in range(70,81):
    for x:int in range(1232,1236):p.append_array(PackedInt32Array([x,y,58]))
   if not wb.paint_editor.commit_cells(p,"Sealed transfer channel control") or not await wait_until(idle):fail("control edit");return
  var first:=await bytes_play()
  var samples:Array=[{"tick":0,"counts":counts(first),"sha":G.digest(first)}]
  if arm=="open" and not await picture("R14-overview",Rect2i(0,0,1536,768)):fail("overview");return
  if not await picture(arm+"-ready",Rect2i(1070,12,420,92)):fail("ready visual");return
  var last:=0
  for tick:int in [20,80,160,320]:
   if not await steps(tick-last):fail("advance");return
   last=tick
   var state:=await bytes_play()
   var c:=counts(state)
   samples.append({"tick":tick,"counts":c,"sha":G.digest(state)})
   print("SILT_R14_SAMPLE ",arm," ",tick," ",JSON.stringify(c))
  if not await picture(arm+"-final",Rect2i(1070,12,420,92)):fail("final visual");return
  if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
  var reset:=await bytes_play()
  if reset!=raw:fail("ordinary reopen differs");return
  rows.append({"arm":arm,"samples":samples,"reopen":G.digest(reset)})
 var positive:Dictionary=rows[0].samples.back().counts
 var negative:Dictionary=rows[1].samples.back().counts
 var passed:bool=positive.water_right+positive.oil_right>50 and negative.water_right==0 and negative.oil_right==0 and positive.oil_total==700 and negative.oil_total==700 and positive.water_total>0 and negative.water_total>0
 var f:=FileAccess.open(out.path_join("receipt-native-r14.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"rows":rows},"  "))
 f.close();host.queue_free();await process_frame;quit(0 if passed else 3)


