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
 var roi:=Rect2i(1195,164,221,163)
 var req:Dictionary=wb.paint_editor.art_context_capture(roi,func(d:Dictionary)->void:receipt.merge(d))
 if not req.get("ok",false):return {"error":"capture refused"}
 var stop:=Time.get_ticks_msec()+30000
 while receipt.is_empty() and Time.get_ticks_msec()<stop:await process_frame
 var cells:PackedInt32Array=receipt.get("materials",PackedInt32Array())
 if cells.size()!=roi.get_area():return {"error":"wrong native count"}
 var ret:Dictionary={"tick":tick(),"water_header":0,"water_lower":0,"water_high_return":0,"water_upper_tower":0,"steam_lower":0,"steam_upper":0,"stone_lower":0,"lava_lower":0,"gate":0,"ice_work":0,"ice_control":0,"steam_control":0,"water_control":0}
 for i:int in cells.size():
  var x:=1195+i%221
  @warning_ignore("integer_division")
  var y:=164+i/221
  var m:int=cells[i]
  if m==3:
   if x>=1205 and x<1249 and y>=237 and y<262:ret.water_header+=1
   if x>=1205 and x<1357 and y>=267 and y<319:ret.water_lower+=1
   if x>=1255 and x<1357 and y>=181 and y<237:ret.water_upper_tower+=1
   if x>=1263 and x<1349 and y>=197 and y<223:ret.water_high_return+=1
   if x>=1375 and x<1406 and y>=181 and y<238:ret.water_control+=1
  if m==22:
   if x>=1205 and x<1357 and y>=237 and y<319:ret.steam_lower+=1
   if x>=1255 and x<1357 and y>=181 and y<237:ret.steam_upper+=1
   if x>=1375 and x<1406 and y>=181 and y<238:ret.steam_control+=1
  if m==13 and x>=1255 and x<1357 and y>=250 and y<319:ret.stone_lower+=1
  if m==8 and x>=1255 and x<1357 and y>=250 and y<319:ret.lava_lower+=1
  if m==76 and x>=1205 and x<1249 and y>=262 and y<266:ret.gate+=1
  if m==9:
   if x>=1255 and x<1357 and y>=181 and y<237:ret.ice_work+=1
   if x>=1375 and x<1406 and y>=181 and y<238:ret.ice_control+=1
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown-r07.json")))
 if not row is Dictionary:die("invalid source recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown-r07.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=Baseline.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):die(str(baseline));return
 row.baseline=baseline
 var bridge: Object=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:die("native bridge unavailable");return
 var start:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(start,false) or not await wait_ready():die("layered load refused "+str(wb.message));return
 wb._name.text="Silt-Crown-v07"
 wb.lighting.suggest(row.lighting)
 wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():die("Ordinary Save refused "+str(wb.message));return
 var initial:=await sample()
 if not await steps(50):die("sealed step "+str(tick()));return
 var sealed:=await sample()
 if not await remove_plate(Rect2i(1205,262,44,4)):die("single return trigger");return
 var observations:Array=[]
 for n:int in [20,30,50,100,150,150]:
  if not await steps(n):die("flow observation "+str(tick()));return
  var shot:=await sample()
  observations.append(shot)
  print("SILT_R07_SAMPLE ",JSON.stringify(shot))
 wb._name.text="Silt-Crown-v07"
 if not wb.load_setup() or not await wait_ready():die("ordinary reopen refused");return
 var reset:=await sample()
 var max_steam_upper:=0
 var max_return:=0
 var max_stone:=0
 var max_steam_lower:=0
 var min_lava:=770
 var max_ice_work:=0
 var control_unchanged:=true
 for s:Dictionary in observations:
  max_steam_upper=max(max_steam_upper,s.get("steam_upper",0))
  max_return=max(max_return,s.get("water_high_return",0))
  max_stone=max(max_stone,s.get("stone_lower",0))
  max_steam_lower=max(max_steam_lower,s.get("steam_lower",0))
  max_ice_work=max(max_ice_work,s.get("ice_work",0))
  min_lava=min(min_lava,s.get("lava_lower",770))
  control_unchanged=control_unchanged and s.get("ice_control",0)==576 and s.get("steam_control",0)==0 and s.get("water_control",0)==0
 var noice:bool=args.size()>2 and args[2]=="noice"
 var passed:bool=initial.get("water_header",-1)==850 and initial.get("lava_lower",-1)==770 and initial.get("gate",-1)==176 and initial.get("ice_work",-1)==(0 if noice else 576) and initial.get("ice_control",-1)==576 and sealed.get("gate",-1)==176 and sealed.get("water_header",-1)>0 and sealed.get("water_lower",-1)==0 and sealed.get("stone_lower",-1)==0 and sealed.get("steam_lower",-1)==0 and sealed.get("steam_upper",-1)==0 and sealed.get("water_upper_tower",-1)==0 and min_lava<sealed.get("lava_lower",-1) and max_steam_lower>0 and max_steam_upper>0 and (noice or (max_return>0 and max_ice_work>576)) and control_unchanged and reset==initial
 var results:Dictionary={"initial":initial,"sealed":sealed,"observations":observations,"reset":reset,"passed":passed,"noice_control":noice,"max_stone_observed":max_stone,"max_steam_lower":max_steam_lower,"min_lava":min_lava,"max_ice_work":max_ice_work,"max_steam_upper":max_steam_upper,"max_high_return":max_return,"control_unchanged":control_unchanged,"renderer":DisplayServer.get_name(),"source_plane_sha256":row.play.sha256,"extent":[1536,768]}
 print("SILT_CROWN_R07_RESULT ",JSON.stringify(results))
 var f:=FileAccess.open(out.path_join("receipt-native-r07.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify(results,"  "))
 f.close()
 host.queue_free()
 await process_frame
 quit(0 if passed else 3)
