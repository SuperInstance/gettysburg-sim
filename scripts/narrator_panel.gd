## The Narrator in the visit (docs/NARRATOR-IN-VISIT.md).
##
## One affordance: a headquarters panel at the lower left of the
## scene where the visitor asks the Narrator without leaving the
## visit. (Lower left, not under the orders board: the board's card
## is taller than the space beneath it, and the two cards overlapped
## there in the first driven run — see docs/NARRATOR-IN-VISIT.md.) It talks to the same narrator service the station page
## uses (POST /ask on :8101 — same seat, same context packs, same
## referee, same per-visitor canon); there is no second narrator.
## The answer is shown in-scene with its sources and its receipt,
## and the spoken reply (voice.py's order: asset -> bridge ->
## Piper) plays in-scene when the service returns one.
##
## Endpoint: http://127.0.0.1:8101 by default — the authoritative
## deployment is the Thor-side scene (APPLICATION.md §10.11), where
## the service is local. Set NARRATOR_URL in the environment to
## point the panel at another host (for example a LAN address such as
## http://192.168.1.50:8101, for a build running elsewhere on the LAN).
extends PanelContainer

## The web port (Cloudflare) replaces the Thor-side :8101 service with the
## narrator Worker; a browser build cannot reach 127.0.0.1 from an https
## page, so the web export must ship this constant pointed at the Worker
## origin. Fill in the real workers.dev subdomain (or cocapn.ai hostname)
## at deploy time and RE-EXPORT before publishing the pck.
##
## The origin is a DEPLOYMENT SETTING, not a fact about this code: it names
## a host that only the deployer knows and that changes when the service
## moves. It is read from the NARRATOR_URL environment variable first, then
## from this constant, which is deliberately left empty so that a build
## shipped without a configured endpoint says so plainly instead of
## pointing at somebody else's deployment.
##
## To publish the web port, export with the endpoint configured, e.g.
##     NARRATOR_URL=https://<your-subdomain>.workers.dev <export command>
## and the panel uses that. The source of record is untouched.
const DEFAULT_BASE := ""

## Button labels are short; the question sent is the full text.
## Each preset was put to the live service before it was shipped
## here, and answered from the record (see docs/NARRATOR-IN-VISIT.md).
## The third column is the library line that answers the preset. When
## that line has a recording, the preset is answered from the library
## and no service is asked.
const PRESETS := [
	["Why did Vincent have to hurry?",
		"Why did Vincent's brigade have to hurry to Little Round Top?",
		"t06-timeline-vincent-little-round-top"],
	["What can be seen from Little Round Top?",
		"What can be seen from Little Round Top at this hour?",
		"h01-lrt-terrain"],
	["Where do the sources disagree?",
		"Where do the sources disagree about this afternoon?",
		"t08-controversy-longstreet"],
]

var _base := DEFAULT_BASE
var _visitor := ""
var _last_question := ""

## The scene's voice bus and the library player. The scene sets them
## before the panel is added to the tree; a panel used on its own makes
## its own bus.
var voice_bus: Node = null
var library: Node = null

## How many questions the visitor has put to the service. A preset
## answered from the library does not count: no service call was made.
var questions_asked := 0
var _voice_playing := false

var _ask_http: HTTPRequest
var _voice_http: HTTPRequest
var _player: AudioStreamPlayer
var _tab: Button

var _field: LineEdit
var _ask_btn: Button
var _preset_btns: Array[Button] = []
var _status: Label
var _answer: Label
var _sources: Label
var _receipt: Label
var _voice_line: Label
var _voice_desc := ""
var _voice_url := ""
var _busy := false


func _ready() -> void:
	if voice_bus == null:
		voice_bus = preload("res://scripts/voice_bus.gd").new()
		add_child(voice_bus)
	if not voice_bus.is_connected("line_finished", _on_voice_finished):
		voice_bus.connect("line_finished", _on_voice_finished)
	var env_base := OS.get_environment("NARRATOR_URL").strip_edges()
	if env_base != "":
		_base = env_base
	_visitor = _load_visitor()
	_build_ui()
	if _base == "":
		# No endpoint was configured for this build. Say so plainly and
		# refuse to ask, rather than issuing a request against a relative
		# URL and reporting a confusing network error.
		print("NARRATOR-PANEL: no service address configured. Set NARRATOR_URL "
			+ "in the environment, or export with DEFAULT_BASE set, before using the panel.")
		_status.text = "The Narrator's service address is not configured for this build."
		_ask_btn.disabled = true
		for b in _preset_btns:
			b.disabled = true
		return
	print("NARRATOR-PANEL ready: visitor ", _visitor, ", service ", _base)


func _load_visitor() -> String:
	# Per-visitor canon (§10.4) applies in-scene exactly as it does
	# on the station: one persistent visitor id per machine, kept in
	# user:// so the canon grows across visits.
	var path := "user://narrator_visitor.txt"
	if FileAccess.file_exists(path):
		var f := FileAccess.open(path, FileAccess.READ)
		if f:
			var v := f.get_as_text().strip_edges()
			if v != "":
				return v
	var v := "scene-%08x" % (randi() % 0xffffffff)
	var f2 := FileAccess.open(path, FileAccess.WRITE)
	if f2:
		f2.store_string(v)
	return v


func _build_ui() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_left = 12
	offset_right = 452
	offset_top = -436
	offset_bottom = -12

	var v := VBoxContainer.new()
	add_child(v)

	var title_row := HBoxContainer.new()
	v.add_child(title_row)
	var title := Label.new()
	title.text = "ASK THE NARRATOR"
	title.add_theme_font_size_override("font_size", 16)
	title_row.add_child(title)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_row.add_child(spacer)
	var hide_btn := Button.new()
	hide_btn.text = "Hide"
	hide_btn.focus_mode = Control.FOCUS_NONE
	hide_btn.pressed.connect(_hide_panel)
	title_row.add_child(hide_btn)

	var sub := Label.new()
	sub.text = "He answers from the record, and speaks his reply aloud. Your canon grows with every question."
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.custom_minimum_size = Vector2(424, 0)
	sub.add_theme_font_size_override("font_size", 11)
	v.add_child(sub)

	for spec in PRESETS:
		var b := Button.new()
		b.text = spec[0]
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_on_preset.bind(str(spec[2]), str(spec[1])))
		v.add_child(b)
		_preset_btns.append(b)

	var ask_row := HBoxContainer.new()
	v.add_child(ask_row)
	_field = LineEdit.new()
	_field.placeholder_text = "Type a question for the Narrator…"
	_field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_field.text_submitted.connect(_ask)
	ask_row.add_child(_field)
	_ask_btn = Button.new()
	_ask_btn.text = "Ask"
	_ask_btn.pressed.connect(func() -> void: _ask(_field.text))
	ask_row.add_child(_ask_btn)

	_status = Label.new()
	_status.text = "Ready — the Narrator is in the scene."
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.custom_minimum_size = Vector2(424, 0)
	_status.add_theme_font_size_override("font_size", 11)
	v.add_child(_status)

	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(424, 96)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	_answer = Label.new()
	_answer.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_answer.custom_minimum_size = Vector2(404, 0)
	_answer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_answer.add_theme_font_size_override("font_size", 13)
	scroll.add_child(_answer)

	_sources = Label.new()
	_sources.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sources.custom_minimum_size = Vector2(424, 0)
	_sources.add_theme_font_size_override("font_size", 11)
	v.add_child(_sources)

	_receipt = Label.new()
	_receipt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_receipt.custom_minimum_size = Vector2(424, 0)
	_receipt.add_theme_font_size_override("font_size", 11)
	v.add_child(_receipt)

	_voice_line = Label.new()
	_voice_line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_voice_line.custom_minimum_size = Vector2(424, 0)
	_voice_line.add_theme_font_size_override("font_size", 11)
	v.add_child(_voice_line)

	# The credit: the voice the visitor hears is a machine's voice.
	var _credit := Label.new()
	_credit.text = "AI-generated voice and music."
	_credit.add_theme_font_size_override("font_size", 10)
	v.add_child(_credit)

	_ask_http = HTTPRequest.new()
	_ask_http.timeout = 300.0
	_ask_http.request_completed.connect(_on_ask_completed)
	add_child(_ask_http)
	_voice_http = HTTPRequest.new()
	_voice_http.timeout = 120.0
	_voice_http.request_completed.connect(_on_voice_completed)
	add_child(_voice_http)

	# The way back in when the panel is hidden: a small tab in the
	# same corner, added to the panel's parent (the UI layer).
	_tab = Button.new()
	_tab.text = "ASK THE NARRATOR (N)"
	_tab.focus_mode = Control.FOCUS_NONE
	_tab.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_tab.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_tab.offset_left = 12
	_tab.offset_right = 232
	_tab.offset_top = -48
	_tab.offset_bottom = -12
	_tab.visible = false
	_tab.pressed.connect(_show_panel)
	get_parent().add_child.call_deferred(_tab)


func _hide_panel() -> void:
	visible = false
	_tab.visible = true


func _show_panel() -> void:
	visible = true
	_tab.visible = false
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	_field.grab_focus()


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and event.keycode == KEY_N:
		# Key events a focused LineEdit wants never reach this
		# handler, so typing an "n" in the question cannot fire it.
		_show_panel()
		get_viewport().set_input_as_handled()


func _set_controls_enabled(on: bool) -> void:
	_ask_btn.disabled = not on
	_field.editable = on
	for b in _preset_btns:
		b.disabled = not on


## A preset question: when the library holds the recorded answer it
## is played and the service is not asked at all; otherwise the
## question goes to the service as before. Returns "clip" or
## "service".
func ask_preset(library_id: String, question: String) -> String:
	if library != null and library.has_line(library_id) and library.topic_has_clip(library_id):
		library.play_topic(library_id)
		return "clip"
	_ask(question)
	return "service"


func _on_preset(library_id: String, question: String) -> void:
	ask_preset(library_id, question)


func _ask(question: String) -> void:
	if _busy:
		return
	var q := question.strip_edges()
	if q == "":
		return
	if _base == "":
		_finish_error("The Narrator's service address is not configured for this build.")
		return
	questions_asked += 1
	_busy = true
	_last_question = q
	_set_controls_enabled(false)
	_status.text = "You asked: " + q
	_answer.text = "Asking the Narrator — his seat thinks at its own pace…"
	_sources.text = ""
	_receipt.text = ""
	_voice_line.text = ""
	print("NARRATOR-PANEL ask: ", q, " (visitor ", _visitor, ")")
	var body := {
		"visitor": _visitor,
		"question": q,
		"register": "docent",
		"persona": null,
		"voice": true,
	}
	var err := _ask_http.request(_base + "/ask",
		["Content-Type: application/json"], HTTPClient.METHOD_POST,
		JSON.stringify(body))
	if err != OK:
		_finish_error("The question could not be sent — the Narrator's service address here is " + _base + ".")


func _finish_error(msg: String) -> void:
	_busy = false
	_set_controls_enabled(true)
	_answer.text = msg
	_voice_line.text = ""
	print("NARRATOR-PANEL error: ", msg)


func _on_ask_completed(result: int, code: int,
		_headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		_finish_error("The Narrator did not answer (the service replied %d). His service on :8101 may be down or busy — nothing was written to your canon." % code)
		return
	var parsed = JSON.parse_string(body.get_string_from_utf8())
	if typeof(parsed) != TYPE_DICTIONARY:
		_finish_error("The Narrator's reply could not be read.")
		return
	var d: Dictionary = parsed
	if d.has("error"):
		_finish_error("The Narrator replied with an error: " + str(d["error"]))
		return
	_busy = false
	_set_controls_enabled(true)

	var text := str(d.get("answer", ""))
	var offer = d.get("offer")
	if typeof(offer) == TYPE_DICTIONARY and offer.has("text"):
		text += "\n\n" + str(offer["text"])
	_answer.text = text

	var seen := {}
	var srcs: Array[String] = []
	for c in d.get("claims", []):
		if typeof(c) == TYPE_DICTIONARY:
			var s := str(c.get("source", ""))
			if s != "" and not seen.has(s):
				seen[s] = true
				srcs.append(s)
	_sources.text = "Sources: " + ("; ".join(srcs) if srcs.size() > 0 \
		else "none cited — the record does not say.")

	var r: Dictionary = d.get("receipt", {})
	var canon: Dictionary = d.get("canon", {})
	_receipt.text = "seat %s · %d ms · cited %d · uncited %d · slants logged %d · your canon: %d entries" % [
		str(r.get("seat", "?")), int(r.get("latency_ms", 0)),
		int(r.get("claims_cited", 0)), int(r.get("claims_uncited", 0)),
		(r.get("slants", []) as Array).size(), int(canon.get("entries", 0))]
	print("NARRATOR-PANEL answer: cited=", int(r.get("claims_cited", 0)),
		" uncited=", int(r.get("claims_uncited", 0)),
		" latency_ms=", int(r.get("latency_ms", 0)))

	var voice = d.get("voice")
	if typeof(voice) == TYPE_DICTIONARY and voice.has("url") \
			and str(voice.get("source", "none")) != "none":
		_voice_desc = "Voice: %s (%s)" % [str(voice.get("source", "")),
			str(voice.get("voice", ""))]
		_voice_line.text = _voice_desc + " — fetching the spoken reply…"
		_voice_url = str(voice["url"])
		var verr := _voice_http.request(_base + _voice_url)
		if verr != OK:
			_voice_line.text = _voice_desc + " — the spoken reply could not be fetched; the text above is the whole answer."
	else:
		_voice_line.text = "Voice: none this time — the spoken leg returned nothing; the text above is the whole answer."
		print("NARRATOR-PANEL voice: none")


func _on_voice_completed(result: int, code: int,
		_headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		_voice_line.text = _voice_desc + " — the spoken reply could not be fetched; the text above is the whole answer."
		return
	# The URL carries the format: .mp3 from the asset pack and the
	# ElevenLabs bridge, .wav from local Piper.
	var stream: AudioStream = null
	if _voice_url.ends_with(".mp3"):
		var mp3 := AudioStreamMP3.new()
		mp3.data = body
		stream = mp3
	elif _voice_url.ends_with(".wav"):
		stream = _wav_stream(body)
	if stream == null:
		_voice_line.text = _voice_desc + " — the spoken reply arrived in a form this scene cannot play; the text above is the whole answer."
		return
	if voice_bus == null or not bool(voice_bus.play(stream, 2)):
		_voice_line.text = _voice_desc + " — another voice holds the floor; the text above is the whole answer."
		return
	_voice_playing = true
	_voice_line.text = _voice_desc + " — speaking now."
	print("NARRATOR-PANEL voice playing: ", _voice_url,
		" (", body.size(), " bytes)")


func _on_voice_finished() -> void:
	if _voice_playing:
		_voice_playing = false
		if _voice_desc != "":
			_voice_line.text = _voice_desc + " — spoken."


## Minimal RIFF walk for the Piper leg's PCM WAV. Returns null for
## anything that is not 16-bit PCM, and the caller says so plainly.
func _wav_stream(bytes: PackedByteArray) -> AudioStreamWAV:
	if bytes.size() < 44:
		return null
	var channels := 1
	var rate := 22050
	var bits := 16
	var data_bytes := PackedByteArray()
	var pos := 12
	while pos + 8 <= bytes.size():
		var cid := bytes.slice(pos, pos + 4).get_string_from_ascii()
		var csize := bytes.decode_u32(pos + 4)
		if cid == "fmt ":
			channels = bytes.decode_u16(pos + 10)
			rate = int(bytes.decode_u32(pos + 12))
			bits = bytes.decode_u16(pos + 22)
		elif cid == "data":
			data_bytes = bytes.slice(pos + 8, pos + 8 + csize)
		if csize <= 0:
			break
		pos += 8 + csize + (csize % 2)
	if data_bytes.is_empty() or bits != 16:
		return null
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = rate
	wav.stereo = channels == 2
	wav.data = data_bytes
	return wav
