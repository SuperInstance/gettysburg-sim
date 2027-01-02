extends RefCounted
## The shipped library against the repository's own facts.
##
## These are data tests, not rule tests: they check that
## narrator/assets/library.json agrees with the blocking files, the
## vantage list and the recorded manifest, so a line can never point at
## a beat or a ground that does not exist.

const LIBRARY := "res://narrator/assets/library.json"
const MANIFEST := "res://narrator/assets/manifest.json"
const VANTAGES := "res://data/vantages.json"

const ALIASES := {
	"maine20": "20th-maine",
	"gt_anderson": "gt-anderson",
	"vincent_lrt": "vincent",
}


static func suite() -> Array:
	return [
		{"name": "the library holds every set in full", "fn": func(k): _counts(k)},
		{"name": "every recorded line's file and text are true", "fn": func(k): _recorded(k)},
		{"name": "every line without audio says so plainly", "fn": func(k): _unrecorded(k)},
		{"name": "every unit moment sits on a real beat", "fn": func(k): _beats(k)},
		{"name": "every viewpoint is a ground the game knows", "fn": func(k): _vantages(k)},
		{"name": "every line is sourced and whole", "fn": func(k): _sourced(k)},
		{"name": "the unit moments follow the alphabetical score order", "fn": func(k): _order(k)},
	]


static func _read(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {}
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return {}
	return parsed


static func _lines() -> Array:
	var doc := _read(LIBRARY)
	return doc.get("lines", [])


static func _of_kind(lines: Array, kind: String) -> Array:
	var out: Array = []
	for l in lines:
		if str(l.get("kind", "")) == kind:
			out.append(l)
	return out


static func _counts(k) -> void:
	var lines := _lines()
	k.eq(lines.size(), 80, "the library does not hold all 80 lines")
	k.eq(_of_kind(lines, "topic").size(), 21, "the topic answers are not all there")
	k.eq(_of_kind(lines, "viewpoint").size(), 13, "the viewpoints are not all there")
	k.eq(_of_kind(lines, "unit-moment").size(), 34, "the unit moments are not all there")
	k.eq(_of_kind(lines, "house").size(), 12, "the house lines are not all there")


static func _recorded(k) -> void:
	var lines := _lines()
	var man := _read(MANIFEST)
	var manifest_lines: Array = man.get("lines", [])
	var recorded := 0
	for l in lines:
		if not bool(l.get("recorded", false)):
			continue
		recorded += 1
		var file := str(l.get("file", ""))
		if not k.ok(FileAccess.file_exists("res://narrator/assets/" + file), "the clip file is missing: " + file):
			continue
		var found := false
		for m in manifest_lines:
			if str(m.get("id", "")) == str(l.get("id", "")):
				found = true
				k.eq(str(l.get("text", "")), str(m.get("text", "")), "the text differs from the recorded manifest")
				k.eq(str(l.get("file", "")), str(m.get("file", "")), "the file differs from the recorded manifest")
				break
		if not k.ok(found, "the recorded line is not in the manifest: " + str(l.get("id", ""))):
			pass
	k.eq(recorded, lines.size(), "not every line in the library is recorded")


static func _unrecorded(k) -> void:
	for l in _lines():
		if bool(l.get("recorded", false)):
			continue
		k.eq(str(l.get("file", "")), "", "a line without audio names a file: " + str(l.get("id", "")))
		k.ok(str(l.get("planned_file", "")) != "", "a line without audio has no planned file name: " + str(l.get("id", "")))
		k.ok(str(l.get("text", "")) != "", "a line without audio has no text: " + str(l.get("id", "")))


static func _beats(k) -> void:
	for l in _of_kind(_lines(), "unit-moment"):
		var unit := str(l.get("unit", ""))
		var at := str(l.get("at", ""))
		var path := "res://blocking/" + unit + ".blocking"
		if not k.ok(FileAccess.file_exists(path), "the blocking file is missing: " + unit):
			continue
		var f := FileAccess.open(path, FileAccess.READ)
		var found := false
		while not f.eof_reached():
			var line := f.get_line()
			if line.begins_with(at + " "):
				found = true
				break
		k.ok(found, "no beat at " + at + " in " + unit + ".blocking")


static func _vantages(k) -> void:
	var doc := _read(VANTAGES)
	var names: Array = []
	for v in doc.get("vantages", []):
		names.append(str(v.get("name", "")))
	for l in _of_kind(_lines(), "viewpoint"):
		var vantage := str(l.get("vantage", ""))
		k.ok(names.has(vantage), "the game does not know the vantage: " + vantage)


static func _sourced(k) -> void:
	for l in _lines():
		var id := str(l.get("id", ""))
		var text := str(l.get("text", ""))
		k.ok(text.strip_edges() != "", "the line is empty: " + id)
		k.eq(int(l.get("chars", -1)), text.length(), "the character count is wrong: " + id)
		var source := str(l.get("source", ""))
		k.ok(source != "", "the line has no source: " + id)
		k.ok(source.find("pack ") >= 0 or source.find("blocking/") >= 0 or source.find("the ") >= 0
			or source.find("the service") >= 0 or source.find("the score") >= 0
			or source.find("the canon") >= 0 or source.find("the deployed") >= 0,
			"the line's source names nothing: " + id)


static func _order(k) -> void:
	var slugs: Array = []
	var dir := DirAccess.open("res://blocking")
	if dir != null:
		for fn in dir.get_files():
			if fn.ends_with(".blocking"):
				slugs.append(fn.get_basename())
	slugs.sort()
	k.eq(slugs.size(), 17, "the score does not hold 17 units")
	var moments := _of_kind(_lines(), "unit-moment")
	for i in moments.size():
		var slug := str(moments[i].get("unit", ""))
		var index := int(i / 2)
		if index >= slugs.size():
			k.ok(false, "more unit moments than units")
			return
		k.eq(slug, str(slugs[index]), "unit moment " + str(i + 1) + " is out of the score's order")
		var want_moment := "steps-off" if i % 2 == 0 else "first-fire"
		k.eq(str(moments[i].get("moment", "")), want_moment, "unit moment " + str(i + 1) + " is the wrong moment")
		var alias := str(ALIASES.get(slug, slug.replace("_", "-")))
		var id := str(moments[i].get("id", ""))
		k.ok(id.find(alias) >= 0, "unit moment " + id + " does not use the score's name for " + slug)
