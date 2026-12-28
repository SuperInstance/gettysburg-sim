# Audio — provenance and licence

Every sound in this project is **procedural**. There are no recordings,
no samples, and nothing downloaded.

| File | What it is | Source |
|---|---|---|
| `assets/audio/volley.wav` | A musket volley: ~46 clustered broadband pops with low thumps, plus a powder-crackle tail | Synthesised by `tools/make_audio.py` |
| `assets/audio/artillery.wav` | One gun: swept-sine boom over lowpassed-noise rumble, with a muzzle crack | Synthesised by `tools/make_audio.py` |
| `assets/audio/ambient_bed.wav` | 60 s looping bed: filtered-noise wind and gusts, distant guns and far volley crackle | Synthesised by `tools/make_audio.py` |
| `assets/audio/soundscape_mix.wav` | A 48 s mixed battle minute (bed + scheduled volleys and artillery) — the audio track muxed onto the dressed video tapes | Synthesised by `tools/make_audio.py` |

Method: `tools/make_audio.py` (numpy) builds each sound from white
noise, one-pole lowpass filters and sine oscillators only. The script
is the asset, after the `tools/mint_assets.py` pattern — the WAVs are
a cache; regenerate them with `python3 tools/make_audio.py`.

Licence: the generator and its outputs are MIT, same as the repo.
No third-party audio is used, so no other licence applies. If recorded
material is ever added, its source and licence must be recorded here
before it ships — that is the repo's provenance rule, applied to sound.
