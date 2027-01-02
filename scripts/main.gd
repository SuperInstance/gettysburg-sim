extends Node3D
## Gettysburg Sim — the afternoon score, 2 July 1863.
## Real DEM terrain + the full July-2 sector score: nine brigade/regiment
## actors moving on puppet-script blocking (blocking/*.blocking, each beat
## carrying its tile address per docs/TILES.md), the 1863 landscape layer
## (data/landscape_1863.json), and the sun driven by the battle's clock.
## Pause / scrub / replay. Everything is built in code from data/ so the
## sim core stays portable: scenes and data, no editor-only state.

const WINDOW_START := 15.0 * 60.0 + 55.0   # 15:55 — Ward already in line
const WINDOW_END := 19.0 * 60.0 + 45.0     # 19:45 — the light going
const SHORT_NAMES := {
	"vincent_lrt": "Vincent", "maine20": "20th Maine", "ward": "Ward",
	"caldwell": "Caldwell", "law": "Law", "robertson": "Robertson",
	"kershaw": "Kershaw", "semmes": "Semmes", "barksdale": "Barksdale",
}

var meta: Dictionary = {}
var heights: PackedFloat32Array = []
var nx := 0
var nz := 0
var size_x := 1.0
var size_z := 1.0

var sun: DirectionalLight3D
var camera: Camera3D
var cam_yaw := -0.7
var cam_pitch := -0.32
var cam_speed := 120.0

var units: Array = []            # unit dicts, see _load_unit
var figure_mesh: Mesh = null     # capsule fallback, built by _make_figure_mesh
var soldier_meshes := {}         # side -> minted soldier Mesh (assets/, tools/mint_assets.py)
var figure_y := 0.87             # instance origin height above ground (0.0 for the minted soldier: origin at its feet)
var figure_tinted := true        # capsule takes side colours per instance; a minted mesh carries its own palette

var sim_minutes := WINDOW_START
var playing := true
var speed_mult := 30.0

# Agency (docs/AGENCY.md): one real decision point. The visitor may
# delay Barksdale's brigade — the afternoon's hinge — by two minutes,
# before its 18:28 step-off. The delay is a director action: it shifts
# the unit's beats, is logged on the tape, and both branches are
# measured in tape/branch_ab.jsonl (godot -- --agency-ab).
const AGENCY_UNIT := "barksdale"
const AGENCY_DELAY_MIN := 2.0
var agency_state := "pending"   # pending | delayed | historical
var agency_button: Button
var agency_label: Label
var tape: FileAccess = null
var beat_fired := {}            # slug -> beats already recorded this pass
var ab_mode := false

var clock_label: Label
var line_label: Label
var fps_label: Label
var scrub: HSlider
var play_button: Button

# Discoverability (R-10, playtest run 02 -> run 03): the orders board,
# the opening orientation flight, and the clickable flight pad.
var caption_label: Label
var capture_hint: Label
var caption_hold_until := 0.0
var orient_active := false
var orient_t := 0.0
var orient_from := Vector3.ZERO
var fly_flags := {}              # flight-pad verb -> held (set by on-screen buttons)
var full_lines := false          # R-11 quiet HUD: key L toggles every brigade line
var board_full_box: VBoxContainer = null  # the orders board, full serve
var board_line_btn: Button = null         # the orders board, collapsed to one line
var board_expanded := true       # R-11 (run 04): full board serves first, then one line
var controls_fired := {}         # named control -> times fired (the game's own log)
var tile_rooms: Array = []       # data/tiles.json rooms (playtester state hook)

# Ground control (Duet R5 delta ruling, docs/GROUND-CONTROL.md): a
# click on the terrain is the first verb. The eye flies to the nearest
# authored observer vantage that SEES the clicked point, judged by the
# same DEM line-of-sight rule the Narrator's referee uses
# (narrator/narrator.py Terrain.los). The named controls and the free
# camera stay; this verb is additive.
var vantages: Array = []         # {name, pos (ground), eye_m} from data/vantages.json
var ground_fly := {}             # active ground flight {from, to, look, t, dur} or empty
var ground_test := false         # --ground-test: driven click proof (docs/GROUND-CONTROL.md)
var ground_test_stage := 0
var ground_test_frames := 0
var ground_test_point := Vector3.ZERO

var benchmark := false
var screenshot_mode := false
var clean_capture := false
var capture_frames := 0
# Clean-capture camera (docs: S10.10 addendum): anchored on Vincent's
# 16:30 halt (39.7883, -77.2364); offset/look tuned against the
# first-look framing of the same moment.
var clean_cam_offset := Vector3(55, 10, 130)
var clean_cam_look := Vector3(-10, 1, -15)
var shot_frames := 0
var bench_elapsed := 0.0
var bench_samples: Array = []
var bench_centre := Vector3.ZERO

# ------------------------------------------------------------- dressing
# Battle dressing (docs/DRESSING.md). The score has no FIRE verb, so
# combat is an inference from the record's own geometry: a deployed
# line with an enemy line or battery inside range is in action, and
# that state drives the fire/load cycle, the fallen, volleys and the
# powder smoke. Inference, stated as inference, here and in DRESSING.md.
const FILE_SPACING := 0.56          # 22 inches per file — the period two-rank line (Hardee)
const RANK_SPACING := 0.9
const ENGAGE_RANGE := 550.0         # m — enemy line in musket range
const ENGAGE_BATTERY_RANGE := 620.0 # m — enemy battery in range
const FALL_CAPS := {"vincent_lrt": 0.10, "maine20": 0.08, "ward": 0.13, "caldwell": 0.09, "law": 0.16, "robertson": 0.12, "kershaw": 0.13, "semmes": 0.11, "barksdale": 0.15}
## The evening light. The sun's geometry is the record (docs/AGENCY.md: -2.75 deg at 19:40)
## and is unchanged. The light's STRENGTH was the game's own choice, and it was
## wrong: the direct light was proportional to sin(elevation), which a
## DirectionalLight3D applies a second time as the incidence angle, so the ground
## fell as sin^2 and was black by half past six while the sun was ten degrees up.
const SUN_DIRECT_BASE := 0.867      # the direct light, anchored so 16:00 keeps its old value
const SUN_DIRECT_FALLOFF := 0.12    # how slowly it falls with the sun
const SUN_FILL_MAX := 1.50          # the sky's own light, which Compatibility will not give the ground
## After the sun is down the ground would be black, and black is not
## readable. This is the extra cool fill that lifts it out of black,
## and it applies to nothing before sunset.
const SUN_FILL_NIGHT := 1.30
## The sky follows the hour, and it is the game's own colour table:
## a blue sky with pale gold low down at half past six, the strong
## orange band at about a quarter to seven, and a cool blue-grey dusk
## with a thin warm band on the horizon after the sun is down. Each
## row is: the sun's sine elevation, the top colour, the horizon
## colour, the colours below the horizon, and the height of the
## horizon band.
var SKY_KEYS := [
	[0.40, Color(0.22, 0.38, 0.62), Color(0.74, 0.76, 0.72), Color(0.66, 0.64, 0.56), Color(0.24, 0.22, 0.18), 0.15],
	[0.1645, Color(0.20, 0.36, 0.60), Color(0.80, 0.74, 0.58), Color(0.64, 0.60, 0.50), Color(0.22, 0.21, 0.17), 0.20],
	[0.0236, Color(0.12, 0.18, 0.38), Color(0.95, 0.45, 0.18), Color(0.50, 0.36, 0.26), Color(0.16, 0.14, 0.12), 0.13],
	[-0.048, Color(0.12, 0.15, 0.22), Color(0.52, 0.44, 0.42), Color(0.30, 0.29, 0.29), Color(0.10, 0.11, 0.13), 0.09],
]
const SKY_TOP_DUSK := Color(0.05, 0.07, 0.16)
const SKY_HORIZON_DAY := Color(0.74, 0.76, 0.72)
const SKY_HORIZON_DUSK := Color(0.98, 0.48, 0.22)
const FALL_MINUTES := 30.0          # sim-minutes of exposure to reach a unit's cap

var battery_pts: Array = []         # {pos, side, id} — filled by _build_guns (name avoids _build_guns local)
var prev_sim := -1.0
var label_nodes: Array = []         # world-space labels/pins — hidden for clean captures
var ui_layer: CanvasLayer = null
var clean_mode := false
var flag_mats := {}

# Powder smoke (docs/DRESSING.md §1): one MultiMesh of billboarded
# soft sprites, one draw call. Volley puffs are born along a firing
# line, swell, drift on the wind and hang — period accounts describe
# the field hidden for minutes. A separate slow set keeps the Plum
# Run low ground hazed. Pool is fixed; oldest puffs are recycled.
const SMOKE_MAX := 720
const SMOKE_VOLLEY_MIN := 0.45      # sim-minutes between a unit's volleys
const SMOKE_ARTY_MIN := 0.8         # sim-minutes between battery salvos
const SMOKE_WIND := Vector2(0.10, 0.045)  # drift, metres per sim-second (light WNW air)
var smoke_mm: MultiMesh = null
var smoke_pool: Array = []          # {pos, vel, age, life, size0, size1, alpha, haze}
var smoke_cursor := 0
var rng_smoke := RandomNumberGenerator.new()

# Ground cover (docs/DRESSING.md §4): instanced cross-quads with a
# wind-sway shader — wheat standing in the Wheatfield, grass in the
# orchards and along Plum Run, scrub on the Round Tops. Three draw
# calls for the whole layer.
const WHEAT_COUNT := 9000
const GRASS_COUNT := 3400
const SCRUB_COUNT := 1500

# Soundscape (docs/DRESSING.md §5, AUDIO.md): fully procedural audio
# generated in-repo by tools/make_audio.py — no recordings. Ambient
# bed loops under the field; volleys and artillery sound from where
# they happen. Silent in benchmark and still-capture modes.
var audio_on := false
var snd_volley: AudioStreamWAV = null
var shot_mode := false
var sun_report := false            # --sun-report=<folder>: the evening-light report
var sun_report_dir := ""
var clean_capture_dir := ""
var sun_report_times: Array = []
var sun_report_step := 0
var sun_report_frames := 0
var env_ref: Environment = null
var sky_mat: ProceduralSkyMaterial = null
var sky_fill: DirectionalLight3D = null
var shot_name := ""
var tape_mode := false
var tape_name := ""
var tape_elapsed := 0.0
var tape_cfg := {}
var snd_artillery: AudioStreamWAV = null
var volley_players := {}
var arty_players := {}
var opening: CanvasLayer = null
var opening_active := false

## The scene's voice: one bus for everything that speaks, so the
## cutscene, the library and the narrator panel can never talk over
## each other; and the library player, which speaks the lines in
## narrator/assets/library.json.
var voice_bus: Node = null
var library: Node = null
var _goodbye_said := false
var opening_clock_frozen := false   # the third shot stops the clock
var opening_pending := false
var _opening_saved := {}             # the clock and the view, as found


func _ready() -> void:
	benchmark = "--benchmark" in OS.get_cmdline_user_args()
	screenshot_mode = "--screenshot" in OS.get_cmdline_user_args()
	clean_mode = "--clean" in OS.get_cmdline_user_args()
	var uargs := OS.get_cmdline_user_args()
	if "--shot" in uargs:
		var si := uargs.find("--shot")
		if si + 1 < uargs.size():
			shot_mode = true
			shot_name = str(uargs[si + 1])
	if "--tape" in uargs:
		var ti := uargs.find("--tape")
		if ti + 1 < uargs.size():
			tape_mode = true
			tape_name = str(uargs[ti + 1])
	for a in uargs:
		if a == "--clean-capture":
			clean_capture = true
		elif a.begins_with("--clean-capture="):
			# The folder the picture goes to is given on the command
			# line: the repository carries no path of anybody's home.
			clean_capture = true
			clean_capture_dir = a.split("=")[1]
	ground_test = "--ground-test" in OS.get_cmdline_user_args()
	ab_mode = "--agency-ab" in OS.get_cmdline_user_args()
	sun_report = _sun_report_requested()
	if sun_report:
		sun_report_times = _sun_report_time_list()
	_load_data()
	_load_tiles()
	_load_vantages()
	_build_terrain()
	if not clean_capture:
		_build_labels()
	_build_sky_and_sun()
	_make_figure_mesh()
	_load_score()
	if ab_mode:
		_run_agency_ab()
		get_tree().quit()
		return
	_build_landscape()
	_build_guns()
	_build_smoke()
	_build_cover()
	_build_audio()
	_build_camera()
	if sun_report:
		_setup_sun_report()
	if not clean_capture:
		_build_ui()
	_register_playtester_state()
	if clean_mode:
		_apply_clean()
	if shot_mode:
		_setup_shot()
	elif tape_mode:
		_setup_tape()
	elif ground_test:
		_setup_ground_test()
	elif not benchmark and not screenshot_mode and not clean_capture and not sun_report:
		_open_tape()
		if not sun_report:
			opening_pending = true
	if benchmark:
		_setup_benchmark()
	print("RENDERER video adapter: ", RenderingServer.get_video_adapter_name(), " | API: ", RenderingServer.get_video_adapter_api_version())
	if not shot_mode and not tape_mode:
		sim_minutes = 16.0 * 60.0   # 16:00 — Hood stepping off
		prev_sim = sim_minutes
	if opening_pending:
		# The opening starts after the clock is set: it takes the clock
		# over for its own shots and gives it back afterwards.
		_start_opening()
	_update_units(0.0)
	_update_sun()


func _load_data() -> void:
	var meta_file := FileAccess.open("res://data/meta.json", FileAccess.READ)
	meta = JSON.parse_string(meta_file.get_as_text())
	nx = int(meta["nx"]); nz = int(meta["nz"])
	size_x = float(meta["size_x_m"]); size_z = float(meta["size_z_m"])
	var bin := FileAccess.open("res://data/heights.bin", FileAccess.READ)
	heights = bin.get_buffer(bin.get_length()).to_float32_array()
	print("DEM loaded: %dx%d, %.0fx%.0f m, elev %.1f..%.1f m — %s" % [nx, nz, size_x, size_z, float(meta["elev_min_m"]), float(meta["elev_max_m"]), str(meta["source"])])


func _load_tiles() -> void:
	var f := FileAccess.open("res://data/tiles.json", FileAccess.READ)
	if f == null:
		print("TILES: data/tiles.json missing — run tools/build_tiles.py")
		return
	var tiles: Dictionary = JSON.parse_string(f.get_as_text())
	var rooms: Array = tiles.get("rooms", [])
	tile_rooms = rooms
	var urooms: Array = tiles.get("units", [])
	print("Tiles loaded: %d rooms, %d unit rooms, leaf %.0f m (docs/TILES.md)" % [rooms.size(), urooms.size(), float(tiles["tile_scheme"]["leaf_size_m"])])
	# Checkable discipline: every unit room named in a blocking header
	# must exist in the registry.
	var known := {}
	for u in urooms:
		known[str(u["address"])] = true
	for path in _blocking_files():
		for raw in FileAccess.open(path, FileAccess.READ).get_as_text().split("\n"):
			var t := raw.strip_edges()
			if t.begins_with("# ROOM:"):
				var addr := t.trim_prefix("# ROOM:").strip_edges()
				if not known.has(addr):
					print("TILES WARNING: ", path, " names unregistered room ", addr)


func latlon_to_world(lat: float, lon: float) -> Vector3:
	var x := (lon - float(meta["lon_min"])) * float(meta["m_per_deg_lon"]) - size_x * 0.5
	var z := (float(meta["lat_max"]) - lat) * float(meta["m_per_deg_lat"]) - size_z * 0.5
	return Vector3(x, ground_height(x, z), z)


func world_to_latlon(p: Vector3) -> Vector2:
	var lat := float(meta["lat_max"]) - (p.z + size_z * 0.5) / float(meta["m_per_deg_lat"])
	var lon := float(meta["lon_min"]) + (p.x + size_x * 0.5) / float(meta["m_per_deg_lon"])
	return Vector2(lat, lon)


func _clock_str(t: float) -> String:
	return "%02d:%02d" % [int(t) / 60, int(t) % 60]


func _unit_by_slug(slug: String) -> Dictionary:
	for u in units:
		if str(u["slug"]) == slug:
			return u
	return {}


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
		label_nodes.append(lab)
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
		label_nodes.append(pin)
	print("Labels placed: %d named features" % meta["features"].size())


## The names of the game's own place labels, so the cutscene can show
## the one the narrator is naming at that moment.
func place_label_names() -> Array:
	var out: Array = []
	for f in meta.get("features", []):
		out.append(str(f.get("name", "")))
	return out


## Show the game's own place labels, and only those, while the opening
## plays: the label for the ground the voice is naming is the one the
## visitor should see.
func show_place_labels(names: Array) -> void:
	var i := 0
	while i < label_nodes.size():
		var node: Node = label_nodes[i]
		var pin: Node = null
		if i + 1 < label_nodes.size():
			pin = label_nodes[i + 1]
		var nm := ""
		if node is Label3D:
			nm = str((node as Label3D).text)
		var on := false
		for want in names:
			if nm.to_lower().find(str(want).to_lower()) >= 0:
				on = true
		if node is Node3D:
			(node as Node3D).visible = on
			if node is Label3D:
				# A place label is a map label: it is drawn on top of
				# the terrain, so the ground never cuts it in half.
				(node as Label3D).no_depth_test = on
		if pin != null and pin is Node3D:
			(pin as Node3D).visible = on
		i += 2


## Every place label visible again, for the rest of the visit.
func show_all_place_labels() -> void:
	for node in label_nodes:
		if node is Node3D:
			(node as Node3D).visible = true
			(node as Node3D).scale = Vector3.ONE
			if node is Label3D:
				# Back to the game's own drawing: the labels are
				# depth-tested again once the opening is over.
				(node as Label3D).no_depth_test = false


## Keep the place labels that the opening is showing at a legible size.
##
## A Label3D is sized in world units, so a place a kilometre away is
## two pixels tall and the visitor cannot read the name the voice is
## saying. The label is scaled here so that its HEIGHT ON SCREEN stays
## about the same whatever the distance: the world height a label needs
## to cover `target_px` pixels at distance d is
##     target_px * 2 * d * tan(fov / 2) / viewport_height
## and the scale is that height over the label's own height.
##
## Only the labels the opening has chosen are touched, and they are put
## back to their own size when the opening ends.
func scale_place_labels(target_px: float) -> void:
	if camera == null:
		return
	var vp := get_viewport().get_visible_rect().size
	var cam_pos := camera.global_position
	var half_fov := deg_to_rad(camera.fov) * 0.5
	for node in label_nodes:
		if node is Label3D and (node as Label3D).visible:
			var lab := node as Label3D
			var d := maxf(cam_pos.distance_to(lab.global_position), 1.0)
			var own := maxf(float(lab.font_size) * lab.pixel_size, 0.001)
			var want := target_px * 2.0 * d * tan(half_fov) / maxf(vp.y, 1.0)
			var s := clampf(want / own, 1.0, 60.0)
			lab.scale = Vector3(s, s, s)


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
	sky_mat = smat
	env.sky = sky
	env_ref = env
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.4
	env.background_energy_multiplier = 0.75
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.85
	env.fog_enabled = false  # depth fog washed the heightfield out at battlefield ranges; off for the blocking test
	we.environment = env
	add_child(we)
	# The sky's own light, as a light of its own: measured, the ambient
	# energy makes NO difference to the picture in the Compatibility
	# renderer, so the sky has to light the ground itself.
	sky_fill = DirectionalLight3D.new()
	sky_fill.rotation_degrees = Vector3(-90.0, 0.0, 0.0)   # straight down
	sky_fill.light_energy = 0.0
	sky_fill.shadow_enabled = false
	add_child(sky_fill)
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
	# The direct light holds while the sun is up, and the incidence angle
	# does the falling. The sun's own height and bearing are unchanged.
	sun.light_energy = clampf(SUN_DIRECT_BASE * pow(maxf(sin_el, 0.0), SUN_DIRECT_FALLOFF), 0.05, 1.0)
	sun.light_color = Color(1.0, lerpf(0.82, 0.96, clampf(sin_el, 0.0, 1.0)), lerpf(0.62, 0.88, clampf(sin_el, 0.0, 1.0)))
	if sun_report_frames == 1 and sky_fill != null:
		print("SUN-REPORT fill energy=%.3f colour=%s in_tree=%s forward=%s" % [sky_fill.light_energy, str(sky_fill.light_color), str(sky_fill.is_inside_tree()), str(-sky_fill.global_transform.basis.z)])
	# The sky follows the hour: a daylight-blue sky at 19:40 was a
	# wrong picture as much as a black ground was.
	var sc := _sky_colors(sin_el)
	if sky_mat != null:
		sky_mat.sky_top_color = sc[0]
		sky_mat.sky_horizon_color = sc[1]
		# The colours below the horizon blend with the sky: a grey-green
		# strip under an orange sky was the wrong picture.
		sky_mat.ground_horizon_color = sc[2]
		sky_mat.ground_bottom_color = sc[3]
		sky_mat.sky_curve = sc[4]
	# The sky's own light, as a light of its own.
	if sky_fill != null:
		var fill := SUN_FILL_MAX * clampf((0.25 - sin_el) / 0.25, 0.0, 1.0)
		if sin_el < 0.0:
			# The sun is down. The ground would be black, and black is
			# not readable. A cool, dim fill - the sky's own colour, not
			# the orange of the horizon - lifts it out of black over the
			# first few degrees, so nothing jumps at sunset and nothing
			# before sunset moves at all.
			fill += SUN_FILL_NIGHT * clampf(-sin_el / 0.05, 0.0, 1.0)
		sky_fill.light_energy = fill
		# The fill takes the sky's own colour, not the orange of the
		# horizon: the ground stays the colour of the grass.
		sky_fill.light_color = sc[0].lerp(sc[1], 0.25)


## The sky's colours at a given sun height, from the table above.
func _sky_colors(sin_el: float) -> Array:
	if sin_el >= SKY_KEYS[0][0]:
		return [SKY_KEYS[0][1], SKY_KEYS[0][2], SKY_KEYS[0][3], SKY_KEYS[0][4], SKY_KEYS[0][5]]
	for i in range(SKY_KEYS.size() - 1):
		var hi: Array = SKY_KEYS[i]
		var lo: Array = SKY_KEYS[i + 1]
		if sin_el <= hi[0] and sin_el >= lo[0]:
			var t: float = (float(hi[0]) - sin_el) / maxf(float(hi[0]) - float(lo[0]), 0.0001)
			return [hi[1].lerp(lo[1], t), hi[2].lerp(lo[2], t), hi[3].lerp(lo[3], t),
					hi[4].lerp(lo[4], t), lerpf(hi[5], lo[5], t)]
	var last: Array = SKY_KEYS[SKY_KEYS.size() - 1]
	return [last[1], last[2], last[3], last[4], last[5]]


## Solar elevation in degrees at a battle-clock time — the same maths as
## _update_sun, exposed for the agency A/B record (docs/AGENCY.md).
func sun_elevation_deg(t_minutes: float) -> float:
	var lat := deg_to_rad(39.815)
	var decl := deg_to_rad(-23.44) * cos(deg_to_rad(360.0 / 365.0 * (183.0 + 10.0)))
	var hour_angle := deg_to_rad(15.0 * (t_minutes / 60.0 - 12.0))
	var sin_el := sin(lat) * sin(decl) + cos(lat) * cos(decl) * cos(hour_angle)
	return rad_to_deg(asin(clampf(sin_el, -1.0, 1.0)))


## The evening-light report. Claude Code asked what the sun is doing at five
## hours of the afternoon, and whether the web build is darker than the
## desktop one. It prints the sun the game itself computes and holds a
## fixed camera so that the pictures differ only in the light.
const SUN_REPORT_TIMES := [960.0, 1050.0, 1108.0, 1155.0, 1180.0]
const SUN_REPORT_LABELS := ["16:00", "17:30", "18:28", "19:15", "19:40"]


func _sun_report_requested() -> bool:
	# The folder the pictures go to is given on the command line, so the
	# repository carries no path of anybody's home directory:
	#     godot --path . -- --sun-report=/some/folder
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sun-report="):
			sun_report_dir = a.split("=")[1]
			return sun_report_dir != ""
	return false


func _sun_report_time_list() -> Array:
	return SUN_REPORT_TIMES.duplicate()


func _setup_sun_report() -> void:
	# The camera is the part-3 camera: behind Barksdale at 18:28, asked of
	# the score. Every picture is taken from it, so the five pictures differ
	# only in the light, and the 18:28 one IS the part-3 view.
	var st: Dictionary = unit_state_at("barksdale", 1108.0)
	if not st.is_empty():
		var p: Vector3 = st["pos"]
		var az := deg_to_rad(float(st["facing"]))
		var dir := Vector3(sin(az), 0.0, -cos(az))
		camera.position = p - dir * 195.0 + Vector3(0, 80, 0)
		camera.look_at(p + Vector3(0, 7, 0), Vector3.UP)
	sun_report_step = 0
	sun_report_frames = 0


func _sun_report_step(delta: float) -> void:
	if sun_report_step >= sun_report_times.size():
		print("SUN-REPORT done")
		if not OS.has_feature("web"):
			get_tree().quit()
		return
	var t: float = float(sun_report_times[sun_report_step])
	sim_minutes = t
	prev_sim = t
	_update_units(0.25)
	_update_sun()
	sun_report_frames += 1
	if sun_report_frames == 1 and ui_layer != null:
		ui_layer.visible = false
	if sun_report_frames == 2:
		var el := sun_elevation_deg(t)
		print("SUN-REPORT t=%d elevation_deg=%+.2f energy=%.3f colour=%s ambient_energy=%.2f ambient_source=%d tonemap=%d exposure=%.2f renderer=%s api=%s method=%s adapter=%s" % [int(t), el, sun.light_energy, str(sun.light_color), (env_ref.ambient_light_energy if env_ref != null else -1.0), (env_ref.ambient_light_source if env_ref != null else -1), (env_ref.tonemap_mode if env_ref != null else -1), (env_ref.tonemap_exposure if env_ref != null else -1.0), str(ProjectSettings.get_setting("rendering/renderer/rendering_method", "?")), RenderingServer.get_video_adapter_api_version(), ProjectSettings.get_setting("rendering/renderer/rendering_method", "?"), RenderingServer.get_video_adapter_name()])
	if sun_report_frames >= 16:
		var label := "%02d:%02d" % [int(t) / 60, int(t) % 60]
		var img := get_viewport().get_texture().get_image()
		var out := sun_report_dir.path_join("desktop-%s.png" % label)
		var err := img.save_png(out)
		print("SUN-REPORT saved ", out, " size=", img.get_size(), " err=", err)
		sun_report_step += 1
		sun_report_frames = 0


# ---------------------------------------------------------------- score

func _blocking_files() -> Array:
	var out: Array = []
	var dir := DirAccess.open("res://blocking")
	if dir:
		dir.list_dir_begin()
		var fn := dir.get_next()
		while fn != "":
			if fn.ends_with(".blocking"):
				out.append("res://blocking/" + fn)
			fn = dir.get_next()
		dir.list_dir_end()
	out.sort()
	return out


func _mesh_from_glb(path: String) -> Mesh:
	if not ResourceLoader.exists(path):
		return null
	var ps := load(path) as PackedScene
	if ps == null:
		return null
	var root := ps.instantiate()
	var mi := _find_mesh_instance(root)
	var m: Mesh = null
	if mi != null:
		m = mi.mesh
	root.free()
	return m


func _find_mesh_instance(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D:
		return n
	for c in n.get_children():
		var r := _find_mesh_instance(c)
		if r != null:
			return r
	return null


func _make_figure_mesh() -> void:
	# The figures increment's minted soldiers (tools/mint_assets.py,
	# Blender on the Thor; provenance in docs/SCORE.md and the mint
	# script). If the assets are absent, fall back to the original
	# test's capsule, tinted per side by instance colour.
	for side in ["USA", "CSA"]:
		var path := "res://assets/soldier_%s.glb" % ("usa" if side == "USA" else "confederate")
		var m := _mesh_from_glb(path)
		if m != null:
			soldier_meshes[side] = m
	if soldier_meshes.size() == 2:
		figure_tinted = false
		figure_y = 0.0
		print("Figures: minted soldiers in use (assets/soldier_usa.glb, assets/soldier_confederate.glb)")
		return
	var cap := CapsuleMesh.new()
	cap.radius = 0.17
	cap.height = 1.72
	cap.radial_segments = 6
	cap.rings = 2
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.9
	cap.material = mat
	figure_mesh = cap
	figure_y = 0.87
	figure_tinted = true
	print("Figures: minted soldiers NOT found — capsule fallback in use")


func _load_score() -> void:
	var total := 0
	for path in _blocking_files():
		var u := _load_unit(path)
		if not u.is_empty():
			units.append(u)
			total += int(u["figures"])
	print("Score loaded: %d units, %d figures" % [units.size(), total])


func _load_unit(path: String) -> Dictionary:
	var slug := path.get_file().get_basename()
	var text := FileAccess.open(path, FileAccess.READ).get_as_text()
	var u := {
		"slug": slug, "name": slug, "short": str(SHORT_NAMES.get(slug, slug)),
		"side": "USA", "figures": 300, "room": "",
		"keyframes": [], "lines": [], "deploy": 0.0, "march": 0.0,
		"engaged": false, "exposure": 0.0, "fallen_frac": 0.0, "volley_acc": 0.0, "arty_acc": 0.0,
	}
	var pos := Vector3.ZERO
	var facing := 180.0
	for raw in text.split("\n"):
		var stripped := raw.strip_edges()
		if stripped.begins_with("#"):
			var body := stripped.trim_prefix("#").strip_edges()
			if body.begins_with("UNIT:"):
				u["name"] = body.trim_prefix("UNIT:").strip_edges()
			elif body.begins_with("SIDE:"):
				u["side"] = body.trim_prefix("SIDE:").strip_edges()
			elif body.begins_with("FIGURES:"):
				u["figures"] = int(body.trim_prefix("FIGURES:").strip_edges())
			elif body.begins_with("ROOM:"):
				u["room"] = body.trim_prefix("ROOM:").strip_edges()
			continue
		var code := stripped
		var comment := ""
		if "#" in code:
			var parts := code.split("#", true, 1)
			code = parts[0].strip_edges()
			comment = parts[1].strip_edges() if parts.size() > 1 else ""
		if code.is_empty():
			continue
		var tok := code.split(" ", false)
		if tok.size() < 2:
			continue
		var tp := tok[0].split(":")
		var t := float(tp[0]) * 60.0 + float(tp[1])
		var verb := tok[1].to_upper()
		var tile := ""
		for tk in tok:
			if tk.begins_with("@"):
				tile = tk.trim_prefix("@")
		var kf := {"t": t, "pos": pos, "facing": facing, "form_line": false, "halted": false, "verb": verb, "comment": comment, "tile": tile}
		if verb == "ENTER" or verb == "MOVE" or verb == "HALT":
			pos = latlon_to_world(float(tok[2]), float(tok[3]))
			kf["pos"] = pos
			var rest := code.to_upper()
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
		(u["keyframes"] as Array).append(kf)
		(u["lines"] as Array).append({"t": t, "text": stripped, "comment": comment, "verb": verb})
	(u["keyframes"] as Array).sort_custom(func(a, b): return float(a["t"]) < float(b["t"]))
	if (u["keyframes"] as Array).is_empty():
		return {}
	_build_unit_figures(u)
	var pace := _implied_pace(u["keyframes"])
	print("SCORE %s (%s, %d figures, %d beats, room %s) avg advance %.0f yd/min over %.0f m (incl. halts)" % [u["short"], u["side"], int(u["figures"]), (u["keyframes"] as Array).size(), u["room"], pace[0], pace[1]])
	return u


func _build_unit_figures(u: Dictionary) -> void:
	var count := int(u["figures"])
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = soldier_meshes.get(str(u["side"]), figure_mesh)
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 18630702 + count
	var base := Color(0.13, 0.17, 0.34) if u["side"] == "USA" else Color(0.40, 0.35, 0.27)
	for i in count:
		var shade := 0.85 + rng.randf() * 0.3
		if figure_tinted:
			mm.set_instance_color(i, Color(base.r * shade, base.g * shade, base.b * shade))
		else:
			mm.set_instance_color(i, Color(shade, shade, shade))
	node.multimesh = mm
	add_child(node)
	u["node"] = node
	# Colours: TWO stands per regiment-actor, carried at the centre —
	# national + regimental (USA) / battle flag + Second National (CSA),
	# procedural textures, shader-waved cloth (docs/DRESSING.md §2).
	u["flags"] = []
	var kinds: Array = ["usa_national", "usa_regimental"] if u["side"] == "USA" else ["csa_battle", "csa_national"]
	var offs := [-0.62, 0.62]
	for fi in 2:
		var pole := MeshInstance3D.new()
		var pm_mesh := CylinderMesh.new()
		pm_mesh.top_radius = 0.03; pm_mesh.bottom_radius = 0.03; pm_mesh.height = 2.9
		pole.mesh = pm_mesh
		var pm := StandardMaterial3D.new()
		pm.albedo_color = Color(0.3, 0.22, 0.14)
		pole.material_override = pm
		add_child(pole)
		var cloth := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(1.5, 0.95)
		plane.subdivide_width = 14
		plane.subdivide_depth = 8
		plane.orientation = PlaneMesh.FACE_Z
		cloth.mesh = plane
		cloth.material_override = _flag_material(kinds[fi])
		add_child(cloth)
		(u["flags"] as Array).append({"pole": pole, "cloth": cloth, "off": offs[fi], "back": 0.55 * float(fi)})


func _implied_pace(kfs: Array) -> Array:
	var dist := 0.0
	for i in range(1, kfs.size()):
		var a: Vector3 = kfs[i - 1]["pos"]
		var b: Vector3 = kfs[i]["pos"]
		dist += Vector2(a.x - b.x, a.z - b.z).length()
	var dur := float(kfs[kfs.size() - 1]["t"]) - float(kfs[0]["t"])
	return [dist / maxf(dur, 0.01) * 1.09361, dist, dur]


func _formation_state(kfs: Array, t: float) -> Dictionary:
	# Piecewise between keyframes: position, facing, deploy target.
	var prev: Dictionary = kfs[0]
	var next: Dictionary = kfs[kfs.size() - 1]
	for i in range(1, kfs.size()):
		if t < float(kfs[i]["t"]):
			next = kfs[i]
			prev = kfs[i - 1]
			break
		prev = kfs[i]
		next = kfs[i]
	var span := maxf(float(next["t"]) - float(prev["t"]), 0.001)
	var f := clampf((t - float(prev["t"])) / span, 0.0, 1.0)
	var pos: Vector3 = (prev["pos"] as Vector3).lerp(next["pos"], f)
	var fa := float(prev["facing"])
	var fb := float(next["facing"])
	var d := fmod(fb - fa + 540.0, 360.0) - 180.0
	var facing := fa + d * f
	var deploy_target := 1.0 if (next["form_line"] or prev["form_line"] and next["halted"]) else 0.0
	var moving := (prev["pos"] as Vector3).distance_to(next["pos"]) > 1.0 and f < 1.0 and t >= float(kfs[0]["t"])
	return {"pos": pos, "facing": facing, "deploy": deploy_target, "moving": moving}


func _update_units(delta: float) -> void:
	for u in units:
		_update_unit(u, delta)


func _update_unit(u: Dictionary, delta: float) -> void:
	var engaged := bool(u.get("engaged", false))
	var fallen_frac := float(u.get("fallen_frac", 0.0))
	var kfs: Array = u["keyframes"]
	if kfs.is_empty():
		return
	var node: MultiMeshInstance3D = u["node"]
	var on_stage := sim_minutes >= float(kfs[0]["t"]) - 0.001
	node.visible = on_stage
	for fl in u["flags"]:
		(fl["pole"] as MeshInstance3D).visible = on_stage
		(fl["cloth"] as MeshInstance3D).visible = on_stage
	if not on_stage:
		return
	var st := _formation_state(kfs, sim_minutes)
	var centre: Vector3 = st["pos"]
	u["deploy"] = move_toward(float(u["deploy"]), float(st["deploy"]), delta * 0.25)
	var deploy_blend := float(u["deploy"])
	var az := deg_to_rad(float(st["facing"]))
	var dir := Vector3(sin(az), 0.0, -cos(az))
	var right := Vector3(-dir.z, 0.0, dir.x)
	if bool(st["moving"]):
		u["march"] = float(u["march"]) + delta * 7.0
	var march_phase := float(u["march"])
	var count := int(u["figures"])
	var mm := node.multimesh
	var line_files := float((count + 1) / 2)
	for i in count:
		# Column of fours.
		var c_file := float(i % 4) - 1.5
		var c_rank := float(i / 4)
		var col := Vector2(c_file * 0.75, -c_rank * 1.0)
		# Two-rank line of battle.
		var l_file := float(i / 2) - (line_files - 1.0) * 0.5
		var l_rank := float(i % 2)
		var line := Vector2(l_file * FILE_SPACING, -l_rank * RANK_SPACING)
		var off2 := col.lerp(line, deploy_blend)
		var p := centre + right * off2.x + dir * off2.y
		# Bone-less animation (docs/DRESSING.md §3): the minted figure is
		# one rigid mesh, so the cycles live in the instance transform —
		# a march rock, a staggered fire/load cycle, and the fallen.
		var hash_i := fposmod(sin(float(i) * 12.9898 + float(count) * 0.37) * 43758.5453, 1.0)
		var yaw := atan2(dir.x, dir.z)
		var pitch := 0.0
		var roll := 0.0
		var sink := 0.0
		var bob := 0.0
		if bool(st["moving"]):
			bob = absf(sin(march_phase + float(i % 7) * 0.6)) * 0.05
			roll = sin(march_phase + float(i % 7) * 0.6) * 0.045
			pitch = 0.035 + sin(march_phase * 0.5 + hash_i * 6.28) * 0.012
		elif engaged and deploy_blend > 0.35:
			# Fire/load cycle, ~21 sim-seconds a round, staggered per
			# figure so the line ripples instead of moving as one block.
			var cyc := fmod(sim_minutes / 0.35 + hash_i * 3.7, 1.0)
			if l_rank < 0.5:
				if cyc < 0.14: pitch = -0.07        # aim
				elif cyc < 0.22: pitch = 0.05       # recoil
				else: pitch = 0.13; sink = 0.05     # load, head down
			else:
				if cyc < 0.30: pitch = 0.10; sink = 0.04
				elif cyc < 0.45: pitch = -0.04
				else: pitch = 0.03
		if fallen_frac > 0.0 and deploy_blend > 0.3 and hash_i < fallen_frac:
			# Fallen where he stood: tipped forward off his feet, still
			# on the ground line, slight yaw scatter.
			var fb := Basis(Vector3.UP, yaw + (hash_i - 0.5) * 0.9) * Basis(Vector3.RIGHT, PI * 0.47)
			p.y = ground_height(p.x, p.z) + 0.15
			mm.set_instance_transform(i, Transform3D(fb, p))
			continue
		p.y = ground_height(p.x, p.z) + figure_y + bob - sink
		var basis := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)
		mm.set_instance_transform(i, Transform3D(basis, p))
	# Flag at centre, two paces behind the front rank.
	var fp := centre - dir * (2.0 - deploy_blend)
	fp.y = ground_height(fp.x, fp.z)
	for fl in u["flags"]:
		var fpos := fp + right * float(fl["off"]) - dir * float(fl["back"])
		fpos.y = ground_height(fpos.x, fpos.z)
		(fl["pole"] as MeshInstance3D).position = fpos + Vector3(0, 1.45, 0)
		(fl["pole"] as MeshInstance3D).rotation.y = atan2(dir.x, dir.z)
		(fl["cloth"] as MeshInstance3D).position = fpos + right * 0.79 + Vector3(0, 2.42, 0)
		(fl["cloth"] as MeshInstance3D).rotation.y = atan2(dir.x, dir.z)


# ------------------------------------------------- dressing: combat state

## Inferred engagement (see the dressing header): a unit is in action
## when it is deployed (deploy > 0.55) and an enemy line stands within
## ENGAGE_RANGE or an enemy battery within ENGAGE_BATTERY_RANGE. While
## engaged it accrues exposure; exposure grows the fallen fraction to
## the unit's cap over FALL_MINUTES, and feeds the volley/artillery
## accumulators the smoke system (and the soundscape) consume.
func _combat_step(dsim: float) -> void:
	if dsim <= 0.0:
		return
	var states := {}
	for u in units:
		var kfs: Array = u["keyframes"]
		if sim_minutes < float(kfs[0]["t"]):
			u["engaged"] = false
			continue
		states[str(u["slug"])] = _formation_state(kfs, sim_minutes)
	for u in units:
		var slug := str(u["slug"])
		if not states.has(slug):
			continue
		var st: Dictionary = states[slug]
		var engaged := false
		var formed := false
		for kf in u["keyframes"]:
			if float(kf["t"]) <= sim_minutes and bool(kf["form_line"]):
				formed = true
				break
		if formed:
			var c: Vector3 = st["pos"]
			for v in units:
				if v == u or str(v["side"]) == str(u["side"]):
					continue
				var vs = states.get(str(v["slug"]), null)
				if vs != null and (vs["pos"] as Vector3).distance_to(c) <= ENGAGE_RANGE:
					engaged = true
					break
			if not engaged:
				for b in battery_pts:
					if str(b["side"]) == str(u["side"]):
						continue
					if (b["pos"] as Vector3).distance_to(c) <= ENGAGE_BATTERY_RANGE:
						engaged = true
						break
		u["engaged"] = engaged
		if engaged:
			u["exposure"] = float(u["exposure"]) + dsim
			var cap := float(FALL_CAPS.get(slug, 0.10))
			u["fallen_frac"] = cap * clampf(float(u["exposure"]) / FALL_MINUTES, 0.0, 1.0)
			u["volley_acc"] = float(u["volley_acc"]) + dsim
			u["arty_acc"] = float(u["arty_acc"]) + dsim
			_smoke_and_sound_step(u, st, dsim)


## Volley/artillery consumer of the combat step: while a unit is
## engaged its accumulators ripen into volleys (smoke along its own
## front) and answering battery fire (smoke at the enemy battery).
func _smoke_and_sound_step(u: Dictionary, st: Dictionary, _dsim: float) -> void:
	if float(u["volley_acc"]) >= SMOKE_VOLLEY_MIN:
		u["volley_acc"] = 0.0
		_spawn_volley(u, st)
		_play_volley_sound(u)
	if float(u["arty_acc"]) >= SMOKE_ARTY_MIN:
		u["arty_acc"] = 0.0
		# The nearest enemy battery answers / is being fired on.
		var c: Vector3 = st["pos"]
		var best: Dictionary = {}
		var best_d := 1e9
		for b in battery_pts:
			if str(b["side"]) == str(u["side"]):
				continue
			var d := (b["pos"] as Vector3).distance_to(c)
			if d < best_d:
				best_d = d
				best = b
		if not best.is_empty() and best_d <= ENGAGE_BATTERY_RANGE:
			_spawn_artillery(best)
			_play_artillery_sound(best)


func _play_volley_sound(u: Dictionary) -> void:
	if not audio_on:
		return
	var p: AudioStreamPlayer3D = volley_players.get(str(u["slug"]), null)
	if p == null:
		return
	var st := _formation_state(u["keyframes"], sim_minutes)
	p.global_position = (st["pos"] as Vector3) + Vector3(0, 2, 0)
	if not p.playing:
		p.play()


func _play_artillery_sound(bat: Dictionary) -> void:
	if not audio_on:
		return
	var p: AudioStreamPlayer3D = arty_players.get(str(bat["id"]), null)
	if p == null:
		return
	p.global_position = (bat["pos"] as Vector3) + Vector3(0, 2, 0)
	if not p.playing:
		p.play()


# ------------------------------------------------- dressing: soundscape

## Runtime WAV load (no import step needed): the generator writes a
## canonical 44-byte header, so the data chunk sits at a fixed offset;
## fall back to a scan if a future file disagrees.
func _load_wav(path: String) -> AudioStreamWAV:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return null
	var bytes := f.get_buffer(f.get_length())
	var data_at := -1
	if bytes.size() > 44 and bytes[36] == 100 and bytes[37] == 97 and bytes[38] == 116 and bytes[39] == 97:
		data_at = 40
	else:
		for i in range(bytes.size() - 4):
			if bytes[i] == 100 and bytes[i + 1] == 97 and bytes[i + 2] == 116 and bytes[i + 3] == 97:
				data_at = i + 4
				break
	if data_at < 0:
		return null
	var size := int(bytes.decode_u32(data_at))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 22050
	stream.stereo = false
	stream.data = bytes.slice(data_at + 4, data_at + 4 + size)
	return stream


func _build_audio() -> void:
	audio_on = not benchmark and not screenshot_mode and not shot_mode and not tape_mode
	if not audio_on:
		return
	snd_volley = _load_wav("res://assets/audio/volley.wav")
	snd_artillery = _load_wav("res://assets/audio/artillery.wav")
	var bed := _load_wav("res://assets/audio/ambient_bed.wav")
	if bed != null:
		bed.loop_mode = AudioStreamWAV.LOOP_FORWARD
		bed.loop_begin = 0
		bed.loop_end = bed.data.size() / 2
		var amb := AudioStreamPlayer.new()
		amb.stream = bed
		amb.volume_db = -17.0
		add_child(amb)
		amb.play()
	for u in units:
		var p := AudioStreamPlayer3D.new()
		p.stream = snd_volley
		p.volume_db = -5.0
		p.unit_size = 14.0
		p.max_distance = 6000.0
		add_child(p)
		volley_players[str(u["slug"])] = p
	for b in battery_pts:
		var p2 := AudioStreamPlayer3D.new()
		p2.stream = snd_artillery
		p2.volume_db = -3.0
		p2.unit_size = 18.0
		p2.max_distance = 8000.0
		add_child(p2)
		arty_players[str(b["id"])] = p2
	print("Soundscape: procedural bed + %d volley voices, %d battery voices (AUDIO.md)" % [volley_players.size(), arty_players.size()])


# ------------------------------------------------- dressing: powder smoke

func _smoke_texture() -> ImageTexture:
	var img := Image.create(128, 128, false, Image.FORMAT_RGBA8)
	var blobs := [Vector2(64, 64), Vector2(42, 52), Vector2(86, 50), Vector2(52, 84), Vector2(80, 82), Vector2(64, 38)]
	for y in 128:
		for x in 128:
			var p := Vector2(x, y)
			var v := 0.0
			for b in blobs:
				var d := p.distance_to(b)
				v += clampf(1.0 - d / 44.0, 0.0, 1.0)
			v = clampf(v * 0.55, 0.0, 1.0)
			var edge := clampf(1.0 - p.distance_to(Vector2(64, 64)) / 66.0, 0.0, 1.0)
			var a := clampf(v * edge * 1.15, 0.0, 1.0)
			img.set_pixel(x, y, Color(1, 1, 1, a))
	return ImageTexture.create_from_image(img)


const SMOKE_SHADER = '''
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;
uniform sampler2D tex : source_color;
varying vec4 tint;
varying vec2 uvv;
void vertex() {
	tint = COLOR;
	uvv = UV;
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float sc = length((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	vec3 to_cam = CAMERA_POSITION_WORLD - origin;
	to_cam.y *= 0.45;
	vec3 fwd = normalize(to_cam);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), fwd));
	vec3 up = cross(fwd, right);
	vec3 world = origin + (right * VERTEX.x + up * VERTEX.y) * sc * 2.0;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(world, 1.0)).xyz;
}
void fragment() {
	vec4 t = texture(tex, uvv);
	ALBEDO = vec3(0.0);
	EMISSION = vec3(0.80, 0.79, 0.75) * tint.rgb * (0.90 + 0.10 * uvv.y);
	ALPHA = t.a * tint.a;
	ROUGHNESS = 1.0;
}
'''


func _build_smoke() -> void:
	rng_smoke.seed = 18630702
	var sh := Shader.new()
	sh.code = SMOKE_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mat.set_shader_parameter("tex", _smoke_texture())
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	quad.material = mat
	smoke_mm = MultiMesh.new()
	smoke_mm.transform_format = MultiMesh.TRANSFORM_3D
	smoke_mm.use_colors = true
	smoke_mm.mesh = quad
	smoke_mm.instance_count = SMOKE_MAX
	var node := MultiMeshInstance3D.new()
	node.multimesh = smoke_mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	smoke_pool.clear()
	for i in SMOKE_MAX:
		smoke_pool.append({"active": false, "pos": Vector3.ZERO, "vel": Vector3.ZERO, "age": 0.0, "life": 1.0, "size0": 1.0, "size1": 2.0, "alpha": 0.0, "haze": false})
		smoke_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(0, -100, 0)))
		smoke_mm.set_instance_color(i, Color(1, 1, 1, 0))
	# Ground haze: Plum Run's low ground holds the morning's damp and
	# the afternoon's powder — broad, faint, slow sheets along the run.
	if FileAccess.file_exists("res://data/landscape_1863.json"):
		var data: Dictionary = JSON.parse_string(FileAccess.open("res://data/landscape_1863.json", FileAccess.READ).get_as_text())
		for feat in data.get("features", []):
			if str(feat.get("kind", "")) == "water":
				var pts := _feat_points(feat, "points")
				for i in range(pts.size() - 1):
					var a: Vector3 = pts[i]
					var b: Vector3 = pts[i + 1]
					var steps := int(a.distance_to(b) / 160.0)
					for s in range(1, steps + 1):
						var p: Vector3 = a.lerp(b, float(s) / float(steps + 1))
						p.x += rng_smoke.randf_range(-30.0, 30.0)
						p.z += rng_smoke.randf_range(-30.0, 30.0)
						p.y = ground_height(p.x, p.z) + rng_smoke.randf_range(2.0, 6.0)
						_spawn_puff(p, Vector3(SMOKE_WIND.x, 0.0, SMOKE_WIND.y) * 0.35, rng_smoke.randf_range(60.0, 120.0), 13.0, 22.0, 0.04, true, rng_smoke.randf_range(0.0, 60.0))
	print("Smoke: pool %d puffs, Plum Run haze laid" % SMOKE_MAX)


func _spawn_puff(pos: Vector3, vel: Vector3, life: float, size0: float, size1: float, alpha: float, haze := false, age0 := 0.0) -> void:
	var slot := smoke_cursor
	smoke_cursor = (smoke_cursor + 1) % SMOKE_MAX
	var p: Dictionary = smoke_pool[slot]
	p["active"] = true
	p["pos"] = pos
	p["vel"] = vel
	p["age"] = age0
	p["life"] = life
	p["size0"] = size0
	p["size1"] = size1
	p["alpha"] = alpha
	p["tone"] = rng_smoke.randf_range(0.86, 1.04)
	p["haze"] = haze
	smoke_pool[slot] = p


func _spawn_volley(u: Dictionary, st: Dictionary) -> void:
	var centre: Vector3 = st["pos"]
	var az := deg_to_rad(float(st["facing"]))
	var dir := Vector3(sin(az), 0.0, -cos(az))
	var right := Vector3(-dir.z, 0.0, dir.x)
	var count := int(u["figures"])
	var files := float((count + 1) / 2) * FILE_SPACING
	var n := clampi(count / 20, 10, 30)
	for k in n:
		var along := (float(k) / float(maxi(n - 1, 1)) - 0.5) * files * 0.92
		along += rng_smoke.randf_range(-1.6, 1.6)
		var p := centre + right * along + dir * rng_smoke.randf_range(1.2, 3.2)
		p.y = ground_height(p.x, p.z) + rng_smoke.randf_range(1.3, 2.1)
		var vel := Vector3(SMOKE_WIND.x * rng_smoke.randf_range(0.7, 1.3), rng_smoke.randf_range(0.010, 0.022), SMOKE_WIND.y * rng_smoke.randf_range(0.7, 1.3))
		_spawn_puff(p, vel, rng_smoke.randf_range(66.0, 156.0), rng_smoke.randf_range(1.6, 2.6), rng_smoke.randf_range(7.0, 11.0), rng_smoke.randf_range(0.16, 0.24))


func _spawn_artillery(bat: Dictionary) -> void:
	var c: Vector3 = bat["pos"]
	var az := 0.0
	# Batteries face their stated azimuth in guns.json; the smoke only
	# needs the gun line, so puffs cluster along a short front here.
	for k in 4:
		var p := c + Vector3(rng_smoke.randf_range(-26.0, 26.0), 0, rng_smoke.randf_range(-3.0, 3.0))
		p.y = ground_height(p.x, p.z) + rng_smoke.randf_range(0.8, 1.4)
		var vel := Vector3(SMOKE_WIND.x, rng_smoke.randf_range(0.008, 0.016), SMOKE_WIND.y)
		_spawn_puff(p, vel, rng_smoke.randf_range(54.0, 108.0), rng_smoke.randf_range(2.2, 3.4), rng_smoke.randf_range(8.0, 12.0), rng_smoke.randf_range(0.20, 0.28))


## Advance the pool by dsim sim-minutes. Haze puffs also creep on real
## time so a paused field still breathes.
func _update_smoke(dsim: float, dreal: float) -> void:
	if smoke_mm == null:
		return
	var step_min := dsim * 60.0  # work in sim-seconds for velocities
	for i in SMOKE_MAX:
		var p: Dictionary = smoke_pool[i]
		if not bool(p["active"]):
			continue
		var adv := dreal if bool(p["haze"]) else step_min
		p["age"] = float(p["age"]) + adv
		if float(p["age"]) >= float(p["life"]):
			if bool(p["haze"]):
				p["age"] = 0.0  # haze renews in place; the valley stays hazed
			else:
				p["active"] = false
				smoke_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(0, -100, 0)))
				smoke_mm.set_instance_color(i, Color(1, 1, 1, 0))
				smoke_pool[i] = p
				continue
		var pos: Vector3 = p["pos"]
		pos += (p["vel"] as Vector3) * adv
		pos.y = maxf(pos.y, ground_height(pos.x, pos.z) + 1.6)
		p["pos"] = pos
		var f := float(p["age"]) / float(p["life"])
		var size := lerpf(float(p["size0"]), float(p["size1"]), pow(f, 0.6))
		var fade := clampf(f / 0.10, 0.0, 1.0) * clampf((1.0 - f) / 0.45, 0.0, 1.0)
		var shade := lerpf(1.0, 0.82, f) * float(p.get("tone", 1.0))
		smoke_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(size, size, size)), pos))
		smoke_mm.set_instance_color(i, Color(shade, shade, shade * 0.99, float(p["alpha"]) * fade))
		smoke_pool[i] = p


# ------------------------------------------------- dressing: the colours

const FLAG_SHADER := """
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform sampler2D tex : source_color;
uniform float wave_speed = 2.4;
void vertex() {
	float hang = UV.x;
	float ph = TIME * wave_speed + UV.x * 8.0 - UV.y * 1.5;
	VERTEX.z += sin(ph) * 0.085 * hang;
	VERTEX.y += cos(ph * 0.77) * 0.03 * hang;
	VERTEX.x += sin(ph * 0.5) * 0.02 * hang;
}
void fragment() {
	ALBEDO = texture(tex, UV).rgb;
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
}
"""


func _flag_material(kind: String) -> ShaderMaterial:
	if flag_mats.has(kind):
		return flag_mats[kind]
	var sh := Shader.new()
	sh.code = FLAG_SHADER
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("tex", _flag_texture(kind))
	flag_mats[kind] = m
	return m


func _draw_disc(img: Image, centre: Vector2i, r: int, col: Color) -> void:
	for y in range(centre.y - r, centre.y + r + 1):
		for x in range(centre.x - r, centre.x + r + 1):
			if x < 0 or y < 0 or x >= img.get_width() or y >= img.get_height():
				continue
			if Vector2(x - centre.x, y - centre.y).length() <= float(r):
				img.set_pixel(x, y, col)


func _draw_ring(img: Image, centre: Vector2i, r: int, w: int, col: Color) -> void:
	for y in range(centre.y - r - w, centre.y + r + w + 1):
		for x in range(centre.x - r - w, centre.x + r + w + 1):
			if x < 0 or y < 0 or x >= img.get_width() or y >= img.get_height():
				continue
			var d := Vector2(x - centre.x, y - centre.y).length()
			if d <= float(r) and d >= float(r - w):
				img.set_pixel(x, y, col)


## A saltire (diagonal cross) over rect: white border band, blue band.
func _draw_saltire(img: Image, border: Color, band: Color, half_w: int, region: Rect2i) -> void:
	var w := float(region.size.x)
	var h := float(region.size.y)
	var norm := sqrt(w * w + h * h)
	for y in range(region.position.y, region.position.y + region.size.y):
		for x in range(region.position.x, region.position.x + region.size.x):
			var lx := float(x - region.position.x)
			var ly := float(y - region.position.y)
			var d1 := absf(h * lx - w * ly) / norm
			var d2 := absf(h * lx + w * ly - w * h) / norm
			var d := minf(d1, d2)
			if d < float(half_w):
				img.set_pixel(x, y, band)
			elif d < float(half_w) + 5.0:
				img.set_pixel(x, y, border)


func _flag_texture(kind: String) -> ImageTexture:
	var img := Image.create(256, 160, false, Image.FORMAT_RGB8)
	match kind:
		"usa_national":
			# The 34-star flag — the national colour of 2 July 1863
			# (West Virginia's star joined the canton on 4 July).
			for s in 13:
				var col := Color(0.62, 0.16, 0.16) if s % 2 == 0 else Color(0.93, 0.90, 0.84)
				img.fill_rect(Rect2i(0, s * 160 / 13, 256, 160 / 13 + 1), col)
			img.fill_rect(Rect2i(0, 0, 103, 86), Color(0.10, 0.14, 0.38))
			var rows := [6, 6, 5, 6, 6, 5]
			var star_col := Color(0.95, 0.94, 0.90)
			for r in rows.size():
				for s2 in rows[r]:
					var cx: int = 12 + int(s2) * 16 + (8 if int(rows[r]) == 5 else 0)
					_draw_disc(img, Vector2i(cx, 10 + r * 13), 3, star_col)
		"usa_regimental":
			# Regimental colour: blue field, gilt device — an eagle is
			# beyond a procedural canvas at this size; ring, disc and
			# corner stars stand for the painted device, honestly.
			img.fill(Color(0.08, 0.13, 0.36))
			var gilt := Color(0.85, 0.68, 0.25)
			_draw_ring(img, Vector2i(128, 80), 40, 3, gilt)
			_draw_disc(img, Vector2i(128, 80), 9, gilt)
			for corner in [Vector2i(26, 22), Vector2i(230, 22), Vector2i(26, 138), Vector2i(230, 138)]:
				_draw_disc(img, corner, 5, gilt)
		"csa_battle":
			img.fill(Color(0.60, 0.13, 0.12))
			_draw_saltire(img, Color(0.95, 0.93, 0.88), Color(0.13, 0.20, 0.48), 21, Rect2i(0, 0, 256, 160))
			var star_col := Color(0.95, 0.94, 0.90)
			for t in [0.14, 0.30, 0.70, 0.86]:
				_draw_disc(img, Vector2i(int(256.0 * t), int(160.0 * t)), 4, star_col)
				_draw_disc(img, Vector2i(int(256.0 * t), int(160.0 * (1.0 - t))), 4, star_col)
			for t2 in [0.38, 0.62]:
				_draw_disc(img, Vector2i(int(256.0 * t2), int(160.0 * t2)), 4, star_col)
				_draw_disc(img, Vector2i(int(256.0 * t2), int(160.0 * (1.0 - t2))), 4, star_col)
			_draw_disc(img, Vector2i(128, 80), 4, star_col)
		"csa_national":
			# The Second National ("Stainless Banner", May 1863): white
			# field, the battle flag as canton.
			img.fill(Color(0.92, 0.90, 0.85))
			img.fill_rect(Rect2i(0, 0, 128, 80), Color(0.60, 0.13, 0.12))
			_draw_saltire(img, Color(0.95, 0.93, 0.88), Color(0.13, 0.20, 0.48), 10, Rect2i(0, 0, 128, 80))
			_draw_disc(img, Vector2i(64, 40), 3, Color(0.95, 0.94, 0.90))
	return ImageTexture.create_from_image(img)


# ------------------------------------------------- dressing: ground cover

const COVER_SHADER = '''
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform sampler2D tex : source_color;
uniform float sway = 0.05;
varying vec2 uvv;
varying vec4 tint;
void vertex() {
	uvv = UV;
	tint = COLOR;
	vec3 anchor = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float ph = anchor.x * 0.35 + anchor.z * 0.41;
	float top = UV.y * UV.y;
	VERTEX.x += sin(TIME * 1.4 + ph) * sway * top;
	VERTEX.z += cos(TIME * 1.13 + ph * 1.3) * sway * 0.6 * top;
}
void fragment() {
	vec4 t = texture(tex, uvv);
	if (t.a < 0.42) discard;
	ALBEDO = t.rgb * tint.rgb;
	ROUGHNESS = 1.0;
}
'''


## A blade texture drawn in strokes: wheat gold with seed heads, or
## meadow green. Transparent between blades; the shader discards.
func _blade_texture(wheat: bool) -> ImageTexture:
	var img := Image.create(128, 128, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 777 if wheat else 778
	for b in 30:
		var x0 := rng.randf_range(6.0, 122.0)
		var h := rng.randf_range(70.0, 124.0)
		var lean := rng.randf_range(-7.0, 7.0)
		var col: Color
		if wheat:
			col = Color(rng.randf_range(0.72, 0.85), rng.randf_range(0.55, 0.66), rng.randf_range(0.22, 0.32), 1.0)
		else:
			col = Color(rng.randf_range(0.16, 0.26), rng.randf_range(0.30, 0.42), rng.randf_range(0.10, 0.16), 1.0)
		var steps := int(h)
		for s in steps:
			var f := float(s) / h
			var x := x0 + lean * f * f
			var y := 127.0 - float(s)
			var wdt := 1 if f > 0.25 else 2
			for dx in range(-wdt, wdt + 1):
				var px := int(x) + dx
				if px >= 0 and px < 128:
					img.set_pixel(px, int(y), col)
		if wheat:
			# Seed head: short diagonal strokes at the tip.
			var tip := Vector2(x0 + lean, 127.0 - h)
			for g in 7:
				var gy := tip.y + float(g) * 1.6
				for dx2 in range(-3, 4):
					var px2 := int(tip.x) + dx2
					var py2 := int(gy - absf(float(dx2)) * 0.8)
					if px2 >= 0 and px2 < 128 and py2 >= 0 and py2 < 128:
						img.set_pixel(px2, py2, col.lightened(0.12))
	return ImageTexture.create_from_image(img)


func _cross_quad_mesh(height: float, width: float) -> ArrayMesh:
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	var normals := PackedVector3Array()
	for rot in [0.0, PI * 0.5]:
		var d := Vector3(sin(rot), 0, cos(rot))
		var a := Vector3(-d.x * width * 0.5, 0, -d.z * width * 0.5)
		var b := Vector3(d.x * width * 0.5, 0, d.z * width * 0.5)
		var base := verts.size()
		verts.append_array([a, b, b + Vector3(0, height, 0), a + Vector3(0, height, 0)])
		uvs.append_array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
		for k in 4:
			normals.append(Vector3.UP)
		# indices appended below via surface arrays with index buffer
	var indices := PackedInt32Array()
	for q in 2:
		var o := q * 4
		indices.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _cover_multimesh(xforms: Array, mesh: Mesh, tex: ImageTexture, sway: float, tint_var: float, rng: RandomNumberGenerator) -> void:
	if xforms.is_empty():
		return
	var sh := Shader.new()
	sh.code = COVER_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mat.set_shader_parameter("tex", tex)
	mat.set_shader_parameter("sway", sway)
	mesh = mesh.duplicate()
	(mesh as ArrayMesh).surface_set_material(0, mat)
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in xforms.size():
		var xf: Dictionary = xforms[i]
		var s := float(xf["scale"])
		var basis := Basis(Vector3.UP, float(xf["yaw"])) * Basis.from_scale(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, xf["pos"]))
		var v := 1.0 - tint_var + rng.randf() * tint_var * 2.0
		mm.set_instance_color(i, Color(v, v, v))
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func _scatter_in_poly(pts: Array, count: int, rng: RandomNumberGenerator, out: Array, h_min: float, h_max: float) -> void:
	if pts.size() < 3:
		return
	var minx := 1e9; var maxx := -1e9; var minz := 1e9; var maxz := -1e9
	for p in pts:
		minx = minf(minx, p.x); maxx = maxf(maxx, p.x)
		minz = minf(minz, p.z); maxz = maxf(maxz, p.z)
	var placed := 0
	var tries := 0
	while placed < count and tries < count * 40:
		tries += 1
		var px := rng.randf_range(minx, maxx)
		var pz := rng.randf_range(minz, maxz)
		if _point_in_poly(Vector2(px, pz), pts):
			out.append({"pos": Vector3(px, ground_height(px, pz), pz), "yaw": rng.randf() * TAU, "scale": rng.randf_range(h_min, h_max)})
			placed += 1


func _build_cover() -> void:
	if not FileAccess.file_exists("res://data/landscape_1863.json"):
		return
	var data: Dictionary = JSON.parse_string(FileAccess.open("res://data/landscape_1863.json", FileAccess.READ).get_as_text())
	var rng := RandomNumberGenerator.new()
	rng.seed = 18630703
	var wheat: Array = []
	var grass: Array = []
	var run_pts: Array = []
	for feat in data.get("features", []):
		var kind := str(feat.get("kind", ""))
		if kind == "field":
			_scatter_in_poly(_feat_points(feat, "polygon"), WHEAT_COUNT, rng, wheat, 0.9, 1.1)
		elif kind == "orchard":
			_scatter_in_poly(_feat_points(feat, "polygon"), GRASS_COUNT / 2, rng, grass, 0.7, 1.0)
		elif kind == "water":
			run_pts = _feat_points(feat, "points")
	# Grass along Plum Run's banks.
	for i in range(run_pts.size() - 1):
		var a: Vector3 = run_pts[i]
		var b: Vector3 = run_pts[i + 1]
		var steps := int(a.distance_to(b) / 9.0)
		for s in steps:
			var p: Vector3 = a.lerp(b, (float(s) + 0.5) / float(maxi(steps, 1)))
			p.x += rng.randf_range(-7.0, 7.0)
			p.z += rng.randf_range(-7.0, 7.0)
			grass.append({"pos": Vector3(p.x, ground_height(p.x, p.z), p.z), "yaw": rng.randf() * TAU, "scale": rng.randf_range(0.8, 1.2)})
	_cover_multimesh(wheat, _cross_quad_mesh(1.0, 1.0), _blade_texture(true), 0.055, 0.16, rng)
	_cover_multimesh(grass, _cross_quad_mesh(0.5, 0.8), _blade_texture(false), 0.04, 0.2, rng)
	# Scrub on the Round Tops: dark tufts where the slope bares rock.
	var scrub: Array = []
	for f in meta["features"]:
		if str(f["name"]) in ["Little Round Top", "Big Round Top"]:
			var c := Vector3(float(f["x_m"]) - size_x * 0.5, 0.0, float(f["z_m"]) - size_z * 0.5)
			var placed := 0
			var tries := 0
			while placed < SCRUB_COUNT / 2 and tries < SCRUB_COUNT * 30:
				tries += 1
				var px := c.x + rng.randf_range(-430.0, 430.0)
				var pz := c.z + rng.randf_range(-430.0, 430.0)
				if Vector2(px - c.x, pz - c.z).length() > 430.0:
					continue
				var g := absf(ground_height(px + 8.0, pz) - ground_height(px - 8.0, pz)) + absf(ground_height(px, pz + 8.0) - ground_height(px, pz - 8.0))
				if g > 2.6:
					scrub.append({"pos": Vector3(px, ground_height(px, pz) - 0.05, pz), "yaw": rng.randf() * TAU, "scale": rng.randf_range(0.7, 1.5)})
					placed += 1
	if not scrub.is_empty():
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_st_box(st, Vector3(0, 0.32, 0), Vector3(1.5, 0.65, 1.5), Color(0.16, 0.24, 0.11), 0.0)
		_st_box(st, Vector3(0.2, 0.72, 0.1), Vector3(1.0, 0.5, 1.0), Color(0.19, 0.28, 0.13), 0.6)
		var smat := StandardMaterial3D.new()
		smat.vertex_color_use_as_albedo = true
		smat.roughness = 1.0
		var smesh := st.commit()
		smesh.surface_set_material(0, smat)
		var node := MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = smesh
		mm.instance_count = scrub.size()
		for i in scrub.size():
			var xf: Dictionary = scrub[i]
			var s := float(xf["scale"])
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, float(xf["yaw"])) * Basis.from_scale(Vector3(s, s, s)), xf["pos"]))
		node.multimesh = mm
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
	print("Cover: %d wheat, %d grass, %d scrub instances" % [wheat.size(), grass.size(), scrub.size()])


# ------------------------------------------------------------- landscape

func _build_landscape() -> void:
	# The 1863 landscape layer is built in the landscape increment from
	# data/landscape_1863.json (Warren/Bachelder layer, provenance and
	# confidence per feature). Absent file = honestly absent layer.
	if not FileAccess.file_exists("res://data/landscape_1863.json"):
		print("Landscape: data/landscape_1863.json not present — 1863 layer not built")
		return
	_build_landscape_from_data()


func _build_landscape_from_data() -> void:
	var f := FileAccess.open("res://data/landscape_1863.json", FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	var feats: Array = data.get("features", [])
	var rail_xforms: Array = []
	var stone_xforms: Array = []
	var tree_xforms: Array = []
	var orchard_xforms: Array = []
	var n_kind := {}
	for feat in feats:
		var kind := str(feat.get("kind", ""))
		n_kind[kind] = int(n_kind.get(kind, 0)) + 1
		match kind:
			"road":
				_add_ribbon(feat, 4.0, Color(0.52, 0.47, 0.38), 0.25)
			"water":
				_add_ribbon(feat, 3.0, Color(0.30, 0.38, 0.42), 0.2)
			"fence":
				_collect_fence(feat, rail_xforms if str(feat.get("material", "")) != "stone" else stone_xforms)
			"woodlot":
				_collect_trees(feat, tree_xforms, false)
			"orchard":
				_collect_trees(feat, orchard_xforms, true)
			"field":
				_add_field_patch(feat)
			"farm":
				_add_farm(feat)
	_build_fence_multimesh(rail_xforms, false)
	_build_fence_multimesh(stone_xforms, true)
	_build_tree_multimesh(tree_xforms, 1.0)
	_build_tree_multimesh(orchard_xforms, 0.62)
	print("Landscape 1863 (first cut): %s features — %d fence sections, %d woodlot trees, %d orchard trees" % [str(n_kind), rail_xforms.size() + stone_xforms.size(), tree_xforms.size(), orchard_xforms.size()])


func _feat_points(feat: Dictionary, key: String) -> Array:
	var out: Array = []
	for p in feat.get(key, []):
		out.append(latlon_to_world(float(p[0]), float(p[1])))
	return out


func _add_ribbon(feat: Dictionary, width: float, color: Color, lift: float) -> void:
	var pts := _feat_points(feat, "points")
	if pts.size() < 2:
		return
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	for i in pts.size():
		var p: Vector3 = pts[i]
		var p_prev: Vector3 = pts[maxi(i - 1, 0)]
		var p_next: Vector3 = pts[mini(i + 1, pts.size() - 1)]
		var d := Vector3(p_next.x - p_prev.x, 0, p_next.z - p_prev.z).normalized()
		var perp := Vector3(-d.z, 0, d.x) * (width * 0.5)
		for s in [-1.0, 1.0]:
			var v: Vector3 = p + perp * float(s)
			v.y = ground_height(v.x, v.z) + lift
			verts.append(v)
			normals.append(Vector3.UP)
			colors.append(color)
		if i > 0:
			var a := (i - 1) * 2
			indices.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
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
	mat.roughness = 1.0
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _add_field_patch(feat: Dictionary) -> void:
	var pts := _feat_points(feat, "polygon")
	if pts.size() < 3:
		return
	var poly := PackedVector2Array()
	for p in pts:
		poly.append(Vector2(p.x, p.z))
	var tris := Geometry2D.triangulate_polygon(poly)
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	for idx in tris:
		var p: Vector3 = pts[idx]
		verts.append(Vector3(p.x, ground_height(p.x, p.z) + 0.18, p.z))
		normals.append(Vector3.UP)
		colors.append(Color(0.72, 0.60, 0.30))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 1.0
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _collect_fence(feat: Dictionary, out: Array) -> void:
	var pts := _feat_points(feat, "points")
	for i in range(pts.size() - 1):
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var flat := Vector2(b.x - a.x, b.z - a.z)
		var len_m := flat.length()
		var dir := flat / maxf(len_m, 0.001)
		var steps := maxi(int(len_m / 3.0), 1)
		for s in steps:
			var mid := a.lerp(b, (float(s) + 0.5) / float(steps))
			mid.y = ground_height(mid.x, mid.z)
			out.append({"pos": mid, "yaw": atan2(-dir.y, dir.x), "len": len_m / float(steps)})


func _st_box(st: SurfaceTool, centre: Vector3, size: Vector3, color: Color, yaw := 0.0) -> void:
	# One box, 12 triangles, flat normals, vertex colours — the landscape
	# layer's only construction verb (fences, trees, farm buildings).
	var hx := size.x * 0.5
	var hy := size.y * 0.5
	var hz := size.z * 0.5
	var basis := Basis(Vector3.UP, yaw)
	var faces := [
		[Vector3(0, 1, 0), [Vector3(-hx, hy, -hz), Vector3(-hx, hy, hz), Vector3(hx, hy, hz), Vector3(hx, hy, -hz)]],
		[Vector3(0, -1, 0), [Vector3(-hx, -hy, hz), Vector3(-hx, -hy, -hz), Vector3(hx, -hy, -hz), Vector3(hx, -hy, hz)]],
		[Vector3(1, 0, 0), [Vector3(hx, -hy, -hz), Vector3(hx, hy, -hz), Vector3(hx, hy, hz), Vector3(hx, -hy, hz)]],
		[Vector3(-1, 0, 0), [Vector3(-hx, -hy, hz), Vector3(-hx, hy, hz), Vector3(-hx, hy, -hz), Vector3(-hx, -hy, -hz)]],
		[Vector3(0, 0, 1), [Vector3(-hx, -hy, hz), Vector3(hx, -hy, hz), Vector3(hx, hy, hz), Vector3(-hx, hy, hz)]],
		[Vector3(0, 0, -1), [Vector3(hx, -hy, -hz), Vector3(-hx, -hy, -hz), Vector3(-hx, hy, -hz), Vector3(hx, hy, -hz)]],
	]
	for face in faces:
		var n: Vector3 = basis * (face[0] as Vector3)
		var quad: Array = face[1]
		var w: Array = []
		for v in quad:
			w.append(centre + basis * (v as Vector3))
		st.set_normal(n)
		st.set_color(color)
		st.add_vertex(w[0]); st.add_vertex(w[1]); st.add_vertex(w[2])
		st.add_vertex(w[0]); st.add_vertex(w[2]); st.add_vertex(w[3])


func _fence_section_mesh(stone: bool) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	if stone:
		_st_box(st, Vector3(0, 0.28, 0), Vector3(3.0, 0.56, 0.42), Color(0.48, 0.46, 0.43))
	else:
		var wood := Color(0.42, 0.33, 0.22)
		_st_box(st, Vector3(-1.42, 0.55, 0), Vector3(0.13, 1.1, 0.13), wood)
		_st_box(st, Vector3(1.42, 0.55, 0), Vector3(0.13, 1.1, 0.13), wood)
		for ry in [0.32, 0.62, 0.92]:
			_st_box(st, Vector3(0, ry, 0), Vector3(3.0, 0.09, 0.05), wood)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.95
	var mesh := st.commit()
	mesh.surface_set_material(0, mat)
	return mesh


func _build_fence_multimesh(xforms: Array, stone: bool) -> void:
	if xforms.is_empty():
		return
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _fence_section_mesh(stone)
	mm.instance_count = xforms.size()
	for i in xforms.size():
		var xf: Dictionary = xforms[i]
		var basis := Basis(Vector3.UP, float(xf["yaw"])) * Basis.from_scale(Vector3(float(xf["len"]) / 3.0, 1.0, 1.0))
		mm.set_instance_transform(i, Transform3D(basis, xf["pos"]))
	node.multimesh = mm
	add_child(node)


func _point_in_poly(p: Vector2, poly: Array) -> bool:
	var inside := false
	var j := poly.size() - 1
	for i in poly.size():
		var a: Vector3 = poly[i]
		var b: Vector3 = poly[j]
		if (a.z > p.y) != (b.z > p.y):
			var x_at := (b.x - a.x) * (p.y - a.z) / (b.z - a.z) + a.x
			if p.x < x_at:
				inside = not inside
		j = i
	return inside


func _collect_trees(feat: Dictionary, out: Array, orchard: bool) -> void:
	var pts := _feat_points(feat, "polygon")
	if pts.size() < 3:
		return
	var minx := 1e9; var maxx := -1e9; var minz := 1e9; var maxz := -1e9
	var area2 := 0.0
	for i in pts.size():
		var p: Vector3 = pts[i]
		var q: Vector3 = pts[(i + 1) % pts.size()]
		minx = minf(minx, p.x); maxx = maxf(maxx, p.x)
		minz = minf(minz, p.z); maxz = maxf(maxz, p.z)
		area2 += p.x * q.z - q.x * p.z
	var area := absf(area2) * 0.5
	var rng := RandomNumberGenerator.new()
	rng.seed = 18630702 + pts.size() * 131 + int(absf(area))
	if orchard:
		var gx := minx + 4.0
		while gx < maxx - 2.0:
			var gz := minz + 4.0
			while gz < maxz - 2.0:
				if _point_in_poly(Vector2(gx, gz), pts):
					out.append({"pos": Vector3(gx, ground_height(gx, gz), gz), "yaw": 0.0, "scale": 0.9 + rng.randf() * 0.2})
				gz += 8.0
			gx += 8.0
	else:
		var target := clampi(int(area / 2200.0), 30, 260)
		var tries := 0
		var placed := 0
		while placed < target and tries < target * 30:
			tries += 1
			var px := rng.randf_range(minx, maxx)
			var pz := rng.randf_range(minz, maxz)
			if _point_in_poly(Vector2(px, pz), pts):
				out.append({"pos": Vector3(px, ground_height(px, pz), pz), "yaw": rng.randf() * TAU, "scale": 0.8 + rng.randf() * 0.5})
				placed += 1


func _tree_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_st_box(st, Vector3(0, 0.7, 0), Vector3(0.28, 1.4, 0.28), Color(0.35, 0.26, 0.17))
	_st_box(st, Vector3(0, 2.5, 0), Vector3(2.4, 2.0, 2.4), Color(0.20, 0.32, 0.14), 0.0)
	_st_box(st, Vector3(0, 3.9, 0), Vector3(1.6, 1.5, 1.6), Color(0.24, 0.37, 0.16), 0.5)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.95
	var mesh := st.commit()
	mesh.surface_set_material(0, mat)
	return mesh


func _build_tree_multimesh(xforms: Array, scale_mul: float) -> void:
	if xforms.is_empty():
		return
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _tree_mesh()
	mm.instance_count = xforms.size()
	for i in xforms.size():
		var xf: Dictionary = xforms[i]
		var s := float(xf["scale"]) * scale_mul
		var basis := Basis(Vector3.UP, float(xf["yaw"])) * Basis.from_scale(Vector3(s, s, s))
		mm.set_instance_transform(i, Transform3D(basis, xf["pos"]))
	node.multimesh = mm
	add_child(node)


func _add_farm(feat: Dictionary) -> void:
	var at: Array = feat.get("at", [])
	if at.size() < 2:
		return
	var c := latlon_to_world(float(at[0]), float(at[1]))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_st_box(st, c + Vector3(0, 1.7, 0), Vector3(7.5, 3.4, 5.5), Color(0.78, 0.74, 0.66))
	_st_box(st, c + Vector3(0, 3.55, 0), Vector3(8.1, 0.28, 6.1), Color(0.30, 0.24, 0.20), 0.0)
	_st_box(st, c + Vector3(9.0, 1.4, 2.0), Vector3(6.0, 2.8, 4.5), Color(0.48, 0.28, 0.20))
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.95
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.mesh.surface_set_material(0, mat)
	add_child(mi)
	if clean_capture:
		return
	var lab := Label3D.new()
	lab.text = str(feat.get("name", "farm"))
	lab.font_size = 48
	lab.pixel_size = 0.09
	lab.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lab.modulate = Color(1.0, 0.97, 0.88)
	lab.outline_size = 8
	lab.outline_modulate = Color(0.08, 0.08, 0.06, 0.9)
	lab.position = c + Vector3(0, 12, 0)
	add_child(lab)
	label_nodes.append(lab)


# -------------------------------------------------------------------- guns

func _build_guns() -> void:
	if not FileAccess.file_exists("res://data/guns.json"):
		print("Guns: data/guns.json not present — batteries not placed")
		return
	var mesh := _mesh_from_glb("res://assets/cannon.glb")
	if mesh == null:
		print("Guns: assets/cannon.glb not loaded — batteries not placed")
		return
	var data: Dictionary = JSON.parse_string(FileAccess.open("res://data/guns.json", FileAccess.READ).get_as_text())
	var batteries: Array = data.get("batteries", [])
	var xforms: Array = []
	for bat in batteries:
		var at: Array = bat["at"]
		var c := latlon_to_world(float(at[0]), float(at[1]))
		var az := deg_to_rad(float(bat["facing"]))
		var dir := Vector3(sin(az), 0, -cos(az))
		var right := Vector3(-dir.z, 0, dir.x)
		battery_pts.append({"pos": c, "side": str(bat["side"]), "id": str(bat["id"])})
		var n := int(bat["guns"])
		for g in n:
			var off := (float(g) - float(n - 1) * 0.5) * 13.0
			var p := c + right * off
			p.y = ground_height(p.x, p.z)
			xforms.append(Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.z)), p))
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
	node.multimesh = mm
	add_child(node)
	print("Guns placed: %d pieces in %d batteries (data/guns.json; Napoleon-class model for every battery — substitution on the record in guns.json)" % [xforms.size(), batteries.size()])


# ------------------------------------------------------------------ agency

func _open_tape() -> void:
	var path := "user://tape.jsonl"
	if FileAccess.file_exists(path):
		tape = FileAccess.open(path, FileAccess.READ_WRITE)
		if tape:
			tape.seek_end()
	else:
		tape = FileAccess.open(path, FileAccess.WRITE)
	_tape({"type": "session_start", "score": "july2-afternoon", "agency_unit": AGENCY_UNIT, "delay_min": AGENCY_DELAY_MIN, "branch": "historical"})


func _tape(rec: Dictionary) -> void:
	if tape == null:
		return
	tape.store_line(JSON.stringify(rec))
	tape.flush()


func _tape_beats() -> void:
	if tape == null:
		return
	for u in units:
		var slug := str(u["slug"])
		var idx := 0
		for kf in u["keyframes"]:
			if sim_minutes >= float(kf["t"]):
				idx += 1
		var fired := int(beat_fired.get(slug, 0))
		if idx > fired:
			for i in range(fired, idx):
				var kf: Dictionary = u["keyframes"][i]
				_tape({"type": "beat", "unit": slug, "clock": _clock_str(float(kf["t"])), "verb": str(kf["verb"]), "tile": str(kf["tile"]), "branch": "delayed+2" if agency_state == "delayed" else "historical"})
				# The unit's own moment: the library speaks it, if it has a
				# line for this beat and no other voice holds the floor.
				if library != null:
					library.play_unit_moment(slug, _clock_str(float(kf["t"])))
		beat_fired[slug] = idx


func _agency_window_check() -> void:
	if agency_state != "pending":
		return
	# The opening is a picture, not a performance: its clock is the
	# scene's, set by the cutscene, and it is not the visitor's
	# battle clock. If the cutscene's third shot showed 18:28, the
	# window would be spent before the visitor ever had the reins,
	# and the tape would carry a WINDOW_PASSED that no performance
	# produced. So the check waits for the opening to finish.
	if opening_active:
		return
	var u := _unit_by_slug(AGENCY_UNIT)
	if u.is_empty():
		return
	if sim_minutes >= float(u["keyframes"][0]["t"]):
		agency_state = "historical"
		_tape({"type": "director_action", "action": "WINDOW_PASSED", "unit": AGENCY_UNIT, "at_clock": _clock_str(sim_minutes), "branch": "historical"})
		if agency_button:
			agency_button.disabled = true
		if agency_label:
			agency_label.text = "Agency: the window passed at 18:28 — this performance runs the historical branch."


func _apply_agency_delay() -> void:
	if agency_state != "pending" or benchmark:
		return
	var u := _unit_by_slug(AGENCY_UNIT)
	if u.is_empty():
		return
	if sim_minutes >= float(u["keyframes"][0]["t"]):
		return
	for kf in u["keyframes"]:
		kf["t"] = float(kf["t"]) + AGENCY_DELAY_MIN
	for bl in u["lines"]:
		bl["t"] = float(bl["t"]) + AGENCY_DELAY_MIN
	agency_state = "delayed"
	_tape({"type": "director_action", "action": "DELAY", "unit": AGENCY_UNIT, "minutes": AGENCY_DELAY_MIN, "at_clock": _clock_str(sim_minutes), "branch": "delayed+2"})
	if agency_button:
		agency_button.disabled = true
	if agency_label:
		agency_label.text = "Agency: Barksdale delayed +2 min — a director action, on the tape. Watch the Peach Orchard at 18:48: he is not there."


func _reset_agency() -> void:
	# Replay = a fresh performance: an applied delay is taken back and
	# the decision is live again. The tape keeps both facts.
	if agency_state == "delayed":
		var u := _unit_by_slug(AGENCY_UNIT)
		if not u.is_empty():
			for kf in u["keyframes"]:
				kf["t"] = float(kf["t"]) - AGENCY_DELAY_MIN
			for bl in u["lines"]:
				bl["t"] = float(bl["t"]) - AGENCY_DELAY_MIN
	if agency_state != "pending":
		agency_state = "pending"
		if agency_button:
			agency_button.disabled = false
		if agency_label:
			agency_label.text = "Agency: one decision — delay Barksdale's step-off by 2 minutes (key B), before 18:28. Logged on the tape as a director action."
	beat_fired.clear()
	_tape({"type": "replay", "agency_reset": true})


func _run_agency_ab() -> void:
	# Measure both branches of the agency decision against the score's
	# own maths and write the record to tape/branch_ab.jsonl. Both
	# branches' full beat tables are recorded, not just the metrics.
	var u := _unit_by_slug(AGENCY_UNIT)
	if u.is_empty():
		print("AGENCY-AB: unit not found")
		return
	var bigelow := Vector3.ZERO
	var gdata: Dictionary = JSON.parse_string(FileAccess.open("res://data/guns.json", FileAccess.READ).get_as_text())
	for bat in gdata.get("batteries", []):
		if str(bat.get("id", "")) == "bigelow-9ma":
			bigelow = latlon_to_world(float(bat["at"][0]), float(bat["at"][1]))
	var road_lon := -77.2452   # Emmitsburg Road at the Peach Orchard latitude (data/landscape_1863.json)
	var da := DirAccess.open("res://")
	if da and not da.dir_exists("tape"):
		da.make_dir("tape")
	var out := FileAccess.open("res://tape/branch_ab.jsonl", FileAccess.WRITE)
	out.store_line(JSON.stringify({"type": "ab_header", "unit": AGENCY_UNIT, "delay_min": AGENCY_DELAY_MIN, "method": "positions from the score's own _formation_state interpolation; distances in metres on the DEM; road crossing = first sample (0.05 min steps) at or east of the Emmitsburg Road line at the Peach Orchard latitude, lon -77.2452 (data/landscape_1863.json); sun from the sim's own solar maths"}))
	for branch in [{"name": "historical", "offset": 0.0}, {"name": "delayed+2", "offset": AGENCY_DELAY_MIN}]:
		var off := float(branch["offset"])
		var kfs: Array = []
		for kf in u["keyframes"]:
			var c: Dictionary = (kf as Dictionary).duplicate()
			c["t"] = float(kf["t"]) + off
			kfs.append(c)
		for c in kfs:
			var ll := world_to_latlon(c["pos"])
			out.store_line(JSON.stringify({"type": "beat", "branch": branch["name"], "clock": _clock_str(float(c["t"])), "verb": str(c["verb"]), "lat": snappedf(ll.x, 0.0001), "lon": snappedf(ll.y, 0.0001), "tile": str(c["tile"])}))
		var m := {"type": "ab_metrics", "branch": branch["name"], "offset_min": off}
		for tc in [18.0 * 60.0 + 48.0, 19.0 * 60.0, 19.0 * 60.0 + 12.0, 19.0 * 60.0 + 28.0]:
			var st := _formation_state(kfs, tc)
			var ll2 := world_to_latlon(st["pos"])
			var key := _clock_str(tc).replace(":", "")
			m["pos_" + key] = [snappedf(ll2.x, 0.0001), snappedf(ll2.y, 0.0001)]
			m["dist_to_bigelow_m_" + key] = int(Vector2((st["pos"] as Vector3).x - bigelow.x, (st["pos"] as Vector3).z - bigelow.z).length())
		var tcross := -1.0
		var t := float(kfs[0]["t"])
		while t <= float(kfs[kfs.size() - 1]["t"]):
			var st2 := _formation_state(kfs, t)
			if world_to_latlon(st2["pos"]).y >= road_lon:
				tcross = t
				break
			t += 0.05
		m["emmitsburg_road_crossing"] = _clock_str(tcross) if tcross > 0.0 else "not crossed"
		m["sun_elev_at_orchard_beat_deg"] = snappedf(sun_elevation_deg(18.0 * 60.0 + 48.0 + off), 0.01)
		m["sun_elev_at_final_halt_deg"] = snappedf(sun_elevation_deg(19.0 * 60.0 + 40.0 + off), 0.01)
		out.store_line(JSON.stringify(m))
		print("AGENCY-AB ", JSON.stringify(m))
	out.close()
	print("AGENCY-AB record written: res://tape/branch_ab.jsonl")


# ------------------------------------------------------------------ stage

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
	sim_minutes = 17.0 * 60.0 + 30.0   # 17:30 — the whole afternoon on stage


func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	ui_layer = layer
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
		_note_control("pause_play")
		playing = not playing
		play_button.text = "Play" if not playing else "Pause")
	row.add_child(play_button)
	var replay := Button.new()
	replay.text = "Replay"
	replay.pressed.connect(func() -> void:
		_note_control("replay")
		sim_minutes = WINDOW_START
		for u in units:
			u["deploy"] = 0.0
		_reset_agency()
		playing = true
		play_button.text = "Pause")
	row.add_child(replay)
	var speed := OptionButton.new()
	for s in ["1x", "10x", "30x", "60x", "240x"]:
		speed.add_item(s)
	speed.selected = 2
	speed.item_selected.connect(func(idx: int) -> void:
		_note_control("speed")
		speed_mult = [1.0, 10.0, 30.0, 60.0, 240.0][idx])
	row.add_child(speed)
	scrub = HSlider.new()
	scrub.min_value = WINDOW_START
	scrub.max_value = WINDOW_END
	scrub.custom_minimum_size = Vector2(430, 0)
	scrub.value_changed.connect(func(v: float) -> void:
		if absf(v - sim_minutes) > 0.05:
			_note_control("scrub")
			sim_minutes = v)
	vbox.add_child(scrub)
	agency_button = Button.new()
	agency_button.text = "Delay Barksdale 2 min (director action)"
	agency_button.pressed.connect(func() -> void:
		_note_control("decision_button")
		_apply_agency_delay())
	vbox.add_child(agency_button)
	agency_label = Label.new()
	agency_label.text = "Agency: one decision — delay Barksdale's step-off by 2 minutes (key B), before 18:28. Logged on the tape as a director action."
	agency_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	agency_label.custom_minimum_size = Vector2(430, 0)
	agency_label.add_theme_font_size_override("font_size", 11)
	vbox.add_child(agency_label)
	line_label = Label.new()
	line_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line_label.custom_minimum_size = Vector2(430, 0)
	line_label.add_theme_font_size_override("font_size", 11)
	vbox.add_child(line_label)
	fps_label = Label.new()
	fps_label.add_theme_font_size_override("font_size", 12)
	vbox.add_child(fps_label)
	var hint := Label.new()
	hint.text = "Click the field to fly — every verb is on the orders board (top right)."
	hint.add_theme_font_size_override("font_size", 12)
	vbox.add_child(hint)
	_build_orders_board(layer)
	# The voice: one bus for the whole scene.
	voice_bus = preload("res://scripts/voice_bus.gd").new()
	add_child(voice_bus)
	var loader := preload("res://scripts/library_loader.gd").make_default()
	add_child(loader)
	library = preload("res://scripts/library_player.gd").new()
	add_child(library)
	library.setup(_library_lines(), voice_bus, loader)
	var narrator_panel := preload("res://scripts/narrator_panel.gd").new()
	narrator_panel.voice_bus = voice_bus
	narrator_panel.library = library
	layer.add_child(narrator_panel)
	var library_panel := preload("res://scripts/library_panel.gd").new()
	library_panel.voice_bus = voice_bus
	library_panel.library = library
	layer.add_child(library_panel)
	# Orientation caption: one line, bottom centre, only while the
	# opening flight is showing the visitor how this place works.
	caption_label = Label.new()
	caption_label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	caption_label.offset_left = 60
	caption_label.offset_right = -60
	caption_label.offset_top = -96
	caption_label.offset_bottom = -36
	caption_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	caption_label.add_theme_font_size_override("font_size", 24)
	caption_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	caption_label.add_theme_constant_override("outline_size", 10)
	caption_label.visible = false
	layer.add_child(caption_label)
	# Run 05 (capture trap): while the visitor holds the reins the
	# screen says so, and says how to let go — the state the panel's
	# seats died in without ever seeing named.
	capture_hint = Label.new()
	capture_hint.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	capture_hint.offset_left = 60
	capture_hint.offset_right = -60
	capture_hint.offset_top = -150
	capture_hint.offset_bottom = -122
	capture_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	capture_hint.add_theme_font_size_override("font_size", 17)
	capture_hint.add_theme_color_override("font_color", Color(1, 0.9, 0.6))
	capture_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	capture_hint.add_theme_constant_override("outline_size", 8)
	capture_hint.text = "You hold the reins — mouse looks, WASD/QE move · click the ground to fly there · Esc lets go"
	capture_hint.visible = false
	layer.add_child(capture_hint)
	if benchmark:
		layer.visible = false


## The headquarters orders board (R-10): every verb the visit has,
## in-world, readable at a glance, with buttons for the verbs a cold
## visitor is likeliest to want before they know any keys exist.
## The library's lines, read from the manifest the player speaks
## from. The file is the library's own; nothing is invented here.
func _library_lines() -> Array:
	var path := "res://narrator/assets/library.json"
	if not FileAccess.file_exists(path):
		push_warning("library.json missing - the library player has no lines")
		return []
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return []
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("library.json unreadable - the library player has no lines")
		return []
	return (parsed as Dictionary).get("lines", [])


func _build_orders_board(layer: CanvasLayer) -> void:
	var card := PanelContainer.new()
	card.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	card.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	card.offset_left = -452
	card.offset_right = -12
	card.offset_top = 12
	card.offset_bottom = 12
	layer.add_child(card)
	var wrap := VBoxContainer.new()
	card.add_child(wrap)
	var v := VBoxContainer.new()
	wrap.add_child(v)
	board_full_box = v
	# R-11 (run 04): after its first serve the board folds to this one
	# line; the full board stays one click (or key H) away.
	board_line_btn = Button.new()
	board_line_btn.text = "ORDERS — click the ground: your eye flies to the nearest vantage that sees it · WASD/QE/wheel · full board: H / click"
	board_line_btn.add_theme_font_size_override("font_size", 12)
	board_line_btn.focus_mode = Control.FOCUS_NONE
	board_line_btn.visible = false
	board_line_btn.pressed.connect(func() -> void:
		_note_control("board_open")
		_set_board(true))
	wrap.add_child(board_line_btn)
	var title := Label.new()
	title.text = "HEADQUARTERS — ORDERS BOARD"
	title.add_theme_font_size_override("font_size", 16)
	v.add_child(title)
	var fly := Label.new()
	fly.text = "GROUND — click any ground and your eye flies to the nearest observer vantage that sees that spot. FLY — click the sky to take the reins: mouse looks, W A S D move, Q down, E up, Shift fast, wheel sets speed, Esc lets go."
	fly.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fly.custom_minimum_size = Vector2(424, 0)
	fly.add_theme_font_size_override("font_size", 12)
	v.add_child(fly)
	var go_row := HBoxContainer.new()
	v.add_child(go_row)
	var go_lab := Label.new()
	go_lab.text = "GO TO:"
	go_lab.add_theme_font_size_override("font_size", 12)
	go_row.add_child(go_lab)
	for place in ["Little Round Top", "Peach Orchard", "Cemetery Hill"]:
		var b := Button.new()
		b.text = place
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_fly_to.bind(place))
		go_row.add_child(b)
	var pad_lab := Label.new()
	pad_lab.text = "OR HOLD A BUTTON TO FLY:"
	pad_lab.add_theme_font_size_override("font_size", 12)
	v.add_child(pad_lab)
	var pad := GridContainer.new()
	pad.columns = 3
	v.add_child(pad)
	for spec in [["Rise (E)", "rise"], ["Forward (W)", "fwd"], ["Sink (Q)", "sink"], ["Left (A)", "left"], ["Back (S)", "back"], ["Right (D)", "right"]]:
		pad.add_child(_pad_button(spec[0], spec[1]))
	var rest := Label.new()
	rest.text = "TIME — Play/Pause, the scrub line and speed sit on the clock panel (top left).\nDECIDE — before 18:28 you may hold Barksdale's brigade back 2 minutes: the button on the clock panel, or key B. It is written on the record.\nASK — the Narrator is in the scene now: the ASK THE NARRATOR panel at lower left (key N). He answers from the record, speaks his reply aloud, and your canon grows with every question. The station page http://thor.local:8101/talk remains his other door.\nBOARD — once you take the reins this board folds to one line; key H (or clicking the line) brings it back."
	rest.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rest.custom_minimum_size = Vector2(424, 0)
	rest.add_theme_font_size_override("font_size", 12)
	v.add_child(rest)


func _pad_button(text: String, verb: String) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(136, 34)
	b.focus_mode = Control.FOCUS_NONE
	b.button_down.connect(func() -> void:
		_note_control("pad:" + verb)
		fly_flags[verb] = true)
	b.button_up.connect(func() -> void: fly_flags[verb] = false)
	return b


## ------------------------------------------------------- the opening
## Version 1, built in code: three shots on the game's own battlefield and
## the game's own camera, with the three recorded lines. No new files and
## nothing to slow the first load — the clips are already in
## narrator/assets/ and the places are the ones the GO TO buttons use.
##
## Shown once per visitor. Afterwards the visitor gets a "Play opening
## again" button and takes the reins as before.
func _start_opening() -> void:
	opening = preload("res://scripts/opening_cutscene.gd").new()
	opening.main = self
	opening.shots = _opening_shots()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--opening-capture="):
			opening.capture_on = a.split("=")[1].replace("+", " ")
		elif a.begins_with("--opening-dir="):
			opening.capture_dir = a.split("=")[1]
	add_child(opening)
	opening.finished.connect(_on_opening_finished)
	opening.replay_requested.connect(_on_opening_replay)
	if opening.has_been_seen():
		# Seen before: no opening, no wait, the visitor is simply here.
		opening.show_replay_button()
		_start_orientation()
		return
	_begin_opening()
	opening.start()


## The opening takes the picture: the clock, the view and the panels
## are taken over for the length of it, and given back afterwards.
func _begin_opening() -> void:
	if _opening_saved.is_empty():
		_opening_saved = {
			"sim_minutes": sim_minutes,
			"cam_pos": camera.position if camera != null else Vector3.ZERO,
			"cam_rot": camera.rotation if camera != null else Vector3.ZERO,
		}
	opening_active = true
	opening_clock_frozen = false
	if ui_layer != null:
		# The clock, the orders board, the narrator and the help panels
		# cover most of the picture. During the opening the picture is
		# the thing.
		ui_layer.visible = false


## Put the clock and the view back the way the visitor left them.
func _end_opening() -> void:
	opening_active = false
	opening_clock_frozen = false
	if ui_layer != null:
		ui_layer.visible = true
	show_all_place_labels()
	if _opening_saved.is_empty():
		return
	sim_minutes = float(_opening_saved["sim_minutes"])
	prev_sim = sim_minutes
	if camera != null:
		camera.position = _opening_saved["cam_pos"]
		camera.rotation = _opening_saved["cam_rot"]
	_opening_saved = {}


## The visitor pressed "Play opening again": the opening owns the
## picture again, from where the visitor left it.
func _on_opening_replay() -> void:
	_begin_opening()


func _on_opening_finished() -> void:
	var was_replay: bool = opening != null and bool(opening.was_replay)
	_end_opening()
	if was_replay:
		return  # the visitor already has the reins; do not fly them again
	_start_orientation()


## The clock a shot happens at. The cutscene asks the sim for it, so
## the shot and the score cannot disagree.
func set_opening_clock(minutes: float) -> void:
	sim_minutes = minutes
	prev_sim = minutes


## Where a unit is at a given minute, from the score's own
## interpolation. The opening's third shot asks for Vincent's column
## rather than naming a coordinate of its own.
func unit_state_at(slug: String, minutes: float) -> Dictionary:
	for u in units:
		if str(u.get("slug", "")) == slug:
			var kfs: Array = u.get("keyframes", [])
			if kfs.is_empty():
				return {}
			return _formation_state(kfs, minutes)
	return {}


## The three shots. Every coordinate is one of the game's own places —
## the same lat/lon the GO TO buttons use — so the opening cannot drift
## away from where the sim actually is.
func _opening_shots() -> Array:
	var lrt := latlon_to_world(39.7920, -77.2364)      # Little Round Top
	var orchard := latlon_to_world(39.8003, -77.2503)  # Peach Orchard
	var ceme := latlon_to_world(39.8213, -77.2294)      # Cemetery Hill
	return [
		{
			"id": "s1-ground",
			# 1 THE GROUND — a slow glide south along Cemetery Ridge,
			# from above the bend of the fishhook. Three hundred and
			# forty metres in forty-one seconds: a glide, not a
			# flight. The first version crossed three kilometres.
			"from": lrt + Vector3(-30, 60, 200),
			"to": lrt + Vector3(-110, 48, 430),
			"look_from": ceme + Vector3(0, 70, 0),
			"look": ceme + Vector3(-140, 40, 260),
			"at_minutes": 15.0 * 60.0 + 30.0,   # half past three
			"fallback_len": 41.0,
		},
		{
			"id": "s2-problem",
			# 2 THE PROBLEM — the Peach Orchard is the subject of the
			# line, so the orchard is what the camera looks at: a high
			# approach over the field to the orchard itself. The first
			# version looked at Little Round Top while the voice talked
			# about the orchard.
			"from": orchard + Vector3(-330, 100, 250),
			"to": orchard + Vector3(-185, 70, 165),
			"look_from": orchard + Vector3(0, 0, 0),
			"look": orchard + Vector3(0, 0, 0),
			"at_minutes": 16.0 * 60.0,          # the armies step off
			"fallback_len": 25.3,
		},
		{
			"id": "s7-decision-closing",
			# 3 THE DECISION — behind Barksdale's brigade in Pitzer's
			# Woods, at the minute the line names: the clock stops
			# here, at 18:28, the brigade's step-off. The camera path
			# is not written down here; it is asked of the score,
			# which knows where that column was at that minute.
			"behind_unit": "barksdale",
			"at_minutes": 18.0 * 60.0 + 28.0,
			"freeze_clock": true,
			"fallback_len": 24.7,
		},
	]


## One click and the visitor is somewhere that matters — the flight
## taught by arrival, before any key is learned.
func _fly_to(place: String) -> void:
	_note_control("goto:" + place)
	var target := Vector3.ZERO
	match place:
		"Little Round Top":
			target = latlon_to_world(39.7920, -77.2364)
		"Peach Orchard":
			target = latlon_to_world(39.8003, -77.2503)
		"Cemetery Hill":
			target = latlon_to_world(39.8213, -77.2294)
	if orient_active:
		_end_orientation()
	camera.position = target + Vector3(300, 130, 380)
	camera.look_at(target + Vector3(0, 8, 0), Vector3.UP)
	var basis := camera.transform.basis
	cam_yaw = basis.get_euler().y
	cam_pitch = basis.get_euler().x
	# Run 05: GO TO hangs the eye ~500 m off the place, looking at it —
	# a panel seat read that honest offset as the button lying. Say
	# where the eye hangs, and name the way down to the ground itself.
	_announce_arrival("GO TO " + place + " — your eye hangs " + str(int(camera.position.distance_to(target))) + " m from it, looking at it. Click its ground to stand where it sees you.")


# ------------------------------------------------------- capture modes

## Dressed captures (docs/DRESSING.md §6): --clean hides the HUD and
## every world-space label/pin for a manual capture; --shot NAME
## stages one dressed beat (clock set, battle warmed so the smoke
## banks and the fallen are already lived-in) and saves a still to
## user://; --tape NAME flies a slow camera along a beat while the
## clock runs, for video capture of the window. All three are clean
## by construction — the sibling lane's --clean-capture (fixed 16:30
## Vincent frame for the Wan skin) is untouched.
func _apply_clean() -> void:
	if ui_layer:
		ui_layer.visible = false
	for n in label_nodes:
		(n as Node3D).visible = false


func _settle_deploy() -> void:
	for k in 16:
		_update_units(0.3)


func _warm_battle(minutes: float) -> void:
	_settle_deploy()
	var steps := int(minutes / 0.06)
	for s in steps:
		_combat_step(0.06)
		_update_smoke(0.06, 0.0)
	_update_units(0.0)
	var active := 0
	for p in smoke_pool:
		if bool(p["active"]):
			active += 1
	var eng: Array = []
	for u in units:
		if bool(u.get("engaged", false)):
			eng.append(str(u["slug"]))
	print("WARM: engaged=", eng, " active puffs=", active)


func _shot_config(name: String) -> Dictionary:
	match name:
		"vincent-crest":
			var a := latlon_to_world(39.7920, -77.2364)
			return {"clock": 16.0 * 60.0 + 47.0, "warm": 7.0, "cam": a + Vector3(128, 40, 178), "look": latlon_to_world(39.7883, -77.2364) + Vector3(0, 4, 0)}
		"vincent-close":
			var a0 := latlon_to_world(39.7883, -77.2364)
			return {"clock": 16.0 * 60.0 + 47.0, "warm": 7.0, "cam": a0 + Vector3(148, 20, 34), "look": a0 + Vector3(-44, 2, 8)}
		"wheatfield":
			var a2 := latlon_to_world(39.7968, -77.2438)
			return {"clock": 17.0 * 60.0 + 54.0, "warm": 8.0, "cam": a2 + Vector3(-168, 40, 172), "look": a2 + Vector3(0, 3, 0)}
		"peach-orchard":
			var a3 := latlon_to_world(39.7996, -77.2448)
			return {"clock": 18.0 * 60.0 + 52.0, "warm": 9.0, "cam": a3 + Vector3(-196, 44, 96), "look": a3 + Vector3(0, 3, 0)}
		_:
			var a4 := latlon_to_world(39.7920, -77.2364)
			return {"clock": 17.0 * 60.0 + 32.0, "warm": 10.0, "cam": a4 + Vector3(760, 300, 890), "look": a4 + Vector3(-150, 0, -100)}


func _setup_shot() -> void:
	_apply_clean()
	var cfg := _shot_config(shot_name)
	sim_minutes = float(cfg["clock"])
	prev_sim = sim_minutes
	_warm_battle(float(cfg["warm"]))
	_update_sun()
	camera.position = cfg["cam"]
	camera.look_at(cfg["look"], Vector3.UP)
	playing = false
	print("DRESSED SHOT staged: ", shot_name, " at ", _clock_str(sim_minutes))


func _setup_tape() -> void:
	_apply_clean()
	match tape_name:
		"peach":
			tape_cfg = {"unit": "barksdale", "clock": 18.0 * 60.0 + 27.0, "speed": 60.0, "dur": 42.0, "cam0": Vector3(-330, 95, 190), "cam1": Vector3(-105, 30, 52)}
		_:
			tape_cfg = {"unit": "vincent_lrt", "clock": 16.0 * 60.0 + 13.0, "speed": 40.0, "dur": 48.0, "cam0": Vector3(330, 120, 400), "cam1": Vector3(62, 15, 84)}
	sim_minutes = float(tape_cfg["clock"])
	prev_sim = sim_minutes
	speed_mult = float(tape_cfg["speed"])
	playing = true
	_settle_deploy()
	print("DRESSED TAPE rolling: ", tape_name, " from ", _clock_str(sim_minutes))


func _tape_camera_step(delta: float) -> void:
	tape_elapsed += delta
	var u := _unit_by_slug(str(tape_cfg["unit"]))
	if u.is_empty():
		return
	var anchor: Vector3 = _formation_state(u["keyframes"], sim_minutes)["pos"]
	var f := smoothstep(0.0, 1.0, clampf(tape_elapsed / float(tape_cfg["dur"]), 0.0, 1.0))
	camera.position = anchor + (tape_cfg["cam0"] as Vector3).lerp(tape_cfg["cam1"], f)
	camera.look_at(anchor + Vector3(0, 4, 0), Vector3.UP)
	if tape_elapsed >= float(tape_cfg["dur"]):
		print("DRESSED TAPE done: ", tape_name)
		get_tree().quit()


# ------------------------------------------------------- orientation

## The opening beat (APPLICATION §1.3, compressed to what this build
## can honestly show): the camera flies itself — one flight, shown not
## told — while four captions name the ground, the race, the reins and
## the decision. Any input ends it; the visitor's first click or key
## is the handover.
const ORIENT_CAPTIONS := [
	[0.0, "2 July 1863 — the afternoon is already moving. Nine brigades are on this field."],
	[6.0, "Hood's men are stepping off below — and Vincent's brigade is racing for that hill: Little Round Top."],
	[12.0, "You can fly this field. Click it to take the reins: mouse looks, W A S D move — or hold the buttons on the orders board."],
	[18.0, "One decision is yours: hold Barksdale back two minutes (key B, before 18:28). Then ask the Narrator anything."],
]

func _start_orientation() -> void:
	orient_active = true
	orient_t = 0.0
	orient_from = camera.position
	caption_label.visible = true
	caption_label.text = ORIENT_CAPTIONS[0][1]


func _end_orientation() -> void:
	orient_active = false
	# The narrator welcomes the visitor once they have the reins.
	if library != null:
		library.play_house("hs01-welcome")
	# R-11 (run 04): the full board has had its first serve by the time
	# the reins hand over — fold it to its one line.
	if not benchmark:
		_set_board(false)
	caption_label.visible = false
	var basis := camera.transform.basis
	cam_yaw = basis.get_euler().y
	cam_pitch = basis.get_euler().x


func _orientation_step(delta: float) -> void:
	orient_t += delta
	var lrt := latlon_to_world(39.7920, -77.2364)
	var close := lrt + Vector3(150, 55, 215)
	var vantage := lrt + Vector3(430, 200, 540)
	if orient_t < 11.0:
		var f := smoothstep(0.0, 1.0, orient_t / 11.0)
		camera.position = orient_from.lerp(close, f)
	else:
		var f2 := smoothstep(0.0, 1.0, clampf((orient_t - 11.0) / 13.0, 0.0, 1.0))
		camera.position = close.lerp(vantage, f2)
	camera.look_at(lrt + Vector3(0, 10, 0), Vector3.UP)
	for cap in ORIENT_CAPTIONS:
		if orient_t >= float(cap[0]):
			caption_label.text = cap[1]
	if orient_t >= 24.0:
		_end_orientation()


func _current_lines() -> String:
	# R-11 (run 02): the old label re-served every brigade's line at
	# every step — news once, noise forever after, and it drowned a
	# 32k-context player in 24 actions. Default is now the quiet HUD:
	# only the freshest beat is news, plus a count. Key L asks for
	# every line, and gets them.
	var all: Array = []
	var latest := ""
	var latest_t := -1.0
	for u in units:
		var kfs: Array = u["keyframes"]
		if sim_minutes < float(kfs[0]["t"]):
			continue
		var s := ""
		var s_t := -1.0
		for bl in u["lines"]:
			if sim_minutes >= float(bl["t"]):
				s = "%s — %s" % [u["short"], str(bl["comment"]).substr(0, 72)]
				s_t = float(bl["t"])
		if s != "":
			all.append(s)
			if s_t > latest_t:
				latest = s
				latest_t = s_t
	if full_lines:
		return "\n".join(all)
	if all.size() > 1:
		return latest + "\n(+%d more movements under way — key L for every line)" % (all.size() - 1)
	return latest


func _process(delta: float) -> void:
	if ground_test:
		_ground_test_step(delta)
		return
	if sun_report:
		_sun_report_step(delta)
		return
	if shot_mode:
		shot_frames += 1
		if shot_frames >= 40:
			var img := get_viewport().get_texture().get_image()
			img.save_png("user://dressed-" + shot_name + ".png")
			print("DRESSED SHOT saved: dressed-", shot_name, ".png size=", img.get_size())
			get_tree().quit()
		return
	if tape_mode:
		_tape_camera_step(delta)
	if clean_capture:
		# Capture-only scene state (S10.10): the tape at 16:30 with every
		# non-diegetic element absent - no feature labels or pins, no farm
		# labels, no HUD. Figures, terrain, landscape and the sim's own
		# sun only, so a diffusion skin has nothing false to carry.
		sim_minutes = 16.0 * 60.0 + 30.0
		if capture_frames == 0:
			# Pre-roll: deploy state is delta-driven (move_toward at
			# 0.25/s), so a cold start would photograph a column still
			# deploying. Six simulated seconds settle every formation
			# to its 16:30 state before the first real frame.
			for k in 24:
				_update_units(0.25)
		_update_units(delta)
		_update_sun()
		var anchor := latlon_to_world(39.7883, -77.2364)
		camera.position = anchor + clean_cam_offset
		camera.look_at(anchor + clean_cam_look, Vector3.UP)
		capture_frames += 1
		if capture_frames == 50:
			var img := get_viewport().get_texture().get_image()
			var out := "user://victincent-crest-1630-clean.png"
			if clean_capture_dir != "":
				out = clean_capture_dir.path_join("victincent-crest-1630-clean.png")
			var err := img.save_png(out)
			print("CLEAN CAPTURE saved size=", img.get_size(), " err=", err)
			get_tree().quit()
		return
	if screenshot_mode:
		sim_minutes = 16.0 * 60.0 + 26.0  # 16:26 — Vincent on the slope
		_update_units(delta)
		_update_sun()
		clock_label.text = "2 July 1863 — 16:26 (times ±20–30 min by source)"
		line_label.text = _current_lines()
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
	if playing and not opening_clock_frozen:
		sim_minutes = minf(sim_minutes + delta * speed_mult / 60.0, WINDOW_END)
	_update_units(delta)
	_update_sun()
	if not _goodbye_said and sim_minutes >= WINDOW_END:
		# The light is going and the score is near its end.
		_goodbye_said = true
		if library != null:
			library.play_house("hs04-goodbye")
	if prev_sim >= 0.0:
		_combat_step(clampf(sim_minutes - prev_sim, 0.0, 0.25))
	_update_smoke(clampf(sim_minutes - prev_sim, 0.0, 0.25) if prev_sim >= 0.0 else 0.0, delta)
	prev_sim = sim_minutes
	if opening_active:
		# The opening owns the camera until it hands over — but it still
		# needs its clock: the shot only ends when the voice line does.
		opening.step(delta)
	elif not ground_fly.is_empty():
		_ground_fly_step(delta)
	elif orient_active:
		_orientation_step(delta)
	elif tape_mode:
		pass  # the tape step above owns the camera
	else:
		_update_camera(delta)
	_tape_beats()
	_agency_window_check()
	# UI
	var hh := int(sim_minutes) / 60
	var mm2 := int(sim_minutes) % 60
	clock_label.text = "2 July 1863 — %02d:%02d (times ±20–30 min by source)" % [hh, mm2]
	if capture_hint != null:
		capture_hint.visible = Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED and not benchmark and not clean_capture
	if caption_hold_until > 0.0 and not orient_active and Time.get_ticks_msec() / 1000.0 > caption_hold_until:
		caption_label.visible = false
		caption_hold_until = 0.0
	line_label.text = _current_lines()
	fps_label.text = "FPS %d — %s" % [Engine.get_frames_per_second(), RenderingServer.get_video_adapter_name()]
	if not scrub.has_focus():
		scrub.set_value_no_signal(sim_minutes)


func _update_camera(delta: float) -> void:
	var pad_held := false
	for v in fly_flags.values():
		if v:
			pad_held = true
	# Keys need the mouse captured; the on-screen pad does not — that
	# asymmetry is the point of the pad (R-10).
	if Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED and not pad_held:
		return
	var mv := Vector3.ZERO
	if Input.is_key_pressed(KEY_W) or fly_flags.get("fwd", false): mv.z -= 1.0
	if Input.is_key_pressed(KEY_S) or fly_flags.get("back", false): mv.z += 1.0
	if Input.is_key_pressed(KEY_A) or fly_flags.get("left", false): mv.x -= 1.0
	if Input.is_key_pressed(KEY_D) or fly_flags.get("right", false): mv.x += 1.0
	if Input.is_key_pressed(KEY_E) or fly_flags.get("rise", false): mv.y += 1.0
	if Input.is_key_pressed(KEY_Q) or fly_flags.get("sink", false): mv.y -= 1.0
	var sp := cam_speed * (4.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	if mv != Vector3.ZERO:
		camera.position += camera.transform.basis * mv.normalized() * sp * delta


func _unhandled_input(event: InputEvent) -> void:
	if opening_active:
		return  # the opening takes its own input (skip, Escape, sound)
	# The orientation flight hands over at the visitor's first input.
	if orient_active and not benchmark and ((event is InputEventMouseButton and event.pressed) or (event is InputEventKey and event.pressed)):
		_end_orientation()
	if event is InputEventMouseButton and event.pressed and not benchmark:
		if event.button_index == MOUSE_BUTTON_LEFT and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			# Run 05 fix — the capture trap. Before this, a left click
			# while holding the reins did nothing at all: a visitor
			# whose first click met sky was captured, and every later
			# terrain click was silently dead (panel run 05, strikes
			# 1-2: 40 clicks, zero ground flights). Now the click lets
			# go AND acts: it raycasts where it fell (in captured mode
			# that is the view centre — what you are looking at); ground
			# there flies the eye, sky simply lets go.
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var hit2 := _raycast_terrain(event.position)
			if not hit2.is_empty():
				_ground_click(hit2["point"])
		elif event.button_index == MOUSE_BUTTON_LEFT:
			# Ground control: a click on the terrain flies the eye to
			# the nearest vantage that sees the clicked point. A click
			# that misses the ground (sky) keeps the old behaviour:
			# capture the mouse for look-around.
			var hit := _raycast_terrain(event.position)
			if not hit.is_empty():
				_ground_click(hit["point"])
			else:
				Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		elif Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_speed *= 1.2
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_speed /= 1.2
	if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	# B, not D: D is strafe-right. Until run 03 the decision shared a
	# key with flying sideways, so a first-minute strafe would have
	# fired the irreversible director action by accident.
	if event is InputEventKey and event.pressed and event.keycode == KEY_B and not benchmark:
		_note_control("key:B")
		_apply_agency_delay()
	if event is InputEventKey and event.pressed and event.keycode == KEY_L and not benchmark:
		_note_control("key:L")
		full_lines = not full_lines
	if event is InputEventKey and event.pressed and event.keycode == KEY_H and not benchmark:
		_note_control("key:H")
		_set_board(not board_expanded)
	if event is InputEventKey and event.pressed and not event.echo and not benchmark and event.keycode in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_Q, KEY_E]:
		_note_control("key:" + OS.get_keycode_string(event.keycode))
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= event.relative.x * 0.0022
		cam_pitch = clampf(cam_pitch - event.relative.y * 0.0022, -1.4, 1.4)
		camera.rotation = Vector3(cam_pitch, cam_yaw, 0.0)


# ------------------------------------------------- ground control

## Load the authored vantage set (data/vantages.json). Each vantage is
## a place a person could stand; its eye height is part of the ruling's
## Stage 5 rule - every frame sits at an observer's eye, and the eye
## only moves between vantages.
func _load_vantages() -> void:
	var f := FileAccess.open("res://data/vantages.json", FileAccess.READ)
	if f == null:
		push_warning("vantages.json missing - ground control disabled")
		return
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("vantages.json unparsable - ground control disabled")
		return
	for v in (parsed as Dictionary).get("vantages", []):
		var d: Dictionary = v
		var pos := latlon_to_world(float(d["lat"]), float(d["lon"]))
		vantages.append({"name": str(d["name"]), "pos": pos, "eye_m": float(d.get("eye_m", 1.7))})
	print("VANTAGES loaded: ", vantages.size())


## The Narrator referee's line-of-sight rule, word for word in effect
## (narrator/narrator.py Terrain.los): eye and target heights above the
## DEM, samples every ~20 m, blocked when the ground rises more than
## 0.5 m above the sight line. Here the heights come from this build's
## own bilinear heightfield - the surface the visitor actually sees -
## over the same DEM (data/heights.bin).
func _los_visible(eye: Vector3, target: Vector3) -> bool:
	var dist := Vector2(target.x - eye.x, target.z - eye.z).length()
	var ha := eye.y
	var hb := target.y
	var steps := maxi(int(dist / 20.0), 2)
	for s in range(1, steps):
		var t := float(s) / float(steps)
		var gx := lerpf(eye.x, target.x, t)
		var gz := lerpf(eye.z, target.z, t)
		var sight := lerpf(ha, hb, t)
		if ground_height(gx, gz) > sight + 0.5:
			return false
	return true


## March the camera ray down to the heightfield. Returns {point} on a
## hit, {} when the ray only meets sky.
func _raycast_terrain(screen_pos: Vector2) -> Dictionary:
	var origin := camera.project_ray_origin(screen_pos)
	var dir := camera.project_ray_normal(screen_pos)
	var prev := origin
	var t := 4.0
	while t <= 6000.0:
		var p := origin + dir * t
		if p.y <= ground_height(p.x, p.z):
			# bisect the crossing for a clean contact point
			var lo := t - 4.0
			var hi := t
			for i in 18:
				var mid := (lo + hi) * 0.5
				var mp := origin + dir * mid
				if mp.y <= ground_height(mp.x, mp.z):
					hi = mid
				else:
					lo = mid
			var hit := origin + dir * hi
			hit.y = ground_height(hit.x, hit.z)
			return {"point": hit}
		prev = p
		t += 4.0
	return {}


## The nearest named room to a world position (the state hook's
## computation, shared with the arrival announcements).
func _nearest_room_name(pos: Vector3) -> String:
	var nearest := ""
	var nearest_d := 1.0e9
	for r in tile_rooms:
		var rp := latlon_to_world(float(r["lat"]), float(r["lon"]))
		var d := Vector2(pos.x - rp.x, pos.z - rp.z).length()
		if d < nearest_d:
			nearest_d = d
			nearest = str(r.get("name", r["address"]))
	return nearest


## Run 05 fix — arrival is announced. Panel seats flew and could not
## tell where they had arrived or whether they had approached at all
## (the assisted seat ratcheted 354 m -> 1,492 m from its target
## while narrating arrival; the rank-climber read GO TO's honest
## offset as a lie). Recognition is a feature; the caption says
## where the eye now stands.
func _announce_arrival(text: String) -> void:
	if caption_label == null:
		return
	caption_label.text = text
	caption_label.visible = true
	caption_hold_until = Time.get_ticks_msec() / 1000.0 + 6.0


## Resolve a ground click: the nearest vantage that sees the point
## wins; if no vantage sees it, the nearest vantage overall (the move
## is logged either way, with its sight verdict on the line).
## Run 05 amendment (the ratchet): the nearest seeing vantage is
## the answer, with three stay guards against regressions the
## visitor did not ask for (already at the vantage; within arm's
## reach of a seen point; the vantage more than twice as far from
## a seen point as the eye) — before this, repeated clicks on near
## ground walked the eye backwards across the field, click by
## click, 354 m -> 1,492 m from the seat's target.
func _ground_click(point: Vector3) -> void:
	if vantages.is_empty():
		return
	var order: Array = vantages.duplicate()
	order.sort_custom(func(a, b): return (a["pos"] as Vector3).distance_squared_to(point) < (b["pos"] as Vector3).distance_squared_to(point))
	var target := point + Vector3(0, 1.7, 0)
	var cur_dist := camera.position.distance_to(point)
	var chosen: Dictionary = {}
	var sees := false
	var farther := false
	for v in order:
		var vd: Dictionary = v
		var eye := (vd["pos"] as Vector3) + Vector3(0, float(vd["eye_m"]), 0)
		if _los_visible(eye, target):
			chosen = vd
			sees = true
			break
	if chosen.is_empty():
		chosen = order[0]
	else:
		# The ratchet guards. The nearest seeing vantage is the
		# answer — except when flying there is a regression the
		# visitor did not ask for: already standing at it; already
		# within arm's reach of the point (150 m) with the vantage
		# farther off; or the vantage more than twice as far from
		# the point as the eye that already sees the point (the
		# assisted run's 354 m -> 1,492 m walk, click by click).
		# Those clicks are answered by staying, and say so.
		var v_dist := (chosen["pos"] as Vector3).distance_to(point)
		var eye_to := (chosen["pos"] as Vector3) + Vector3(0, float(chosen["eye_m"]), 0)
		farther = v_dist > cur_dist
		if eye_to.distance_to(camera.position) < 5.0 or (farther and _los_visible(camera.position, target) and (cur_dist <= 150.0 or v_dist > 2.0 * cur_dist)):
			_note_control("ground:stay")
			print("GROUND click at ", point, " -> already in view at ", snappedf(cur_dist, 0.1), " m; the seeing vantage \"", chosen["name"], "\" is ", snappedf(v_dist, 0.1), " m from it — staying. controls_fired=", controls_fired)
			# FIX-3b (replay): a stay was silent in the scene — log
			# line only — so answered clicks read like the old void.
			# The caption says the click landed and why nothing flew.
			_announce_arrival("That ground is already in your view — no stand sees it closer than your eye does. Click farther ground to fly.")
			return
	if not ground_fly.is_empty() and str(ground_fly.get("name", "")) == str(chosen["name"]):
		# FIX-2c (replay): a click that resolves to the vantage the
		# eye is already flying to lets the flight land. Without
		# this, a click-every-step seat re-tasks the same flight
		# forever and crawls (strike-3: 15 re-tasks, 7 m a step,
		# never arrived). A click resolving elsewhere re-tasks.
		_note_control("ground:enroute")
		print("GROUND click at ", point, " -> already flying to \"", chosen["name"], "\"; letting it land. controls_fired=", controls_fired)
		return
	_note_control("ground:" + str(chosen["name"]))
	var eye_to := (chosen["pos"] as Vector3) + Vector3(0, float(chosen["eye_m"]), 0)
	var dist := camera.position.distance_to(eye_to)
	ground_fly = {"from": camera.position, "to": eye_to, "look": target, "t": 0.0, "dur": clampf(dist / 260.0, 1.2, 3.5), "name": str(chosen["name"])}
	print("GROUND click at ", point, " -> vantage \"", chosen["name"], "\" sees=", sees, " farther=", farther, " dist_m=", snappedf((chosen["pos"] as Vector3).distance_to(point), 0.1), " controls_fired=", controls_fired)


func _ground_fly_step(delta: float) -> void:
	ground_fly["t"] = float(ground_fly["t"]) + delta
	var f := smoothstep(0.0, 1.0, clampf(float(ground_fly["t"]) / float(ground_fly["dur"]), 0.0, 1.0))
	camera.position = (ground_fly["from"] as Vector3).lerp(ground_fly["to"] as Vector3, f)
	camera.look_at(ground_fly["look"] as Vector3, Vector3.UP)
	if float(ground_fly["t"]) >= float(ground_fly["dur"]):
		var arrived_name := str(ground_fly.get("name", ""))
		ground_fly = {}
		var basis := camera.transform.basis
		cam_yaw = basis.get_euler().y
		cam_pitch = basis.get_euler().x
		print("GROUND flight arrived; state=", _playtester_state())
		if arrived_name != "":
			_announce_arrival("Your eye: " + arrived_name + " — nearest named ground: " + _nearest_room_name(camera.position) + ".")
			# The ground the visitor just arrived at speaks for itself.
			if library != null:
				library.play_vantage(arrived_name)


# ------------------------------------------------- board fold + control log

## The board's two serves (R-11, run 04): full at first, one line
## after the handover; H or a click on the line brings the full board
## back. The screen a playtester reads each step carries the board's
## text, so the fold is the served-text fix as well as a calmer HUD.
func _set_board(expanded: bool) -> void:
	board_expanded = expanded
	if board_full_box != null:
		board_full_box.visible = expanded
	if board_line_btn != null:
		board_line_btn.visible = not expanded


## Every named control the visitor can fire notes itself here, so a
## playtest run's log can say what actually fired — the ground truth
## behind the R-10 strike standard (a cold player fires a named
## control unaided).
func _note_control(control_name: String) -> void:
	controls_fired[control_name] = int(controls_fired.get(control_name, 0)) + 1


# ------------------------------------------------- ground test

## Driven proof for docs/GROUND-CONTROL.md: --ground-test parks the
## camera over Warfield Ridge looking at the Plum Run valley, saves a
## BEFORE frame, then sends a real left-click InputEvent through the
## input path (Input.parse_input_event) at the screen position of a
## point in the valley below the Wheatfield. The ground verb resolves
## and flies; on arrival an AFTER frame is saved and the state printed.
func _setup_ground_test() -> void:
	playing = false
	if "lrt" in OS.get_cmdline_user_args():
		# The delta ruling's named case: a click on Little Round Top
		# itself must resolve to the crest vantage.
		ground_test_point = latlon_to_world(39.7905, -77.2375)  # LRT's western slope
		var start2 := latlon_to_world(39.7983, -77.2558) + Vector3(0, 90, 0)
		camera.position = start2
		camera.look_at(ground_test_point + Vector3(0, 2, 0), Vector3.UP)
		print("GROUND-TEST staged (lrt): cam=", camera.position, " click point=", ground_test_point)
		return
	ground_test_point = latlon_to_world(39.7985, -77.2405)  # Plum Run, below the Wheatfield's east edge
	var start := latlon_to_world(39.7983, -77.2558) + Vector3(0, 90, 0)
	camera.position = start
	camera.look_at(ground_test_point + Vector3(0, 2, 0), Vector3.UP)
	print("GROUND-TEST staged: cam=", camera.position, " click point=", ground_test_point)


func _ground_test_step(delta: float) -> void:
	ground_test_frames += 1
	if ground_test_frames == 2:
		# 17:30: the Wheatfield / Plum Run fight is fully developed, so
		# the frames show the ground the click is about.
		sim_minutes = 16.0 * 60.0 + 30.0 if "lrt" in OS.get_cmdline_user_args() else 17.0 * 60.0 + 30.0
		_update_sun()
	_update_units(0.0)
	if not ground_fly.is_empty():
		_ground_fly_step(delta)
	match ground_test_stage:
		0:
			if ground_test_frames >= 30:
				var img := get_viewport().get_texture().get_image()
				img.save_png("user://ground-lrt-before.png" if "lrt" in OS.get_cmdline_user_args() else "user://ground-before.png")
				print("GROUND-TEST before frame saved; adapter=", RenderingServer.get_video_adapter_name())
				var sp := camera.unproject_position(ground_test_point)
				var ev := InputEventMouseButton.new()
				ev.button_index = MOUSE_BUTTON_LEFT
				ev.pressed = true
				ev.position = sp
				print("GROUND-TEST dispatching click at screen ", sp)
				Input.parse_input_event(ev)
				ground_test_stage = 1
				ground_test_frames = 0
		1:
			if ground_fly.is_empty() and ground_test_frames > 10:
				ground_test_stage = 2
				ground_test_frames = 0
			elif ground_test_frames > 600:
				print("GROUND-TEST FAIL: flight never completed")
				get_tree().quit()
		2:
			if ground_test_frames >= 20:
				var img2 := get_viewport().get_texture().get_image()
				img2.save_png("user://ground-lrt-after.png" if "lrt" in OS.get_cmdline_user_args() else "user://ground-after.png")
				print("GROUND-TEST after frame saved; cam=", camera.position)
				print("GROUND-TEST state=", _playtester_state())
				get_tree().quit()


# ------------------------------------------------- playtester state hook

## Hidden state for the playtester addon (its state() contract: "for
## you and the report — the agent never sees it"). Registered only
## when the Playtester autoload is present (playtest trial copies);
## in the shipped build this is a no-op. It puts the camera's
## position, tile address and the fired-controls log into the run's
## record, so arrival at Little Round Top is evidenced in the log —
## position and address — not inferred from a picture.
func _register_playtester_state() -> void:
	var pt := get_node_or_null("/root/Playtester")
	if pt != null and pt.has_method("state"):
		pt.call("state", _playtester_state)


## The camera's quadtree tile address — the same computation as
## tools/build_tiles.py tile_path(), over world coordinates.
func _tile_address(p: Vector3) -> String:
	var x := p.x + size_x * 0.5
	var z := p.z + size_z * 0.5
	var side := maxf(size_x, size_z)
	var digits := ""
	var x0 := 0.0
	var z0 := 0.0
	var s := side
	for i in 5:
		s /= 2.0
		var east := x >= x0 + s
		var south := z >= z0 + s
		digits += str((2 if south else 0) + (1 if east else 0))
		if east:
			x0 += s
		if south:
			z0 += s
	return "gb/q" + digits


func _playtester_state() -> Dictionary:
	var lrt := latlon_to_world(39.7920, -77.2364)
	var dist := Vector2(camera.position.x - lrt.x, camera.position.z - lrt.z).length()
	var tile := _tile_address(camera.position)
	var ll := world_to_latlon(camera.position)
	var nearest := ""
	var nearest_d := 1.0e9
	for r in tile_rooms:
		var rp := latlon_to_world(float(r["lat"]), float(r["lon"]))
		var d := Vector2(camera.position.x - rp.x, camera.position.z - rp.z).length()
		if d < nearest_d:
			nearest_d = d
			nearest = str(r["address"])
	return {
		"cam": [snappedf(camera.position.x, 0.1), snappedf(camera.position.y, 0.1), snappedf(camera.position.z, 0.1)],
		"cam_latlon": [snappedf(ll.x, 5), snappedf(ll.y, 5)],
		"cam_tile": tile,
		"dist_lrt_m": snappedf(dist, 0.1),
		"at_lrt": dist <= 500.0 or tile == "gb/q21212",
		"nearest_room": nearest,
		"clock": _clock_str(sim_minutes),
		"board": "full" if board_expanded else "one-line",
		"controls_fired": controls_fired.duplicate(),
		"mouse_mode": "captured" if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED else "visible",
	}
