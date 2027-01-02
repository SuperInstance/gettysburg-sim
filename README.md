# Gettysburg Sim

A historically-grounded simulation of the Battle of Gettysburg, built the
fleet's way: real terrain data, the record as the source of truth, and the
battle *blocked like a play* — movements written as puppet-script lines that
any cast can re-perform.

The first build was the blocking test: one regiment, one movement, the
engine route proven. **The second build is the afternoon itself**: the
full July-2 southern sector as a score — nine brigade actors on one
battle clock (15:55–19:45), every beat addressed in the tile tree, the
1863 landscape on the ground, minted soldiers in the ranks, guns at the
batteries, and one real decision a visitor can make and watch cost
something.

![Blocking test: the lead regiment of Vincent's brigade deploying on the southern slope of Little Round Top, 16:26, 2 July 1863](docs/screenshot.png)

## The afternoon, built (second build, 2026-12-27)

- **Tile-tree addressing** (`docs/TILES.md`, `data/tiles.json`):
  APPLICATION.md §10.3 made concrete — `gb/q<digits>` quadtree tiles
  (~451 m leaves over the DEM extent), `gb/room/<slug>` named rooms,
  `gb/unit/...` unit rooms. Every blocking beat carries its tile
  address; `tools/build_tiles.py --check` recomputes every annotation
  from lat/lon and fails on disagreement.
- **The full afternoon score** (`docs/SCORE.md`, `blocking/`): Ward,
  Law, Robertson, Vincent's lead regiment, the 20th Maine, Kershaw,
  Semmes, Caldwell, Barksdale — 4,920 figures on one clock, each file
  sourced in its header from the research report, times ±20–30 min,
  disputes (the 20th Maine's charge hour; Caldwell's timing) stated,
  not smoothed. Who is deliberately not blocked yet is listed in
  SCORE.md.
- **The 1863 landscape, first cut** (`data/landscape_1863.json`):
  23 features from the Warren/Bachelder layer as described in the
  research — roads, Plum Run, post-and-rail and stone fences (841
  instanced sections), woodlots (489 trees), orchards (1,006 trees at
  historic 8 m spacing), the Wheatfield, five farms. Every feature
  carries provenance, a confidence grade, and its room + tile
  address. Nothing claims to be a digitisation of the period sheets.
- **Figures** (`tools/mint_assets.py`, `assets/`): a low-poly soldier
  minted in Blender in-repo — one geometry, Union and Confederate
  palettes (152/192 tris) — and a Napoleon-class gun (396 tris);
  32 pieces placed in 6 batteries from `data/guns.json`, which records
  that the Napoleon stands in for Parrott and Ordnance rifles.
- **Agency** (`docs/AGENCY.md`): one real decision — delay Barksdale
  by two minutes before his 18:28 step-off (button or key B). A
  director action, logged on the tape with both branches measured in
  `tape/branch_ab.jsonl`: at 19:12 the historical brigade stands on
  Bigelow's position; the delayed one is 43 m short of it, finishing
  under a sun 0.32° further gone.
- **Frame rate after all of it** (Thor, 1280×720, benchmark orbit over
  Little Round Top at 17:30, full field staged): **114.2 fps average /
  102.0 min** — against 136.6/105.0 for this session's single-unit
  capsule build on the same route, and the first build's 194.6 avg at
  500 capsules on the desktop. Ten times the figures plus the whole
  landscape for ~16% of average frame rate. Runs were taken under
  varying fleet load; the method is stated in each commit.

## What is proven (measured, first build)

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
  DEM spot-checks against the research table (grid max within 100 m of
  each mapped point, the D2 method): Little Round Top 663 ft
  (report 650–664), Cemetery Hill 614 ft (report ~610–627), Big Round
  Top 779 ft (report 785–793 — the 1 m lidar ground, corrected
  2026-12-28 under Duet R5 test D2; the native 1 m summit sample is
  785 ft and the residual is the output cells averaging the cone —
  full record in docs/DUET-R5-DLIST-RESULTS.md).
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
tile and crop recorded in `data/meta.json`. Figures and guns: minted
in-repo by `tools/mint_assets.py` (Blender; the script is the asset,
the GLB is a cache) — no downloaded models. Landscape: per-feature
provenance and confidence in `data/landscape_1863.json`. Blocking:
the research report's timeline (NPS / Pfanz / Sears synthesis; see the
report for the full source list), per-file headers. Nothing enters
silently; downloaded assets in future builds get a source/licence line
here before they ship.

## The Narrator's voice

**The public site never calls a voice service for a visitor.** Every sound
it plays is made ahead of time and shipped as a static file: the recorded
clips in `narrator/assets/`, listed with their text and their own
provenance in `narrator/assets/manifest.json`. A visitor gets files, not
a call. Clips may be made with ElevenLabs or with MiniMax; the rule is the
same either way — made ahead of time, shipped as a file.

**The direct ElevenLabs path is for making the clips, or for a private
local setup.** `narrator/voice_elevenlabs.py` (`eleven_multilingual_v2`)
and the VM-hosted bridge in `narrator/voice.py` are that path. The
bridge is reached over a loopback SSH forward to the VM where the key
lives, so the Thor never holds the key, and it is enabled only when
`ELEVENLABS_API_KEY` is set in the environment. The deployed narrator
service has no spoken leg at all: a reply arrives as text, and the panel
says so rather than pretending otherwise. A local run that has neither
the pack nor the bridge falls back to Piper, and if that fails, to text
only — voice is a register, not a gate.

**Credit to ElevenLabs** (https://elevenlabs.io), whose text-to-speech
models produced the recorded narrator audio in `narrator/assets/`. The
voice ids are per-register settings (`ELEVENLABS_VOICE_PERIOD`,
`ELEVENLABS_VOICE_DOCENT`) and default to ElevenLabs' public voice
catalog. The recorded files carry their own provenance in
`narrator/assets/manifest.json`.

## Honest gaps

- **It is a score, not a combat simulation.** Formations move, deploy,
  face and halt where the record puts them; nothing adjudicates fire,
  casualties, morale or ammunition — the record's necessary mechanics
  (research report S4: an ammo counter per regiment is historically
  necessary) are future work, named as such.
- **The landscape is a first cut.** Features are placed from the
  research report's geography and modern traces, each with its
  confidence on the record — not digitised from the Warren/Bachelder
  sheets. The terrain is the modern DEM: modern road cuts and the
  park's monument-era grading are in it, uncorrected.
- **DEM caveats.** 153 cells of a tile-edge artefact (<100 m) in the
  southern lowlands were replaced by neighbour means (recorded in
  `data/meta.json`); the far-southern lowlands still read ~20–40 m low
  against GNIS spot heights. The battlefield core spot-checks clean.
  A 1 m 3DEP DTM pass is the known upgrade.
- **One decision.** Agency has exactly one decision point, one unit,
  one magnitude; the delayed brigade walks the same road two minutes
  later and nobody reacts to it. The plumbing (director action,
  branch, tape, measured consequence) is the prototype's claim.
- **Depth fog is off.** Godot's depth fog washed the heightfield out at
  battlefield ranges in this configuration; disabled rather than tuned,
  recorded here instead of hidden.
- **No streaming client yet.** The build runs on the Thor's desktop;
  the Aura-pattern stream (heavy box renders, light screen plays) is
  the stated route and is unproven for this build.
- **EdenLive-class cinematic passes** over recorded tapes remain a
  later garnish, per the engine inventory — not the engine, not the plan.

## Run it

On the Thor (Godot 4.4.1 ARM64 at `~/godot/`). A fresh clone needs one
import pass before the minted assets load (`godot --headless --editor
--import --path . --quit`); without it the figures honestly fall back
to capsules and say so in the log.

```
cd ~/gettysburg-sim
DISPLAY=:1 ~/godot/Godot_v4.4.1-stable_linux.arm64 --path .
```

Click the scene to capture the mouse; WASD/QE fly, Shift fast, Esc
releases. The panel carries Pause, Replay, a time scrubber
(15:55–19:45), speed from 1× to 240×, and the agency button
(**Delay Barksdale 2 min**, key B, live until 18:28). The headquarters
orders board (top right) lists every verb and carries GO TO buttons
and a hold-to-fly pad; once you take the reins it folds to a one-line
summary — key H (or clicking the line) brings the full board back.
Headless
measurements: `-- --benchmark` (frame rate) and `-- --agency-ab`
(writes `tape/branch_ab.jsonl`).

## Lineage

Engine choice and asset pipeline: `NOTES/2026-12-27-gettysburg-engine-inventory.md`
(synergy). Blocking mechanic: the SCUMM survey (`2026-12-27-scumm-line.md`) —
puppet.js blocking scripts, re-performance over re-emission. Historical
foundation: the Gettysburg deep-research report (terrain, order of battle,
timeline, period movement rates), filed with the fleet's research notes.
Doctrine, in Casey's words: *gaming engines are really just simulation
engines built to be worth playing.*

MIT licence.
