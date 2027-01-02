extends Node
## The voice bus: one voice at a time.
##
## Everything that speaks in the scene - the cutscene's lines, the
## library's lines, and the narrator panel's answers - speaks through
## this one player, so two voices can never overlap. A line that
## matters more may take the floor from a line that matters less; a
## line that matters less waits, and is dropped if the floor is held.

signal line_finished()

var _player: AudioStreamPlayer = null
var _priority := -1
var _muted := false
var _volume := 1.0


func _ready() -> void:
	_ensure_player()


func _ensure_player() -> void:
	if _player != null:
		return
	_player = AudioStreamPlayer.new()
	_player.bus = "Master"
	add_child(_player)
	_player.finished.connect(_on_player_finished)


## May a line of this priority take the floor? A line of the same or
## lower priority may not: one voice at a time.
func can_take(priority: int) -> bool:
	if _player == null or not _player.playing:
		return true
	return priority > _priority


## Speak a stream. Returns false when the floor is already held by a
## line of the same or higher priority.
func play(stream: AudioStream, priority: int) -> bool:
	if stream == null:
		return false
	_ensure_player()
	if _player.playing:
		if priority <= _priority:
			return false
		# A more important line takes the floor from a less important
		# one: the visitor asked a question, the unit moment stops.
		_player.stop()
		_emit_finished()
	_player.stream = stream
	_player.volume_db = _volume_db()
	_player.play()
	_priority = priority
	return true


func stop() -> void:
	if _player != null and _player.playing:
		_player.stop()
		_emit_finished()


func is_playing() -> bool:
	return _player != null and _player.playing


func current_priority() -> int:
	return _priority


func set_muted(muted: bool) -> void:
	_muted = muted
	_apply_volume()


func is_muted() -> bool:
	return _muted


func set_volume(v: float) -> void:
	_volume = clampf(v, 0.0, 1.0)
	_apply_volume()


func volume() -> float:
	return _volume


func _apply_volume() -> void:
	if _player == null:
		return
	_player.volume_db = _volume_db()


func _volume_db() -> float:
	if _muted:
		return -80.0
	return linear_to_db(maxf(_volume, 0.0001))


func _on_player_finished() -> void:
	_emit_finished()


func _emit_finished() -> void:
	_priority = -1
	line_finished.emit()
