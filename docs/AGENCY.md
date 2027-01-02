# Agency — one real decision (playtest run 1's price of return)

Playtest run 2026-12-27-01 put four cold visitors through the build.
None would return. The skeptic named the exact price:

> "a second movement with one ugly piece of real agency — delay a
> brigade by two minutes and watch what it costs. Not more labels."

The second movement is now the whole afternoon (docs/SCORE.md). This
is the agency.

## The decision

**Delay Barksdale's brigade by two minutes.** Barksdale is the
afternoon's hinge: the last and most violent of McLaws' echelon,
whose 18:48 smash through the Peach Orchard angle unhinges the Union
left. The visitor — button in the panel, or key **B** — may hold his
step-off from 18:28 to 18:30, any time before 18:28 on the battle
clock. After 18:28 the window has passed and the performance runs the
historical branch; the tape records that too (`WINDOW_PASSED`).

The key is **B**: the game binds the decision to `KEY_B`
(`scripts/main.gd`). **D** is strafe-right, so the decision does not
share a key with flying sideways.

The opening cutscene shows this decision's minute — 18:28, Barksdale's
step-off, with the clock frozen there — but the cutscene is a picture,
not a performance: the window check waits for the opening to finish,
so the cutscene never spends the visitor's window and the tape never
carries a `WINDOW_PASSED` that no performance produced.

The delay is a **director action** in the stage's sense: it does not
edit the score file. It shifts the unit's beats in the running
performance, is written to the tape (`user://tape.jsonl`) as a
`director_action` record with the clock at which it was taken, and
every beat that subsequently fires is taped under the branch name
`delayed+2` instead of `historical`. Replay takes the delay back and
re-opens the decision — and the tape keeps both facts.

## What it costs — measured, both branches

`godot --path . -- --agency-ab` runs the score's own formation maths
over both branches and writes the full record — both branches' beat
tables plus metrics — to `tape/branch_ab.jsonl`. Method: positions
from the same interpolation the scene renders; distances in metres on
the DEM; the road crossing is the first 0.05-min sample at or east of
the Emmitsburg Road line at the Peach Orchard latitude (lon −77.2452,
from `data/landscape_1863.json`); the sun is the sim's own solar maths.
Measured 2026-12-27, on the record in that file:

| Measure | Historical | Delayed +2 |
|---|---|---|
| Emmitsburg Road crossing | 18:50 | 18:52 |
| At 18:48 (the orchard beat) | **at the Peach Orchard angle** (39.7993, −77.2462), 726 m from Bigelow's guns | still ~390 m west (39.7998, −77.2466), 754 m from Bigelow — the salient gets its two minutes |
| Distance to Bigelow's battery at 19:00 | 345 m | 408 m |
| Distance to Bigelow's battery at 19:12 | **85 m — on the Trostle ground** | 128 m — not yet there |
| Sun elevation at his final halt | −2.75° (19:40) | −3.07° (19:42) — the last of the advance in deeper twilight |

Read honestly: a two-minute delay costs two minutes everywhere —
that is arithmetic, not emergence — and the fixed-clock snapshots are
where it becomes visible: at 19:12 the historical brigade is standing
on Bigelow's position and the delayed one is still 43 m short of it,
and everything after happens under a sun measurably further gone.
Nobody claims more for it than that. It is one decision, deliberately
small, and it is real: the score, the tape and the record all treat
the two performances as different afternoons.

## Bounds

- One decision point, one unit, one magnitude (2 minutes). The
  design's decision space (APPLICATION.md §10.2) is larger; this is
  the prototype that proves the plumbing — director action, branch,
  tape, measured consequence — end to end.
- The delay shifts beats; it does not re-plan them. Barksdale walks
  the same road two minutes later. Consequences that would require
  the other actors to *react* (Graham using the two minutes, Bigelow
  retiring earlier) are not modelled — the score is a score.
- The A/B metrics are computed from the score's interpolation, not
  rendered frames. They are the record's numbers about the record.
