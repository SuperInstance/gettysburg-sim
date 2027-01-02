extends Node
## The loader hook: where a clip comes from.
##
## The player asks this for a clip only when it is about to speak it,
## so the game's first load does not grow by the size of the library.
## The tests replace this with a loader that answers with a generated
## tone, so no recorded clip is needed to test the player.


## The desktop build: the clip is in the project, and is loaded from it
## when the line is about to speak.
class Pck extends Node:
	func has_clip(entry: Dictionary) -> bool:
		var file := str(entry.get("file", ""))
		return file != "" and ResourceLoader.exists("res://narrator/assets/" + file)

	func request_clip(entry: Dictionary, cb: Callable) -> void:
		var file := str(entry.get("file", ""))
		if file == "":
			cb.call(null)
			return
		var stream = ResourceLoader.load("res://narrator/assets/" + file)
		cb.call(stream)


## The web build: the clip is fetched over HTTP the first time it is
## needed. The clips sit beside the page, not inside the pck, so the
## page does not carry the library.
class Http extends Node:
	func has_clip(entry: Dictionary) -> bool:
		return str(entry.get("file", "")) != ""

	func request_clip(entry: Dictionary, cb: Callable) -> void:
		var file := str(entry.get("file", ""))
		if file == "":
			cb.call(null)
			return
		var http := HTTPRequest.new()
		add_child(http)
		http.timeout = 30.0
		http.request_completed.connect(func(result: int, code: int,
				_headers: PackedStringArray, body: PackedByteArray) -> void:
			http.queue_free()
			if result != HTTPRequest.RESULT_SUCCESS or code != 200:
				cb.call(null)
				return
			var mp3 := AudioStreamMP3.new()
			mp3.data = body
			cb.call(mp3))
		var err := http.request(_clip_url(file))
		if err != OK:
			http.queue_free()
			cb.call(null)


	## Where the clip is fetched from. In a browser the request needs an
	## absolute address: a relative one never leaves the page. The clips
	## sit beside the page, not inside the pck.
	func _clip_url(file: String) -> String:
		var path := "narrator/assets/" + file
		if not OS.has_feature("web"):
			return path
		var href = JavaScriptBridge.eval("window.location.href", true)
		if typeof(href) == TYPE_STRING and str(href) != "":
			var s := str(href)
			var cut := s.rfind("/")
			if cut > 0:
				return s.substr(0, cut + 1) + path
		return path


## The loader the scene should use: the pck on a desktop, HTTP in a
## browser.
static func make_default() -> Node:
	if OS.has_feature("web"):
		return Http.new()
	return Pck.new()
