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
var ui
var sun := DirectionalLight3D.new()
var campaign: Array
var mode := "menu"
var level := 0
var leg := 0
var practice := false
var expedition := true
var scenario := false
var tools := 0
var contract := 0
var saved_ok := true
var quality := 1
var assist := true
var follow := true
var obstacles := Node3D.new()
var aim := Vector3.ZERO
var error_m := -1.0
var release_time := 0.0
var target_rate := .19
var settings := ConfigFile.new()

var survivor := Node3D.new()
var target_time := 0.0
var rescued := false
var lab
var crew := false
var difficulty := ["Mudah","Sedang","Sulit"]
var gear := ["Standar","Baterai +25%","Parasut","Winch"]
var contracts := ["Reguler","Prioritas • 24 detik","Titipan • tambahan 0,3 kg"]
var keys := [KEY_W,KEY_S,KEY_A,KEY_D,KEY_Q,KEY_E]
var actions := ["maju","mundur","kiri","kanan","turun","naik"]
var rig := 0

func _ready():
	ports = JSON.parse_string(FileAccess.get_file_as_string("res://ports.json"))
	completed.load(save_path)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky_mat=ShaderMaterial.new()
	sky_mat.shader=preload("res://sky.gdshader")
	env.sky.sky_material=sky_mat
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_density = 0.000035
	env.ambient_light_energy = .53
	env.tonemap_exposure = .78
	camera.environment = env
	camera.far = 15000
	camera.fov = 58
	sun.rotation_degrees = Vector3(-46,-34,0)
	sun.shadow_enabled = true
	sun.light_energy = 1.15
	for node in [camera,sun,drone,boat,cargo]:
		add_child(node)
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(280,280)
	plane.subdivide_width = 184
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
	add_child(obstacles)
	add_child(survivor)
	Fleet.part(survivor,Vector3.ZERO,Vector3(2.4,.4,2.4),"ff7416",true)
	Fleet.part(survivor,Vector3.UP*.65,Vector3(.6,1,.6),"ffbf3c",true)
	Fleet.part(survivor,Vector3.UP*1.3,Vector3(.43,.44,.43),"cd9069",true)
	survivor.position=Vector3(4,.4,-26)
	campaign = JSON.parse_string(FileAccess.get_file_as_string("res://campaign.json"))
	settings.load("user://pilihan.cfg")
	for i in actions.size():
		if not InputMap.has_action(actions[i]):InputMap.add_action(actions[i])
		map_key(i,settings.get_value("tombol",actions[i],keys[i]))
	ui = preload("res://console.gd").new()
	ui.game = self
	add_child(ui)
	lab = preload("res://lab.gd").new()
	quality = settings.get_value("grafis","mutu",1)
	if "--low" in OS.get_cmdline_user_args():
		quality = 0
	apply_quality()
	pilot.mass = 6
	pilot.drag = .09
	select(0)

func select(i: int):
	index = posmod(i,ports.size())
	orbit = 0
	if terrain:
		terrain.free()
	for child in obstacles.get_children():
		child.free()
	terrain = Landscape.new()
	add_child(terrain)
	terrain.build(ports[index])
	Fleet.bridge(terrain,ports[index].spacing)
	parcel.wind = ports[index].wind
	pilot.wind = parcel.wind
	reset()

func reset():
	survivor.visible=false
	drone.rotation=Vector3.ZERO
	boat.rotation=Vector3.ZERO
	ocean.set_shader_parameter("seconds",0.)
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

func map_key(i:int,k:int):
	var e := InputEventKey.new()
	e.keycode = k
	keys[i]=k
	InputMap.action_erase_events(actions[i])
	InputMap.action_add_event(actions[i],e)

func apply_quality():
	sun.shadow_enabled = quality>0
	sun.directional_shadow_max_distance = [50,120,250][quality]
	get_viewport().scaling_3d_scale = [.72,1.,1.][quality]
	get_viewport().msaa_3d = [0,1,2][quality]
	Engine.max_fps = [30,45,60][quality]
	camera.far = [5500,9000,15000][quality]
	camera.environment.ssao_enabled = quality==2 and RenderingServer.get_current_rendering_method()=="forward_plus"
	ocean.set_shader_parameter("detail",quality>0)

func route() -> Dictionary:
	return campaign[level][index]

func freight() -> Dictionary:
	return route().legs[leg]

func code(i:int) -> String:
	return "%d-%d"%[level+1,i]

func unlocked() -> bool:
	return practice or route().start or completed.has_section_key("bintang",code(index-1))

func record(next:int):
	if practice or scenario:
		return
	completed.set_value("posisi",code(index),next)
	completed.set_value("terakhir","data",[index,level,next,expedition,tools,contract])
	saved_ok = completed.save(save_path)==OK

func resume_game():
	var data = completed.get_value("terakhir","data",[0,0,0,true,0,0])
	level = data[1]
	leg = data[2]
	expedition = data[3]
	tools = data[4]
	contract = data[5]
	practice = false
	select(data[0])
	screen("brief")

func screen(next:String):
	mode = next
	overview = next!="flight"
	paused = next=="pause"
	ui.cursor=0
	ui.overlay=0
	if next=="lab" or next=="talk":
		lab.page=0
		lab.restart(self)
	if next=="menu" or next=="map":
		for node in obstacles.get_children():node.free()
		reset()
		overview=true

func launch():
	reset()
	screen("flight")
	var data := route()
	target_rate = .19 if scenario else .19*float(data.speed)/.4
	parcel.mass = 1.0 if scenario else freight().mass+(.3 if contract==2 else 0.)
	parcel.drag = .09 if tools==2 else .019
	battery = 125 if tools==1 else 100
	assist = level<2
	error_m = -1.
	crew = not scenario and expedition and (index==4 or (index==8 and leg==data.legs.size()-1))
	for child in obstacles.get_children():
		child.free()
	rescued=false
	survivor.visible=crew
	if not scenario:
		for kind in freight().obstacles:
			var obj := Node3D.new()
			obstacles.add_child(obj)
			obj.name = kind
			if kind=="M":
				Fleet.part(obj,Vector3(0,9,0),Vector3(.65,18,.65),"fa6245",true)
				for j in 5:
					Fleet.part(obj,Vector3(0,3*j+3,0),Vector3(.68,1,.68),"ffffff",true)
			elif kind=="K":
				Fleet.part(obj,Vector3(0,14,0),Vector3(20,.16,.16),"eb9328")
				for side in [-10,10]:
					Fleet.part(obj,Vector3(side,8,0),Vector3(.3,16,.3),"424952")
			else:
				for j in 6:
					Fleet.part(obj,Vector3(j-3,16+.4*sin(j),0),Vector3(.85,.12,.26),"eeeeea").rotation.z=sin(j)*.35
			obj.position.z=-17-23*(obj.get_index())
		record(leg)
	camera.environment.fog_density = {"Cerah":.000035,"Gerimis":.00065,"Badai":.002}[data.weather]
	sun.light_energy = {"Cerah":1.15,"Gerimis":.86,"Badai":.64}[data.weather]

func release():
	if not drop.is_empty() or result!="":
		return
	if crew and not rescued:
		return
	release_time=elapsed
	drop = q.duplicate()
	drop[1] -= 1.75

func _unhandled_key_input(e: InputEvent):
	if e.pressed and not e.echo:
		ui.press(e.keycode)

func _physics_process(dt):
	if mode=="lab" or mode=="talk":
		lab.update(self,dt)
	if overview or paused or result!="":
		return
	advance(Vector3(Input.get_axis("kiri","kanan"),Input.get_axis("turun","naik"),Input.get_axis("maju","mundur")))
	if result!="":
		screen("result")

func forecast():
	var path := q.duplicate()
	path[1]-=1.75
	for i in 120:
		path=parcel.step(path,Vector3.ZERO,.05)
		if tools==3:
			path[4]=-2.5
			path[0]=q[0]
			path[2]=q[2]
		target_time=elapsed+(i+1)*.05
		if path[1]<=Flight.deck(target_time,target_rate).y+.475:
			break
	aim=Flight.point(path)

func advance(stick: Vector3):
	var h := Flight.H
	elapsed += h
	ocean.set_shader_parameter("seconds",elapsed)
	boat.position = Flight.deck(elapsed,target_rate)
	boat.rotation.z = .04*sin(elapsed*1.6)
	boat.rotation.x = .025*cos(elapsed*1.9)
	if crew and not rescued and Vector2(q[0]-4,q[2]+26).length()<4 and q[1]<=10:
		rescued=true
		survivor.visible=false
	if contract==1 and elapsed>24:
		result="Waktu kontrak habis"
		return
	if drop.is_empty():
		for obj in obstacles.get_children():
			if obj.name=="B":
				obj.position.x=5*sin(elapsed*1.8)
				obj.position.y=.6*sin(3*elapsed)
			if abs(q[2]-obj.position.z)<1.7:
				var dx=abs(q[0]-obj.position.x)
				if (obj.name=="B" and dx<4 and abs(q[1]-16-obj.position.y)<1.9) or (obj.name=="M" and dx<2.3 and q[1]<20) or (obj.name=="K" and dx<11 and q[1]>13):
					result="Tabrakan di jalur"
					return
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
		if tools==3:
			drop[4]=-2.5
			drop[0]=q[0]
			drop[2]=q[2]
		cargo.position = Flight.point(drop)
		var rel := Flight.relative(cargo.position,elapsed,target_rate)
		if abs(rel.x+6)<2.05 and abs(rel.z)<3.55 and rel.y<3.2 and rel.y>=0:
			result="Paket menabrak kabin"
			return
		var a := Flight.clearance(prev,elapsed-h,target_rate)
		var b := Flight.clearance(cargo.position,elapsed,target_rate)
		if a>=0 and b<=0:
			var f := Flight.crossing(prev,cargo.position,elapsed-h,h,target_rate)
			var hit := prev.lerp(cargo.position,f)
			var local := Flight.relative(hit,elapsed-h+f*h,target_rate)
			error_m=Vector2(local.x,local.z).length()
			if abs(local.x)<=7.45 and abs(local.z)<=3.45 and error_m<=[3.,2.5,2.][level]:
				result = "Bantuan diterima"
				if scenario:
					completed.set_value("medis",ports[index].name,true)
					saved_ok=completed.save(save_path)==OK
				elif not practice:
					var next := leg+1
					if next>=route().legs.size():
						completed.set_value("bintang",code(index),maxi(completed.get_value("bintang",code(index),0),3 if error_m<1 else 2))
						next=0
					record(next)
					if next==0 and index<29:
						completed.set_value("terakhir","data",[index+1,level,0,expedition,tools,contract])
						saved_ok=completed.save(save_path)==OK
				cargo.position = hit
			elif abs(local.x)<8 and abs(local.z)<4:
				result = "Di luar lingkaran"
		if abs(drop[0])<=19 and drop[2]>=-6 and cargo.position.y<=2.475:
			result="Paket jatuh di dermaga"
			cargo.position.y=2.475
		elif cargo.position.y-.475<=Flight.wave(drop[0],drop[2],elapsed):
			result = "Paket jatuh ke laut"
	for blade in blades:
		blade.rotate_y(h*(85+abs(q[4])*4))


var interval := 0.
func _process(dt):
	var pos := drone.position if drop.is_empty() or not follow else cargo.position
	var eye := Vector3(19,11,26)
	var look := Vector3(-3,6,0)
	if mode=="map" or mode=="atlas":
		orbit += dt*(Input.get_axis("kanan","kiri"))
		eye=Vector3(0,1750,1150).rotated(Vector3.UP,orbit)*zoom*ports[index].spacing/38.
		look=Vector3.ZERO
	elif mode in ["flight","pause","result"]:
		eye=pos+[Vector3(0,6,13),Vector3(0,42,.1),Vector3(0,.1,-1.7)][rig]
		look=pos+[Vector3(0,-2,-3),Vector3.ZERO,Vector3(0,-4,-16)][rig]
		if mode=="result":
			eye=cargo.position+Vector3(8,10,-9)
			look=cargo.position
		if mode=="flight" and drop.is_empty() and assist:
			interval-=dt
			if interval<=0:
				interval=.1
				forecast()
	elif mode in ["lab","talk"]:
		eye=Vector3(27,15,-25)
		look=Vector3(-6,6,-42)
	elif mode=="dock":
		orbit+=dt*.26
		eye=drone.position+Vector3(4,1.5,5).rotated(Vector3.UP,orbit)
		look=drone.position-Vector3.UP*.6
	else:
		orbit+=dt*.08
		eye=Vector3(14+sin(orbit)*4,17,13)
		look=Vector3(-5,9,-8)
	camera.position=camera.position.lerp(eye,1-exp(-dt*12)) if mode=="flight" and rig==0 and camera.position.distance_to(eye)<20 else eye
	camera.look_at(look)
	ui.queue_redraw()
