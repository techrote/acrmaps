extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const EXT:=Vector2i(2048,1024)
const IDS=["scripted","effects","background"]
const PARENT_HASH="98951dbe9d8c4b9f4a783ddd4788ffdbd924f6e3acf9195a29648eaa3edb9138"
const EXPECTED_REAR={"scripted":"038957c46b3106e5497155e35892895c727494ac08c3861f8bbe4c14bcf22f85","effects":"35f9253714c7687ff877948687f62fe9ebf3b3aebc7f51b6429462e62489a322","background":"46699e269144289ba552b14323c3c53f5da164856e2c82b0666d0b0e02e65d63"}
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
 printerr("SABLE_R02_FAIL ",msg);quit(2)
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
func observe(label:String,b:PackedByteArray)->Dictionary:
 if b.size()!=EXT.x*EXT.y*3:return {}
 var groups:Array=[]
 var copy:=b.duplicate()
 for z:Dictionary in points.zones:
  var count:=0;var sum_y:=0;var lo:=1024;var hi:=-1
  for y in range(int(z.bounds[1]),int(z.bounds[3])):
   for x in range(int(z.bounds[0]),int(z.bounds[2])):
    var i:=3*(y*EXT.x+x)
    if int(b[i])+256*int(b[i+1])==14:
     count+=1;sum_y+=y;lo=mini(lo,y);hi=maxi(hi,y)
     copy[i]=0;copy[i+1]=0;copy[i+2]=0
  groups.append({"count":count,"mean_y":float(sum_y)/maxi(1,count),"min_y":lo,"max_y":hi})
 var row:Dictionary={"label":label,"tick":tick(),"sha256":G.digest(b),"terrain_and_outside_exact":copy==original,"groups":groups}
 observations.append(row);print("SABLE_R02_OBSERVE ",JSON.stringify(row))
 return row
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
 var row:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-sable-orchard-r02.json")))
 points=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("husk-coordinates.json")))
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-sable-orchard-r02.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 original=FileAccess.get_file_as_bytes(data.path_join("../ACR0036-SableOrchard-20270101-1631/sheet-sable-orchard-r01.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if G.digest(raw)!=row.play.sha256 or G.digest(original)!=PARENT_HASH:fail("source identity");return
 var native:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var catalog:Dictionary=native.inspect_material_catalogue()
 var dust:Dictionary=catalog.materials[14]
 if not dust.valid or dust.name.to_lower()!="dust" or dust.state_name!="Powder":fail("native dust identity");return
 print("SABLE_R02_MATERIAL ",dust.id," ",dust.name," ",dust.state_name)
 if not await load_row(row.duplicate(true),raw):fail("positive load");return
 var initial:PackedByteArray=await bytes_play()
 var initial_rear:=rear()
 if initial!=raw or initial_rear.size()!=3:fail("exact positive source");return
 for id in IDS:
  if G.digest(initial_rear[id])!=EXPECTED_REAR[id]:fail("rear original "+id);return
 wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true);wb._name.text="Sable_Orchard_R02"
 if not wb.save_setup():fail("save");return
 var named:Dictionary=Document.read_named("Sable_Orchard_R02")
 if named.has("error") or not named.get("layered",false) or not named.setup.actors.is_empty() or named.document.presentation.lights.size()!=6 or named.baseline.cells!=raw:fail("saved identity");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Sable_Orchard_R02"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Sable_Orchard_R02.json"))!=OK:fail("save copy");return
 if not wb.load_setup() or not await wait_until(idle):fail("reopen");return
 var reopened:PackedByteArray=await bytes_play()
 if reopened!=raw or rear()!=initial_rear:fail("ordinary reopen exact");return
 var p0:=observe("positive exact reopened",reopened)
 var po_start:=tick()
 if not await steps(32):fail("positive 32");return
 var p32:=observe("positive step32",await bytes_play())
 if not await steps(64):fail("positive 96");return
 var p96:=observe("positive step96",await bytes_play())
 if tick()-po_start!=96 or rear()!=initial_rear:fail("positive steps/rear identity");return
 # Matched negative: same coordinates and native material but on purely decorative effects plane.
 var neg:=row.duplicate(true)
 neg.planes.effects.append_array(points.negative_rectangles)
 neg.id="sheet-sable-orchard-r02-negative"
 if not await load_row(neg,original):fail("negative load");return
 var nraw:PackedByteArray=await bytes_play()
 var nrear:=rear()
 var expected:PackedByteArray=initial_rear.effects.duplicate()
 for p:Array in points.points:expected[int(p[1])*EXT.x+int(p[0])]=14
 if nraw!=original or nrear.effects!=expected or nrear.background!=initial_rear.background or nrear.scripted!=initial_rear.scripted:fail("negative exact placement");return
 var n0:=observe("negative rear same coords",nraw)
 var nstart:=tick()
 if not await steps(96):fail("negative 96");return
 var n96:=observe("negative step96",await bytes_play())
 if tick()-nstart!=96 or rear()!=nrear:fail("negative step/rear identity");return
 var passed:bool=true
 for row_ in observations:
  if row_.is_empty() or not row_.terrain_and_outside_exact:passed=false
 for i in range(3):
  if p0.groups[i].count!=points.zones[i].count or p32.groups[i].count!=p0.groups[i].count or p96.groups[i].count!=p0.groups[i].count or p32.groups[i].mean_y<p0.groups[i].mean_y+10.0 or p96.groups[i].mean_y<p0.groups[i].mean_y+35.0 or n0.groups[i].count!=0 or n96.groups[i].count!=0:passed=false
 # Ensure the player can reopen the unstepped authored start after both trials.
 wb._name.text="Sable_Orchard_R02"
 if not wb.load_setup() or not await wait_until(idle):fail("final reopen");return
 var final:=await bytes_play()
 passed=passed and final==raw and rear()==initial_rear
 var f:=FileAccess.open(out.path_join("receipt-native-r02.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"material":{"id":dust.id,"name":dust.name,"state":dust.state_name},"renderer":DisplayServer.get_name(),"native_workers":2,"native_extent":[EXT.x,EXT.y],"positive_steps":96,"negative_steps":96,"initial_rear_exact":true,"rear_unchanged_in_positive":true,"negative_rear_exact":true,"ordinary_reopen_exact":final==raw,"source_raw_sha256":G.digest(initial),"full_native_bytes":final.size(),"lights":6,"actors":0,"observations":observations,"no_route_claim":true}, "  "))
 f.close();print("SABLE_R02_PASSED ",passed)
 host.queue_free();await process_frame;quit(0 if passed else 3)

