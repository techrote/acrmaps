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
 var roi:=Rect2i(580,165,460,525)
 var req:Dictionary=wb.paint_editor.art_context_capture(roi,func(d:Dictionary)->void:receipt.merge(d))
 if not req.get("ok",false):return {"error":"capture refused"}
 var stop:=Time.get_ticks_msec()+30000
 while receipt.is_empty() and Time.get_ticks_msec()<stop:await process_frame
 if receipt.get("status","")!="completed":return {"error":"missing native capture"}
 var cells:PackedInt32Array=receipt.get("materials",PackedInt32Array())
 if cells.size()!=roi.get_area():return {"error":"wrong native count"}
 var ret:Dictionary={"tick":tick(),"upper":0,"middle":0,"receiver":0,"other":0,"plate_a":0,"plate_b":0}
 for i:int in cells.size():
  var x:=580+i%460
  @warning_ignore("integer_division")
  var y:=165+i/460
  var m:int=cells[i]
  if m==76 and x>=770 and x<806 and y>=283 and y<295:ret.plate_a+=1
  if m==76 and x>=852 and x<888 and y>=473 and y<485:ret.plate_b+=1
  if m!=3:continue
  if y<300:ret.upper+=1
  elif y>=330 and y<490:ret.middle+=1
  elif x>=802 and x<1014 and y>=558 and y<671:ret.receiver+=1
  else:ret.other+=1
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown.json")))
 if not row is Dictionary:die("invalid source recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=Baseline.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):die(str(baseline));return
 row.baseline=baseline
 var bridge: Object=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:die("native bridge unavailable");return
 var start:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(start,false) or not await wait_ready():die("layered load refused "+str(wb.message));return
 wb._name.text="Silt-Crown-v01"
 wb.lighting.suggest(row.lighting)
 wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():die("Ordinary Save refused "+str(wb.message));return
 var initial:=await sample()
 if not await capture("01-silt-crown-start",Rect2i(0,0,1536,768)):die("capture initial");return
 if not await steps(50):die("sealed step "+str(tick()));return
 var sealed:=await sample()
 if not await remove_plate(Rect2i(770,283,36,12)) or not await steps(140):die("first release "+str(tick()));return
 var middle:=await sample()
 if not await capture("02-metering-bowl",Rect2i(560,145,510,560)):die("capture middle");return
 if not await remove_plate(Rect2i(852,473,36,12)) or not await steps(170):die("second release "+str(tick()));return
 var receiver:=await sample()
 if not await capture("03-lower-receiver",Rect2i(560,145,510,560)):die("capture receiver");return
 wb._name.text="Silt-Crown-v01"
 if not wb.load_setup() or not await wait_ready():die("ordinary reopen refused");return
 var reset:=await sample()
 var passed:bool=initial.get("upper",0)==3792 and sealed.get("middle",-1)==0 and sealed.get("receiver",-1)==0 and sealed.get("plate_a",0)==432 and sealed.get("plate_b",0)==432 and middle.get("middle",0)>100 and middle.get("receiver",-1)==0 and middle.get("plate_b",0)==432 and receiver.get("receiver",0)>100 and receiver.get("plate_b",-1)==0 and reset==initial
 var results:Dictionary={"initial":initial,"sealed":sealed,"middle":middle,"receiver":receiver,"reset":reset,"passed":passed,"renderer":DisplayServer.get_name(),"source_plane_sha256":row.play.sha256,"extent":[1536,768]}
 print("SILT_CROWN_RESULT ",JSON.stringify(results))
 var f:=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify(results,"  "))
 f.close()
 host.queue_free()
 await process_frame
 quit(0 if passed else 3)

