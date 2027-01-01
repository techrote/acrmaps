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
 printerr("SILT_R11_FAIL ",msg);quit(2)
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
func count(a:PackedByteArray)->Dictionary:
 var result:Dictionary={"upper":0,"middle":0,"receiver":0,"plate_a":0,"plate_b":0}
 for y:int in range(165,690):
  for x:int in range(580,1040):
   var i:=3*(y*EXT.x+x)
   var m:int=a[i]|(a[i+1]<<8)
   if m==76 and x>=770 and x<806 and y>=283 and y<295:result.plate_a+=1
   if m==76 and x>=852 and x<888 and y>=473 and y<485:result.plate_b+=1
   if m!=3:continue
   if y<300:result.upper+=1
   elif y>=330 and y<490:result.middle+=1
   elif x>=802 and x<1014 and y>=558 and y<671:result.receiver+=1
 return result
func rear()->PackedInt32Array:
 var a:Dictionary=wb.strata.layer_owner.capture_region("background",Rect2i(735,195,64,64))
 return a.get("materials",PackedInt32Array())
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
 var prior_sealed:=PackedByteArray()
 var prior_open:=PackedByteArray()
 var prior_bg:=PackedInt32Array()
 for revision:String in ["10","11"]:
  var folder:=data.path_join("R"+revision)
  var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sheet-siltcrown-r"+revision+".json")))
  if not row is Dictionary:fail("recipe");return
  var raw:=FileAccess.get_file_as_bytes(folder.path_join("sheet-siltcrown-r"+revision+".play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
  var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
  if baseline.has("error"):fail(str(baseline));return
  row.baseline=baseline
  var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
  if bridge==null:fail("bridge");return
  if not wb.ensure_strata().load_document(Maps.make(row,bridge.default_liquid_policy()),false) or not await wait_until(idle):fail("layered load R"+revision);return
  wb._name.text="Silt-Crown-v"+revision
  wb.lighting.suggest(row.lighting)
  wb.workspace_layout.set_collapsed(true)
  if not wb.save_setup():fail("ordinary save");return
  var initial:PackedByteArray=await bytes_play()
  var initial_bg:=rear()
  if initial!=raw or initial_bg.size()!=4096:fail("native initial capture");return
  if not await picture("R"+revision+"-overview",Rect2i(0,0,1536,768)) or not await picture("R"+revision+"-bowl-ready",Rect2i(570,145,480,370)):fail("ready images");return
  if not await steps(50):fail("sealed steps");return
  var sealed:=await bytes_play()
  var s:=count(sealed)
  if s.plate_a!=432 or s.plate_b!=432 or s.middle!=0 or s.receiver!=0:fail("sealed unexpected "+str(s));return
  var p:=PackedInt32Array()
  for y:int in range(283,295):
   for x:int in range(770,806):p.append_array(PackedInt32Array([x,y,0]))
  if not wb.paint_editor.commit_cells(p,"Open upper metering plate") or not await wait_until(idle):fail("ordinary gate edit");return
  if not await steps(140):fail("released steps");return
  var released:=await bytes_play()
  var t:=count(released)
  if t.plate_a!=0 or t.plate_b!=432 or t.middle<100 or t.receiver!=0:fail("release unexpected "+str(t));return
  if not await picture("R"+revision+"-bowl-metered",Rect2i(570,145,480,370)):fail("metered image");return
  if revision=="10":prior0=initial;prior_sealed=sealed;prior_open=released;prior_bg=initial_bg
  elif initial!=prior0 or sealed!=prior_sealed or released!=prior_open or initial_bg==prior_bg:fail("matched physical proof or rear difference");return
  wb._name.text="Silt-Crown-v"+revision
  if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
  var reset:PackedByteArray=await bytes_play()
  if reset!=initial or rear()!=initial_bg:fail("ordinary reopen differs");return
  rows.append({"revision":revision,"play0":G.digest(initial),"sealed50":G.digest(sealed),"release190":G.digest(released),"reopen":G.digest(reset),"sealed":s,"metered":t,"rear_roi_sha256":G.digest(initial_bg.to_byte_array()),"rear_roi_cells":initial_bg.size(),"full_play_matches":true,"rear_reopen_exact":true})
  print("SILT_R11_ARM ",JSON.stringify(rows.back()))
 var f:=FileAccess.open(out.path_join("receipt-native-r11.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":true,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"rows":rows},"  "))
 f.close();host.queue_free();await process_frame;quit(0)
