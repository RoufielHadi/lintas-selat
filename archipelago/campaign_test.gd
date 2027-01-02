extends SceneTree

func _initialize():
	run.call_deferred()

# Autopilot for tests only. Apply bounded controls without teleporting the package.
func steer(g,goal):
	var v=Vector3(g.q[3],g.q[4],g.q[5])
	var desired=(goal-g.drone.position)*1.7
	g.advance(((desired-v*.18)/6.3).clamp(Vector3(-1,-1,-1),Vector3.ONE))

func run():
	var g=preload("res://main.tscn").instantiate()
	g.save_path="user://test-expedition-%d.cfg"%OS.get_process_id()
	root.add_child(g)
	g.set_physics_process(false)
	g.level=int(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() else 0
	print(g.difficulty[g.level])
	var count=0
	for i in 30:
		g.select(i)
		assert(g.unlocked())
		for j in g.route().legs.size():
			g.leg=j
			g.launch()
			var points=[Vector3(15,14,0),Vector3(15,14,-54)]
			if g.crew:
				points=[Vector3(15,14,0),Vector3(15,9,-26),Vector3(4,8,-26),Vector3(15,9,-26),Vector3(15,14,-54)]
			for point in points:
				for t in 850:
					if g.result!="" or g.drone.position.distance_to(point)<.65:break
					steer(g,point)
			for t in 6800:
				if g.result!="":break
				steer(g,Vector3(0,14,-54))
				if t>370 and t%12==0:
					g.forecast()
					if g.aim.distance_to(g.Flight.deck(g.target_time,g.target_rate))<1.5:
						g.release()
						break
			for t in 500:g._physics_process(1./120)
			if g.result!="Bantuan diterima":
				print("FAIL ",i," ",j," ",g.result," ",g.q)
				quit(1)
				return
			count+=1
		print(g.ports[i].name," ",count)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path))
	print("CAMPAIGN PASS ",count)
	quit()
