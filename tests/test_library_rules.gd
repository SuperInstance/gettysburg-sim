extends RefCounted
## The library player's rules, one test each.
##
## The player is loaded by path, not by class name, so this file still
## parses before the player exists - the test then fails, which is the
## point of writing it first.

const PLAYER := "res://scripts/library_player.gd"
const BUS := "res://scripts/voice_bus.gd"
const NARRATOR_PANEL := "res://scripts/narrator_panel.gd"
const LIBRARY_PANEL := "res://scripts/library_panel.gd"
const KIT := preload("res://tests/test_kit.gd")


static func suite() -> Array:
	return [
		{"name": "a topic question plays its clip", "fn": func(k): _topic_plays(k)},
		{"name": "a viewpoint arrival plays its clip", "fn": func(k): _viewpoint_plays(k)},
		{"name": "a unit moment plays its clip", "fn": func(k): _unit_moment_plays(k)},
		{"name": "a house line plays its clip", "fn": func(k): _house_plays(k)},
		{"name": "one voice at a time", "fn": func(k): _one_voice(k)},
		{"name": "a unit moment never talks over an answer", "fn": func(k): _no_talk_over(k)},
		{"name": "no line repeats within three minutes", "fn": func(k): _no_repeat(k)},
		{"name": "a preset question with a clip makes no service call", "fn": func(k): _preset_no_service(k)},
		{"name": "the caption is the clip's own text", "fn": func(k): _caption_is_text(k)},
		{"name": "a missing clip shows its caption and stays silent", "fn": func(k): _missing_clip(k)},
		{"name": "clips load only when they are needed", "fn": func(k): _loads_on_demand(k)},
		{"name": "mute and volume control the voice", "fn": func(k): _mute_and_volume(k)},
		{"name": "the recorded clip loads from the project", "fn": func(k): _recorded_clip(k)},
	]


## A small library: one topic with audio, one viewpoint with audio,
## two unit moments with audio, one house line with no audio yet.
static func _entries() -> Array:
	return [
		{"id": "t01-topic", "kind": "topic", "title": "Big Round Top", "register": "docent",
			"text": "Big Round Top is the highest ground on the field.",
			"source": "pack terrain-big-round-top", "chars": 51,
			"file": "t01-topic--docent--aaaa1111.mp3", "recorded": true},
		{"id": "v01-viewpoint", "kind": "viewpoint", "vantage": "Devil's Den", "title": "Devil's Den",
			"register": "docent", "text": "You are on the boulders above the Den.",
			"source": "pack terrain-devils-den", "chars": 39,
			"file": "v01-viewpoint--docent--bbbb2222.mp3", "recorded": true},
		{"id": "u01-law-steps-off", "kind": "unit-moment", "unit": "law", "moment": "steps-off",
			"at": "16:00", "title": "Law steps off", "register": "docent",
			"text": "Law's brigade steps off from Warfield Ridge.",
			"source": "blocking/law.blocking 16:00", "chars": 46,
			"file": "u01-law-steps-off--docent--cccc3333.mp3", "recorded": true},
		{"id": "u02-law-first-fire", "kind": "unit-moment", "unit": "law", "moment": "first-fire",
			"at": "16:40", "title": "Law under fire", "register": "docent",
			"text": "Law takes the saddle between the Den and the hill.",
			"source": "blocking/law.blocking 16:40", "chars": 46,
			"file": "u02-law-first-fire--docent--dddd4444.mp3", "recorded": true},
		{"id": "hs01-welcome", "kind": "house", "title": "welcome", "register": "docent",
			"text": "Welcome to Gettysburg: the afternoon score.",
			"source": "the service's own canon", "chars": 43,
			"file": "", "planned_file": "hs01-welcome--docent--eeee5555.mp3", "recorded": false},
	]


## Build the player, its voice bus and the loader hook. Returns an
## empty dictionary if the scripts are not there yet.
static func _rig(k, entries: Array, clock) -> Dictionary:
	var LP = load(PLAYER)
	var VB = load(BUS)
	if LP == null:
		k.ok(false, "scripts/library_player.gd is missing")
		return {}
	if VB == null:
		k.ok(false, "scripts/voice_bus.gd is missing")
		return {}
	# ERR_ALREADY_IN_USE means the script is already compiled and in
	# use, which is as good as it gets.
	var player_err: int = LP.reload()
	var bus_err: int = VB.reload()
	if player_err != OK and player_err != ERR_ALREADY_IN_USE:
		k.ok(false, "scripts/library_player.gd does not compile (error " + str(player_err) + ")")
		return {}
	if bus_err != OK and bus_err != ERR_ALREADY_IN_USE:
		k.ok(false, "scripts/voice_bus.gd does not compile (error " + str(bus_err) + ")")
		return {}
	var bus = VB.new()
	var loader = KIT.FakeLoader.new()
	var player = LP.new()
	k.root.add_child(bus)
	k.root.add_child(loader)
	k.root.add_child(player)
	player.setup(entries, bus, loader)
	player.set_clock(Callable(clock, "now_seconds"))
	return {"player": player, "bus": bus, "loader": loader}


static func _topic_plays(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	var bus = s["bus"]
	k.ok(player.play_topic("t01-topic"), "play_topic refused a topic that has a clip")
	k.eq(s["loader"].requests, 1, "the topic clip was not loaded")
	k.eq(bus.is_playing(), true, "the topic clip is not playing")
	k.eq(player.caption(), "Big Round Top is the highest ground on the field.", "the caption is wrong")
	k.ok(not player.play_topic("no-such-topic"), "a topic that does not exist was accepted")


static func _viewpoint_plays(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	k.ok(player.play_vantage("Devil's Den"), "play_vantage refused the vantage that has a clip")
	k.eq(s["loader"].requests, 1, "the viewpoint clip was not loaded")
	k.eq(player.caption(), "You are on the boulders above the Den.", "the caption is wrong")
	k.ok(not player.play_vantage("Nowhere at all"), "a vantage that does not exist was accepted")


static func _unit_moment_plays(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	k.ok(player.play_unit_moment("law", "16:00"), "the unit moment at its own beat was refused")
	k.eq(s["loader"].requests, 1, "the unit moment clip was not loaded")
	k.eq(player.caption(), "Law's brigade steps off from Warfield Ridge.", "the caption is wrong")
	k.ok(not player.play_unit_moment("law", "17:33"), "a unit moment at a beat that is not its own was accepted")
	k.ok(not player.play_unit_moment("nobody", "16:00"), "a unit moment for a unit that does not exist was accepted")


static func _house_plays(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	k.ok(player.play_house("hs01-welcome"), "play_house refused the house line")
	k.eq(player.caption(), "Welcome to Gettysburg: the afternoon score.", "the caption is wrong")
	k.ok(not player.play_house("hs99-nothing"), "a house line that does not exist was accepted")


static func _one_voice(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	var bus = s["bus"]
	k.ok(player.play_unit_moment("law", "16:00"), "the first unit moment was refused")
	k.ok(not player.play_unit_moment("law", "16:40"), "a second voice started while one was speaking")
	k.eq(bus.is_playing(), true, "the voice stopped instead of holding the floor")
	k.eq(s["loader"].requests, 1, "the second line was loaded even though it was refused")


static func _no_talk_over(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	var bus = s["bus"]
	k.ok(player.play_topic("t01-topic"), "the answer was refused")
	k.ok(not player.play_unit_moment("law", "16:00"), "a unit moment talked over an answer")
	k.eq(bus.is_playing(), true, "the answer stopped when the unit moment arrived")
	k.eq(player.caption(), "Big Round Top is the highest ground on the field.", "the answer's caption was lost")
	k.eq(s["loader"].requests, 1, "the unit moment was loaded even though it was dropped")


static func _no_repeat(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	var bus = s["bus"]
	k.ok(player.play_topic("t01-topic"), "the first playing was refused")
	bus.stop()
	clock.advance(179.0)
	k.ok(not player.play_topic("t01-topic"), "the line repeated inside three minutes")
	clock.advance(2.0)
	k.ok(player.play_topic("t01-topic"), "the line did not come back after three minutes")
	k.eq(s["loader"].requests, 2, "the repeated line was loaded the wrong number of times")


static func _preset_no_service(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var NP = load(NARRATOR_PANEL)
	if NP == null:
		k.ok(false, "scripts/narrator_panel.gd is missing")
		return
	var panel = NP.new()
	panel.voice_bus = s["bus"]
	panel.library = s["player"]
	k.root.add_child(panel)
	var served: String = panel.ask_preset("t01-topic", "What is Big Round Top?")
	k.eq(served, "clip", "the preset did not come from the library")
	k.eq(panel.questions_asked, 0, "the service was asked although the library had the clip")
	k.eq(s["loader"].requests, 1, "the library clip was not loaded for the preset")


static func _caption_is_text(k) -> void:
	var clock := KIT.FakeClock.new()
	var entries := _entries()
	var s := _rig(k, entries, clock)
	if s.is_empty():
		return
	var player = s["player"]
	player.play_topic("t01-topic")
	var entry: Dictionary = entries[0]
	k.eq(player.caption(), str(entry["text"]), "the caption is not the line's own text")


static func _missing_clip(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	var bus = s["bus"]
	k.ok(player.play_house("hs01-welcome"), "the house line without a clip was refused")
	k.eq(player.caption(), "Welcome to Gettysburg: the afternoon score.", "the caption did not show")
	k.eq(bus.is_playing(), false, "a line with no clip made a sound")
	k.eq(s["loader"].requests, 0, "a clip that does not exist was asked for")
	k.eq(player.errors(), 0, "a line with no clip raised an error")


static func _loads_on_demand(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var player = s["player"]
	k.eq(s["loader"].requests, 0, "a clip was loaded when the library was set up")
	k.eq(s["loader"].checks, 0, "the library touched the clips when it was set up")
	player.play_topic("t01-topic")
	k.eq(s["loader"].requests, 1, "the clip was not loaded when it was needed")
	# the floor is held by the first line; the second line is asked for
	# only after it is given up
	s["bus"].stop()
	player.play_vantage("Devil's Den")
	k.eq(s["loader"].requests, 2, "the second clip was not loaded when it was needed")


## The shipped library and a real recorded clip, through the real
## loader: the player must find the line and speak it.
static func _recorded_clip(k) -> void:
	var LP = load(PLAYER)
	var VB = load(BUS)
	var LD = load("res://scripts/library_loader.gd")
	if LP == null or VB == null or LD == null:
		k.ok(false, "the player, the bus or the loader is missing")
		return
	var f := FileAccess.open("res://narrator/assets/library.json", FileAccess.READ)
	if f == null:
		k.ok(false, "the shipped library is missing")
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		k.ok(false, "the shipped library does not parse")
		return
	var lines: Array = (parsed as Dictionary).get("lines", [])
	var bus = VB.new()
	var loader = LD.make_default()
	var player = LP.new()
	k.root.add_child(bus)
	k.root.add_child(loader)
	k.root.add_child(player)
	player.setup(lines, bus, loader)
	k.ok(player.topic_has_clip("h01-lrt-terrain"), "the recorded topic clip is not found")
	k.ok(player.play_topic("h01-lrt-terrain"), "the recorded topic was refused")
	k.eq(bus.is_playing(), true, "the recorded clip is not playing")
	k.ok(player.caption().length() > 100, "the caption did not show")


static func _mute_and_volume(k) -> void:
	var clock := KIT.FakeClock.new()
	var s := _rig(k, _entries(), clock)
	if s.is_empty():
		return
	var bus = s["bus"]
	k.eq(bus.is_muted(), false, "the voice starts unmuted")
	bus.set_muted(true)
	k.eq(bus.is_muted(), true, "mute did not take")
	bus.set_muted(false)
	bus.set_volume(0.5)
	k.eq(bus.volume(), 0.5, "the volume control did not take")
	var LP = load(LIBRARY_PANEL)
	if LP == null:
		k.ok(false, "scripts/library_panel.gd is missing")
		return
	var panel = LP.new()
	panel.voice_bus = bus
	panel.library = s["player"]
	k.root.add_child(panel)
	var mute_button = panel.find_child("MuteButton", true, false)
	var slider = panel.find_child("VolumeSlider", true, false)
	if not k.ok(mute_button != null, "the library panel has no mute button"):
		return
	if not k.ok(slider != null, "the library panel has no volume control"):
		return
	k.ok(mute_button.is_connected("toggled", Callable(panel, "_on_mute_toggled")), "the mute button is not wired to the panel")
	k.ok(slider.is_connected("value_changed", Callable(panel, "_on_volume_changed")), "the volume slider is not wired to the panel")
	panel.set_mute(true)
	k.eq(bus.is_muted(), true, "the mute control did not mute the voice")
	panel.set_volume(0.25)
	k.eq(bus.volume(), 0.25, "the volume control did not set the volume")
