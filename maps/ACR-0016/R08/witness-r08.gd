extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const Baseline=preload("res://scripts/workbench_material_baseline.gd")
const EXT:=Vector2i(1536,768)
var host:Node
var wb:Variant
var out:String
var data:String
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
 printerr("SILT_CROWN_R08_FAIL ",reason)
 quit(1)
func steps(n:int)->bool:
 for i:int in n:
  if not wb.step_once() or not await wait_ready():return false
 return true
func sample()->Dictionary:
 var receipt:={}
 var roi:=Rect2i(802,485,212,186)
 var req:Dictionary=wb.paint_editor.art_context_capture(roi,func(d:Dictionary)->void:receipt.merge(d))
 if not req.get("ok",false):return {"error":"capture refused"}
 var stop:=Time.get_ticks_msec()+30000
 while receipt.is_empty() and Time.get_ticks_msec()<stop:await process_frame
 var cells:PackedInt32Array=receipt.get("materials",PackedInt32Array())
 if cells.size()!=roi.get_area():return {"error":"wrong native count"}
 var rows:Dictionary={"tick":tick(),"linked":{"gate":0,"input_sand":0,"sand_on_sensor":0,"salt_upper":0,"salt_receiver":0,"bolt":0,"filings":0},"broken":{"gate":0,"input_sand":0,"sand_on_sensor":0,"salt_upper":0,"salt_receiver":0,"bolt":0,"filings":0}}
 for i:int in cells.size():
  var x:=802+i%212
  @warning_ignore("integer_division")
  var y:=485+i/212
  var key:String="linked" if x<906 else "broken"
  var b:int=806 if key=="linked" else 910
  var xx:=x-b
  var m:int=cells[i]
  if m==76 and xx>=7 and xx<27 and y>=514 and y<518:rows[key].gate+=1
  if m==2 and xx>=7 and xx<27 and y>=496 and y<550:rows[key].input_sand+=1
  if m==2 and xx>=15 and xx<=19 and y>=544 and y<550:rows[key].sand_on_sensor+=1
  if m==23 and xx>=43 and xx<89 and y>=512 and y<=570:rows[key].salt_upper+=1
  if m==23 and xx>=43 and xx<89 and y>571 and y<651:rows[key].salt_receiver+=1
  if m==253 and xx==66 and y==570:rows[key].bolt+=1
  if m==235 and xx>=43 and xx<89 and y>570 and y<651:rows[key].filings+=1
 return rows
func remove_plates()->bool:
 for base:int in [806,910]:
  var p:=PackedInt32Array()
  for y in range(514,518):
   for x in range(base+7,base+27):p.append_array(PackedInt32Array([x,y,0]))
  if not wb.paint_editor.commit_cells(p,"Release weighing hopper") or not await wait_ready():return false
  print("R08_EDIT_STATUS ",wb.message," ",JSON.stringify(await sample()))
 return true
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:die("arguments");return
 data=args[0];out=args[1]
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown-r08.json")))
 if not row is Dictionary:die("invalid recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown-r08.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=Baseline.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):die(str(baseline));return
 row.baseline=baseline
 var bridge:Object=ClassDB.instantiate(&"CyberDemoBridge")
 if bridge==null:die("bridge missing");return
 var start:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(start,false) or not await wait_ready():die("layered load "+str(wb.message));return
 wb._name.text="Silt-Crown-v08"
 wb.lighting.suggest(row.lighting)
 wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():die("ordinary save "+str(wb.message));return
 var initial:=await sample()
 if not await steps(50):die("sealed step "+str(tick()));return
 var sealed:=await sample()
 if not await remove_plates():die("one ordinary paired release");return
 var observations:Array=[]
 for n:int in [20,30,50,100,150,150]:
  if not await steps(n):die("native observation "+str(tick()));return
  var s:=await sample()
  observations.append(s)
  print("SILT_R08_SAMPLE ",JSON.stringify(s))
 wb._name.text="Silt-Crown-v08"
 if not wb.load_setup() or not await wait_ready():die("ordinary reopen");return
 var reset:=await sample()
 var max_linked:=0
 var min_linked_bolt:=1
 var max_filings:=0
 var control_ok:=true
 var saw_both_sand:=false
 for s:Dictionary in observations:
  max_linked=max(max_linked,s.linked.salt_receiver)
  min_linked_bolt=min(min_linked_bolt,s.linked.bolt)
  max_filings=max(max_filings,s.linked.filings)
  control_ok=control_ok and s.broken.bolt==1 and s.broken.salt_receiver==0
  saw_both_sand=saw_both_sand or (s.linked.sand_on_sensor>0 and s.broken.sand_on_sensor>0)
 var passed:bool=initial.linked.gate==80 and initial.broken.gate==80 and initial.linked.salt_upper==741 and initial.broken.salt_upper==741 and initial.linked.bolt==1 and initial.broken.bolt==1 and initial.linked.salt_receiver==0 and initial.broken.salt_receiver==0 and sealed.linked.bolt==1 and sealed.broken.bolt==1 and sealed.linked.salt_receiver==0 and sealed.broken.salt_receiver==0 and sealed.linked.gate==80 and sealed.broken.gate==80 and saw_both_sand and min_linked_bolt==0 and max_filings>0 and max_linked>0 and control_ok and reset==initial
 var result:Dictionary={"initial":initial,"sealed":sealed,"observations":observations,"reset":reset,"passed":passed,"max_linked_salt_received":max_linked,"min_linked_bolt":min_linked_bolt,"max_linked_filings":max_filings,"control_unchanged":control_ok,"both_sensors_received_powder":saw_both_sand,"renderer":DisplayServer.get_name(),"source_plane_sha256":row.play.sha256,"extent":[1536,768]}
 print("SILT_CROWN_R08_RESULT ",JSON.stringify(result))
 var f:=FileAccess.open(out.path_join("receipt-native-r08.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify(result,"  "))
 f.close()
 host.queue_free()
 await process_frame
 quit(0 if passed else 3)
