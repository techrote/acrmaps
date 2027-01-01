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
 printerr("SILT_R16_FAIL ",msg);quit(2)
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
func sample()->Dictionary:
 var a:PackedByteArray=await bytes_play()
 if a.is_empty():return {}
 var result:Dictionary={}
 for b:int in [92,242]:
  var z:Dictionary={"plate":0,"header_brine":0,"receiver_brine":0,"receiver_water":0,"reed":0,"limestone":0}
  for y:int in range(34,91):
   for xx:int in range(98):
    var i:=3*(y*EXT.x+b+xx)
    var m:int=a[i]|(a[i+1]<<8)
    if m==76 and y>=58 and y<62:z.plate+=1
    if m==24 and y<58:z.header_brine+=1
    if m==24 and y>=62:z.receiver_brine+=1
    if m==3 and y>=62:z.receiver_water+=1
    if m==221:z.reed+=1
    if m==38:z.limestone+=1
  result["working" if b==92 else "sealed"]=z
 return result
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown-r16.json")))
 if not row is Dictionary:fail("recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown-r16.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:fail("bridge");return
 if not wb.ensure_strata().load_document(Maps.make(row,bridge.default_liquid_policy()),false) or not await wait_until(idle):fail("layered load");return
 wb._name.text="Silt-Crown-v16"
 wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():fail("ordinary save");return
 var initial:PackedByteArray=await bytes_play()
 if initial!=raw:fail("initial full plane mismatch");return
 var first:=await sample()
 if not await picture("overview",Rect2i(0,0,1536,768)) or not await picture("reed-ready",Rect2i(80,27,272,74)):fail("ready image");return
 if not await steps(24):fail("sealed steps");return
 var sealed:=await sample()
 var p:=PackedInt32Array()
 for y:int in range(58,62):
  for x:int in range(96,186):p.append_array(PackedInt32Array([x,y,0]))
 if not wb.paint_editor.commit_cells(p,"Open left desalting cassette") or not await wait_until(idle):fail("plate edit");return
 var released:=await sample()
 var rows:Array=[]
 for n:int in [20,30,50,100,150]:
  if not await steps(n):fail("open steps");return
  var s:=await sample();s.tick=host.latest_snapshot.tick_index
  rows.append(s);print("SILT_R16_SAMPLE ",JSON.stringify(s))
 if not await picture("reed-received",Rect2i(80,27,272,74)):fail("received image");return
 wb._name.text="Silt-Crown-v16"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reset:PackedByteArray=await bytes_play()
 var restored:=await sample()
 var max_water:int=0;var max_receiver_brine:int=0;var stable:=true
 for sample_row:Dictionary in rows:
  max_water=max(max_water,int(sample_row.working.receiver_water))
  max_receiver_brine=max(max_receiver_brine,int(sample_row.working.receiver_brine))
  stable=stable and sample_row.sealed.plate==360 and sample_row.sealed.receiver_brine==0 and sample_row.sealed.receiver_water==0 and sample_row.sealed.reed==first.sealed.reed
 var passed:bool=first.working.plate==360 and first.sealed.plate==360 and first.working.header_brine==1092 and first.working.reed>0 and sealed.working.plate==360 and sealed.working.receiver_water==0 and released.working.plate==0 and released.sealed.plate==360 and max_receiver_brine>0 and max_water>30 and stable and reset==initial and first==restored
 var result:Dictionary={"passed":passed,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"initial":first,"sealed":sealed,"released":released,"observations":rows,"reset":restored,"full_reset_exact":reset==initial,"max_receiver_water":max_water,"max_receiver_brine":max_receiver_brine,"control_unchanged":stable,"source_sha256":row.play.sha256}
 var f:=FileAccess.open(out.path_join("receipt-native-r16.json"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
 print("SILT_R16_RESULT ",JSON.stringify(result))
 host.queue_free();await process_frame;quit(0 if passed else 3)

