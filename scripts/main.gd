extends Node3D
## Gettysburg Sim — blocking test.
## Real DEM terrain + one regiment (~500 instanced figures) marching the
## Vincent's-brigade movement to Little Round Top, 2 July 1863, blocked in
## puppet-script lines (blocking/vincent_lrt.blocking). Pause / scrub /
## replay. Sun is driven by the battle's clock.
## Everything is built in code from data/ (heights.bin + meta.json) so the
## sim core stays portable: scenes and data, no editor-only state.

const WINDOW_START := 16.0 * 60.0        # 16:00, 2 July 1863
const WINDOW_END := 16.0 * 60.0 + 45.0   # 16:45
const REGIMENT_SIZE := 500

var meta: Dictionary = {}
var heights: PackedFloat32Array = []
var nx := 0
var nz := 0
var size_x := 1.0
var size_z := 1.0

var sun: DirectionalLight3D
var regiment: MultiMeshInstance3D
var flag_pole: MeshInstance3D
var flag_cloth: MeshInstance3D
var camera: Camera3D
var cam_yaw := -0.7
var cam_pitch := -0.32
var cam_speed := 120.0

var keyframes: Array = []        # {t, pos:Vector3(latlon->world), facing, form_line, halted, text}
var blocking_lines: Array = []   # raw display lines with times
var sim_minutes := WINDOW_START
var playing := true
var speed_mult := 30.0
var deploy_blend := 0.0
var march_phase := 0.0

var clock_label: Label
var line_label: Label
var fps_label: Label
var scrub: HSlider
var play_button: Button

var benchmark := false
var screenshot_mode := false
var shot_frames := 0
var bench_elapsed := 0.0
var bench_samples: Array = []
var bench_centre := Vector3.ZERO


func _ready() -> void:
	benchmark = "--benchmark" in OS.get_cmdline_user_args()
	screenshot_mode = "--screenshot" in OS.get_cmdline_user_args()
	_load_data()
	_build_terrain()
	_build_labels()
	_build_sky_and_sun()
	_build_regiment()
	_load_blocking()
	_build_camera()
	_build_ui()
	if benchmark:
		_setup_benchmark()
	var pace := _implied_pace()
	print("BLOCKING implied pace: %.0f yd/min over %.0f m in %.1f min (period double-quick = 151 yd/min)" % [pace[0], pace[1], pace[2]])
	print("RENDERER video adapter: ", RenderingServer.get_video_adapter_name(), " | API: ", RenderingServer.get_video_adapter_api_version())
	sim_minutes = WINDOW_START + 16.0  # start at the ENTER beat, 16:16
	_update_regiment(0.0)
	_update_sun()


func _load_data() -> void:
	var meta_file := FileAccess.open("res://data/meta.json", FileAccess.READ)
	meta = JSON.parse_string(meta_file.get_as_text())
	nx = int(meta["nx"]); nz = int(meta["nz"])
	size_x = float(meta["size_x_m"]); size_z = float(meta["size_z_m"])
	var bin := FileAccess.open("res://data/heights.bin", FileAccess.READ)
	heights = bin.get_buffer(bin.get_length()).to_float32_array()
	print("DEM loaded: %dx%d, %.0fx%.0f m, elev %.1f..%.1f m — %s" % [nx, nz, size_x, size_z, float(meta["elev_min_m"]), float(meta["elev_max_m"]), str(meta["source"])])


func latlon_to_world(lat: float, lon: float) -> Vector3:
	var x := (lon - float(meta["lon_min"])) * float(meta["m_per_deg_lon"]) - size_x * 0.5
	var z := (float(meta["lat_max"]) - lat) * float(meta["m_per_deg_lat"]) - size_z * 0.5
	return Vector3(x, ground_height(x, z), z)


func ground_height(x: float, z: float) -> float:
	var fx := (x + size_x * 0.5) / size_x * float(nx - 1)
	var fy := (z + size_z * 0.5) / size_z * float(nz - 1)
	var x0 := clampi(int(fx), 0, nx - 2)
	var y0 := clampi(int(fy), 0, nz - 2)
	var tx := clampf(fx - x0, 0.0, 1.0)
	var ty := clampf(fy - y0, 0.0, 1.0)
	var a := heights[y0 * nx + x0]
	var b := heights[y0 * nx + x0 + 1]
	var c := heights[(y0 + 1) * nx + x0]
	var d := heights[(y0 + 1) * nx + x0 + 1]
	return lerpf(lerpf(a, b, tx), lerpf(c, d, tx), ty)


func _build_terrain() -> void:
	var dx := size_x / float(nx - 1)
	var dz := size_z / float(nz - 1)
	var lo := float(meta["elev_min_m"])
	var hi := float(meta["elev_max_m"])
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	verts.resize(nx * nz); normals.resize(nx * nz); colors.resize(nx * nz)
	var c_low := Color(0.36, 0.40, 0.22)
	var c_mid := Color(0.44, 0.45, 0.26)
	var c_high := Color(0.48, 0.46, 0.36)
	var c_rock := Color(0.46, 0.44, 0.41)
	for j in nz:
		for i in nx:
			var idx := j * nx + i
			var h := heights[idx]
			var x := float(i) * dx - size_x * 0.5
			var z := float(j) * dz - size_z * 0.5
			verts[idx] = Vector3(x, h, z)
			var hl := heights[j * nx + maxi(i - 1, 0)]
			var hr := heights[j * nx + mini(i + 1, nx - 1)]
			var hu := heights[maxi(j - 1, 0) * nx + i]
			var hd := heights[mini(j + 1, nz - 1) * nx + i]
			var n := Vector3(-(hr - hl) / (2.0 * dx), 1.0, -(hd - hu) / (2.0 * dz)).normalized()
			normals[idx] = n
			var t := clampf((h - lo) / maxf(hi - lo, 1.0), 0.0, 1.0)
			var col := c_low.lerp(c_mid, clampf(t * 2.2, 0.0, 1.0)).lerp(c_high, clampf((t - 0.45) * 1.8, 0.0, 1.0))
			var steep := 1.0 - n.y
			if steep > 0.06:
				col = col.lerp(c_rock, clampf((steep - 0.06) * 6.0, 0.0, 0.75))
			var jitter := 0.96 + 0.07 * fmod(sin(float(idx) * 12.9898) * 43758.5453, 1.0)
			colors[idx] = Color(col.r * jitter, col.g * jitter, col.b * jitter)
	var indices := PackedInt32Array()
	indices.resize((nx - 1) * (nz - 1) * 6)
	var k := 0
	for j in nz - 1:
		for i in nx - 1:
			var a := j * nx + i
			var b := a + 1
			var c := a + nx
			var d := c + 1
			# Godot front faces wind clockwise seen from the normal side.
			indices[k] = a; indices[k + 1] = b; indices[k + 2] = c
			indices[k + 3] = b; indices[k + 4] = d; indices[k + 5] = c
			k += 6
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.96
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	print("Terrain mesh built: %d verts" % verts.size())


func _build_labels() -> void:
	for f in meta["features"]:
		var pos := Vector3(float(f["x_m"]) - size_x * 0.5, 0.0, float(f["z_m"]) - size_z * 0.5)
		pos.y = ground_height(pos.x, pos.z)
		var lab := Label3D.new()
		lab.text = str(f["name"])
		lab.font_size = 72
		lab.pixel_size = 0.09
		lab.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lab.modulate = Color(1.0, 0.97, 0.88)
		lab.outline_size = 10
		lab.outline_modulate = Color(0.08, 0.08, 0.06, 0.9)
		lab.position = pos + Vector3(0, 26, 0)
		add_child(lab)
		var pin := MeshInstance3D.new()
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.8; cyl.bottom_radius = 0.8; cyl.height = 22.0
		pin.mesh = cyl
		var pm := StandardMaterial3D.new()
		pm.albedo_color = Color(0.95, 0.85, 0.4, 0.55)
		pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		pin.material_override = pm
		pin.position = pos + Vector3(0, 11, 0)
		add_child(pin)
	print("Labels placed: %d named features" % meta["features"].size())


func _build_sky_and_sun() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.22, 0.38, 0.62)
	smat.sky_horizon_color = Color(0.74, 0.76, 0.72)
	smat.ground_bottom_color = Color(0.24, 0.22, 0.18)
	smat.ground_horizon_color = Color(0.66, 0.64, 0.56)
	sky.sky_material = smat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.4
	env.background_energy_multiplier = 0.75
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.85
	env.fog_enabled = false  # depth fog washed the heightfield out at battlefield ranges; off for the blocking test
	we.environment = env
	add_child(we)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 7000.0
	sun.light_energy = 1.1
	add_child(sun)


## Sun from the battle's clock: 2 July 1863, lat 39.815.
## Local mean time ~= clock time (noted approximation; research times
## themselves carry +-20-30 min variance).
func _update_sun() -> void:
	var lat := deg_to_rad(39.815)
	var day_of_year := 183.0  # 2 July
	var decl := deg_to_rad(-23.44) * cos(deg_to_rad(360.0 / 365.0 * (day_of_year + 10.0)))
	var solar_hours := sim_minutes / 60.0
	var hour_angle := deg_to_rad(15.0 * (solar_hours - 12.0))
	var sin_el := sin(lat) * sin(decl) + cos(lat) * cos(decl) * cos(hour_angle)
	var el := asin(clampf(sin_el, -1.0, 1.0))
	var az := atan2(sin(hour_angle), cos(hour_angle) * sin(lat) - tan(decl) * cos(lat)) + PI
	var dir := Vector3(cos(el) * sin(az), sin(el), -cos(el) * cos(az))  # toward the sun
	sun.position = dir * 5000.0
	sun.look_at(Vector3.ZERO, Vector3.UP)
	sun.light_energy = clampf(sin_el * 1.35, 0.05, 1.0)
	sun.light_color = Color(1.0, lerpf(0.82, 0.96, clampf(sin_el, 0.0, 1.0)), lerpf(0.62, 0.88, clampf(sin_el, 0.0, 1.0)))


func _build_regiment() -> void:
	regiment = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var cap := CapsuleMesh.new()
	cap.radius = 0.17
	cap.height = 1.72
	cap.radial_segments = 6
	cap.rings = 2
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.9
	cap.material = mat
	mm.mesh = cap
	mm.instance_count = REGIMENT_SIZE
	var rng := RandomNumberGenerator.new()
	rng.seed = 18630702
	for i in REGIMENT_SIZE:
		var shade := 0.85 + rng.randf() * 0.3
		mm.set_instance_color(i, Color(0.13 * shade, 0.17 * shade, 0.34 * shade))
	regiment.multimesh = mm
	add_child(regiment)
	# Colour-bearer: pole + cloth at the formation's centre-front.
	flag_pole = MeshInstance3D.new()
	var pole := CylinderMesh.new()
	pole.top_radius = 0.03; pole.bottom_radius = 0.03; pole.height = 2.7
	flag_pole.mesh = pole
	var pm := StandardMaterial3D.new()
	pm.albedo_color = Color(0.3, 0.22, 0.14)
	flag_pole.material_override = pm
	add_child(flag_pole)
	flag_cloth = MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(1.5, 0.95)
	flag_cloth.mesh = quad
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.16, 0.22, 0.48)
	fm.cull_mode = BaseMaterial3D.CULL_DISABLED
	flag_cloth.material_override = fm
	add_child(flag_cloth)


func _load_blocking() -> void:
	var file := FileAccess.open("res://blocking/vincent_lrt.blocking", FileAccess.READ)
	var pos := Vector3.ZERO
	var facing := 180.0
	for raw in file.get_as_text().split("\n"):
		var text := raw.strip_edges()
		var comment := ""
		if "#" in text:
			var parts := text.split("#", true, 1)
			text = parts[0].strip_edges()
			comment = parts[1].strip_edges() if parts.size() > 1 else ""
		if text.is_empty():
			continue
		var tok := text.split(" ", false)
		var tp := tok[0].split(":")
		var t := float(tp[0]) * 60.0 + float(tp[1])
		var verb := tok[1].to_upper()
		var kf := {"t": t, "pos": pos, "facing": facing, "form_line": false, "halted": false, "text": raw.strip_edges()}
		if verb == "ENTER" or verb == "MOVE" or verb == "HALT":
			pos = latlon_to_world(float(tok[2]), float(tok[3]))
			kf["pos"] = pos
			var rest := text.to_upper()
			kf["form_line"] = "FORM LINE" in rest
			if verb == "HALT":
				kf["halted"] = true
			if "FACE" in rest:
				var fi := tok.find("FACE")
				if fi >= 0 and fi + 1 < tok.size():
					facing = float(tok[fi + 1])
		elif verb == "FACE":
			facing = float(tok[2])
		kf["facing"] = facing
		keyframes.append(kf)
		blocking_lines.append({"t": t, "text": raw.strip_edges()})
	keyframes.sort_custom(func(a, b): return float(a["t"]) < float(b["t"]))
	print("Blocking loaded: %d beats" % keyframes.size())


func _implied_pace() -> Array:
	var dist := 0.0
	for i in range(1, keyframes.size()):
		var a: Vector3 = keyframes[i - 1]["pos"]
		var b: Vector3 = keyframes[i]["pos"]
		dist += Vector2(a.x - b.x, a.z - b.z).length()
	var dur := float(keyframes[keyframes.size() - 1]["t"]) - float(keyframes[0]["t"])
	return [dist / maxf(dur, 0.01) * 1.09361, dist, dur]


func _formation_state(t: float) -> Dictionary:
	# Piecewise between keyframes: position, facing, deploy target.
	var prev: Dictionary = keyframes[0]
	var next: Dictionary = keyframes[keyframes.size() - 1]
	for i in range(1, keyframes.size()):
		if t < float(keyframes[i]["t"]):
			next = keyframes[i]
			prev = keyframes[i - 1]
			break
		prev = keyframes[i]
		next = keyframes[i]
	var span := maxf(float(next["t"]) - float(prev["t"]), 0.001)
	var f := clampf((t - float(prev["t"])) / span, 0.0, 1.0)
	var pos: Vector3 = (prev["pos"] as Vector3).lerp(next["pos"], f)
	var fa := float(prev["facing"])
	var fb := float(next["facing"])
	var d := fmod(fb - fa + 540.0, 360.0) - 180.0
	var facing := fa + d * f
	var deploy_target := 1.0 if (next["form_line"] or prev["form_line"] and next["halted"]) else 0.0
	var moving := (prev["pos"] as Vector3).distance_to(next["pos"]) > 1.0 and f < 1.0 and t >= float(keyframes[0]["t"])
	return {"pos": pos, "facing": facing, "deploy": deploy_target, "moving": moving}


func _update_regiment(delta: float) -> void:
	if keyframes.is_empty():
		return
	var st := _formation_state(sim_minutes)
	var centre: Vector3 = st["pos"]
	deploy_blend = move_toward(deploy_blend, float(st["deploy"]), delta * 0.25)
	var az := deg_to_rad(float(st["facing"]))
	var dir := Vector3(sin(az), 0.0, -cos(az))
	var right := Vector3(-dir.z, 0.0, dir.x)
	if bool(st["moving"]):
		march_phase += delta * 7.0
	var mm := regiment.multimesh
	for i in REGIMENT_SIZE:
		# Column of fours.
		var c_file := float(i % 4) - 1.5
		var c_rank := float(i / 4)
		var col := Vector2(c_file * 0.75, -c_rank * 1.0)
		# Two-rank line of battle.
		var l_file := float(i / 2) - 124.5
		var l_rank := float(i % 2)
		var line := Vector2(l_file * 0.62, -l_rank * 0.9)
		var off2 := col.lerp(line, deploy_blend)
		var p := centre + right * off2.x + dir * off2.y
		var bob := 0.0
		if bool(st["moving"]):
			bob = absf(sin(march_phase + float(i % 7) * 0.6)) * 0.05
		p.y = ground_height(p.x, p.z) + 0.87 + bob
		var basis := Basis(Vector3.UP, atan2(dir.x, dir.z))
		mm.set_instance_transform(i, Transform3D(basis, p))
	# Flag at centre, two paces behind the front rank.
	var fp := centre - dir * (2.0 - deploy_blend) + Vector3(0, 0, 0)
	fp.y = ground_height(fp.x, fp.z)
	flag_pole.position = fp + Vector3(0, 1.35, 0)
	flag_pole.rotation.y = atan2(dir.x, dir.z)
	flag_cloth.position = fp + right * 0.78 + Vector3(0, 2.2, 0)
	flag_cloth.rotation.y = atan2(dir.x, dir.z)


func _build_camera() -> void:
	camera = Camera3D.new()
	camera.far = 30000.0
	var lrt := latlon_to_world(39.7920, -77.2364)
	camera.position = lrt + Vector3(420, 190, 520)
	add_child(camera)
	camera.look_at(lrt + Vector3(0, 10, 0), Vector3.UP)
	var basis := camera.transform.basis
	cam_yaw = basis.get_euler().y
	cam_pitch = basis.get_euler().x


func _setup_benchmark() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for f in meta["features"]:
		if str(f["name"]) == "Little Round Top":
			bench_centre = Vector3(float(f["x_m"]) - size_x * 0.5, float(f["elev_m"]), float(f["z_m"]) - size_z * 0.5)
	playing = true
	speed_mult = 30.0


func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := PanelContainer.new()
	panel.position = Vector2(12, 12)
	layer.add_child(panel)
	var vbox := VBoxContainer.new()
	panel.add_child(vbox)
	clock_label = Label.new()
	clock_label.add_theme_font_size_override("font_size", 20)
	vbox.add_child(clock_label)
	var row := HBoxContainer.new()
	vbox.add_child(row)
	play_button = Button.new()
	play_button.text = "Pause"
	play_button.pressed.connect(func() -> void:
		playing = not playing
		play_button.text = "Play" if not playing else "Pause")
	row.add_child(play_button)
	var replay := Button.new()
	replay.text = "Replay"
	replay.pressed.connect(func() -> void:
		sim_minutes = float(keyframes[0]["t"])
		deploy_blend = 0.0
		playing = true
		play_button.text = "Pause")
	row.add_child(replay)
	var speed := OptionButton.new()
	for s in ["1x", "10x", "30x", "60x", "240x"]:
		speed.add_item(s)
	speed.selected = 2
	speed.item_selected.connect(func(idx: int) -> void:
		speed_mult = [1.0, 10.0, 30.0, 60.0, 240.0][idx])
	row.add_child(speed)
	scrub = HSlider.new()
	scrub.min_value = WINDOW_START
	scrub.max_value = WINDOW_END
	scrub.custom_minimum_size = Vector2(430, 0)
	scrub.value_changed.connect(func(v: float) -> void:
		if absf(v - sim_minutes) > 0.05:
			sim_minutes = v)
	vbox.add_child(scrub)
	line_label = Label.new()
	line_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line_label.custom_minimum_size = Vector2(430, 0)
	line_label.add_theme_font_size_override("font_size", 13)
	vbox.add_child(line_label)
	fps_label = Label.new()
	fps_label.add_theme_font_size_override("font_size", 12)
	vbox.add_child(fps_label)
	var hint := Label.new()
	hint.text = "Click scene to capture mouse - WASD/QE fly, Shift fast, Esc release"
	hint.add_theme_font_size_override("font_size", 12)
	vbox.add_child(hint)
	if benchmark:
		layer.visible = false


func _current_line() -> String:
	var s := ""
	for bl in blocking_lines:
		if sim_minutes >= float(bl["t"]):
			s = str(bl["text"])
	return s


func _process(delta: float) -> void:
	if screenshot_mode:
		sim_minutes = WINDOW_START + 26.0  # 16:26 — the regiment on the slope
		_update_regiment(delta)
		_update_sun()
		clock_label.text = "2 July 1863 — 16:26 (times ±20–30 min by source)"
		line_label.text = _current_line()
		var lrt2 := latlon_to_world(39.7920, -77.2364)
		camera.position = lrt2 + Vector3(165, 62, 235)
		camera.look_at(lrt2 + Vector3(-40, 2, -30), Vector3.UP)
		shot_frames += 1
		if shot_frames == 45:
			var img := get_viewport().get_texture().get_image()
			img.save_png("user://gettysburg-blocking-test.png")
			print("SCREENSHOT saved")
			get_tree().quit()
		return
	if benchmark:
		bench_elapsed += delta
		var ang := bench_elapsed * 0.11
		camera.position = bench_centre + Vector3(sin(ang) * 950.0, 330.0, cos(ang) * 950.0)
		camera.look_at(bench_centre, Vector3.UP)
		if bench_elapsed > 3.0:
			bench_samples.append(Engine.get_frames_per_second())
		if bench_elapsed >= 13.0:
			var sum := 0.0
			var mn := 100000.0
			for v in bench_samples:
				sum += v
				mn = minf(mn, v)
			var avg := sum / maxf(bench_samples.size(), 1.0)
			var out := "BENCHMARK avg_fps=%.1f min_fps=%.1f samples=%d adapter=%s viewport=%s" % [avg, mn, bench_samples.size(), RenderingServer.get_video_adapter_name(), str(get_viewport().get_visible_rect().size)]
			print(out)
			var f := FileAccess.open("user://benchmark.txt", FileAccess.WRITE)
			f.store_string(out + "\n")
			get_tree().quit()
		return
	if playing:
		sim_minutes = minf(sim_minutes + delta * speed_mult / 60.0, WINDOW_END)
	_update_regiment(delta)
	_update_sun()
	_update_camera(delta)
	# UI
	var hh := int(sim_minutes) / 60
	var mm2 := int(sim_minutes) % 60
	clock_label.text = "2 July 1863 — %02d:%02d (times ±20–30 min by source)" % [hh, mm2]
	line_label.text = _current_line()
	fps_label.text = "FPS %d — %s" % [Engine.get_frames_per_second(), RenderingServer.get_video_adapter_name()]
	if not scrub.has_focus():
		scrub.set_value_no_signal(sim_minutes)


func _update_camera(delta: float) -> void:
	if Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED:
		return
	var mv := Vector3.ZERO
	if Input.is_key_pressed(KEY_W): mv.z -= 1.0
	if Input.is_key_pressed(KEY_S): mv.z += 1.0
	if Input.is_key_pressed(KEY_A): mv.x -= 1.0
	if Input.is_key_pressed(KEY_D): mv.x += 1.0
	if Input.is_key_pressed(KEY_E): mv.y += 1.0
	if Input.is_key_pressed(KEY_Q): mv.y -= 1.0
	var sp := cam_speed * (4.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	if mv != Vector3.ZERO:
		camera.position += camera.transform.basis * mv.normalized() * sp * delta


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and not benchmark:
		if Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_speed *= 1.2
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_speed /= 1.2
	if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= event.relative.x * 0.0022
		cam_pitch = clampf(cam_pitch - event.relative.y * 0.0022, -1.4, 1.4)
		camera.rotation = Vector3(cam_pitch, cam_yaw, 0.0)
