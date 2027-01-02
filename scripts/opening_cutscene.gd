extends CanvasLayer
## The opening, version 1: three shots, played by the game's own camera,
## with the recorded lines s1-ground, s2-problem and s7-decision-closing.
##
## Built in code on purpose. No new files, no new downloads, nothing to
## slow the first load: the shots are the game's own battlefield, the
## camera paths start from the game's own places, and the audio is the
## three clips already in narrator/assets/.
##
## The plan's rules, and how each is kept:
##   - "each shot lasts as long as its voice line" — the length is READ
##     from the clip at run time, never guessed from a table;
##   - "captions always on" — the caption comes from the same text the
##     clip was made from, read out of narrator/assets/manifest.json,
##     split into short pieces and timed to the shot's own clock;
##   - "browsers block sound until a click" — the camera moves SILENTLY
##     from the first frame and a "Click for sound" hint stays up until
##     the browser lets the sound out;
##   - "skip button and the Escape key work at once" — both end the
##     opening on the same frame;
##   - "reduced motion" — still views with fades instead of a glide;
##   - "shown once per visitor" — a flag in user://, and a
##     "Play opening again" button afterwards.
##
## The shots carry the game's own clock. Each shot sets the hour it
## happens at — 15:30 for the ground, 16:00 for the armies, 18:28 for
## the decision, where the line says the time stops and the clock is
## frozen for the length of the shot. The game puts the clock back
## where the visitor left it when the opening ends.

signal finished
signal replay_requested

## The browser's own flag, so a reload does not replay the opening.
const SEEN_KEY := "gettysburg_opening_seen_v1"

## The music bed under the opening. It sits well below the voice and
## ducks further while a line is speaking, so it never covers a word.
## The bed is AI-generated too (MiniMax music, plan allowance).
const MUSIC_PATH := "res://assets/audio/battlefield-bed--minimax.mp3"
const MUSIC_DB := -12.0
const MUSIC_DUCK_DB := -17.0

var main: Node = null
var shots: Array = []
var index := 0
var elapsed := 0.0
var shot_len := 0.0
var active := false
var sound_allowed := false
var reduced_motion := false
var fade := 0.0
var was_replay := false
var clock_frozen := false

var _caption: Label
var _skip: Button
var _sound_hint: Label
var _replay: Button
var _fade_rect: ColorRect
var _player: AudioStreamPlayer
var _music: AudioStreamPlayer
var _manifest: Dictionary = {}
var _seen_path := "user://opening_seen.txt"

# The shot's own clock. A slow browser must not stretch a shot, so the
# shot is timed from the AUDIO's position when the browser lets the
# sound out, and from real time when it does not.
var _shot_started_ms := 0
var _audio_running := false
var _pieces: Array = []
var _piece_index := -1

## A picture of the opening, for the record: the frame where the caption
## names a place, saved with that place's label on screen. Off by default;
## the game sets it with --opening-capture=<text> (+ for a space).
var capture_on := ""
var capture_dir := ""
var _capture_pending := false
var _capture_done := false


func _ready() -> void:
	layer = 10
	var rm: bool = _prefers_reduced_motion()
	reduced_motion = rm
	print("OPENING reduced_motion=", str(reduced_motion), " typeof=", typeof(reduced_motion))
	_build_ui()
	_apply_caption_metrics()
	get_viewport().size_changed.connect(_apply_caption_metrics)
	_player = AudioStreamPlayer.new()
	_player.bus = "Master"
	add_child(_player)
	_music = AudioStreamPlayer.new()
	_music.bus = "Master"
	_music.volume_db = MUSIC_DB
	add_child(_music)
	if ResourceLoader.exists(MUSIC_PATH):
		_music.stream = load(MUSIC_PATH)
	_manifest = _load_manifest()


func _load_manifest() -> Dictionary:
	var f := FileAccess.open("res://narrator/assets/manifest.json", FileAccess.READ)
	if f == null:
		return {}
	var d: Variant = JSON.parse_string(f.get_as_text())
	return d if d is Dictionary else {}


## The caption text for a line id, from the same manifest the clip was
## recorded from. One text, two uses: the voice and the caption.
func _line_text(id: String) -> String:
	for l in (_manifest.get("lines", []) as Array):
		if l is Dictionary and str(l.get("id", "")) == id:
			return str(l.get("text", ""))
	return ""


func _line_stream(id: String) -> AudioStream:
	for l in (_manifest.get("lines", []) as Array):
		if l is Dictionary and str(l.get("id", "")) == id:
			var file := str(l.get("file", ""))
			if file != "":
				var path := "res://narrator/assets/" + file
				if ResourceLoader.exists(path):
					return load(path)
	return null


func _build_ui() -> void:
	_fade_rect = ColorRect.new()
	_fade_rect.color = Color(0, 0, 0, 0)
	_fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fade_rect)

	# The caption is centred on the picture, and it is a full-width
	# box: the game's panels are hidden while the opening plays, so
	# there is nothing to dodge, and a narrow box on a small screen
	# is a caption nobody can read.
	_caption = Label.new()
	_caption.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_caption.offset_left = 40
	_caption.offset_right = -40
	_caption.offset_top = -212
	_caption.offset_bottom = -112
	_caption.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_caption.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_caption.add_theme_font_size_override("font_size", 20)
	_caption.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_caption.add_theme_constant_override("outline_size", 10)
	_caption.text = ""
	add_child(_caption)

	# The controls live at the bottom right: the orders board owns the
	# top right, the narrator panel owns the bottom left, and the bottom
	# right is the one corner nobody else is using.
	_skip = Button.new()
	_skip.text = "Skip opening (Esc)"
	_skip.focus_mode = Control.FOCUS_NONE
	_skip.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_skip.offset_left = -170
	_skip.offset_right = -12
	_skip.offset_top = -72
	_skip.offset_bottom = -36
	_skip.pressed.connect(skip)
	# Hidden until an opening actually starts: a visitor who has been
	# here before gets the "Play opening again" button and nothing else.
	_skip.visible = false
	add_child(_skip)

	_sound_hint = Label.new()
	_sound_hint.text = "Click for sound"
	_sound_hint.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_sound_hint.offset_left = -170
	_sound_hint.offset_right = -12
	_sound_hint.offset_top = -102
	_sound_hint.offset_bottom = -80
	_sound_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sound_hint.add_theme_font_size_override("font_size", 13)
	_sound_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_sound_hint.add_theme_constant_override("outline_size", 8)
	_sound_hint.visible = false
	add_child(_sound_hint)

	_replay = Button.new()
	_replay.text = "Play opening again"
	_replay.focus_mode = Control.FOCUS_NONE
	_replay.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_replay.offset_left = -170
	_replay.offset_right = -12
	_replay.offset_bottom = -6
	_replay.offset_top = -30
	_replay.pressed.connect(_on_replay_pressed)
	_replay.visible = false
	add_child(_replay)


## A browser's prefers-reduced-motion, asked of the page itself.
func _prefers_reduced_motion() -> bool:
	if not OS.has_feature("web"):
		return false
	# A static call, and a definite boolean on the JavaScript side: a
	# null back from the bridge is NOT the same as "no preference".
	var res = JavaScriptBridge.eval(
		"(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) ? true : false",
		true)
	print("OPENING reduced-motion probe -> ", res, " typeof=", typeof(res))
	# The bridge hands a JavaScript boolean back as an int (0 or 1), so
	# both spellings have to be understood: a null or a false means
	# "no preference", a 1 or a true means "give me stills".
	if res is bool:
		return res
	if res is int or res is float:
		return res != 0
	return false


## Has this visitor been here before? The opening is shown once. In a
## browser the flag lives in the page's own localStorage, so a reload
## does not replay the opening; the user:// file is the fallback for a
## desktop build.
func has_been_seen() -> bool:
	if _web_flag_set():
		return true
	return FileAccess.file_exists(_seen_path)


## The browser's own flag, read and written through the JavaScript
## bridge. A null back from the bridge means "no flag", never "yes".
func _web_flag_set() -> bool:
	if not OS.has_feature("web"):
		return false
	var res = JavaScriptBridge.eval(
		"(() => { try { return window.localStorage.getItem('" + SEEN_KEY + "') ? '1' : ''; } catch (e) { return ''; } })()",
		true)
	return str(res) == "1"


func _mark_seen() -> void:
	var f := FileAccess.open(_seen_path, FileAccess.WRITE)
	if f:
		f.store_string("seen\n")
	if OS.has_feature("web"):
		JavaScriptBridge.eval(
			"(() => { try { window.localStorage.setItem('" + SEEN_KEY + "', '1'); } catch (e) {} })()",
			true)


## After a first visit, the button that lets the visitor play it again.
func show_replay_button() -> void:
	_replay.visible = true


## The replay button: the game has to know the opening is running
## again, or nothing will step the shot clock.
func _on_replay_pressed() -> void:
	replay_requested.emit()
	start(true)


## Start the opening. Called by the game on the first visit, and by the
## "Play opening again" button afterwards.
func start(replay := false) -> void:
	if shots.is_empty():
		return
	was_replay = replay
	active = true
	index = 0
	elapsed = 0.0
	fade = 0.0
	sound_allowed = false
	_skip.visible = true
	_sound_hint.visible = true
	_replay.visible = false
	_fade_rect.color = Color(0, 0, 0, 0)
	_enter_shot()


func _enter_shot() -> void:
	var shot: Dictionary = shots[index]
	var id := str(shot.get("id", ""))
	var stream: AudioStream = _line_stream(id)
	shot_len = 0.0
	if stream != null:
		shot_len = stream.get_length()
		_player.stream = stream
	if shot_len <= 0.0:
		shot_len = float(shot.get("fallback_len", 12.0))
	# The camera path: a shot may be fixed, or it may be computed from
	# the score itself (behind a column, at the minute it marches).
	_setup_camera(shot)
	# The clock: the hour this shot happens at, and whether it moves.
	clock_frozen = bool(shot.get("freeze_clock", false))
	if main != null:
		# The game owns the clock while the opening plays. A shot that
		# says the time stops has to tell the game to stop it, or the
		# clock runs on under the line that says it does not.
		main.opening_clock_frozen = clock_frozen
	var at_minutes := float(shot.get("at_minutes", 0.0))
	if main != null and at_minutes > 0.0:
		main.set_opening_clock(at_minutes)
	elapsed = 0.0
	_audio_running = false
	_shot_started_ms = Time.get_ticks_msec()
	_pieces = _split_caption(_line_text(id))
	_piece_index = -1
	_caption.text = ""
	if sound_allowed and stream != null:
		_player.stream = stream
		_player.play(0.0)
		_audio_running = true
	print("OPENING shot ", index + 1, "/", shots.size(), " — ", id, " ", "%.1f s" % shot_len,
		" | clock=", _fmt_clock(at_minutes), (" frozen" if clock_frozen else ""),
		" | reduced_motion=", ("yes" if reduced_motion else "no"),
		" | cam=", _cam_pos(), " | to=", _vec_str(shot.get("to", Vector3.ZERO)),
		" | look=", _vec_str(shot.get("look", Vector3.ZERO)),
		(" | col=" + _vec_str(shot["column"])) if shot.has("column") else "")


## A shot that follows a column: the camera goes behind it, from the
## score's own interpolation of where that column is at that minute.
func _setup_camera(shot: Dictionary) -> void:
	var slug := str(shot.get("behind_unit", ""))
	if slug == "" or main == null:
		return
	var st: Dictionary = main.unit_state_at(slug, float(shot.get("at_minutes", 0.0)))
	if st.is_empty():
		return
	var p: Vector3 = st["pos"]
	var az := deg_to_rad(float(st["facing"]))
	var dir := Vector3(sin(az), 0.0, -cos(az))
	shot["from"] = p - dir * 195.0 + Vector3(0, 80, 0)
	shot["to"] = p - dir * 115.0 + Vector3(0, 34, 0)
	shot["look_from"] = p + Vector3(0, 7, 0)
	shot["look"] = p + Vector3(0, 2, 0)
	shot["column"] = p


## The shot's own clock: the audio's position when the sound is out,
## real time when it is not. A slow browser must not stretch a shot.
func _now() -> float:
	if _audio_running and _player != null and _player.playing:
		return minf(_player.get_playback_position(), shot_len)
	return float(Time.get_ticks_msec() - _shot_started_ms) / 1000.0


## Called by the game every frame; the cutscene owns the camera while it
## runs.
func step(delta: float) -> void:
	# The bed ducks while a line is speaking: the voice is the point.
	if _music != null and _music.playing:
		var talking: bool = _audio_running and _player != null and _player.playing
		_music.volume_db = MUSIC_DUCK_DB if talking else MUSIC_DB
	if not active:
		return
	if _capture_pending:
		# The frame after the caption changed: the framebuffer now holds
		# the new caption and the label it turned on.
		_capture_pending = false
		_capture_done = true
		var img := get_viewport().get_texture().get_image()
		var safe := capture_on.to_lower().replace(" ", "_").replace("'", "")
		var out := capture_dir.path_join("opening-%s.png" % safe)
		img.save_png(out)
		print("OPENING captured ", out, " caption=", _caption.text, " size=", img.get_size())
	elapsed = _now()
	if fade > 0.0:
		# A soft cut: the picture is black at the change of shot and
		# comes back up over the next fraction of a second.
		fade = maxf(0.0, fade - delta)
		_fade_rect.color = Color(0, 0, 0, 0.9 * (fade / 0.45))
	var shot: Dictionary = shots[index]
	var t: float = clampf(elapsed / maxf(shot_len, 0.001), 0.0, 1.0)
	if reduced_motion:
		# Still views with fades: the shot's own framing, held.
		_camera_to(shot)
	else:
		var e: float = t * t * (3.0 - 2.0 * t)
		_camera_at(shot, e)
	_update_caption()
	if main != null:
		# The place the voice is naming has to be readable, and a
		# world-space label a kilometre away is two pixels tall.
		main.scale_place_labels(22.0)
	if elapsed >= shot_len:
		_next_shot()


## The caption is cut into short pieces and shown one at a time, each
## piece timed to the shot's own clock by its share of the words.
func _update_caption() -> void:
	if _pieces.is_empty():
		return
	var i := 0
	while i < _pieces.size() and float(_pieces[i]["end"]) <= elapsed:
		i += 1
	if i == _piece_index:
		return
	_piece_index = i
	_caption.text = str(_pieces[i]["text"]) if i < _pieces.size() else ""
	if capture_on != "" and capture_dir != "" and not _capture_done and _caption.text.find(capture_on) >= 0:
		# One frame later, so the framebuffer holds this caption and the
		# label it turned on.
		_capture_pending = true
	_show_named_places(_caption.text)


## The game's own place label for the ground the voice is naming at
## this moment: the label for the place being named, and only that one.
func _show_named_places(text: String) -> void:
	if main == null:
		return
	var names: Array = []
	for nm in main.place_label_names():
		if nm != "" and text.to_lower().find(str(nm).to_lower()) >= 0:
			names.append(nm)
	main.show_place_labels(names)
	if names.size() > 0:
		print("OPENING place labels: ", names)


## The caption is scaled to the window: a fixed size fills a small
## screen and vanishes on a large one. It stays in the bottom fifth.
func _apply_caption_metrics() -> void:
	if _caption == null:
		return
	var vp := get_viewport().get_visible_rect().size
	var w := maxf(vp.x, 320.0)
	var h := maxf(vp.y, 240.0)
	_caption.add_theme_font_size_override("font_size", clampi(int(round(h / 48.0)), 12, 30))
	_caption.offset_left = int(round(w * 0.04))
	_caption.offset_right = -int(round(w * 0.04))
	_caption.offset_top = -int(round(h * 0.20))
	_caption.offset_bottom = -int(round(h * 0.045))


## One text, cut into pieces that can be read while they are spoken.
func _split_caption(text: String, max_chars := 84) -> Array:
	var clean := text.strip_edges()
	if clean.is_empty():
		return []
	var chunks: Array = []
	for sentence in clean.split(". "):
		var s := sentence.strip_edges()
		if s.is_empty():
			continue
		if not s.ends_with("."):
			s += "."
		if s.length() <= max_chars:
			chunks.append(s)
			continue
		# Too long for one card: cut it at the punctuation a reader
		# expects a pause at, not in the middle of a phrase.
		var clauses: Array = []
		var cur := ""
		for w in s.split(" ", false):
			if cur.is_empty():
				cur = w
			else:
				cur += " " + w
			if cur.ends_with(",") or cur.ends_with(";") or cur.ends_with("—"):
				clauses.append(cur)
				cur = ""
		if not cur.is_empty():
			clauses.append(cur)
		var card := ""
		for cl in clauses:
			if card.is_empty():
				card = cl
			elif (card + " " + cl).length() <= max_chars:
				card += " " + cl
			else:
				chunks.append(card)
				card = cl
		if not card.is_empty():
			chunks.append(card)
	var total := 0
	for c in chunks:
		total += str(c).length()
	var out: Array = []
	var acc := 0
	for c in chunks:
		var t0 := shot_len * float(acc) / float(maxi(total, 1))
		acc += str(c).length()
		var t1 := shot_len * float(acc) / float(maxi(total, 1))
		out.append({"text": c, "start": t0, "end": t1})
	return out


func _next_shot() -> void:
	index += 1
	if index >= shots.size():
		_finish()
		return
	elapsed = 0.0
	fade = 0.45
	_fade_rect.color = Color(0, 0, 0, 0.9)
	_enter_shot()


func _camera_at(shot: Dictionary, e: float) -> void:
	var cam: Camera3D = main.camera
	if cam == null:
		return
	var from: Vector3 = shot.get("from", Vector3.ZERO)
	var to: Vector3 = shot.get("to", from)
	var look_from: Vector3 = shot.get("look_from", shot.get("look", to))
	var look_to: Vector3 = shot.get("look", look_from)
	cam.position = from.lerp(to, e)
	cam.look_at(look_from.lerp(look_to, e), Vector3.UP)


func _camera_to(shot: Dictionary) -> void:
	var cam: Camera3D = main.camera
	if cam == null:
		return
	cam.position = shot.get("to", Vector3.ZERO)
	cam.look_at(shot.get("look", cam.position), Vector3.UP)


func _finish() -> void:
	active = false
	_player.stop()
	_audio_running = false
	if _music != null:
		_music.stop()
	_caption.text = ""
	_skip.visible = false
	_sound_hint.visible = false
	_replay.visible = true
	_mark_seen()
	print("OPENING finished — control returned to the visitor")
	finished.emit()


## Skip and the Escape key are the same action, on the same frame.
func skip() -> void:
	if not active:
		return
	print("OPENING skipped by the visitor")
	_finish()


func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	var pressed := false
	var is_escape := false
	if event is InputEventKey and event.pressed and not event.echo:
		pressed = true
		is_escape = event.keycode == KEY_ESCAPE
	elif event is InputEventMouseButton and event.pressed:
		pressed = true
	if not pressed:
		return
	if not sound_allowed:
		# The first click is what a browser wants before it lets the
		# sound out. It does not skip; it only opens the gate.
		sound_allowed = true
		_sound_hint.visible = false
		# The bed starts with the sound, not before it: a browser
		# will not let either out until the visitor clicks.
		if _music != null and _music.stream != null and not _music.playing:
			_music.play(0.0)
		var shot: Dictionary = shots[index]
		var stream: AudioStream = _line_stream(str(shot.get("id", "")))
		if stream != null:
			_player.stream = stream
			# The clip starts where the shot already is, so the voice
			# ends with the picture instead of trailing behind it.
			_player.play(clampf(elapsed, 0.0, maxf(shot_len - 0.05, 0.0)))
			_audio_running = true
	if is_escape:
		skip()


## Where the camera actually is, and where this shot wants it. Printed
## so a shot can be tuned from the log instead of from a guess.
func _cam_pos() -> String:
	if main == null or main.camera == null:
		return "none"
	return _vec_str(main.camera.position)


func _vec_str(v: Vector3) -> String:
	return "%.0f,%.0f,%.0f" % [v.x, v.y, v.z]


func _fmt_clock(minutes: float) -> String:
	var m := int(round(minutes))
	return "%02d:%02d" % [int(m / 60.0), m % 60]
