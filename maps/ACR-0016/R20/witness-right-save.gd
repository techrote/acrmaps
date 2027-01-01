extends SceneTree
const Maps=preload("res://scripts/workbench_exemplar_maps.gd")
const B=preload("res://scripts/workbench_material_baseline.gd")
const G=preload("res://scripts/workbench_generated_map.gd")
const Setup_=preload("res://scripts/workbench_setup.gd")
const EXT:=Vector2i(1536,768)
const ZONE:=Rect2i(344,406,154,89)
var host:Variant
var wb:Variant
var out:String
var data:String
var initial:PackedByteArray
var rows:Array=[]
var edit_receipt:Dictionary={}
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
 printerr("SILT_R20_FAIL ",msg);quit(2)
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
func mat(b:PackedByteArray,x:int,y:int)->int:
 var i:=3*(y*EXT.x+x)
 return int(b[i])+256*int(b[i+1])
func outside_exact(a:PackedByteArray,b:PackedByteArray)->bool:
 if a.size()!=EXT.x*EXT.y*3 or b.size()!=a.size():return false
 if a.slice(0,3*EXT.x*ZONE.position.y)!=b.slice(0,3*EXT.x*ZONE.position.y):return false
 if a.slice(3*EXT.x*ZONE.end.y)!=b.slice(3*EXT.x*ZONE.end.y):return false
 for y in range(ZONE.position.y,ZONE.end.y):
  var start:=3*EXT.x*y
  if a.slice(start,start+ZONE.position.x*3)!=b.slice(start,start+ZONE.position.x*3):return false
  if a.slice(start+ZONE.end.x*3,start+EXT.x*3)!=b.slice(start+ZONE.end.x*3,start+EXT.x*3):return false
 return true
func observe(label:String,b:PackedByteArray)->Dictionary:
 if b.size()!=EXT.x*EXT.y*3:return {}
 var bins:Array=[0,0,0]
 var wrong:=0
 for y in range(ZONE.position.y,ZONE.end.y):
  for x in range(ZONE.position.x,ZONE.end.x):
   var m:=mat(b,x,y)
   if m==29:
    if y>=470 and x<419:bins[0]+=1
    elif y>=470 and x>=422:bins[1]+=1
    else:bins[2]+=1
   elif m!=0 and m!=1:wrong+=1
 var rr:Dictionary={"label":label,"tick":tick(),"bins":bins,"stock_total":bins[0]+bins[1]+bins[2],"unexpected":wrong,"sha256":G.digest(b)}
 rows.append(rr);print("SILT_R20_ARM ",JSON.stringify(rr))
 return rr
func run()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:fail("arguments");return
 data=args[0];out=args[1]
 if DisplayServer.get_name()!="headless":fail("headless only");return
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
 var row:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("sheet-siltcrown-r20.json")))
 var selector:Variant=JSON.parse_string(FileAccess.get_file_as_string(data.path_join("selector.json")))
 if not row is Dictionary or not selector is Dictionary:fail("recipe");return
 var raw:=FileAccess.get_file_as_bytes(data.path_join("sheet-siltcrown-r20.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var parent:=FileAccess.get_file_as_bytes(data.path_join("../R19/sheet-siltcrown-r19.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 if G.digest(parent)!="0785bdeb11fcacfcee1cb7512647d1343ad6a0c638b31276acaca19db1fb2113" or not outside_exact(raw,parent):fail("parent identity");return
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):fail(str(baseline));return
 row.baseline=baseline
 var bridge:Variant=ClassDB.instantiate(&"CyberDemoBridge")
 var doc:=Maps.make(row,bridge.default_liquid_policy())
 if not wb.ensure_strata().load_document(doc,false) or not await wait_until(idle):fail("layered load");return
 initial=await bytes_play()
 if initial!=raw:fail("full authored native Play");return
 wb._name.text="Silt-Crown-v20";wb.lighting.suggest(row.lighting);wb.workspace_layout.set_collapsed(true)
 if not wb.save_setup():fail("ordinary save");return
 var fp:String=ProjectSettings.globalize_path(Setup_._path("Silt-Crown-v20"))
 if DirAccess.copy_absolute(fp,out.path_join("workbench-Silt-Crown-v20.json"))!=OK:fail("copy save");return
 var before:=observe("authored stock",initial)
 if before.bins!=[0,0,35] or before.unexpected!=0:fail("initial stock");return
 var edits:Dictionary={}
 for q:Array in selector.left:edits[Vector2i(int(q[0]),int(q[1]))]=0
 for q:Array in selector.right:edits[Vector2i(int(q[0]),int(q[1]))]=1
 var paint:=PackedInt32Array()
 var ordered:Array=edits.keys()
 ordered.sort_custom(func(a:Vector2i,b:Vector2i)->bool:return a.y<b.y or (a.y==b.y and a.x<b.x))
 for p:Vector2i in ordered:paint.append_array(PackedInt32Array([p.x,p.y,edits[p]]))
 wb.paint_editor.cells_operation_finished.connect(func(t:int,r:Dictionary)->void:if t==20: edit_receipt=r)
 if not wb.paint_editor.commit_cells(paint,"Mirror sample chute ribbon",20) or not await wait_until(func()->bool:return idle() and not edit_receipt.is_empty()):fail("ordinary mirror edit");return
 print("SILT_R20_EDIT ",JSON.stringify(edit_receipt))
 var mirrored:PackedByteArray=await bytes_play()
 print("SILT_R20_EDIT_ID ",G.digest(mirrored)," equal=",mirrored==initial," outside=",outside_exact(mirrored,initial))
 if mirrored==initial or not outside_exact(mirrored,initial):
  var diff:=0;var first:=Vector2i(-1,-1)
  for y in range(EXT.y):
   for x in range(EXT.x):
    var i:=3*(y*EXT.x+x)
    if not ZONE.has_point(Vector2i(x,y)) and mirrored.slice(i,i+3)!=initial.slice(i,i+3):
     diff+=1;if first.x<0:first=Vector2i(x,y)
  fail("edit outside zone: "+str(diff)+" first "+str(first));return
 for p:Vector2i in edits:
  if mat(mirrored,p.x,p.y)!=edits[p]:fail("mirror material readback");return
 if G.digest(mirrored)!="c17f926ca0e3483283590c326324848bd4efb51b22637bc6b5a3ab54ee67dca6":fail("tested right hash");return
 wb._name.text="Silt-Crown-v20-Right"
 if not wb.save_setup():fail("ordinary right save");return
 var rightfp:String=ProjectSettings.globalize_path(Setup_._path("Silt-Crown-v20-Right"))
 if DirAccess.copy_absolute(rightfp,out.path_join("workbench-Silt-Crown-v20-Right.json"))!=OK:fail("copy right save");return
 if not wb.load_setup() or not await wait_until(idle):fail("right reopen");return
 var reopened:PackedByteArray=await bytes_play()
 var passed:bool=reopened==mirrored
 var f:=FileAccess.open(out.path_join("receipt-right-save.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"passed":passed,"renderer":DisplayServer.get_name(),"right_tested_hash":G.digest(mirrored),"right_reopen_hash":G.digest(reopened),"actual_steps":0,"native_bytes":reopened.size()}, "  "))
 f.close();print("SILT_R20_RIGHT_SAVE_PASSED ",passed);host.queue_free();await process_frame;quit(0 if passed else 3)
