extends RefCounted
const Flight=preload("res://flight.gd")
var methods=["Euler","Heun","Midpoint","RK4","RK45"]
var names=["Metode","Langkah (s)","Massa (kg)","Gravitasi","Angin","Hambatan","Laju kapal"]
var values=[3,.05,1.,9.81,0.,.019,1.]
var increments=[1,.005,.1,.1,.5,.001,.1]
var cursor=0
var step=0
var rows=[]
var history=""
var playing=false
var clock=0.
var model=Flight.new()
var paths=[]
var note=""
var reference=[]
var page=0

func combine(q,h,ks,weights):
	var out=q.duplicate()
	for j in weights.size():
		out=model.add(out,ks[j],h*weights[j])
	return out

func adaptive(q,h):
	var left=h
	var dt=h
	while left>1e-10:
		dt=min(dt,left)
		var ks=[model.slope(q,Vector3.ZERO)]
		for w in [[.25],[3./32,9./32],[1932./2197,-7200./2197,7296./2197],[439./216,-8.,3680./513,-845./4104],[-8./27,2.,-3544./2565,1859./4104,-11./40]]:
			ks.append(model.slope(combine(q,dt,ks,w),Vector3.ZERO))
		var fourth=combine(q,dt,ks,[25./216,0,1408./2565,2197./4104,-.2])
		var fifth=combine(q,dt,ks,[16./135,0,6656./12825,28561./56430,-9./50,2./55])
		var err=0.
		for j in 6:err=max(err,abs(fourth[j]-fifth[j]))
		if err<1e-8 or dt<1e-7:
			q=fifth
			left-=dt
		dt*=clamp(.9*pow(1e-8/max(err,1e-16),.2),.2,4.)
	return q

func solve(method,h):
	var q=PackedFloat64Array([7,14,-44,0,0,-6])
	var data=[[0.,q]]
	var t=0.
	while t<10:
		var prev=q
		q=adaptive(q,h) if method=="RK45" else model.step(q,Vector3.ZERO,h,method)
		if Flight.clearance(Flight.point(q),t+h,.19*values[6])<=0:
			var fraction=Flight.crossing(Flight.point(prev),Flight.point(q),t,h,.19*values[6])
			for j in 6:q[j]=lerp(prev[j],q[j],fraction)
			data.append([t+fraction*h,q])
			break
		t+=h
		data.append([t,q])
	return data

func clear_paths():
	for p in paths:p.free()
	paths.clear()

func restart(g):
	step=0
	playing=false
	clock=0.
	note=""
	model.mass=values[2]
	model.gravity=values[3]
	model.wind=values[4]
	model.drag=values[5]
	clear_paths()
	g.drone.position=Vector3(7,15.75,-44)
	reference=solve("RK4",.001)
	rows=solve(methods[values[0]],values[1])
	var traces=[reference,solve("Euler",values[1]),solve("RK4",values[1]),solve("RK45",values[1]),rows]
	for i in traces.size():
		var node=MeshInstance3D.new()
		var mesh=ImmediateMesh.new()
		var mat=StandardMaterial3D.new()
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color=[Color.WHITE,Color.RED,Color.GREEN,Color.DODGER_BLUE,Color.GOLD][i]
		mesh.surface_begin(Mesh.PRIMITIVE_LINE_STRIP,mat)
		for row in traces[i]:mesh.surface_add_vertex(Flight.point(row[1]))
		mesh.surface_end()
		node.mesh=mesh
		g.add_child(node)
		paths.append(node)
	update(g,0.)

func update(g,dt):
	if playing:
		clock+=dt
		while step+1<rows.size() and rows[step+1][0]<=clock:step+=1
		if step==rows.size()-1:playing=false
	g.cargo.position=Flight.point(rows[step][1])
	g.boat.position=Flight.deck(rows[step][0],values[6]*.19)
	g.boat.rotation=Vector3(.025*cos(rows[step][0]*1.9),0,.04*sin(rows[step][0]*1.6))
	g.ocean.set_shader_parameter("seconds",rows[step][0])

func close(g):
	clear_paths()
	g.reset()

func summary():
	return "%s  h %.3f  t %.5f s  Δr %.6f m  Δt %.6f s"%[methods[values[0]],values[1],rows[-1][0],Flight.point(rows[-1][1]).distance_to(Flight.point(reference[-1][1])),abs(rows[-1][0]-reference[-1][0])]

func press(g,k):
	if g.mode=="talk" and k==KEY_ENTER:
		page=(page+1)%4
	match k:
		KEY_UP,KEY_DOWN:cursor=posmod(cursor+(1 if k==KEY_DOWN else -1),7)
		KEY_LEFT,KEY_RIGHT:
			var d=1 if k==KEY_RIGHT else -1
			if cursor==0:values[0]=posmod(values[0]+d,5)
			else:values[cursor]=clamp(values[cursor]+d*increments[cursor],[0,.005,.5,3,-10,0,-3][cursor],[4,.1,5,15,10,.05,3][cursor])
			restart(g)
		KEY_SPACE,KEY_P:
			if step==rows.size()-1:step=0
			clock=rows[step][0]
			playing=not playing
		KEY_COMMA,KEY_PERIOD:
			playing=false
			step=clampi(step+(1 if k==KEY_PERIOD else -1),0,rows.size()-1)
		KEY_R:restart(g)
		KEY_A:history=summary()
		KEY_E:
			var f=FileAccess.open("user://eksperimen.csv",FileAccess.WRITE)
			var md=FileAccess.open("user://eksperimen.md",FileAccess.WRITE)
			if not f or not md:
				note="Ekspor gagal"
				return
			f.store_line("t,x,y,z,vx,vy,vz")
			for row in rows:
				var a=PackedStringArray([str(row[0])])
				for value in row[1]:a.append(str(value))
				f.store_csv_line(a)
			md.store_line("# Perbandingan lintasan\n\nA   "+history+"\n\nB   "+summary()+"\n\n"+str(names)+"\n\n"+str(values))
			note="Tersimpan di user://eksperimen.csv dan .md"

func draw(ui,g):
	ui.box(20,18,490,685)
	ui.label(41,58,"Presentasi dosen" if g.mode=="talk" else "Laboratorium numerik",29)
	ui.label(41,88,"dr/dt = v       dv/dt = −g eᵧ − k |v−w| (v−w) / m",17,ui.CYAN)
	for i in 7:
		ui.label(43,126+30*i,names[i]+"    "+(methods[values[0]] if i==0 else "%.3f"%values[i]),17,ui.GOLD if i==cursor else ui.WHITE)
	var q=rows[step][1]
	var a=model.slope(q,Vector3.ZERO)
	ui.label(41,347,"Iterasi %d / %d      t = %.4f s"%[step,rows.size()-1,rows[step][0]],18,ui.CYAN)
	for i in 3:
		var v=[q.slice(0,3),q.slice(3,6),a.slice(3,6)][i]
		ui.label(41,378+25*i,["r","v","a"][i]+"    (%.4f, %.4f, %.4f)"%[v[0],v[1],v[2]],16)
	var end=rows[-1][1]
	ui.label(41,463,"Energi kinetik akhir %.3f J"%(.5*model.mass*(end[3]**2+end[4]**2+end[5]**2)),16)
	ui.label(41,495,"A   "+history,14)
	ui.label(41,522,"B   "+summary(),14,ui.CYAN)
	ui.label(41,558,"↑ ↓   Parameter    ← →   Nilai    A   Simpan acuan A",16)
	ui.label(41,585,"Spasi   Putar / jeda      , / .   Langkah      R   Ulang",16)
	ui.label(41,612,"E   Ekspor CSV dan Markdown      Esc   Menu",16)
	ui.label(41,645,note,16,ui.GOLD)
	if g.mode=="talk":
		ui.box(535,18,715,192)
		var topics=["1   Gaya dan percepatan","2   Empat tahap RK4","3   Kontak dek","4   Interpretasi galat"]
		ui.label(555,53,topics[page]+"     •     Enter   Berikutnya",20,ui.CYAN)
		var notes=["Gunakan kecepatan relatif terhadap angin untuk gaya hambat.","Kolom menunjukkan turunan kecepatan dalam m/s².","Perubahan tanda jarak ke bidang dek mengurung akar.","Acuan RK4 h = 0,001 s juga mengandung galat diskretisasi."]
		ui.label(555,84,notes[page],17)
		var b=model.slope(model.add(q,a,values[1]*.5),Vector3.ZERO)
		var c=model.slope(model.add(q,b,values[1]*.5),Vector3.ZERO)
		var d=model.slope(model.add(q,c,values[1]),Vector3.ZERO)
		for i in 4:
			var slope=[a,b,c,d][i]
			ui.label(555,111+22*i,"RK4   k%d    (%+.6f, %+.6f, %+.6f)"%[i+1,slope[3],slope[4],slope[5]],15)
	else:
		ui.box(936,24,312,132)
		ui.label(951,49,"Ketinggian (m) terhadap waktu (s)",14)
		for i in range(1,rows.size()):
			var x0=950+280*rows[i-1][0]/rows[-1][0]
			var x1=950+280*rows[i][0]/rows[-1][0]
			ui.draw_line(Vector2(x0,145-6*rows[i-1][1][1]),Vector2(x1,145-6*rows[i][1][1]),ui.CYAN if i<=step else ui.WHITE,2)
	ui.box(583,500,671,196)
	ui.label(600,528,"t (s)                 x (m)                 y (m)                 z (m)",16,ui.CYAN)
	for j in range(max(0,step-4),step+1):
		var v=rows[j][1]
		ui.label(600,552+(4+j-step)*23,"%8.4f            %8.4f            %8.4f            %8.4f"%[rows[j][0],v[0],v[1],v[2]],15)
	ui.label(599,684,"Merah Euler   •   Hijau RK4   •   Biru RK45   •   Putih acuan   •   Emas pilihan",15)
