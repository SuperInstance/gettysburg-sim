extends Node
## The library player: the scene's voice for the lines in
## narrator/assets/library.json.
##
## The rules it keeps (docs/LIBRARY-PLAYER.md):
##   * one voice at a time - a line never speaks over another;
##   * a unit moment never talks over an answer;
##   * no line repeats within three minutes;
##   * the caption is the clip's own text, not a re-write;
##   * a line with no clip shows its caption, stays silent, and is
##     not an error - so the scene works before the audio exists.
##
## The clip is fetched through the loader hook only when the line is
## about to speak, so the game's first load does not grow by the size
## of the library.

signal caption_changed(text: String)
signal line_started(id: String)
signal line_finished(id: String)
signal line_refused(id: String, reason: String)

const REPEAT_SECONDS := 180.0

const PRIORITY_ANSWER := 2
const PRIORITY_VANTAGE := 1
const PRIORITY_HOUSE := 1
const PRIORITY_UNIT := 0

var _entries := {}
var _topics := {}
var _viewpoints := {}
var _moments := {}
var _recent := {}
var _bus: Node = null
var _loader: Node = null
var _clock: Callable = Callable()
var _caption := ""
var _current_id := ""
var _current_priority := -1
var _error_count := 0


## Give the player its lines, its voice bus and its loader.
func setup(entries: Array, bus: Node, loader: Node) -> void:
	_bus = bus
	_loader = loader
	for e in entries:
		if typeof(e) != TYPE_DICTIONARY:
			continue
		var id := str(e.get("id", ""))
		if id == "":
			continue
		_entries[id] = e
		match str(e.get("kind", "")):
			"topic":
				_topics[id] = e
			"viewpoint":
				_viewpoints[_key(str(e.get("vantage", "")))] = id
			"unit-moment":
				_moments[str(e.get("unit", "")) + "@" + str(e.get("at", ""))] = id
			"house":
				pass
	if _bus != null and not _bus.is_connected("line_finished", _on_bus_finished):
		_bus.connect("line_finished", _on_bus_finished)


## The clock the three-minute rule is measured on. The tests move it
## by hand.
func set_clock(clock: Callable) -> void:
	_clock = clock


func has_line(id: String) -> bool:
	return _entries.has(id)


## Does this topic have a recorded clip? A topic with a clip is
## answered from the library, with no service call.
func topic_has_clip(id: String) -> bool:
	if not _topics.has(id):
		return false
	if _loader == null:
		return false
	return bool(_loader.has_clip(_topics[id]))


## The topic answers, in the order the library holds them.
func topics() -> Array:
	var out: Array = []
	for id in _topics.keys():
		out.append(_topics[id])
	return out


func caption() -> String:
	return _caption


func errors() -> int:
	return _error_count


func play_topic(id: String) -> bool:
	return play(id, PRIORITY_ANSWER)


func play_vantage(vantage_name: String) -> bool:
	var id := str(_viewpoints.get(_key(vantage_name), ""))
	if id == "":
		line_refused.emit("", "no line for the vantage " + vantage_name)
		return false
	return play(id, PRIORITY_VANTAGE)


func play_unit_moment(unit: String, at: String) -> bool:
	var id := str(_moments.get(unit + "@" + at, ""))
	if id == "":
		return false
	return play(id, PRIORITY_UNIT)


func play_house(id: String) -> bool:
	return play(id, PRIORITY_HOUSE)


## Speak a line, if the rules allow it.
func play(id: String, priority: int) -> bool:
	if not _entries.has(id):
		_refuse(id, "there is no line with that name")
		return false
	var now := _now()
	if _recent.has(id) and now - float(_recent[id]) < REPEAT_SECONDS:
		_refuse(id, "it was spoken within the last three minutes")
		return false
	if _bus != null and not bool(_bus.can_take(priority)):
		_refuse(id, "another voice holds the floor")
		return false
	var entry: Dictionary = _entries[id]
	_recent[id] = now
	_current_id = id
	_current_priority = priority
	if _loader == null:
		_error_count += 1
		_show_caption(str(entry.get("text", "")))
		_finish(id)
		return false
	if not bool(_loader.has_clip(entry)):
		# The line has no audio yet. Its caption shows, there is no
		# sound, and this is not an error.
		_show_caption(str(entry.get("text", "")))
		print("LIBRARY: ", id, " has no recording yet - caption only, no sound")
		_finish(id)
		return true
	_loader.request_clip(entry, func(stream): _on_clip(id, stream))
	return true


func _on_clip(id: String, stream) -> void:
	if id != _current_id:
		# A newer line took the floor while this one was loading.
		return
	var entry: Dictionary = _entries.get(id, {})
	if stream == null:
		# The clip could not be fetched. The caption still shows, and
		# there is still no error.
		print("LIBRARY: ", id, " could not be fetched - caption only, no sound")
		_show_caption(str(entry.get("text", "")))
		_finish(id)
		return
	if _bus == null or not bool(_bus.play(stream, _current_priority)):
		print("LIBRARY: ", id, " was not spoken - another voice holds the floor")
		_finish(id)
		return
	_show_caption(str(entry.get("text", "")))
	print("LIBRARY: speaking ", id, " (", str(entry.get("kind", "")), ")")
	line_started.emit(id)


func _on_bus_finished() -> void:
	if _current_id != "":
		_finish(_current_id)


func _finish(id: String) -> void:
	_current_id = ""
	_current_priority = -1
	line_finished.emit(id)


func _show_caption(text: String) -> void:
	_caption = text
	caption_changed.emit(text)


func _refuse(id: String, reason: String) -> void:
	print("LIBRARY: refused ", id, " - ", reason)
	line_refused.emit(id, reason)


func _now() -> float:
	if _clock.is_valid():
		return float(_clock.call())
	return float(Time.get_ticks_msec()) / 1000.0


## The key a ground is filed under: case and a leading "the" do not
## matter, so the vantage the game arrives at and the vantage the
## library holds are the same ground.
static func _key(name: String) -> String:
	var s := name.strip_edges().to_lower()
	if s.begins_with("the "):
		s = s.substr(4)
	s = s.replace("'", "").replace("\u2019", "")
	var out := ""
	for i in s.length():
		var c := s[i]
		if (c >= "a" and c <= "z") or (c >= "0" and c <= "9"):
			out += c
		elif out.length() > 0 and not out.ends_with("-"):
			out += "-"
	while out.begins_with("-"):
		out = out.substr(1)
	while out.ends_with("-"):
		out = out.substr(0, out.length() - 1)
	return out
