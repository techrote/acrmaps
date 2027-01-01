extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const EXT:=Vector2i(2048,1024)
const IDS=["scripted","effects","background"]
const PARENT_HASH="ac2e2dc57b6e56a82b4ff0b9aaa5a9ba858421b9442a28da2a22bfeb4b64422b"
const EXPECTED_REAR={"scripted":"04b16a45cca6cce8749cb2b8551de72b650574d5d8eb10daa6dce7cfd8be17f4","effects":"e62aea43f8c1edfe4f294f89b1b5f42a402b4c5b8b9e9f335c5bdae215d8dd86","background":"75eaf715584fe6a57fb9b8e9767b9afb941b85545b871b6b2c75ede192f37bf5"}
var host:Variant
var wb:Variant
var out:String
var data:String
var points:Dictionary
var original:PackedByteArray
var observations:Array=[]
func _initialize()->void:
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 run.call_deferred()
func idle()->bool:
 return is_instance_valid(host) and host.latest_snapshot!=null and host.latest_snapshot.paused and host.paused and wb!=null and not wb.applied.is_empty() and not wb.busy(true) and not wb.step_pending and not host.simulation_worker.paint_state().busy
func wait_until(pred:Callable,ms:int=90000)->bool:
 var till:=Time.get_ticks_msec()+ms
 while Time.get_ticks_msec()<till:
  if pred.call():return true
  if host!=null and host.simulation_worker.has_failed():break
  await process_frame
 return pred.call()
func fail(msg:String)->void:
 printerr("TEMPEST_R02_FAIL ",msg);quit(2)
func tick()->int:return int(host.latest_snapshot.tick_index)
func steps(n:int)->bool:
 for i in n:
  var before:=tick()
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
func rear()->Dictionary:
 var ret:Dictionary={}
 for id in IDS:
  var b:PackedByteArray=wb.ensure_strata().layer_owner.layer_materials(id)
  if b.size()!=EXT.x*EXT.y:return {}
  ret[id]=b
 return ret
func observe(label:String,b:PackedByteArray,dry:PackedByteArray)->Dictionary:
 if b.size()!=EXT.x*EXT.y*3:return {}
 var copy:=b.duplicate()
 var count:=0;var receiver:=0;var ysum:=0;var lo:=1024;var hi:=-1
 var z:Array=points.zone
 var r:Array=points.receiver
 for y in range(int(z[1]),int(z[3])):
  for x in range(int(z[0]),int(z[2])):
   var i:=3*(y*EXT.x+x)
   if int(b[i])+256*int(b[i+1])==3:
    count+=1;ysum+=y;lo=mini(lo,y);hi=maxi(hi,y)
    if x>=int(r[0]) and x<int(r[2]) and y>=int(r[1]) and y<int(r[3]):receiver+=1
    copy[i]=0;copy[i+1]=0;copy[i+2]=0
 var row:Dictionary={"label":label,"tick":tick(),"sha256":G.digest(b),"terrain_and_outside_exact":copy==dry,"water_cell_count":count,"receiver_water":receiver,"mean_y":float(ysum)/maxi(1,count),"min_y":lo,"max_y":hi}
 observations.append(row);print("TEMPEST_R02_OBSERVE ",JSON.stringify(row));return row
func load_row(row:Dictionary,raw:PackedByteArray)->bool:
 var baseline:=B.restore_plane(2,EXT,raw,G.digest(raw))
 if baseline.has("error"):return false
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):return false
 return true
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:fail("arguments");return
 data=args[0];out=args[1]
 if DisplayServer.get_name()!="headless":fail("headless only");return
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("profile isolation");return
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host;wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial workbench");return
 var row:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-tempest-spires-r02.json")))
 points=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("raincleft-coordinates.json")))
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-tempest-spires-r02.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 original=FileAccess.get_file_as_bytes(data.path_join("../ACR0039-TempestSpires-20270101/sheet-tempest-spires-r01.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if G.digest(raw)!=row.play.sha256 or G.digest(original)!=PARENT_HASH:fail("source identity");return
 var native:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var catalog:Dictionary=native.inspect_material_catalogue()
 var water_id:Dictionary=catalog.materials[3]
 if not water_id.valid or water_id.name.to_lower()!="water" or water_id.state_name!="Liquid":fail("native water identity");return
 print("TEMPEST_R02_MATERIAL ",water_id.id," ",water_id.name," ",water_id.state_name)
 if not await load_row(row.duplicate(true),raw):fail("positive load");return
 var initial:PackedByteArray=await bytes_play()
 var initial_rear:=rear()
 if initial!=raw or initial_rear.size()!=3:fail("exact positive source");return
 for id in IDS:
  if G.digest(initial_rear[id])!=EXPECTED_REAR[id]:fail("rear original "+id);return
 wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true);wb._name.text="Tempest_Spires_R02"
 if not wb.save_setup():fail("save");return
 var named:Dictionary=Document.read_named("Tempest_Spires_R02")
 if named.has("error") or not named.get("layered",false) or not named.setup.actors.is_empty() or named.document.presentation.lights.size()!=6 or named.baseline.cells!=raw:fail("saved identity");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Tempest_Spires_R02"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Tempest_Spires_R02.json"))!=OK:fail("save copy");return
 if not wb.load_setup() or not await wait_until(idle):fail("reopen");return
 var reopened:PackedByteArray=await bytes_play()
 if reopened!=raw or rear()!=initial_rear:fail("ordinary reopen exact");return
 var p0:=observe("open cleft initial",reopened,original)
 var po_start:=tick()
 if not await steps(64):fail("positive64");return
 var p64:=observe("open cleft step64",await bytes_play(),original)
 if not await steps(128):fail("positive192");return
 var p192:=observe("open cleft step192",await bytes_play(),original)
 if tick()-po_start!=192 or rear()!=initial_rear:fail("positive ticks/rear identity");return
 # Matched source and stock; control-only natural rock jam at the cleft throat.
 var sealed:=raw.duplicate()
 var sealed_dry:=original.duplicate()
 for p:Array in points.fixture_only_plug:
  var i:=3*(int(p[1])*EXT.x+int(p[0]))
  if sealed[i]!=0 or sealed[i+1]!=0 or sealed[i+2]!=0:fail("plug source occupied");return
  sealed[i]=40;sealed[i+1]=0;sealed[i+2]=16
  sealed_dry[i]=40;sealed_dry[i+1]=0;sealed_dry[i+2]=16
 if G.digest(sealed)!=points.negative_raw_sha256:fail("negative source identity");return
 var neg:=row.duplicate(true);neg.id="sheet-tempest-spires-r02-negative"
 if not await load_row(neg,sealed):fail("negative load");return
 var nraw:=await bytes_play()
 if nraw!=sealed or rear()!=initial_rear:fail("negative exact source");return
 var n0:=observe("jammed cleft initial",nraw,sealed_dry)
 var nstart:=tick()
 if not await steps(192):fail("negative192");return
 var n192:=observe("jammed cleft step192",await bytes_play(),sealed_dry)
 if tick()-nstart!=192 or rear()!=initial_rear:fail("negative ticks/rear identity");return
 var passed:bool=true
 for row_ in observations:
  if row_.is_empty() or not row_.terrain_and_outside_exact or row_.water_cell_count<=0:passed=false
 # Material capture contains ID16 + finish8 only, not internal liquid mass.
 # Assert initial exact authored occupancy and observed destination of the actual
 # final occupied water cells; do not equate occupied-cell count with mass.
 passed=passed and p0.water_cell_count==points.stock and n0.water_cell_count==points.stock and p0.receiver_water==0 and n0.receiver_water==0 and p192.receiver_water>=int(p192.water_cell_count*.6) and p192.receiver_water>=int(points.stock*.6) and n192.receiver_water==0 and p192.mean_y>n192.mean_y+35.0
 # Ensure the player can reopen the unstepped authored start after both trials.
 wb._name.text="Tempest_Spires_R02"
 if not wb.load_setup() or not await wait_until(idle):fail("final reopen");return
 var final:=await bytes_play()
 passed=passed and final==raw and rear()==initial_rear
 var f:=FileAccess.open(out.path_join("receipt-native-r02.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"material":{"id":water_id.id,"name":water_id.name,"state":water_id.state_name},"renderer":DisplayServer.get_name(),"native_workers":2,"native_extent":[EXT.x,EXT.y],"positive_steps":192,"negative_steps":192,"initial_rear_exact":true,"rear_unchanged_in_positive":true,"negative_rear_exact":true,"negative_raw_sha256":G.digest(sealed),"ordinary_reopen_exact":final==raw,"source_raw_sha256":G.digest(initial),"full_native_bytes":final.size(),"lights":6,"actors":0,"observations":observations,"no_route_claim":true}, "  "))
 f.close();print("TEMPEST_R02_PASSED ",passed)
 host.queue_free();await process_frame;quit(0 if passed else 3)

