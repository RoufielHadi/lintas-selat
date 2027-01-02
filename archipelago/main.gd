extends Node3D

const Flight = preload("res://flight.gd")
const Fleet = preload("res://fleet.gd")
const Landscape = preload("res://landscape.gd")
var ports: Array
var index := 0
var terrain: Node3D
var drone := Node3D.new()
var boat := Node3D.new()
var cargo := Node3D.new()
var camera := Camera3D.new()
var hud := Label.new()
var ocean := ShaderMaterial.new()
var blades: Array
var pilot := Flight.new()
var parcel := Flight.new()
var q: PackedFloat64Array
var drop := PackedFloat64Array()
var elapsed := 0.0
var battery := 100.0
var overview := true
var result := ""
var completed := ConfigFile.new()
var save_path := "user://ekspedisi.cfg"
var paused := false
var zoom := 1.0
var orbit := 0.0
var marker := Label.new()
var rig := 0

func _ready():
	ports = JSON.parse_string(FileAccess.get_file_as_string("res://ports.json"))
	completed.load(save_path)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = ProceduralSkyMaterial.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_density = 0.000035
	env.ambient_light_energy = .53
	env.tonemap_exposure = .78
	camera.environment = env
	camera.far = 15000
	camera.fov = 53
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46,-34,0)
	sun.shadow_enabled = true
	sun.light_energy = 1.15
	for node in [camera,sun,drone,boat,cargo]:
		add_child(node)
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(280,280)
	plane.subdivide_width = 256
	plane.subdivide_depth = 256
	water.mesh = plane
	ocean.shader = preload("res://ocean.gdshader")
	water.material_override = ocean
	water.extra_cull_margin = 8000
	add_child(water)
	Fleet.ship(boat)
	Fleet.dock(self)
	blades = Fleet.drone(drone)
	Fleet.part(cargo,Vector3.ZERO,Vector3(1.1,.95,1),"f9e6c6")
	for i in 2:
		Fleet.part(cargo,Vector3(0,0,.505),Vector3(.66,.2,.03),"d74334").rotation.z=i*PI/2
	Fleet.part(drone,Vector3(0,-.8,0),Vector3(.05,1.2,.05),"1d384b")
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color("092438e8")
	style.set_corner_radius_all(12)
	style.set_content_margin_all(16)
	panel.add_theme_stylebox_override("panel",style)
	panel.position = Vector2(24,22)
	panel.add_child(hud)
	add_child(panel)
	hud.add_theme_font_size_override("font_size",17)
	hud.add_theme_color_override("font_color",Color("fff4d5"))
	marker.text = "▼"
	marker.add_theme_color_override("font_color",Color("ffc54a"))
	marker.add_theme_constant_override("outline_size",6)
	marker.add_theme_font_size_override("font_size",25)
	add_child(marker)
	pilot.mass = 6
	pilot.drag = .09
	select(0)

func select(i: int):
	index = posmod(i,ports.size())
	orbit = 0
	if terrain:
		terrain.free()
	terrain = Landscape.new()
	add_child(terrain)
	terrain.build(ports[index])
	Fleet.bridge(terrain,ports[index].spacing)
	parcel.wind = ports[index].wind
	pilot.wind = parcel.wind
	reset()

func reset():
	q = PackedFloat64Array([0,14,0,0,0,0])
	drop.clear()
	result = ""
	elapsed = 0
	battery = 100
	paused = false
	cargo.visible = true
	boat.position = Flight.deck(0)
	drone.position = Flight.point(q)
	cargo.position = drone.position-Vector3.UP*1.75

func _unhandled_key_input(e: InputEvent):
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_UP: zoom = maxf(.25, zoom-.15)
		KEY_DOWN: zoom = minf(1.25, zoom+.15)
		KEY_N: orbit = deg_to_rad(ports[index].bearing)
		KEY_G: OS.shell_open(ports[index].mission_url)
		KEY_C: rig = (rig+1)%3
		KEY_RIGHT: select(index+1)
		KEY_LEFT: select(index-1)
		KEY_TAB: overview = not overview
		KEY_R: reset()
		KEY_P: paused = not paused
		KEY_SPACE:
			if drop.is_empty() and result.is_empty() and not paused and not overview:
				drop = q.duplicate()
				drop[1] -= 1.75
		KEY_ESCAPE: get_tree().quit()

func _physics_process(_delta):
	if overview or paused or result!="":
		return
	advance(Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),int(Input.is_key_pressed(KEY_E))-int(Input.is_key_pressed(KEY_Q)),int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W))))

func advance(stick: Vector3):
	var h := Flight.H
	elapsed += h
	ocean.set_shader_parameter("seconds",elapsed)
	boat.position = Flight.deck(elapsed)
	boat.rotation.z = .04*sin(elapsed*1.6)
	boat.rotation.x = .025*cos(elapsed*1.9)
	if drop.is_empty():
		var thrust := stick*12-Vector3(q[3],q[4],q[5])*1.8+Vector3.UP*9.81
		q = pilot.step(q,thrust)
		battery -= h*(.45+.004*thrust.length_squared())
		drone.position = Flight.point(q)
		drone.rotation = Vector3(q[5]*.025,0,-q[3]*.025)
		cargo.position = drone.position-Vector3.UP*1.75
		if q[0]<-8 and q[0]>-18 and q[2]>-23 and q[1]<20:
			result = "Memasuki zona derek"
		elif battery<=0 or q[1]<5 or q[1]>80 or abs(q[0])>35 or q[2]>1 or q[2]<-72:
			result = "Baterai habis atau keluar koridor"
	else:
		var prev := cargo.position
		drop = parcel.step(drop)
		cargo.position = Flight.point(drop)
		var a := Flight.clearance(prev,elapsed-h)
		var b := Flight.clearance(cargo.position,elapsed)
		if a>=0 and b<=0:
			var f := Flight.crossing(prev,cargo.position,elapsed-h,h)
			var hit := prev.lerp(cargo.position,f)
			var local := Flight.relative(hit,elapsed-h+f*h)
			if Vector2(local.x,local.z).length()<=3:
				result = "Bantuan diterima"
				completed.set_value("medis",ports[index].name,true)
				if completed.save(save_path)!=OK:
					result += " • progres gagal disimpan"
				cargo.position = hit
			elif abs(local.x)<8 and abs(local.z)<4:
				result = "Di luar lingkaran"
		if cargo.position.y-.475<=Flight.wave(drop[0],drop[2],elapsed):
			result = "Paket jatuh ke laut"
	for blade in blades:
		blade.rotate_y(h*93)

func _process(dt):
	var s: Dictionary = ports[index]
	var title := "%02d / 30    %s    •    %s" % [index+1,s.name,"TERKIRIM" if completed.has_section_key("medis",s.name) else "BANTUAN MEDIS"]
	marker.visible = overview
	if overview:
		orbit += dt*(int(Input.is_key_pressed(KEY_A))-int(Input.is_key_pressed(KEY_D)))
		camera.position = Vector3(0,1750,1150).rotated(Vector3.UP,orbit)*zoom*s.spacing/38.0
		camera.look_at(Vector3.ZERO)
		marker.position = camera.unproject_position(Vector3.ZERO)-Vector2(10,31)
		hud.text = title+"\n"+s.note+"\n%.3f°, %.3f°    •    Arah laut %d°\n← →  Pilih pelabuhan      Tab  Terbang" % [s.lat,s.lon,s.bearing]
		hud.text += "\n↑ ↓  Zoom    A/D  Orbit    N  Utara    G  Google Earth"
		hud.text += "\nTitik misi   %.5f°, %.5f°" % [s.start[0],s.start[1]]
	else:
		var pos := drone.position if drop.is_empty() else cargo.position
		camera.position = pos+[Vector3(0,6,13),Vector3(0,42,0.1),Vector3(12,4,-11)][rig]
		camera.look_at(pos+Vector3(0,-2,-3) if rig==0 else pos)
		var dx := boat.position.x-pos.x
		var dz := pos.z-boat.position.z
		hud.text = title+"\nRK4   %.1f m   %.1f m/s   %.0f%%   Angin %+.1f m/s\nTarget    kanan %+.1f m    maju %+.1f m\nWASD  Gerak    Q/E  Turun/naik    Spasi  Lepas\nTab  Atlas    P  Jeda    R  Ulang" % [pos.y,Vector3(q[3],q[4],q[5]).length(),battery,parcel.wind,dx,dz]
		hud.text += "    C  Kamera"
		if paused or result!="":
			hud.text += "\n"+("Jeda" if paused else result)
