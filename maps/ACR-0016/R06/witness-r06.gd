extends SceneTree
const Setup=preload("res://scripts/workbench_setup.gd")
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const Baseline=preload("res://scripts/workbench_material_baseline.gd")
const EXT:=Vector2i(1536,768)
var host:Node
var wb:Variant
var out:String
var data:String
var render:bool
func _initialize()->void:run.call_deferred()
func ready()->bool:return is_instance_valid(host) and host.latest_snapshot!=null and host.latest_snapshot.paused and host.paused and wb!=null and not wb.applied.is_empty() and not wb.busy(true) and not wb.step_pending
func tick()->int:return host.latest_snapshot.tick_index if host.latest_snapshot!=null else -1
func wait_ready()->bool:
 var limit:=Time.get_ticks_msec()+30000
 while Time.get_ticks_msec()<limit:
  if ready():return true
  await process_frame
 return false
func die(reason:String)->void:
 printerr("SILT_CROWN_FAIL ",reason)
 quit(1)
func steps(n:int)->bool:
 for i:int in n:
  if not wb.step_once() or not await wait_ready():return false
 return true
func sample()->Dictionary:
 var receipt:={}
 var roi:=Rect2i(520,80,460,77)
 var req:Dictionary=wb.paint_editor.art_context_capture(roi,func(d:Dictionary)->void:receipt.merge(d))
 if not req.get("ok",false):return {"error":"capture refused"}
 var stop:=Time.get_ticks_msec()+30000
 while receipt.is_empty() and Time.get_ticks_msec()<stop:await process_frame
 var cells:PackedInt32Array=receipt.get("materials",PackedInt32Array())
 if cells.size()!=roi.get_area():return {"error":"wrong native count"}
 var ret:Dictionary={"tick":tick(),"water_header":0,"water_left_upper":0,"water_right_upper":0,"water_left_lower":0,"water_right_lower":0,"gate":0,"gypsum_board":0,"wall_board":0,"paste_left_lower":0,"paste_right_lower":0,"paste_left_total":0,"paste_right_total":0}
 for i:int in cells.size():
  var x:=520+i%460
  @warning_ignore("integer_division")
  var y:=80+i/460
  var m:int=cells[i]
  if m==3:
   if x>=730 and x<770 and y>=89 and y<104:ret.water_header+=1
   if x>=646 and x<746 and y>=108 and y<135:ret.water_left_upper+=1
   if x>=754 and x<854 and y>=108 and y<135:ret.water_right_upper+=1
   if x>=646 and x<746 and y>=136 and y<151:ret.water_left_lower+=1
   if x>=754 and x<854 and y>=136 and y<151:ret.water_right_lower+=1
  if m==76 and x>=730 and x<770 and y>=104 and y<108:ret.gate+=1
  if m==107 and x>=646 and x<746 and y==135:ret.gypsum_board+=1
  if m==1 and x>=754 and x<854 and y==135:ret.wall_board+=1
  if m==20:
   if x>=646 and x<746:
    ret.paste_left_total+=1
    if y>=136 and y<151:ret.paste_left_lower+=1
   if x>=754 and x<854:
    ret.paste_right_total+=1
    if y>=136 and y<151:ret.paste_right_lower+=1
 return ret
func capture(name:String,view:Rect2i)->bool:
 if not render:return true
 wb.set_camera(0)
 wb._set_view(Vector2(view.position),view.size)
 for i:int in range(3):await RenderingServer.frame_post_draw
 var im:Image=root.get_texture().get_image()
 return im!=null and not im.is_empty() and im.save_png(out.path_join(name+".png"))==OK
func remove_plate(area:Rect2i)->bool:
 var p:=PackedInt32Array()
 for y in range(area.position.y,area.end.y):
  for x in range(area.position.x,area.end.x):p.append_array(PackedInt32Array([x,y,0]))
 return wb.paint_editor.commit_cells(p,"Remove metering plate") and await wait_ready()
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:die("arguments");return
 data=args[0];out=args[1];render=DisplayServer.get_name()!="headless"
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host)
 current_scene=host
 var until:=Time.get_ticks_msec()+30000
 while not ready() and Time.get_ticks_msec()<until:
  wb=host.shared_workbench
  await process_frame
 if not ready():die("initial Workbench not ready");return
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown-r06.json")))
 if not row is Dictionary:die("invalid source recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown-r06.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=Baseline.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):die(str(baseline));return
 row.baseline=baseline
 var bridge: Object=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:die("native bridge unavailable");return
 var start:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(start,false) or not await wait_ready():die("layered load refused "+str(wb.message));return
 wb._name.text="Silt-Crown-v06"
 wb.lighting.suggest(row.lighting)
 wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():die("Ordinary Save refused "+str(wb.message));return
 var initial:=await sample()
 if not await capture("01-silt-r06-start",Rect2i(0,0,1536,768)):die("capture initial");return
 if not await capture("02-silt-r06-ready",Rect2i(510,76,480,90)):die("capture gallery start");return
 if not await steps(50):die("sealed step "+str(tick()));return
 var sealed:=await sample()
 if not await remove_plate(Rect2i(730,104,40,4)):die("single gallery trigger");return
 if not await steps(100):die("branch observation "+str(tick()));return
 var cast:=await sample()
 if not await steps(200):die("flow observation "+str(tick()));return
 var received:=await sample()
 if not await capture("03-silt-r06-received",Rect2i(510,76,480,90)):die("capture gallery");return
 wb._name.text="Silt-Crown-v06"
 if not wb.load_setup() or not await wait_ready():die("ordinary reopen refused");return
 var reset:=await sample()
 var passed:bool=initial.get("water_header",-1)==600 and initial.get("gypsum_board",-1)==100 and initial.get("wall_board",-1)==100 and initial.get("gate",-1)==160 and sealed.get("gypsum_board",-1)==100 and sealed.get("wall_board",-1)==100 and sealed.get("paste_left_total",-1)==0 and sealed.get("water_left_upper",-1)==0 and sealed.get("water_right_upper",-1)==0 and cast.get("water_right_upper",0)>0 and received.get("gypsum_board",100)<100 and received.get("paste_left_lower",0)>0 and received.get("water_left_lower",0)>0 and received.get("wall_board",-1)==100 and received.get("water_right_lower",-1)==0 and received.get("paste_right_total",-1)==0 and reset==initial
 var results:Dictionary={"initial":initial,"sealed":sealed,"cast":cast,"received":received,"reset":reset,"passed":passed,"renderer":DisplayServer.get_name(),"source_plane_sha256":row.play.sha256,"extent":[1536,768]}
 print("SILT_CROWN_R06_RESULT ",JSON.stringify(results))
 var f:=FileAccess.open(out.path_join("receipt-native-r06.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify(results,"  "))
 f.close()
 host.queue_free()
 await process_frame
 quit(0 if passed else 3)
