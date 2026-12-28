# D7 settled — the eight are blocked

Duet R5 test D7 (`docs/DUET-R5-DLIST-RESULTS.md`) failed the score on
its pass line — *every unit inside the sector is either blocked or
descoped in writing by the director* — with all eight named units
inside the sector and window, none blocked, none descoped. The
settling action was a decision: descope in writing, or block them.
The director's standing direction is the full afternoon, so on
2026-12-28 the world lane **blocked all eight**. No unit was
descoped.

## What landed

Eight new files in `blocking/`, in the existing format (one actor per
file, tile-annotated beats, sourcing and confidence in the header),
registered in `tools/build_tiles.py`'s unit table and in
`data/tiles.json`:

| File | Actor | Figures | Ground, in one line |
|---|---|---|---|
| `benning.blocking` | Benning (CSA, Hood) | 470 | Robertson's support; the Den with him ~16:30–17:00; up Houck's Ridge into the Valley of Death |
| `gt_anderson.blocking` | G. T. Anderson (CSA, Hood) | 480 | Law's support; the Plum Run valley to the foot of Little Round Top; Anderson wounded in the evening fighting |
| `wofford.blocking` | Wofford (CSA, McLaws) | 470 | McLaws' reserve; down the Wheatfield Road into Caldwell's flank; on to Plum Run — the sector's deepest advance |
| `graham.blocking` | Graham (USA, Birney) | 500 | The Peach Orchard angle from Sickles' advance; broken by Barksdale at 18:48; Graham wounded and captured |
| `humphreys.blocking` | Humphreys (USA, III Corps) | 700 | Division as one actor (Caldwell precedent, recorded in the header); the Emmitsburg Road line, rolled up to Cemetery Ridge |
| `willard.blocking` | Willard (USA, Hays) | 520 | The counterattack across Plum Run into Barksdale's spent advance; Willard killed in it |
| `mcgilvery.blocking` | McGilvery (USA, Artillery Reserve) | 230 | The ~30-gun Plum Run line; receives Barksdale ~19:12. Figures are crews and drivers (~30 guns × a battery's ~150 men ÷ 3) — an estimate, labelled in the header; the guns stay in `data/guns.json` |
| `minnesota1.blocking` | 1st Minnesota (USA, Gibbon) | 87 | Hancock's order: 262 men (the report's number) charge alone into the Plum Run bottom, ~19:00; the ~82% rides in the header — the score adjudicates no casualties |

Sources throughout: the research report
(`gettysburg-simulation-research`) S2 OOB / S3 timeline, the same
class as the existing nine files; each header names its specifics,
carries the report's ±20–30 min variance, and flags its recorded
simplifications (Humphreys as one actor; McGilvery's crew basis;
Wofford read on Caldwell's later Wheatfield timing).

**Score: 17 actors, 8,377 figures** (was 9 actors, 4,920).

## Checks

- `tools/build_tiles.py --check` — **0 mismatches** across all 17
  blocking files (every beat's `@gb/q…` annotation recomputed from
  its coordinates).
- Headless load (Godot 4.4.1, `--headless`, parse + pace pass only):
  **"Score loaded: 17 units, 8377 figures"**, no errors; every new
  actor's implied average advance sits in the existing family's
  range (4–23 yd/min including halts, against Ward's 4 and
  Robertson's 9) — no teleporting beats, no actor in two places at
  once inside its own track. Cross-actor co-locations are the fights
  themselves, each cross-referenced in both files' headers
  (Benning↔Robertson/Ward at the Den, Wofford↔Caldwell in the
  Wheatfield, Graham↔Barksdale at the angle, Willard/McGilvery/
  1st Minnesota↔Barksdale at Plum Run).
- `data/tiles.json` regenerated (17 units). One by-product line: the
  extent `source` string updated to the D2-corrected 1 m DEM text —
  `meta.json` had moved under the D2 lane and the committed
  `tiles.json` was stale against it; regeneration closed that gap.

## Frame rate — deferred, on the record

Not measured by this lane. At measurement time the Thor's GPU was
at 98% under the sibling genre-dressing and playtest run-04 lanes;
a benchmark run would have measured their contention, not this
change, and queue-jumping them was not on. The before number stands
on the world lane's record: **114.2 avg / 102.0 min fps at 1280×720
full-field with 4,920 figures** (post-figures increment). The after
number at 8,377 figures is owed to the next clear benchmark window
(the `--benchmark` orbit is the dressing lane's instrument).

## Who remains unblocked, and why

Named in `docs/SCORE.md`: De Trobriand (a future file), Weed (would
double-block Little Round Top), Anderson's division (Hill) — centre
sector, north of this score's ground — and Ayres' Regulars /
Crawford's Reserves, whose counterattack lands at and after the
19:45 window edge. None of the eight D7 named is among them: D7's
inventory is fully inside the score now.

## Frame rate — the after-measurement (2026-12-28, ground-control lane)

Measured on a calm box (the delta consequence, run after the
ground-control build, one heavy job at a time): **141.8 avg / 141.0
min fps at 1280x720, full-field benchmark orbit (the --benchmark route), 17 units /
8,377 figures, dressed build, adapter NVIDIA Thor** — two runs,
141.8 and 141.9 avg, on the real X display. The same route under a
virtual (xvfb) display reads 75.8–87.7 avg: the presentation path,
not the scene, is that difference, and the virtual-display numbers
are not comparable to this line. Against the before number above
(114.2 avg at 4,920 figures), the full score with dressing runs
faster than the part score did — the earlier 172.9 dressed figure
(docs/DRESSING.md) was taken under conditions this lane could not
fully reproduce, and this measurement, not that one, is the
8,377-figure after-number D7 owed.
