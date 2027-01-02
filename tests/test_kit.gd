extends RefCounted
## The test kit for the library player's rules.
##
## Nothing in here ships in the game. The test clip is a tone generated
## in tests/test_tone.gd, so no recorded audio is needed to test the
## player and no test clip can end up in the game.

const Tone := preload("res://tests/test_tone.gd")

var failures: Array = []
var checks := 0
var current := ""
var root: Node = null


func start(test_name: String) -> void:
	current = test_name


func ok(cond: bool, msg: String) -> bool:
	checks += 1
	if not cond:
		failures.append(current + ": " + msg)
	return cond


func eq(got, want, msg: String) -> bool:
	return ok(got == want, "%s (got %s, want %s)" % [msg, str(got), str(want)])


static func tone(hz: float = 220.0, seconds: float = 0.2) -> AudioStreamWAV:
	return Tone.tone(hz, seconds)


## The loader hook's test double. It counts what the player asks for
## and answers with a generated tone - never a recorded clip.
class FakeLoader extends Node:
	const ToneFile := preload("res://tests/test_tone.gd")

	var requests := 0
	var checks := 0
	var missing: Array = []

	func has_clip(entry: Dictionary) -> bool:
		checks += 1
		var id := str(entry.get("id", ""))
		if missing.has(id):
			return false
		return str(entry.get("file", "")) != ""

	func request_clip(entry: Dictionary, cb: Callable) -> void:
		requests += 1
		cb.call(ToneFile.tone())


## A clock the test moves by hand, so the three-minute rule is exact.
class FakeClock extends RefCounted:
	var now := 1000.0

	func now_seconds() -> float:
		return now

	func advance(seconds: float) -> void:
		now += seconds
