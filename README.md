# Gettysburg Sim — Blocking Test

A historically-grounded simulation of the Battle of Gettysburg, built the
fleet's way: real terrain data, the record as the source of truth, and the
battle *blocked like a play* — movements written as puppet-script lines that
any cast can re-perform.

**This first build is the blocking test, not a battle.** It proves, in one
artefact: real Gettysburg terrain in an Unreal-class engine running on the
Thor, one regiment marching one recorded movement on puppet-script blocking,
a sun driven by the battle's own clock, and the measured frame rate the whole
route stands on.

![Blocking test: the lead regiment of Vincent's brigade deploying on the southern slope of Little Round Top, 16:26, 2 July 1863](docs/screenshot.png)

## What is proven (measured, this build)

- **Engine route: Godot 4.4.1 (native ARM64 Linux, MIT) on the Thor.**
  Vulkan 1.4.329, Forward+ renderer, device "NVIDIA Thor".
  **Frame rate: 194.6 fps average / 174 min at 1280×720, vsync off**,
  camera orbiting Little Round Top over the full 512×512 heightfield
  (262,144 verts) with 500 instanced figures and shadows on.
  (On the 60 Hz desktop display, vsync caps the same scene at 60.1 fps.)
  Reproduce: `godot --path . --resolution 1280x720 -- --benchmark`
- **Terrain is real.** USGS **3DEP 1 arc-second DEM** (tile `n40w078`),
  cropped to the research report's simulation bbox
  (lat 39.75–39.88, lon −77.29…−77.17; 10,275 × 14,434 m at true scale,
  no vertical exaggeration), resampled to a 512×512 grid (~20 × 28 m
  postings). Fetch: `tools/fetch_dem_gettysburg.py` (3DEP preferred;
  SRTM via AWS skadi is the labelled fallback, after the Foundry pattern).
  DEM spot-checks against the research table: Little Round Top 659 ft
  (report 650–664), Cemetery Hill 599 ft (report ~610), Big Round Top
  749 ft (report 785–793 — point-sampling on a boulder summit reads low).
- **The ground is named in-world.** Labelled from the research, not vibes:
  Cemetery Hill, Cemetery Ridge, Little Round Top, Big Round Top,
  Seminary Ridge, Devil's Den, the Peach Orchard, Plum Run.
- **One regiment, one recorded movement.** ~500 instanced figures as a
  formation system (column of fours → two-rank line of battle, with a
  colour-bearer) marching **Vincent's brigade's lead regiment to Little
  Round Top, 2 July 1863, entering 16:16 and standing on the southern
  crest by 16:30** — the movement the research timeline records at
  ~16:15–16:30, ~10 minutes ahead of the Confederate arrival.
  Blocked in [`blocking/vincent_lrt.blocking`](blocking/vincent_lrt.blocking):
  `ENTER / MOVE / FACE / HALT` lines with clock times — the puppet-script
  mechanic from the estate's SCUMM line, so the scene is re-performable
  with a different cast. Pause, scrub (rewind), and replay all work.
  Implied pace over the blocked path: **119 yd/min over 1,517 m in
  14 min** — a hard quick-time (period quick time 109 yd/min;
  double-quick 151 yd/min). Research times carry **±20–30 min source
  variance**; the blocking uses the central reading and says so in-world.
- **July 2 sun.** The directional light is computed from the battle's
  clock: 2 July 1863, lat 39.815°, solar declination +23.1°; at 16:26 the
  sun stands at elevation ~32°, azimuth ~274° (WNW). Local mean time is
  treated as clock time — an approximation smaller than the source
  variance in the times themselves.

## Provenance rule

Every asset carries its source. Terrain: USGS 3DEP (public domain),
tile and crop recorded in `data/meta.json`. Figures: procedural capsules
generated in code (no external model). Blocking: the research report's
timeline (NPS / Pfanz / Sears synthesis; see the report for the full
source list). Nothing enters silently; downloaded assets in future
builds get a source/licence line here before they ship.

## Honest gaps

- **One regiment, one movement, 45 minutes of one afternoon.** No other
  units, no combat, no morale, no artillery — yet. The formation system
  is built to be cast many times; the battle is content on top of it.
- **No vegetation, buildings, roads, fences, or stone walls.** The 1863
  landscape layer (woodlots, orchards, the Trostle farm, the road net)
  is builder-program work that has not been done. The terrain is the
  modern DEM: modern road cuts and the park's monument-era grading are
  in it, uncorrected.
- **DEM caveats.** 153 cells of a tile-edge artefact (<100 m) in the
  southern lowlands were replaced by neighbour means (recorded in
  `data/meta.json`); the far-southern lowlands still read ~20–40 m low
  against GNIS spot heights. The battlefield core spot-checks clean.
  A 1 m 3DEP DTM pass is the known upgrade.
- **Figures are capsules.** A regiment is a formation system — position,
  facing, cohesion — and the figure is texture. Low-poly soldier models
  are a later asset pass, not a simulation change.
- **Depth fog is off.** Godot's depth fog washed the heightfield out at
  battlefield ranges in this configuration; disabled rather than tuned,
  recorded here instead of hidden.
- **No streaming client yet.** The build runs on the Thor's desktop;
  the Aura-pattern stream (heavy box renders, light screen plays) is
  the stated route and is unproven for this build.
- **EdenLive-class cinematic passes** over recorded tapes remain a
  later garnish, per the engine inventory — not the engine, not the plan.

## Run it

On the Thor (Godot 4.4.1 ARM64 at `~/godot/`):

```
cd ~/gettysburg-sim
DISPLAY=:1 ~/godot/Godot_v4.4.1-stable_linux.arm64 --path .
```

Click the scene to capture the mouse; WASD/QE fly, Shift fast, Esc
releases. Space is in the panel: Pause, Replay, a time scrubber
(16:00–16:45), and speed from 1× to 240×.

## Lineage

Engine choice and asset pipeline: `NOTES/2026-12-27-gettysburg-engine-inventory.md`
(synergy). Blocking mechanic: the SCUMM survey (`2026-12-27-scumm-line.md`) —
puppet.js blocking scripts, re-performance over re-emission. Historical
foundation: the Gettysburg deep-research report (terrain, order of battle,
timeline, period movement rates), filed with the fleet's research notes.
Doctrine, in Casey's words: *gaming engines are really just simulation
engines built to be worth playing.*

MIT licence.
