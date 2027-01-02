extends RefCounted

static func part(parent: Node3D, pos: Vector3, size: Vector3, color: String, round_part := false) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(color)
	if round_part:
		var cyl := CylinderMesh.new()
		cyl.height = size.y
		cyl.top_radius = size.x/2
		cyl.bottom_radius = size.x/2
		piece.mesh = cyl
	else:
		var box := BoxMesh.new()
		box.size = size
		piece.mesh = box
	piece.material_override = mat
	piece.position = pos
	parent.add_child(piece)
	return piece

static func drone(root: Node3D) -> Array:
	var blades := []
	part(root,Vector3.ZERO,Vector3(1.4,.52,1.5),"1a3044")
	part(root,Vector3(0,.3,0),Vector3(1.22,.18,1.25),"ffa52c")
	part(root,Vector3(0,-.25,-.8),Vector3(.45,.42,.4),"253d4e",true)
	for x in [-1,1]:
		part(root,Vector3(x*.64,-.48,0),Vector3(.08,.6,1),"182439")
		for z in [-1,1]:
			var p := Vector3(x*1.42,.14,z*1.42)
			part(root,p*.5,Vector3(.22,.19,2.1),"334653").rotation.y=x*z*PI/4
			part(root,p,Vector3(.41,.48,.41),"111b28",true)
			part(root,p+Vector3.UP*.17,Vector3(.43,.09,.43),"fa5353" if x<0 else "44ffbf",true)
			blades.append(part(root,p+Vector3.UP*.32,Vector3(2.0,.05,.14),"263548"))
	return blades

static func ship(root: Node3D):
	part(root,Vector3(0,-1.3,0),Vector3(16,2,8),"aa3e32")
	part(root,Vector3(0,-.57,0),Vector3(16,1,8.1),"173c50")
	part(root,Vector3(0,-.04,0),Vector3(16,.08,8),"51867e")
	part(root,Vector3(-6,1.4,0),Vector3(3,3,6),"fff4dc")
	part(root,Vector3(-6,2.35,0),Vector3(3.1,.7,6.1),"204861")
	part(root,Vector3(-6,3.1,0),Vector3(3.6,.22,6.6),"ef7946")
	part(root,Vector3(-6,4.1,0),Vector3(.13,2,.13),"193856")
	part(root,Vector3(0,.015,0),Vector3(6,.03,6),"ffb732",true)
	part(root,Vector3(0,.04,0),Vector3(5.4,.03,5.4),"244655",true)
	for i in 2:
		part(root,Vector3(0,.07,0),Vector3(3,.05,.85),"ffffff").rotation.y=i*PI/2
	for i in 3:
		part(root,Vector3(6,.55,2*i-2),Vector3(3,1.1,1.9),["db5232","ffbb37","36749a"][i])

static func bridge(terrain: Node3D, spacing: float):
	var link := Node3D.new()
	terrain.add_child(link)
	link.rotation.y = -terrain.rotation.y
	var length := (ceilf(83/spacing)+1)*spacing
	part(link,Vector3(0,1.4,(length+30)/2),Vector3(9,1.15,length-30),"5e676f")
	for z in range(34,int(length),10):
		part(link,Vector3(0,2,z),Vector3(.18,.03,5),"ffcd66")
		for side in [-4,4]:
			part(link,Vector3(side,0,z),Vector3(.65,4,.65),"273c46",true)

static func dock(root: Node3D):
	part(root,Vector3(0,.5,12),Vector3(38,3,36),"646f76")
	for i in 15:
		part(root,Vector3(i*2.5-17.5,2.05,-5.6),Vector3(1.4,.12,.6),"ffc14b")
		for j in 2:
			if abs(i-7)>2:
				part(root,Vector3(i*2.5-17.5,3.25+2.55*j,6),Vector3(2.4,2.5,10),["ab4536","277e92","e09c37","495975"][(i+j)%4])
	for x in [-16,-10]:
		for z in [-3,7]:
			part(root,Vector3(x,10,z),Vector3(.7,17,.7),"e06332")
		part(root,Vector3(x,18,-6),Vector3(.8,1,32),"ff9931")
		part(root,Vector3(x,13,-12),Vector3(.09,10,.09),"243947")
		part(root,Vector3(x,8,-12),Vector3(1,.6,2),"fcb63c")
