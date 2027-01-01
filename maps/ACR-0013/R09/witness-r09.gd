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
 printerr("HUSH_R09_FAIL ",msg);quit(2)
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
func sample(name:String)->Dictionary:
 var a:PackedByteArray=await bytes_play()
 if a.is_empty():return {}
 var row:Dictionary={"name":name,"tick":tick(),"left":{"cement_upper":0,"cement_lower":0,"concrete_upper":0,"concrete_lower":0,"gate":0,"cement_receiver":0,"concrete_receiver":0},"right":{"cement_upper":0,"cement_lower":0,"concrete_upper":0,"concrete_lower":0,"gate":0,"cement_receiver":0,"concrete_receiver":0}}
 for k in ["left","right"]:
  var x0:int=1622 if k=="left" else 1782
  for yy in range(174,279):
   for xx in range(x0+8,x0+118):
    var i:int=(yy*EXT.x+xx)*B.STRIDE
    var m:int=int(a[i])|(int(a[i+1])<<8)
    var upper:bool=yy<202
    if m==30:row[k]["cement_upper" if upper else "cement_lower"]+=1
    if m==31:row[k]["concrete_upper" if upper else "concrete_lower"]+=1
    if m==76:row[k].gate+=1
    if yy>=251 and m==30:row[k].cement_receiver+=1
    if yy>=251 and m==31:row[k].concrete_receiver+=1
 rows.append(row);print("HUSH_R09_ARM ",JSON.stringify(row))
 return row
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
func total(q:Dictionary)->int:return int(q.cement_upper+q.cement_lower+q.concrete_upper+q.concrete_lower)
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-hush-vault-r09.json")))
 if not row is Dictionary:fail("recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-hush-vault-r09.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:fail("bridge");return
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("layered load "+str(wb.message));return
 wb._name.text="HushVault-v09";wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var initial:PackedByteArray=await bytes_play()
 if initial!=raw:fail("raw initial mismatch");return
 var t0:Dictionary=await sample("initial")
 if t0.is_empty():fail("initial capture");return
 if not await picture("overview",Rect2i(0,0,2048,1024)) or not await picture("ready",Rect2i(1605,150,330,155)):fail("ready image");return
 if not await steps(8):fail("sealed steps");return
 var sealed:Dictionary=await sample("sealed")
 var edits:=PackedInt32Array()
 for y in range(202,206):
  for x in range(1634,1736):edits.append_array(PackedInt32Array([x,y,0]))
 if not wb.paint_editor.commit_cells(edits,"Open left casting plate") or not await wait_until(idle):fail("metering opening");return
 if not await steps(64):fail("first transfer");return
 var cast:Dictionary=await sample("transfer")
 if not await steps(180):fail("curing");return
 var cured:Dictionary=await sample("curing")
 if not await steps(200):fail("settled");return
 var final:Dictionary=await sample("settled")
 if not await picture("received",Rect2i(1605,150,330,155)):fail("received image");return
 wb._name.text="HushVault-v09"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reset:PackedByteArray=await bytes_play()
 var passed:bool= t0.left.cement_upper==1332 and t0.right.cement_upper==1332 and t0.left.gate==408 and t0.right.gate==408 and sealed.left.cement_lower+sealed.left.concrete_lower==0 and sealed.right.cement_lower+sealed.right.concrete_lower==0 and cast.left.cement_lower+cast.left.concrete_lower>0 and final.left.concrete_receiver>0 and cast.left.cement_receiver>0 and final.right.cement_receiver+final.right.concrete_receiver==0 and final.left.gate==0 and final.right.gate==408 and final.right.cement_lower+final.right.concrete_lower==0 and reset==initial
 var f:=FileAccess.open(out.path_join("receipt-native-r09.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"rows":rows,"source_plane_sha256":G.digest(initial),"reopen_sha256":G.digest(reset),"native_bytes":initial.size(),"full_reopen_equal":reset==initial,"stock_conserved_final":[total(final.left),total(final.right)]},"  "))
 f.close();host.queue_free();await process_frame;quit(0 if passed else 3)


