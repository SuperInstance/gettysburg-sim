extends CanvasLayer
## The opening, version 1: three shots, played by the game's own camera,
## with the recorded lines s1-ground, s2-problem and s4-decision.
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
##     clip was made from, read out of narrator/assets/manifest.json;
##   - "browsers block sound until a click" — the camera moves SILENTLY
##     from the first frame and a "Click for sound" hint stays up until
##     the browser lets the sound out;
##   - "skip button and the Escape key work at once" — both end the
##     opening on the same frame;
##   - "reduced motion" — still views with fades instead of a glide;
##   - "shown once per visitor" — a flag in user://, and a
##     "Play opening again" button afterwards.

signal finished

var main: Node = null
var shots: Array = []
var index := 0
var elapsed := 0.0
var shot_len := 0.0
var active := false
var sound_allowed := false
var reduced_motion := false
var fade := 0.0

var _caption: Label
var _skip: Button
var _sound_hint: Label
var _replay: Button
var _fade_rect: ColorRect
var _player: AudioStreamPlayer
var _manifest: Dictionary = {}
var _seen_path := "user://opening_seen.txt"
var was_replay := false


func _ready() -> void:
	layer = 10
	var rm: bool = _prefers_reduced_motion()
	reduced_motion = rm
	print("OPENING reduced_motion=", str(reduced_motion), " typeof=", typeof(reduced_motion))
	_build_ui()
	_player = AudioStreamPlayer.new()
	_player.bus = "Master"
	add_child(_player)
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

	_caption = Label.new()
	_caption.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	# The caption keeps clear of the narrator panel on the lower left:
	# two blocks of text on top of each other is two unreadable blocks.
	_caption.offset_left = 470
	_caption.offset_right = -20
	_caption.offset_top = -300
	_caption.offset_bottom = -132
	# A long line of speech must GROW UPWARD from the bottom of the
	# screen, not run off the bottom of it.
	_caption.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_caption.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_caption.add_theme_font_size_override("font_size", 18)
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
	_skip.offset_top = -86
	_skip.offset_bottom = -48
	_skip.pressed.connect(skip)
	add_child(_skip)

	_sound_hint = Label.new()
	_sound_hint.text = "Click for sound"
	_sound_hint.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_sound_hint.offset_left = -170
	_sound_hint.offset_right = -12
	_sound_hint.offset_top = -122
	_sound_hint.offset_bottom = -100
	_sound_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sound_hint.add_theme_font_size_override("font_size", 13)
	_sound_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_sound_hint.add_theme_constant_override("outline_size", 8)
	add_child(_sound_hint)

	_replay = Button.new()
	_replay.text = "Play opening again"
	_replay.focus_mode = Control.FOCUS_NONE
	_replay.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_replay.offset_left = -170
	_replay.offset_right = -12
	_replay.offset_bottom = -12
	_replay.offset_top = -44
	_replay.pressed.connect(func() -> void: start(true))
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


## Has this visitor been here before? The opening is shown once.
func has_been_seen() -> bool:
	return FileAccess.file_exists(_seen_path)


## After a first visit, the button that lets the visitor play it again.
func show_replay_button() -> void:
	_replay.visible = true


func _mark_seen() -> void:
	var f := FileAccess.open(_seen_path, FileAccess.WRITE)
	if f:
		f.store_string("seen\n")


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
	_caption.text = _line_text(str(shot.get("id", "")))
	var stream: AudioStream = _line_stream(str(shot.get("id", "")))
	shot_len = 0.0
	if stream != null:
		shot_len = stream.get_length()
		_player.stream = stream
	if shot_len <= 0.0:
		shot_len = float(shot.get("fallback_len", 12.0))
	elapsed = 0.0
	if sound_allowed and stream != null:
		_player.play()
	print("OPENING shot ", index + 1, "/", shots.size(), " — ", str(shot.get("id", "")), " ", "%.1f s" % shot_len,
		" | reduced_motion=", ("yes" if reduced_motion else "no"),
		" | cam=", _cam_pos(), " | to=", _vec_str(shot.get("to", Vector3.ZERO)))


## Where the camera actually is, and where this shot wants it. Printed
## so a shot can be tuned from the log instead of from a guess.
func _cam_pos() -> String:
	if main == null or main.camera == null:
		return "none"
	return _vec_str(main.camera.position)


func _vec_str(v: Vector3) -> String:
	return "%.0f,%.0f,%.0f" % [v.x, v.y, v.z]


## Called by the game every frame; the cutscene owns the camera while it
## runs.
func step(delta: float) -> void:
	if not active:
		return
	elapsed += delta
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
	if elapsed >= shot_len:
		_next_shot()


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
		var shot: Dictionary = shots[index]
		var stream: AudioStream = _line_stream(str(shot.get("id", "")))
		if stream != null:
			_player.stream = stream
			# The clip starts where the shot already is, so the voice
			# ends with the picture instead of trailing behind it.
			_player.play(clampf(elapsed, 0.0, maxf(shot_len - 0.05, 0.0)))
	if is_escape:
		skip()
