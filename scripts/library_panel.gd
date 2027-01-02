extends PanelContainer
## The library panel: the visitor's shelf of the narrator's own lines.
##
## It carries the mute button and the volume control for the whole
## scene's voice - the cutscene, the library and the narrator panel
## all speak through one bus - and the caption of the line being
## spoken. A line marked * has no recording yet: its caption shows and
## the scene stays silent, which is not an error.

var voice_bus: Node = null
var library: Node = null

var _caption: Label
var _mute_button: CheckButton
var _slider: HSlider
var _tab: Button


func _ready() -> void:
	_build_ui()
	if library != null:
		library.caption_changed.connect(_on_caption)
		_on_caption(library.caption())


func _build_ui() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	grow_horizontal = Control.GROW_DIRECTION_BEGIN
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_left = -372
	offset_right = -12
	offset_top = -448
	offset_bottom = -12

	var v := VBoxContainer.new()
	add_child(v)

	var title_row := HBoxContainer.new()
	v.add_child(title_row)
	var title := Label.new()
	title.text = "THE LIBRARY"
	title.add_theme_font_size_override("font_size", 15)
	title_row.add_child(title)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_row.add_child(spacer)

	_mute_button = CheckButton.new()
	_mute_button.text = "Mute"
	_mute_button.name = "MuteButton"
	_mute_button.focus_mode = Control.FOCUS_NONE
	_mute_button.toggled.connect(_on_mute_toggled)
	title_row.add_child(_mute_button)

	_slider = HSlider.new()
	_slider.name = "VolumeSlider"
	_slider.min_value = 0
	_slider.max_value = 100
	_slider.step = 5
	_slider.value = 100
	_slider.custom_minimum_size = Vector2(76, 18)
	_slider.focus_mode = Control.FOCUS_NONE
	_slider.value_changed.connect(_on_volume_changed)
	title_row.add_child(_slider)

	var hide_btn := Button.new()
	hide_btn.text = "Hide"
	hide_btn.focus_mode = Control.FOCUS_NONE
	hide_btn.pressed.connect(_hide_panel)
	title_row.add_child(hide_btn)

	_caption = Label.new()
	_caption.name = "CaptionLabel"
	_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_caption.custom_minimum_size = Vector2(344, 52)
	_caption.add_theme_font_size_override("font_size", 12)
	v.add_child(_caption)

	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(344, 214)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)

	if library != null:
		for entry in library.topics():
			var b := Button.new()
			var title_text := str(entry.get("title", entry.get("id", "")))
			if not library.topic_has_clip(str(entry.get("id", ""))):
				title_text += " *"
			b.text = title_text
			b.tooltip_text = str(entry.get("text", ""))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.focus_mode = Control.FOCUS_NONE
			b.pressed.connect(_on_topic.bind(str(entry.get("id", ""))))
			list.add_child(b)

	var note := Label.new()
	note.text = "every line here is recorded; its clip is fetched the first time it is spoken."
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size = Vector2(344, 0)
	note.add_theme_font_size_override("font_size", 10)
	v.add_child(note)

	# The way back in when the panel is hidden.
	_tab = Button.new()
	_tab.text = "LIBRARY (L)"
	_tab.name = "LibraryTab"
	_tab.focus_mode = Control.FOCUS_NONE
	_tab.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_tab.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_tab.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_tab.offset_left = -196
	_tab.offset_right = -12
	_tab.offset_top = -48
	_tab.offset_bottom = -12
	_tab.visible = false
	_tab.pressed.connect(_show_panel)
	get_parent().add_child.call_deferred(_tab)


func _hide_panel() -> void:
	visible = false
	if _tab != null:
		_tab.visible = true


func _show_panel() -> void:
	visible = true
	if _tab != null:
		_tab.visible = false


func _on_topic(id: String) -> void:
	if library != null:
		library.play_topic(id)


func _on_caption(text: String) -> void:
	if _caption != null:
		_caption.text = text


## The mute control: the whole scene's voice goes quiet, not only the
## library's.
func set_mute(muted: bool) -> void:
	if _mute_button != null:
		_mute_button.set_pressed_no_signal(muted)
	if voice_bus != null:
		voice_bus.set_muted(muted)


func set_volume(v: float) -> void:
	if _slider != null:
		_slider.set_value_no_signal(v * 100.0)
	if voice_bus != null:
		voice_bus.set_volume(v)


func _on_mute_toggled(pressed: bool) -> void:
	if voice_bus != null:
		voice_bus.set_muted(pressed)


func _on_volume_changed(value: float) -> void:
	if voice_bus != null:
		voice_bus.set_volume(value / 100.0)
