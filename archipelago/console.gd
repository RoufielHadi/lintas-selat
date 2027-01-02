extends Control

var game
var cursor := 0
var overlay := 0
var rebind := -1
var buttons := []
const CYAN := Color("63e9df")
const WHITE := Color("f3f8fa")
const GOLD := Color("ffd079")
const BG := Color("081e31ee")
const HOME := ["Permainan baru","Lanjutkan","Pilih misi","Latihan bebas","Laboratorium numerik","Presentasi dosen","Pengaturan","Panduan","Tentang","Keluar"]

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_IGNORE

func choices() -> Array:
	var g=game
	match g.mode:
		"menu": return HOME
		"difficulty": return g.difficulty
		"brief": return ["Siapkan drone","Mode   ·   "+("Ekspedisi" if g.expedition else "Pengiriman"),"Kontrak   ·   "+g.contracts[g.contract],"Alat   ·   "+g.gear[g.tools],"Peta"]
		"dock": return ["Mulai penerbangan","Ubah persiapan"]
		"pause": return ["Lanjut terbang","Ulang kiriman","Menu utama"]
		"result": return ["Lanjut" if g.result=="Bantuan diterima" else "Coba lagi","Ulang kiriman","Peta","Menu utama"]
		"settings": return ["Grafis   ·   "+["Rendah","Sedang","Tinggi"][g.quality],"Layar penuh   ·   "+str(DisplayServer.window_get_mode()==3).replace("true","Ya").replace("false","Tidak"),"Sudut kamera   ·   %d°"%g.camera.fov,"Ikuti paket   ·   "+("Ya" if g.follow else "Tidak"),"Batas FPS   ·   %d"%Engine.max_fps,"VSync   ·   "+("Aktif" if DisplayServer.window_get_vsync_mode()!=0 else "Mati"),"Ubah tombol","Kembali"]
		"keys":
			var out := []
			for i in 6:
				out.append(g.actions[i].capitalize()+"    "+OS.get_keycode_string(g.keys[i]))
			return out+["Kembali"]
	return []

func _input(e):
	if e is InputEventMouseButton and e.pressed and e.button_index==1:
		for i in buttons.size():
			if buttons[i].has_point(e.position):
				cursor=i
				press(KEY_ENTER)
				return

func press(k):
	var g=game
	var m=g.mode
	if rebind>=0:
		if k==KEY_ESCAPE:
			rebind=-1
		elif k>=KEY_A and k<=KEY_Z and k not in [KEY_C,KEY_R,KEY_P,KEY_G,KEY_N,KEY_H] and k not in g.keys:
			g.map_key(rebind,k)
			g.settings.set_value("tombol",g.actions[rebind],k)
			g.settings.save("user://pilihan.cfg")
			rebind=-1
		return
	if k in [KEY_F1,KEY_F2,KEY_F3]:
		overlay=0 if overlay==k else k
		return
	if m=="flight":
		match k:
			KEY_C:g.rig=(g.rig+1)%3
			KEY_SPACE:g.release()
			KEY_P,KEY_ESCAPE:g.screen("pause")
			KEY_R:g.launch()
			KEY_H:g.assist=not g.assist
			KEY_TAB:g.screen("atlas")
		return
	if m=="pause" and k in [KEY_ESCAPE,KEY_P]:
		g.screen("flight")
		return
	if m in ["map","atlas"]:
		match k:
			KEY_ESCAPE,KEY_TAB:g.screen("menu" if m=="map" else "flight")
			KEY_LEFT,KEY_RIGHT:
				if m=="map":
					g.select(g.index+(1 if k==KEY_RIGHT else -1))
			KEY_UP:g.zoom=max(.25,g.zoom-.15)
			KEY_DOWN:g.zoom=min(1.2,g.zoom+.15)
			KEY_N:g.orbit=deg_to_rad(g.ports[g.index].bearing)
			KEY_G:OS.shell_open(g.ports[g.index].mission_url)
			KEY_ENTER:
				if m=="map" and g.unlocked():
					g.leg=0 if g.practice else g.completed.get_value("posisi",g.code(g.index),0)
					g.screen("brief")
		return
	if k==KEY_ESCAPE:
		if m in ["lab","talk"]:
			g.lab.close(g)
		g.screen({"brief":"map","dock":"brief","result":"map","keys":"settings"}.get(m,"menu"))
		return
	if m in ["lab","talk"]:
		g.lab.press(g,k)
		return
	var list=choices()
	if list.is_empty():
		return
	if k in [KEY_UP,KEY_DOWN]:
		cursor=posmod(cursor+(1 if k==KEY_DOWN else -1),list.size())
	if k!=KEY_ENTER:
		return
	var i=cursor
	match m:
		"menu":
			g.practice=i==3
			if i==1:
				g.resume_game()
			elif i in [0,2,3]:
				if i==0:
					g.select(0)
					g.tools=0
					g.contract=0
					g.expedition=true
				g.screen("map" if i==3 else "difficulty")
			elif i==9:
				get_tree().quit()
			else:
				g.screen(["lab","talk","settings","guide","about"][i-4])
		"difficulty":
			g.level=i
			g.screen("map")
		"brief":
			match i:
				0:g.screen("dock")
				1:g.expedition=not g.expedition
				2:g.contract=(g.contract+1)%3
				3:g.tools=(g.tools+1)%4
				4:g.screen("map")
		"dock":
			if i==0:g.launch()
			else:g.screen("brief")
		"pause":
			if i==1:g.launch()
			else:g.screen("flight" if i==0 else "menu")
		"result":
			if i==0 and g.result=="Bantuan diterima":
				if g.leg+1<g.route().legs.size():
					g.leg+=1
					g.reset()
					g.screen("brief")
				else:
					g.leg=0
					g.select(g.index+1)
					g.screen("map")
			elif i<2:g.launch()
			else:g.screen("map" if i==2 else "menu")
		"settings":
			match i:
				0:
					g.quality=(g.quality+1)%3
					g.apply_quality()
					g.settings.set_value("grafis","mutu",g.quality)
					g.settings.save("user://pilihan.cfg")
				1:DisplayServer.window_set_mode(0 if DisplayServer.window_get_mode()==3 else 3)
				2:g.camera.fov=45 if g.camera.fov>=85 else g.camera.fov+5
				3:g.follow=not g.follow
				4:Engine.max_fps=60 if Engine.max_fps<60 else (120 if Engine.max_fps==60 else 30)
				5:DisplayServer.window_set_vsync_mode(1 if DisplayServer.window_get_vsync_mode()==0 else 0)
				6:g.screen("keys")
				7:g.screen("menu")
		"keys":
			if i==6:g.screen("settings")
			else:rebind=i

func label(x,y,s,sz=18,col=WHITE):
	draw_string(ThemeDB.fallback_font,Vector2(x,y),str(s),HORIZONTAL_ALIGNMENT_LEFT,-1,sz,col)

func box(x,y,w,h,col=BG):
	draw_rect(Rect2(x,y,w,h),col)

func _draw():
	var g=game
	var m=g.mode
	var s=g.ports[g.index]
	var r=g.route()
	buttons.clear()
	if m=="flight":
		flight()
	elif m in ["lab","talk"]:
		g.lab.draw(self,g)
	elif m in ["map","atlas"]:
		box(30,30,495,185)
		label(52,64,"%02d / 30     %s    •    BAB %d"%[g.index+1,r.region.to_upper(),1+g.index/3],16,CYAN)
		label(52,105,s.name,31)
		label(52,140,s.note,15)
		label(52,169,"%.5f°   %.5f°     •     %s"%[s.start[0],s.start[1],r.weather],15)
		label(52,196,"Latihan bebas" if g.practice else g.difficulty[g.level]+"    •    "+r.title,16,GOLD)
		draw_circle(Vector2(640,360),9,GOLD)
		box(30,621,1218,65)
		label(52,661,("Tab   Kembali terbang" if m=="atlas" else ("← →   Lokasi    Enter   Pilih" if g.unlocked() else "← →   Lokasi    •    Terkunci, selesaikan lokasi sebelumnya"))+"      ↑ ↓   Zoom     A/D   Orbit     N   Utara     G   Google Earth     Esc   Kembali",16)
	else:
		box(0,0,492,720)
		box(40,42,44,4,CYAN)
		label(42,78,"LINTAS SELAT    /    EKSPEDISI MARITIM",15,CYAN)
		var titles={"menu":"LINTAS SELAT 3D","difficulty":"Tingkat kesulitan","brief":s.name,"dock":"Persiapan drone","pause":"Jeda","result":"Kiriman berhasil" if g.result=="Bantuan diterima" else "Kiriman gagal","guide":"Panduan","about":"Tentang","settings":"Pengaturan","keys":"Kontrol"}
		label(40,134,titles[m],37)
		var info=[]
		match m:
			"menu":info=["Ekspedisi Maritim"]
			"difficulty":info=["Progres tersimpan per tingkat kesulitan."]
			"brief","dock":
				var f=g.freight()
				info=["Bab %d   /   %s"%[1+g.index/3,r.chapter[0]],"%s   •   %s   %d/%d"%[r.title,f.cargo,g.leg+1,r.legs.size()],"%.2f kg    •    %s    •    Angin %+.1f m/s"%[f.mass+(.3 if g.contract==2 else 0.),r.weather,r.wind],"Laju acuan kapal %+.1f m/s"%r.speed,"Rintangan   "+f.obstacles.replace("M","Tiang  ").replace("B","Burung  ").replace("K","Kabel  ")+"Derek","Bidik lingkaran kuning di dek."]
			"result":info=[g.result,"Waktu %.2f s   •   Baterai %.1f%%"%[g.elapsed,g.battery],"Galat pusat %.3f m"%g.error_m if g.error_m>=0 else "Tidak ada kontak di dek","RK4    h = 1/120 s    •    %d langkah"%round(g.elapsed*120),"Latihan tanpa progres" if g.practice else ("Tersimpan" if g.saved_ok else "Gagal menyimpan")]
			"guide":info=["WASD   Gerak     Q / E   Turun / naik","Spasi   Lepas peti    C   Kamera","H   Prediksi    Tab   Peta    R   Ulang","P / Esc   Jeda    F2   Numerik    F3   Kinerja","Priok mudah, alat standar","Tahan W + D selama 1,7 detik.","Terus maju dengan W hingga tersisa 8 m.","Tekan Spasi sambil tetap bergerak.","Batas tinggi 5–80 m. Hindari derek kiri."]
			"about":info=["Roufiel Hadi   •   POLBAN","Komputasi Numerik   /   Godot 4.8","Medan Mapzen dan ESA WorldCover 2021","Bentuk dermaga dan kapal prosedural.","Simulasi pendidikan, bukan alat navigasi."]
			"keys":info=["Tekan huruf bebas atau Esc." if rebind>=0 else "Pilih gerakan lalu tekan Enter."]
		var y=174
		for line in info:
			label(43,y,line,17,GOLD if m=="result" else WHITE)
			y+=29
		y+=9
		var options=choices()
		for i in options.size():
			var rect=Rect2(40,y,408,39)
			buttons.append(rect)
			draw_rect(rect,CYAN if cursor==i else Color("183649"))
			label(57,y+26,options[i],17,BG if cursor==i else WHITE)
			y+=44
		label(42,683,"↑ ↓    Pilih      Enter    Buka      Esc    Kembali",15,CYAN)
	if overlay:
		box(610,140,620,110)
		var lines=["WASD   Bergerak    Q/E   Ketinggian    Spasi   Lepas","P   Jeda    C   Kamera    H   Prediksi    Tab   Peta"]
		if overlay==KEY_F2:
			var v=g.q if g.drop.is_empty() else g.drop
			lines=["RK4  •  h = 1/120 s    r = %s"%str(g.Flight.point(v)),"v = (%.3f, %.3f, %.3f) m/s"%[v[3],v[4],v[5]]]
		elif overlay==KEY_F3:
			lines=["%d FPS   %.2f ms    Fisika %.3f ms    %s"%[Engine.get_frames_per_second(),1000./max(1,Engine.get_frames_per_second()),Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000,RenderingServer.get_current_rendering_method()],"Gambar %d    Objek %d    Primitif %d    %.1f MB"%[Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),OS.get_static_memory_usage()/1e6],str(get_viewport().get_texture().get_size()*get_viewport().scaling_3d_scale)]
		for i in lines.size():label(630,170+29*i,lines[i],16)

func flight():
	var g=game
	var p=g.drone.position if g.drop.is_empty() else g.cargo.position
	var r=g.route()
	box(24,22,330,85)
	label(42,55,g.ports[g.index].name,23)
	label(42,85,"%s   %d/%d    •    Bidik dek"%[g.freight().cargo,g.leg+1,r.legs.size()],16,CYAN)
	box(932,22,325,85)
	label(953,55,"Daya %d%%      %.1f s"%[g.battery,g.elapsed],20)
	label(953,85,"%s   •   Angin %+.1f m/s"%[r.weather,r.wind],16,CYAN)
	var v=g.q if g.drop.is_empty() else g.drop
	box(928,597,330,100)
	label(947,628,"%.1f m   •   %.1f m/s   •   VY %+.1f"%[p.y,Vector2(v[3],v[5]).length(),v[4]],17)
	label(947,658,"RK4    •    "+("Terikat" if g.drop.is_empty() else "Dilepas"),16,CYAN)
	label(947,683,"F1   Bantuan    H   Prediksi",14)
	box(24,535,162,162)
	var center=Vector2(105,678)
	for obj in g.obstacles.get_children():draw_circle(center+Vector2(obj.position.x,obj.position.z)*1.7,4,Color.CORAL)
	draw_circle(center+Vector2(p.x,p.z)*1.7,4,WHITE)
	draw_circle(center+Vector2(g.boat.position.x,-54)*1.7,6,GOLD)
	var d=g.boat.position-p
	box(480,26,320,43)
	label(497,54,"Kanan %+.1f m    Maju %+.1f m"%[d.x,-d.z],17)
	if not g.camera.is_position_behind(g.boat.position):
		draw_arc(g.camera.unproject_position(g.boat.position),23,0,TAU,40,GOLD,2,true)
	if g.crew and not g.rescued:
		box(350,536,580,50)
		label(369,568,"SAR    Ke rakit jingga (x 4, z −26) dan turun ke 5–10 m",18,GOLD)
		draw_circle(center+Vector2(4,-26)*1.7,6,Color.ORANGE)
	elif g.assist and g.drop.is_empty() and not g.camera.is_position_behind(g.aim):
		var diff=g.aim-g.Flight.deck(g.target_time,g.target_rate)
		var ok=Vector2(diff.x,diff.z).length()<[3,2.5,2][g.level]
		draw_circle(g.camera.unproject_position(g.aim),6,CYAN if ok else Color.CORAL)
		if ok:
			box(509,584,262,45)
			label(535,614,"SPASI    Lepas sekarang",18,CYAN)
