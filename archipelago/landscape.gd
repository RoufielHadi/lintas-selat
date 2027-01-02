extends Node3D

const N = 193
const COLORS = {10:"28725b",20:"65975b",30:"92b765",40:"b4b465",50:"999994",60:"e4c693",80:"21b7bb",90:"569888",95:"206959"}

func build(site: Dictionary):
	var step: float = site.spacing
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var trees: Array[Transform3D]=[]
	var city: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(site.name)
	for j in N*N:
		var row := floori(float(j)/N)
		var col := j%N
		var kind := int(site.cover[j])
		var height: float = site.heights[j]
		var p := Vector3((col-site.origin[0])*step,height if height>0 else -4,(row-site.origin[1])*step)
		vertices.append(p)
		colors.append(Color(COLORS.get(kind,"799855")).darkened(rng.randf_range(0,0.12)))
		if kind in [10,95] and p.length()<750:
			trees.append(Transform3D(Basis.from_scale(Vector3(6,10,6)),p+Vector3.UP*4))
		if kind==50 and rng.randf()<0.42:
			var size := Vector3(step*0.66,rng.randf_range(6,24),step*0.57)
			city.append(Transform3D(Basis.from_scale(size),p+Vector3.UP*size.y*0.32))
		if row<N-1 and col<N-1:
			indices.append_array(PackedInt32Array([j,j+1,j+N,j+1,j+N+1,j+N]))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in vertices.size():
		st.set_color(colors[j])
		st.add_vertex(vertices[j])
	for i in indices:
		st.add_index(i)
	st.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	st.set_material(mat)
	var land := MeshInstance3D.new()
	land.mesh = st.commit()
	add_child(land)
	var blocks := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = BoxMesh.new()
	mm.instance_count = city.size()
	for i in city.size():
		mm.set_instance_transform(i,city[i])
	blocks.visibility_range_end=1550
	blocks.multimesh = mm
	var concrete := StandardMaterial3D.new()
	concrete.albedo_color = Color("d4cabe")
	blocks.material_override = concrete
	add_child(blocks)
	if trees.size()>0:
		var plant=MultiMeshInstance3D.new()
		var tree=MultiMesh.new()
		tree.transform_format=MultiMesh.TRANSFORM_3D
		var canopy=SphereMesh.new()
		canopy.radial_segments=6
		canopy.rings=3
		tree.mesh=canopy
		tree.instance_count=trees.size()
		for j in trees.size():tree.set_instance_transform(j,trees[j])
		plant.multimesh=tree
		var leaf=StandardMaterial3D.new()
		leaf.albedo_color=Color("34865c")
		plant.material_override=leaf
		plant.visibility_range_end=1200
		add_child(plant)
	rotation.y = deg_to_rad(site.bearing)
