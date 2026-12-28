# Ground control — make the ground the control

*Built 2026-12-28 under the Duet Round 5 delta ruling
(`docs/DUET-R5-DELTA.md`, "Run 04, the design change"). Casey directed
the Duet kept productive; the sim is his standing all-night project.*

## The ruling, and what was built to its letter

Duet's prescription: *"a click on the ground moves the visitor's eye
to the nearest observer vantage that sees the clicked point, with the
Little Round Top crest vantage the nearest for that hill. The named
controls and the free camera stay. The gesture the visitor already
makes then becomes the first verb… It keeps Stage 5's rule that every
frame sits at an observer's eye, because the eye only moves between
vantages."* The cost it named — a vantage set to author — is paid
here; the second cost (C1's "reach" shrinks) it accepted, and so does
this build.

Shipped:

- **`data/vantages.json`** — 13 authored observer vantages across the
  July-2 sector (both Round Tops, Devil's Den, Houck's Ridge, Plum
  Run, the Wheatfield, Peach Orchard, Trostle lane, Emmitsburg Road
  ridge, Cemetery Ridge, Cemetery Hill, Warfield Ridge, Seminary
  Ridge woods), each with an observer eye height and a note. A vantage
  is a place a person could stand; the eye sits at that height and
  nowhere else.
- **The referee's own sight rule** — `_los_visible()` in
  `scripts/main.gd` is the Narrator referee's line-of-sight rule in
  effect word for word (`narrator/narrator.py`, `Terrain.los`): eye
  and target heights above the DEM, samples every ~20 m, blocked when
  the ground rises more than 0.5 m above the sight line. One
  interpretation, recorded: the heights are sampled from this build's
  bilinear heightfield — the surface the visitor actually sees — over
  the same DEM (`data/heights.bin`), where the referee samples its
  nearest cell. No second standard was invented; the sampling of the
  shared grid is the build's own.
- **The verb** — a left click that lands on terrain (ray marched to
  the heightfield) resolves the nearest vantage that *sees* the
  clicked point and flies the eye there on the existing flight path's
  terms (smoothstep flight, 1.2–3.5 s by distance). If no vantage
  sees the point, the eye still goes to the nearest vantage and the
  log line says `sees=false` — the move never silently pretends a
  view it does not have. Every firing is written to the game's
  fired-controls log as `ground:<vantage name>`, so the next playtest
  counts it like any named control. A click that misses the ground
  (sky) keeps the old behaviour — it captures the mouse for
  look-around — and the orders board now teaches exactly that split.
- **Additive, as ordered** — GO TO buttons, the flight pad, WASD/QE,
  wheel speed, keys B/L/H/N, the orientation flight and the Narrator
  panel are untouched. The board's text gained the GROUND line; the
  collapsed one-line board names the verb first.

## One interpretation the terrain forced

The ruling names the crest vantage "the nearest for that hill". At
the mapped summit point (39.7920, −77.2364) that sentence is false on
this DEM: the line of sight from the summit point to the hill's own
western slope is blocked by a shoulder at 85 m (measured, table
below). The crest vantage therefore stands at the crest's **western
rocks** (39.7915, −77.2378 — ground 190.6 m on the grid, above the
summit point's own 185.2 m shoulder cell), the observation edge
Vincent's line actually held. From there the slope and Plum Run are
both visible, and the ruling's sentence holds. The vantage file
records the reason in its note.

## Driven proof (real renderer, real input path)

`--ground-test` stages the camera over Warfield Ridge, saves a BEFORE
frame, then sends a real left-click `InputEvent` through
`Input.parse_input_event` at the screen position of a ground point —
the click travels the shipped input path, not a back door. Run on the
Thor, Godot 4.4.1, adapter **NVIDIA Thor / Vulkan 1.4.329** (xvfb
display), 2026-12-28:

| Click | Resolved vantage | Sees | Distance | Log |
|---|---|---|---|---|
| Plum Run valley floor below the Wheatfield's east edge (39.7985, −77.2405), clock 17:30 | Plum Run valley | true | 354.1 m | `ground:Plum Run valley` ×1 |
| Little Round Top's western slope (39.7905, −77.2375), clock 16:30 | Little Round Top crest | true | 114.7 m | `ground:Little Round Top crest` ×1 |

The Plum Run click's nearer neighbour, the Wheatfield vantage
(317 m), was correctly passed over — its sight line to the point is
blocked at 63 m; the resolver took the nearest vantage that *sees*,
not the nearest pin on the map. After the LRT flight the playtester
state reads `dist_lrt_m 132.1, at_lrt true, tile gb/q21203`.

Frames (in `~/workspace/gettysburg-firstlook/`): `ground-control-before.png`,
`ground-control-after.png` (Plum Run — the eye at 2 m in the valley,
looking at the clicked ground, troops on the skyline),
`ground-control-lrt-after.png` (from the crest rocks, down the
western slope the click named).

## What this does not do

Run 05 has not been run: whether a cold seat now fires the ground
verb inside the amended D1 line (a named control fired unaided +
arrival inside 20 actions, 2 of 3 runs, shipped renderer) is the next
playtest's question, not this build's claim. The vantage set covers
the visit's sector as scored; ground outside it resolves to the
nearest vantage regardless, with `sees` judged honestly.
