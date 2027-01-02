extends SceneTree

var g
var visual:=false
var testfile:="user://journey-%d.cfg"%OS.get_process_id()

func _initialize():
	run.call_deferred()

func create():
	g=preload("res://main.tscn").instantiate()
	g.save_path=testfile
	root.add_child(g)
	g.set_physics_process(false)

func key(k):
	var e:=InputEventKey.new()
	e.keycode=k
	e.pressed=true
	g._unhandled_key_input(e)

func snap(title):
	if visual:
		for j in 5:await RenderingServer.frame_post_draw
		var picture=root.get_texture().get_image()
		assert(picture.save_png("res://bukti/visual/"+title+".png")==OK)

func fly():
	for i in 940:
		g.advance(Vector3(1 if i<200 else 0,0,-1))

func run():
	visual=DisplayServer.get_name()!="headless"
	create()
	await snap("01_menu_utama")
	key(KEY_ENTER)
	assert(g.mode=="difficulty")
	key(KEY_ENTER)
	await snap("02_pilih_misi")
	key(KEY_RIGHT)
	key(KEY_ENTER)
	assert(g.mode=="map")
	key(KEY_LEFT)
	key(KEY_ENTER)
	assert(g.mode=="brief")
	await snap("03_briefing")
	key(KEY_ENTER)
	await snap("04_dermaga")
	key(KEY_ENTER)
	assert(g.mode=="flight")
	await snap("05_drone")
	key(KEY_C)
	assert(g.rig==1)
	key(KEY_C)
	key(KEY_C)
	key(KEY_P)
	g._physics_process(.01)
	assert(g.elapsed==0)
	key(KEY_P)
	for i in 940:
		g.advance(Vector3(1 if i<200 else 0,0,-1))
		if i==510:await snap("06_penerbangan")
	await snap("07_kapal")
	key(KEY_SPACE)
	await snap("08_pelepasan_paket")
	for i in 300:
		g._physics_process(1./120)
		if i==100:await snap("09_paket_jatuh")
	print(g.mode," ",g.result," ",g.error_m)
	assert(g.mode=="result" and g.result=="Bantuan diterima")
	await snap("10_misi_berhasil")
	key(KEY_ENTER)
	assert(g.leg==1 and g.mode=="brief")
	g.free()
	create()
	key(KEY_DOWN)
	key(KEY_ENTER)
	assert(g.leg==1 and g.mode=="brief")
	key(KEY_ENTER)
	key(KEY_ENTER)
	fly()
	key(KEY_SPACE)
	for i in 300:g._physics_process(1./120)
	assert(g.result=="Bantuan diterima")
	key(KEY_ENTER)
	assert(g.index==1 and g.unlocked())
	g.select(0)
	g.launch()
	for tick in 300:g.advance(Vector3.FORWARD)
	key(KEY_SPACE)
	for i in 300:g._physics_process(1./120)
	assert(g.result=="Paket jatuh ke laut")
	await snap("11_misi_gagal")
	key(KEY_ENTER)
	g.battery=.00001
	g._physics_process(.01)
	assert(g.result.contains("Baterai"))
	key(KEY_ENTER)
	for i in 350:
		if g.result=="":g.advance(Vector3.LEFT)
	assert(g.result.contains("derek"))
	key(KEY_R)
	g.launch()
	key(KEY_R)
	assert(g.elapsed==0.)
	key(KEY_ESCAPE)
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_ENTER)
	assert(g.mode=="menu")
	for i in 4:key(KEY_DOWN)
	key(KEY_ENTER)
	assert(g.mode=="lab")
	key(KEY_RIGHT)
	key(KEY_PERIOD)
	g.lab.update(g,0)
	assert(g.lab.step==1)
	await snap("12_laboratorium")
	key(KEY_ESCAPE)
	g.screen("talk")
	key(KEY_ENTER)
	assert(g.lab.page==1)
	await snap("16_presentasi")
	key(KEY_ESCAPE)
	g.screen("settings")
	await snap("13_pengaturan")
	for i in [0,2]:
		g.quality=i
		g.apply_quality()
		g.launch()
		await snap("14_grafis_low" if i==0 else "15_grafis_high")
	if visual:
		for i in [0,1,4,2,29]:
			g.select(i)
			g.screen("map")
			await snap("atlas_%02d_%d"%[i,root.size.x])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(testfile))
	print("JOURNEY PASS ",root.size)
	quit()
