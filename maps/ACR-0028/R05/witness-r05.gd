extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Document=preload("res://scripts/depth/workbench_layer_document.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const EXT:=Vector2i(2048,1024)
const ZONE:=Rect2i(530,190,150,120)
const IDS=["scripted","effects","background"]
var host:Variant
var wb:Variant
var out:String
var data:String
var initial:PackedByteArray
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
 printerr("CATENARY_R05_FAIL ",msg);quit(2)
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
func rear()->Dictionary:
 var ret:Dictionary={}
 for id in IDS:
  var b:PackedByteArray=wb.ensure_strata().layer_owner.layer_materials(id)
  if b.size()!=EXT.x*EXT.y:return {}
  ret[id]=G.digest(b)
 return ret
func outside_exact(a:PackedByteArray,b:PackedByteArray)->bool:
 if a.size()!=EXT.x*EXT.y*3 or b.size()!=a.size():return false
 if a.slice(0,3*EXT.x*ZONE.position.y)!=b.slice(0,3*EXT.x*ZONE.position.y):return false
 if a.slice(3*EXT.x*ZONE.end.y)!=b.slice(3*EXT.x*ZONE.end.y):return false
 for y in range(ZONE.position.y,ZONE.end.y):
  var start:=3*EXT.x*y
  if a.slice(start,start+ZONE.position.x*3)!=b.slice(start,start+ZONE.position.x*3):return false
  if a.slice(start+ZONE.end.x*3,start+EXT.x*3)!=b.slice(start+ZONE.end.x*3,start+EXT.x*3):return false
 return true
func observe(label:String)->Dictionary:
 var b:PackedByteArray=await bytes_play()
 if not outside_exact(initial,b):return {}
 var stock:Array=[0,0];var below:Array=[0,0];var gates:Array=[0,0];var fixed:=true;var unexpected:=0
 for y in range(ZONE.position.y,ZONE.end.y):
  for x in range(ZONE.position.x,ZONE.end.x):
   var i:=3*(y*EXT.x+x)
   var m:=int(b[i])+256*int(b[i+1])
   var old:=int(initial[i])+256*int(initial[i+1])
   if old==1 and m!=1:fixed=false
   if m==29:
    var arm:=-1
    if x>=542 and x<596:arm=0
    elif x>=614 and x<668:arm=1
    if arm<0:unexpected+=1
    else:
     stock[arm]+=1
     if y>=242:below[arm]+=1
   if m==76:
    if y>=238 and y<242 and x>=542 and x<596:gates[0]+=1
    elif y>=238 and y<242 and x>=614 and x<668:gates[1]+=1
    else:unexpected+=1
   if m!=0 and m!=1 and m!=29 and m!=76:unexpected+=1
 var row:Dictionary={"label":label,"tick":tick(),"stock":stock,"received":below,"gate_cells":gates,"walls_exact":fixed,"unexpected":unexpected,"outside_zone_exact":true,"full_play_sha256":G.digest(b)}
 rows.append(row);print("CATENARY_R05_ARM ",JSON.stringify(row))
 return row
func valid(r:Dictionary)->bool:
 return not r.is_empty() and r.stock==[360,300] and r.walls_exact and r.unexpected==0 and r.outside_zone_exact
func erase_gate(x0:int)->bool:
 var p:=PackedInt32Array()
 for y in range(238,242):
  for x in range(x0,x0+54):p.append_array(PackedInt32Array([x,y,0]))
 return wb.paint_editor.commit_cells(p,"Remove selected ballast magazine gate") and await wait_until(idle)
func read_raw(folder:String,rev:String)->PackedByteArray:
 return FileAccess.get_file_as_bytes(folder.path_join("sheet-catenary-basilica-"+rev+".play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<3:fail("arguments");return
 data=args[0];out=args[1];var parent:String=args[2]
 if DisplayServer.get_name()!="headless":fail("headless witness only");return
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):fail("isolated profile required");return
 root.size=Vector2i(1440,900)
 set_meta("cybersand_feature","shared_workbench")
 host=load("res://main.tscn").instantiate()
 var water:Dictionary=ClassDB.class_call_static(&"CyberNativeCellWorld",&"gameplay_water_options")
 water.workbench_wave_flow=false
 for k:String in water.keys():
  if k.begins_with("workbench_wave_") and k!="workbench_wave_flow":water.erase(k)
 host.workbench_water_options=water
 root.add_child(host);current_scene=host;wb=host.shared_workbench
 if not await wait_until(idle,120000):fail("initial Workbench");return
 var prior:PackedByteArray=read_raw(parent,"r04")
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-catenary-basilica-r05.json")))
 if not row is Dictionary:fail("recipe");return
 var raw:=read_raw(data,"r05")
 if not outside_exact(raw,prior) or G.digest(prior)!="03d804408e81b002bb2a5852abf786c0f4dfe6b362c6ec42a8d9877514d78109":fail("exact parent");return
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("layered load");return
 initial=await bytes_play()
 if initial!=raw:fail("full native authoring identity");return
 var rear0:=rear()
 if rear0.size()!=3:fail("native rear capture");return
 for id in IDS:
  if Document.plane(wb.ensure_strata().document(),id).rectangles!=Document.plane(doc.document,id).rectangles:fail("native document rectangle identity");return
 wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true)
 wb._name.text="Catenary_Basilica_R05"
 if not wb.save_setup():fail("ordinary save "+str(wb.message));return
 var named:Dictionary=Document.read_named("Catenary_Basilica_R05")
 if named.has("error") or not named.get("layered",false) or named.setup.structures.joins.size()!=2 or named.document.presentation.lights.size()!=12 or not named.setup.actors.is_empty() or named.baseline.cells!=initial:fail("ordinary save identities");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Catenary_Basilica_R05"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Catenary_Basilica_R05.json"))!=OK:fail("copy named save");return
 var before:Dictionary=await observe("authored")
 if not valid(before) or before.received!=[0,0] or before.gate_cells!=[216,216]:fail("authored stock");return
 if not await steps(32):fail("sealed step");return
 var sealed:Dictionary=await observe("both sealed")
 if not valid(sealed) or sealed.received!=[0,0] or sealed.gate_cells!=[216,216]:fail("sealed negative failed "+str(sealed));return
 if not await erase_gate(542):fail("left gate edit");return
 if not await steps(80):fail("left steps");return
 var left:Dictionary=await observe("left open right sealed")
 if not valid(left) or left.received[0]!=360 or left.received[1]!=0 or left.gate_cells!=[0,216]:fail("selective left transfer "+str(left));return
 if not await erase_gate(614):fail("right gate edit");return
 if not await steps(80):fail("right steps");return
 var both:Dictionary=await observe("both released")
 if not valid(both) or both.received!=[360,300] or both.gate_cells!=[0,0]:fail("selective right transfer "+str(both));return
 wb._name.text="Catenary_Basilica_R05"
 if not wb.load_setup() or not await wait_until(idle):fail("ordinary reopen");return
 var reset:PackedByteArray=await bytes_play()
 var rear1:=rear()
 var pass_ok:=reset==initial and rear1==rear0
 var f:=FileAccess.open(out.path_join("receipt-native-r05.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":pass_ok,"renderer":DisplayServer.get_name(),"native_workers":2,"actual_steps":192,"source_raw_sha256":G.digest(initial),"parent_raw_sha256":G.digest(prior),"full_native_bytes":reset.size(),"full_play_reset_exact":reset==initial,"all_rear_reset_exact":rear1==rear0,"rows":rows,"rear_sha256":rear0,"preserved_structure_join_count":named.setup.structures.joins.size(),"preserved_lights":named.document.presentation.lights.size(),"actors":named.setup.actors.size(),"bounded_receiver_test":true,"no_new_route_claim":true}, "  "))
 f.close();print("CATENARY_R05_PASSED ",pass_ok);host.queue_free();await process_frame;quit(0 if pass_ok else 3)

