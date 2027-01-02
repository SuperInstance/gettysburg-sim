extends SceneTree
## The headless test runner: prints one line per test, exits non-zero
## if any test failed.
##
##   godot --headless --path . --script res://tests/run_tests.gd

var done := false


func _process(_delta: float) -> bool:
	if done:
		return true
	done = true
	var kit_script = load("res://tests/test_kit.gd")
	if kit_script == null:
		print("FAIL  the test kit could not be loaded")
		quit(1)
		return true
	var kit = kit_script.new()
	kit.root = root
	var suites := [
		load("res://tests/test_library_rules.gd"),
		load("res://tests/test_library_data.gd"),
	]
	var passed := 0
	var failed := 0
	for suite in suites:
		if suite == null:
			print("FAIL  a test suite could not be loaded")
			failed += 1
			continue
		var reload_err: int = suite.reload()
		if reload_err != OK:
			print("FAIL  a test suite does not compile (error ", reload_err, ")")
			failed += 1
			continue
		for test in suite.suite():
			kit.start(str(test["name"]))
			var before: int = kit.failures.size()
			var fn: Callable = test["fn"]
			fn.call(kit)
			if kit.failures.size() == before:
				passed += 1
				print("PASS  ", test["name"])
			else:
				failed += 1
				print("FAIL  ", test["name"])
	print("----")
	print("tests: %d passed, %d failed; %d checks" % [passed, failed, kit.checks])
	for f in kit.failures:
		print("  - ", f)
	quit(failed)
	return true
