extends SceneTree

const Flight = preload("res://flight.gd")
func _initialize():
	run.call_deferred()

func run():
	var game = preload("res://main.tscn").instantiate()
	game.save_path = "user://test-%d.cfg" % OS.get_process_id()
	root.add_child(game)
	assert(game.ports.size()==30)
	game.scenario = true
	game.launch()
	for tick in 940:
		game.advance(Vector3(1 if tick<200 else 0,0,-1))
	var release := InputEventKey.new()
	release.keycode = KEY_SPACE
	release.pressed = true
	game._unhandled_key_input(release)
	for tick in 300:
		game._physics_process(Flight.H)
	print("Priok ",game.result," ",game.cargo.position)
	assert(game.result=="Bantuan diterima")
	for i in 30:
		game.select(i)
		game.launch()
		var s = game.ports[i]
		assert(s.heights.size()==193*193)
		assert(s.cover[int(s.origin[1])*193+int(s.origin[0])]==80)
		game.overview = false
		game.drop = PackedFloat64Array([3,12,-54,0,0,0])
		game.cargo.position = Flight.point(game.drop)
		for k in 300:
			game._physics_process(Flight.H)
		assert(game.result=="Bantuan diterima",s.name+" "+game.result)
		print("OK ",s.name)
	var f = Flight.new()
	f.gravity = 0
	f.linear = true
	f.drag = .2
	f.wind = -3
	for method in ["Euler","Heun","Midpoint","RK4"]:
		var q = PackedFloat64Array([0,0,0,10,0,0])
		for j in 100:
			q = f.step(q,Vector3.ZERO,.02,method)
		print("REF ",method," ",String.num(q[0],13)," ",String.num(q[3],13))
	game.select(0)
	game.launch()
	game.drop = PackedFloat64Array([20,12,-54,0,0,0])
	game.cargo.position = Flight.point(game.drop)
	for k in 300:
		game._physics_process(Flight.H)
	assert(game.result=="Paket jatuh ke laut")
	var saved := ConfigFile.new()
	assert(saved.load(game.save_path)==OK and saved.get_section_keys("medis").size()==30)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.save_path))
	print("PASS")
	quit()
