extends RefCounted
## The test clip: a short generated tone.
##
## It is generated, never recorded, and it exists only here - so no
## test clip can end up in the game.

## 0.2 s of a 220 Hz sine at 22.05 kHz, mono, 16-bit.
static func tone(hz: float = 220.0, seconds: float = 0.2) -> AudioStreamWAV:
	var rate := 22050
	var count := int(rate * seconds)
	var data := PackedByteArray()
	data.resize(count * 2)
	for i in count:
		var s := sin(TAU * hz * float(i) / float(rate))
		data.encode_s16(i * 2, int(clampf(s, -1.0, 1.0) * 20000.0))
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = rate
	wav.stereo = false
	wav.data = data
	return wav
