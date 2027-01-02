# The library player

The narrator's own lines, spoken in the scene. This is the player that
reads `narrator/assets/library.json` and speaks the line the moment
calls for.

## What is in the library

80 lines in four sets, all written first and sourced (the tables in the
audio library scripts document):

| Set | Lines | Played when |
|---|---|---|
| A — topic answers | 21 | the visitor asks one of the eighteen packs |
| B — viewpoints | 13 | the camera arrives at one of the thirteen vantages |
| C — unit moments | 34 | one of the seventeen units steps off, or first comes under fire |
| D — house lines | 12 | welcome, goodbye, the record's limits, the question limit |

Six lines have audio today. The other 74 carry text only, so the player
shows their caption and stays silent — which is not an error, and is
why the scene works before the recordings exist.

## The rules, and where each one is kept

| Rule | Kept by |
|---|---|
| One voice at a time | `scripts/voice_bus.gd` — the whole scene speaks through one player. A line of the same or lower priority is refused while another holds the floor. |
| A unit moment never talks over an answer | The same bus, with the priorities in `scripts/library_player.gd`: answer 2, viewpoint and house line 1, unit moment 0. A unit moment is dropped while an answer speaks. |
| No line repeats within three minutes | `LibraryPlayer.REPEAT_SECONDS`, measured on an injected clock so the rule is exact in the tests. |
| The caption is the clip's own text | The caption is the manifest entry's `text`, never a re-write. The recorded lines' texts are byte-identical to `narrator/assets/manifest.json`. |
| A line with no clip shows its caption and stays silent | The player asks the loader hook whether the clip is there. If it is not, the caption shows, nothing is fetched, and no error is raised. |
| A preset question with a clip plays it with no service call | `narrator_panel.gd`'s `ask_preset()`: if the library holds the recorded answer, it is played and the service is not asked at all. |
| Clips load when needed, so the first load does not grow | The loader hook is asked for a clip only when the line is about to speak. In a browser the clips are fetched over HTTP; they are not in the pck. |

## The loader hook

`scripts/library_loader.gd` has the seam:

    func has_clip(entry: Dictionary) -> bool
    func request_clip(entry: Dictionary, cb: Callable) -> void

* `Pck` — the desktop build: the clip is in the project, loaded from it
  when the line is about to speak.
* `Http` — the web build: the clip is fetched over HTTP the first time
  that line is spoken. The address is absolute, because a relative one
  never leaves the page.

The tests replace the loader with one that answers with a short
generated tone (`tests/test_tone.gd`), so no recorded clip is needed to
test the player and no test clip can end up in the game.

## The web arrangement

The library's clips do not travel inside the pck. `tools/export-web.sh`
copies the six recorded clips beside the page, and
`export_presets.cfg` excludes `narrator/assets/h*.mp3` from the
export, so the cutscene's own clips stay in the pck and the library
does not.

Measured on the export of 2027-01-01: `index.pck` went from
38,752,768 bytes to 33,243,824 bytes — the first download is 5.5 MB
smaller, and the library's clips arrive only when a line is spoken. The
old period voices (h03, h04, h09) are named by no line and do not ship:
the three replacements are caption only.

## The tests

```
godot --headless --path . --script res://tests/run_tests.gd
```

One line per test, and the exit status is non-zero if any test failed.
20 tests, 812 checks: twelve rule tests and seven data tests, plus the
end-to-end check that the recorded clip loads through the real loader.

The data tests hold the library to the repository's own facts: every
unit moment sits on a beat that exists in that unit's blocking file,
every viewpoint is a ground in `data/vantages.json`, the unit moments
follow the score's alphabetical order, and every recorded line's text
and file match `narrator/assets/manifest.json`.

## What the tests do not cover

* The web loader's fetch is exercised in a browser, not in the tests: the
  tests run the desktop loader.
* The sound itself — that a clip is audible, and how loud it is — is not
  asserted anywhere. The tests assert that the right clip is fetched and
  handed to the bus.
* The narrator service's own answer path is unchanged; the tests cover
  only the case where the library has the answer and the service is not
  asked.
