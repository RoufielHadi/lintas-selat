extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var game = preload("res://main.tscn").instantiate()
	root.add_child(game)
	for i in [0,4,9,29,-1]:
		game.select(max(0,i))
		game.overview = i>=0
		game.paused = true
		for k in 6:
			await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://preview%d.png"%i)
	quit()
