extends RefCounted

static func part(parent: Node3D, pos: Vector3, size: Vector3, color: String, round_part := false) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(color)
	if round_part:
		var cyl := CylinderMesh.new()
		cyl.radial_segments=12
		cyl.rings=1
		cyl.height = size.y
		cyl.top_radius = size.x/2
		cyl.bottom_radius = size.x/2
		piece.mesh = cyl
	else:
		var box := BoxMesh.new()
		box.size = size
		piece.mesh = box
	mat.roughness = .45
	mat.metallic = .2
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
	for side in [-1,1]:
		part(root,Vector3(.76*side,-.77,0),Vector3(.12,.12,1.85),"1c242e")
		for j in 5:
			part(root,Vector3(.72*side,0,.18*j-.4),Vector3(.06,.22,.075),"0f1c23")
		part(root,Vector3(side*.39,.03,.79),Vector3(.44,.11,.12),"52fbc4")
	for i in 7:
		part(root,Vector3(0,.4,.11*i-.35),Vector3(.76,.04,.044),"354650")
	part(root,Vector3(0,-.29,-1.02),Vector3(.27,.16,.27),"61acc6",true).rotation.x=PI/2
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
	for side in [-1,1]:
		for i in 10:
			part(root,Vector3(i*1.6-7.2,.34,side*3.92),Vector3(.065,.68,.065),"edf5f3")
		for h in [.36,.68]:
			part(root,Vector3(0,h,side*3.92),Vector3(15,.05,.05),"edf5f3")
		for i in 5:
			part(root,Vector3(-6.8+i*.4,2.35,3.08*side),Vector3(.06,.8,.07),"f1f3e7")
		part(root,Vector3(-6+side,3.6,0),Vector3(.4,1,.4),"253644",true)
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
	for side in [-1,1]:
		for j in 4:
			part(root,Vector3(side*8,2.03,3+j*6),Vector3(.12,.05,3),"f4dca7")
		for j in 6:
			part(root,Vector3(side*16,2.5,-4+5*j),Vector3(.6,.8,.6),"ebad39",true)
	for x in [-16,-10]:
		for j in 6:
			part(root,Vector3(x,17.5,-16+4*j),Vector3(.3,5,.3),"e47636").rotation.x=.94
		part(root,Vector3(x,15,0),Vector3(.38,18,.38),"ec853b").rotation.x=.67
		for z in [-3,7]:
			part(root,Vector3(x,10,z),Vector3(.7,17,.7),"e06332")
		part(root,Vector3(x,18,-6),Vector3(.8,1,32),"ff9931")
		part(root,Vector3(x,13,-12),Vector3(.09,10,.09),"243947")
		part(root,Vector3(x,8,-12),Vector3(1,.6,2),"fcb63c")
