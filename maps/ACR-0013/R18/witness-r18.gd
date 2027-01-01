extends "res://tests/test_workbench_worlds.gd"
const B=preload("res://scripts/workbench_material_baseline.gd")
const D=preload("res://scripts/depth/workbench_layer_document.gd")
const EXT:=Vector2i(2048,1024)
var dest:String
var out:String
var row:Dictionary
var rows:Array=[]
func run()->void:
 ProjectSettings.set_setting("cybersand/native_worker_threads",2)
 root.size=Vector2i(1440,900)
 var args:=OS.get_cmdline_user_args()
 if args.size()<2:quit(2);return
 dest=args[0];out=args[1]
 var profile:=ProjectSettings.globalize_path("user://").replace("\\","/").to_lower()
 if not profile.begins_with(out.replace("\\","/").to_lower()+"/"):quit(2);return
 set_meta("cybersand_feature","shared_workbench")
 var parsed:Variant=JSON.parse_string(FileAccess.get_file_as_string(dest.path_join("sheet-hush-vault-r18.json")))
 if not parsed is Dictionary:quit(2);return
 row=parsed
 var raw:=FileAccess.get_file_as_bytes(dest.path_join("sheet-hush-vault-r18.play")).decompress(EXT.x*EXT.y*3,FileAccess.COMPRESSION_DEFLATE)
 var baseline:=B.restore_plane(2,EXT,raw,row.play.sha256)
 if baseline.has("error"):quit(2);return
 row.baseline=baseline;row.cells=raw
 var passed:=false
 if change_scene_to_file("res://main.tscn")==OK and await ready_gallery(false):
  passed=await proof()
 var receipt={"passed":passed,"checks":checks,"failed":failures,"rows":rows,"native_sha256":_native_sha256,"source_plane_sha256":row.play.sha256,"native_bytes":raw.size()}
 var f:=FileAccess.open(out.path_join("receipt-native-r18.json"),FileAccess.WRITE);f.store_string(JSON.stringify(receipt,"  "));f.close()
 print("HUSH_R18_RESULT ",JSON.stringify(receipt))
 if is_instance_valid(current_scene):current_scene.queue_free()
 await process_frame
 quit(0 if passed and failures.is_empty() else 3)
func ready_gallery(mechanical:bool)->bool:
 var deadline:=Time.get_ticks_msec()+90000
 while Time.get_ticks_msec()<deadline:
  await process_frame
  if not is_instance_valid(current_scene) or not is_instance_valid(current_scene.get("shared_workbench")):continue
  take(current_scene)
  if ui.busy() or ui.applied.is_empty():continue
  if not mechanical:return true
  if ctl==null or not ctl.active() or not ui.breakable.awake:continue
  if Setup_.extent_of(ui.applied)!=EXT:continue
  return true
 return check(false,"native setup timed out")
func advance_r18(n:int)->bool:
 if host.paused and not ui.toggle_pause():return false
 var finish:int=ctl.completed_intervals+n
 if not await until(func()->bool:return ctl.completed_intervals>=finish or not ctl.active(),"advance new annex"):return false
 if not ctl.active() or not ctl.fault.is_empty():return false
 if not host.paused and not ui.toggle_pause():return false
 return ctl.settle_for_pause()
func snap(name:String)->Dictionary:
 var s:Dictionary=ui.foreground.state("repair-west-carrier")
 var e:Dictionary=ui.foreground.state("repair-east-carrier")
 var body:Dictionary=ctl.material.body_summary(int(s.get("body_id",0))) if s.get("body_id",0)>0 else {}
 var bonds={}
 for j:Dictionary in ctl.structures.inspect(Vector2i(1283,385)).get("joins",[]):bonds[j.id]=j.active
 var r:Dictionary={"name":name,"west":s,"east":e,"body":body,"bonds":bonds}
 rows.append(r);print("HUSH_R18_ARM ",JSON.stringify(r));return r
func enable()->bool:
 return ui.breakable.want(true) and await ready_gallery(true)
func proof()->bool:
 var start:=Maps.make(row,ui._liquids.bridge.default_liquid_policy())
 var card:=row.duplicate()
 for k in ["cells","baseline","planes","play"]:card.erase(k)
 card.start_breakable=false;start.map=card
 if not check(ui.ensure_strata().load_document(start,false),"load exact layered R18"):return false
 if not await until(func()->bool:return not ui.busy() and Setup_.extent_of(ui.applied)==EXT,"native admission"):return false
 ui._name.text="HushVault-v18";ui.lighting.suggest(row.lighting)
 if not check(ui.save_setup(),"ordinary baseline save"):return false
 var saved:Dictionary=D.read_named("HushVault-v18")
 if not check(saved.baseline.cells==row.cells and saved.setup.structures.joins.size()==12,"exact baseline and all twelve authored joins"):return false
 if not await enable():return false
 if not await advance_r18(12):return false
 var a:=snap("original")
 if not check(a.west.phase=="attached" and a.east.phase=="attached" and a.bonds["repair-west-primary"] and a.bonds["repair-west-spare"],"original independent carriers; spare tie exists but is not linked"):return false
 if not check(ctl.structures.cut_at(Vector2i(1283,385),2),"cut original west primary"):return false
 if not await advance_r18(85):return false
 var b:=snap("unrepaired")
 if not check(b.west.phase=="physical" and b.west.body_id>0 and b.body.get("structural",0)==1326 and b.body.get("position_y",0)>421.0 and b.east.phase=="attached" and b.bonds["repair-east-primary"] and b.bonds["repair-west-spare"],"unrepaired carrier physically drops, independent east/spare retained"):return false
 if not check(ui.breakable.again(),"ordinary reset before authoring"):return false
 if not await ready_gallery(true):return false
 # Use the existing Structures authoring panel's real selector and link
 # operation; no invented endpoint, no raw document rewrite of the fixture.
 var lab:Variant=ctl._panel
 lab.open();lab.select("foreground","repair-west-carrier")
 var index:=-1
 for i in lab._bond.item_count:
  if lab._bond.get_item_metadata(i)=="repair-west-spare":index=i
 if not check(index>=0 and not lab._bond.is_item_disabled(index),"ordinary free spare selected in authoring panel"):return false
 lab._bond.select(index);lab._link()
 if not check(lab.apply_draft(false),"apply linked spare as authored start"):return false
 ui._name.text="HushVault-v18-repaired"
 if not check(ui.save_setup(),"ordinary repaired save"):return false
 var repaired:Dictionary=D.read_named("HushVault-v18-repaired")
 var linked:bool=false
 for f:Dictionary in repaired.setup.structures.foreground:
  if f.id=="repair-west-carrier":linked="repair-west-spare" in f.joins and "repair-west-primary" in f.joins
 if not check(linked and repaired.baseline.cells==row.cells,"saved two bonds and exact Play/finish bytes"):return false
 if not check(ui.load_setup(),"ordinary repaired reopen"):return false
 if not await ready_gallery(false):return false
 if not ctl.active() and not await enable():return false
 if not await ready_gallery(true):return false
 if not await advance_r18(12):return false
 if not check(ctl.structures.cut_at(Vector2i(1283,385),2),"same primary cut after repair"):return false
 if not await advance_r18(85):return false
 var c:=snap("repaired")
 if not check(c.west.phase=="attached" and c.west.body_id==0 and c.east.phase=="attached" and not c.bonds["repair-west-primary"] and c.bonds["repair-west-spare"] and c.bonds["repair-east-primary"],"actual repaired carrier remains attached; matched primary cut"):return false
 ui._name.text="HushVault-v18"
 if not check(ui.load_setup(),"ordinary original reopen"):return false
 if not await ready_gallery(false):return false
 if not check(ui.applied.get("structures",{})==saved.setup.structures,"ordinary original restored applied attachment document"):return false
 ui._name.text="HushVault-v18-resetverify"
 if not check(ui.save_setup(),"ordinary save again after original reopen"):return false
 var original:Dictionary=D.read_named("HushVault-v18-resetverify")
 return check(original.baseline.cells==row.cells and original.setup.structures==saved.setup.structures,"exact original ordinary reset and original authored bonds")

