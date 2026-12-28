# Battle dressing — what shipped, what it cost, what is still bare

Casey's verdict on the second build's video was "bare — doesn't seem
like a battle scene or a game." This pass closes the closable visual
gaps against the genre (Ultimate General: Gettysburg, Total War,
War of Rights, Grand Tactician), in the order a viewer's eye notices
them: smoke, density and colours, animation, ground cover, sound.
Everything here is procedural and in-repo; no downloaded assets.

Frame floor held throughout: **≥60 fps at 1280×720** on the Thor,
full-field benchmark orbit (the `--benchmark` route), measured after
dressing under normal fleet load. Numbers in §7.

## §1 Powder smoke

Period accounts of July 2 describe fields hidden by powder smoke for
minutes at a time. The sim now carries it:

- One `MultiMesh` pool of **720 billboarded soft sprites** (custom
  shader: cylindrical billboard, per-instance tint/alpha), one draw
  call. The sprite texture is procedural — six overlapping radial
  blobs on a 128×128 canvas.
- **Volley puffs**: while a unit is in action (see the engagement
  note below), a volley every **0.45 sim-minutes** lays 8–26 puffs
  along its front rank. Puffs are born at 1.6–2.6 m, swell to
  8–13 m, drift on a light WNW air (0.10, 0.045 m per sim-second,
  plus a slow rise), and live **1.1–2.6 sim-minutes** — so a firing
  line builds the hanging bank the accounts describe instead of a
  row of puffs that vanish.
- **Artillery puffs**: every 0.8 sim-minutes an engaged unit's
  nearest enemy battery fires — 4 larger puffs (to 9–14 m) along
  its gun line.
- **Ground haze**: broad, faint sheets (22–42 m, alpha 0.075) laid
  along Plum Run's course from the landscape layer's water feature,
  renewing in place. The Valley of Death sits in its own weather.

**The engagement note (honesty)**: the score has no FIRE verb, so
combat is *inferred from the record's own geometry*: a unit is in
action when it is deployed (deploy blend > 0.55) and an enemy line
stands within **550 m** or an enemy battery within **620 m**. That
single inferred state drives the smoke, the fire/load cycle, the
fallen, and the positional sounds. It is an inference, labelled as
one — the score itself is unchanged.

## §2 Density and colours

- **Period spacing**: the two-rank line now stands at **0.56 m per
  file — 22 inches**, the period file width (Hardee's Tactics), at
  0.9 m rank spacing. (Was 0.62 m.) Column of fours unchanged.
- **Two stands of colours per regiment-actor**, carried at the
  centre, where the score already placed its single colour:
  USA — the **34-star national colour** (the flag of 2 July 1863;
  West Virginia's star joined the canton on 4 July) and a blue
  **regimental colour** with a gilt device; CSA — the **battle
  flag** and the **Second National** ("Stainless Banner", May
  1863). All four are procedural canvas textures drawn in code.
- **Cloth wave**: the colours are subdivided planes (14×8) under a
  vertex shader — a travelling sine wave whose amplitude grows from
  hoist to fly. The old flat quads are gone.

## §3 Animation — bone-less, stated plainly

The minted figure is one rigid low-poly mesh; there are no bones and
this pass did not add any. The cycles live in the per-instance
transforms, and at capture distance they read:

- **March**: the existing bob gains a roll (±0.045 rad at step
  frequency, per-file phase) and a slight forward pitch — the column
  sways instead of gliding.
- **Fire/load**: an engaged, deployed line runs a **~21 sim-second
  cycle**, staggered per figure by a hash so the line ripples:
  aim (pitch −0.07) → recoil (+0.05) → load (head down, pitch
  +0.13, sink 0.05 m). The rear rank works a slower loading cycle.
- **Fall state**: exposure accrues while a unit is in action; the
  fallen fraction grows over **30 sim-minutes** to a per-unit cap
  set from the afternoon's known cost (Law 16%, Barksdale 15%,
  Ward 13%, Kershaw 13%, Robertson 12%, Semmes 11%, Vincent 10%,
  Caldwell 9%, 20th Maine 8%). Fallen figures tip forward off their
  feet where they stood, with yaw scatter, and stay.

## §4 Ground cover

Three more draw calls, instanced cross-quads under a wind-sway
vertex shader (procedural blade textures, alpha-discard):

- **The Wheatfield stands in wheat**: 9,000 instances, ~1 m gold
  stalks with seed heads, scattered in the landscape layer's field
  polygon.
- **Grass**: 3,400 instances — in the two orchard polygons and along
  Plum Run's banks.
- **Scrub on the Round Tops**: 1,500 dark tufts scattered by DEM
  slope (kept where the gradient bares rock) around Little and Big
  Round Top.

## §5 Soundscape

Fully procedural — see `AUDIO.md`. `tools/make_audio.py` (numpy)
synthesises a musket volley, an artillery boom, a 60 s wind-and-
distant-fire bed, and a 48 s mixed battle minute. In the sim: the
bed loops quietly; each unit has a positional volley voice and each
battery a positional artillery voice, played from where the fire
happens. The mixed track is muxed onto the dressed video tapes.
No recordings, no downloads, nothing unlicensed — that was the
constraint, and procedural was the choice it pointed to anyway:
the generator is the asset, like the minted figures.

## §6 Captures

- `--shot NAME` stages a dressed beat (clock set, battle *warmed*
  — combat steps run in fast-forward so the smoke banks and fallen
  are already lived-in), hides HUD and labels, saves a still:
  `vincent-crest` (16:47), `wheatfield` (17:54), `peach-orchard`
  (18:58), `wide` (17:32).
- `--tape NAME` flies a slow camera along a beat while the clock
  runs (`vincent`, `peach`), for video. `--clean` hides HUD/labels
  for manual captures. The sibling lane's `--clean-capture` is
  untouched.

## §7 Frame rate (Thor, 1280×720, `--benchmark` orbit, fleet load)

- Before dressing (this clone, measured the same night, same
  route): **181.9 avg / 180.0 min fps** — the README's 114.2 figure
  was taken under heavier fleet load; both are on the record.
- After dressing, all five items in, same night and route:
  **172.9 avg / 165.0 min fps** (load average ~4.2 at the run).
  Dressing cost ≈ 5% of average frame rate.
- Floor: 60 fps. Headroom was large (the undressed field ran
  114–182 fps depending on load), so no density trades were needed;
  if a future dressing item breaks the floor, its counts are the
  consts at the top of the dressing sections in `scripts/main.gd`
  (SMOKE_MAX, WHEAT_COUNT, GRASS_COUNT, SCRUB_COUNT).

## §8 What remains below par, honestly

- Figures are still rigid meshes: no limbs move. The fire/load
  cycle is posture and rhythm, not hands and ramrods; a close
  camera will see it. Real skeletal figures are a minting project,
  not a dressing item.
- Smoke sprites are soft billboards — no volumetric shadowing, and
  two puffs crossing can show their discs at grazing angles.
- The engagement model is range geometry, not adjudication: no
  morale, no ammunition, no routs. The score's own honest-gaps list
  still stands; dressing made the afternoon *look* fought, it did
  not make it a combat simulation.
- Flags wave in a steady wind that does not gust with the firing;
  the regimental colour's device is a gilt ring-and-disc stand-in
  for the painted eagle, named as such in the code.
