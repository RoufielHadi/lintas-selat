extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var game = preload("res://main.tscn").instantiate()
	root.add_child(game)
	if game.has_method("launch"):
		game.launch()
	game.overview = false
	game.set_physics_process(false)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var frames := []
	var cpu := 0
	var calls := 0
	var primitives := 0
	var start := Time.get_ticks_usec()
	var last := start
	var tick := 0
	while last-start<66000000:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		var measure := last-start>=5000000
		if measure:
			frames.append((now-last)/1000.0)
			calls += int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
			primitives += int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		while tick < (now-start)*.00012:
			if tick%940==0:
				game.reset()
			game.advance(Vector3(1 if tick%940<200 else 0,0,-1))
			tick+=1
		if measure:
			cpu+=Time.get_ticks_usec()-now
		last=now
	frames.sort()
	var n := frames.size()
	var low := frames.slice(floori(n*.99))
	var stats := {"cpu":OS.get_processor_name(),"gpu":RenderingServer.get_video_adapter_name(),"renderer":RenderingServer.get_current_rendering_method(),"size":str(root.size),"frames":n,"seconds":frames.reduce(func(a,b):return a+b)/1000.0,"low1":1000.0*low.size()/low.reduce(func(a,b):return a+b),"p50_ms":frames[n/2],"p95_ms":frames[int(n*.95)],"p99_ms":frames[int(n*.99)],"calls":float(calls)/n,"primitives":float(primitives)/n,"simulation_ms_frame":cpu/1000.0/n,"memory_MB":OS.get_static_memory_usage()/1e6}
	stats.fps=n/stats.seconds
	FileAccess.open("res://benchmark/result.json",FileAccess.WRITE).store_string(JSON.stringify(stats,"  "))
	quit()
