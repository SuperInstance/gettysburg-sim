# Genre Benchmark — gettysburg-sim vs. its peers

**Refresh note (2026-12-28, post-dressing):** this benchmark was
scored against the undressed build. Since that scoring, the
dressing pass has shipped (powder smoke, a boneless animation
cycle, fully procedural audio, period 0.56 m-per-file spacing,
regimental colours, ground cover), the eight remaining sector
formations have been blocked (17 actors / 8,377 figures), the
narrator has entered the visit, and cold-player confusion has
been re-measured (0.33 in run 03, 0.40 in run 04). Every "us"
figure below has been refreshed to current main; the peer
figures and their UNVERIFIED blanks are unchanged from the
original scoring.

**Date:** 2026-12-28. **Trigger:** the first video material was judged
"bare — doesn't seem like a battle scene or a game." This document
measures that judgement, dimension by dimension, against the genre.

**Method.** Every cell is *their number / our number / source*.
Peer numbers come only from primary or published sources (developer
pages, the shipped field manual, Steam store pages, developer patch
notes and dev blogs, period drill manuals). Where a peer number
could not be verified from such a source it is marked **UNVERIFIED**
and left as a claim-shape, not a number. Our numbers come only from
this repo's own measured records (`docs/SCORE.md`, `docs/TILES.md`,
`docs/SPLAT-BENCH.md`, `docs/APPLICATION.md`, `docs/AGENCY.md`,
`playtest/ROCKS.md`, `playtest/RUN-*.md`, `README.md`,
`blocking/*.blocking` headers, `scripts/main.gd` formation code) —
where the brief's summary and the repo differed, the repo was used.

**Peers.** *Ultimate General: Gettysburg* (UG:G — the direct peer,
same battle), *Total War: Napoleon* (NTW) and *Total War: Shogun 2*
(S2) (gunpowder-era Total War; S2's Fall of the Samurai is the
gunpowder case, its unit-size table is the published one),
*War of Rights* (WoR), *Grand Tactician: The Civil War* (GT).

---

## 0. Our baseline (all measured, all from this repo)

| Fact | Value | Source (in-repo) |
|---|---|---|
| Window simulated | 15:55–19:45, July 2, 1863, southern sector | `docs/SCORE.md` |
| Units (actors) blocked | **17** actors — the original nine (Ward, Law, Robertson, Vincent's lead regiment, 20th Maine, Kershaw, Semmes, Caldwell, Barksdale) plus Benning, G. T. Anderson, Wofford, Graham, Humphreys, Willard, McGilvery, 1st Minnesota (D7 blocking) | `docs/SCORE.md` table; `docs/D7-BLOCKING.md` |
| Figures on the field | **8,377** | `README.md`; per-actor counts in `blocking/*.blocking` headers (original nine 700/700/700/630/580/530/500/450/130; D7 additions 470/480/470/500/700/520/230/87) |
| Figure scale | **1 figure per 3 men**, capped at 700 per actor (Vincent's lead regiment keeps its original 500; the 20th Maine is 130 figures for ~386 men) | `docs/SCORE.md` conventions; blocking headers |
| Men represented | ≈14,700 for the original nine (sum of header strengths: ~2,100 + ~2,150 + ~1,900 + ~500 + ~386 + ~1,750 + ~1,350 + ~1,600 + ~3,000); the eight added formations carry their strengths in their own headers | `blocking/*.blocking` headers |
| Figure geometry | 152 tris (Union) / 192 tris (Confederate); gun 396 tris; 32 guns in 6 batteries | `README.md` |
| Landscape | 23 sourced features; **841** instanced fence sections; **489** woodlot trees + **1,006** orchard trees = **1,495 trees**; 5 farms | `README.md`; `data/landscape_1863.json` |
| Colours & ground cover | Two stands of colours per regiment (34-star national + regimental for the US; battle flag + Second National for the CS) on procedural shader-waved cloth; 9,000 wheat instances in the Wheatfield, 3,400 grass (orchards, Plum Run banks), 1,500 slope-scattered scrub tufts on the Round Tops | `docs/DRESSING.md` |
| Terrain | USGS 3DEP DEM, 10,275 × 14,434 m, true scale, no vertical exaggeration | `README.md` |
| Performance | **172.9 fps avg / 165.0 min at 1280×720**, full-field orbit, dressed build (8,377 figures + full landscape + smoke + audio), Thor (Godot 4.4.1, Vulkan Forward+); same-night undressed baseline on the same route 181.9 avg / 180.0 min (dressing cost ≈5%); the earlier 114.2 / 102.0 was recorded under heavier fleet load | `docs/DRESSING.md`; `README.md` |
| Combat resolution | **None** — "nothing adjudicates fire, casualties, morale or ammunition" | `README.md` honest gaps; `docs/SCORE.md` |
| Agency decisions | **1** (delay Barksdale +2 min; measured cost: at 19:12 historical brigade is on Bigelow's position, delayed is 43 m short) | `docs/AGENCY.md` |
| Smoke | **Present** — per-volley puffs that linger and drift, hanging banks over engaged lines, ground-haze sheets along Plum Run; driven by an inferred engagement state (deployed + enemy within range), honestly labelled — the score has no FIRE verb | `docs/DRESSING.md` |
| Animation cycles | **Present, boneless** — march sway/pitch, a ~21 sim-second fire/load cycle rippling per-figure, and a fall state (fallen fractions grow over 30 sim-minutes to per-unit caps from the afternoon's known cost); no skeletal articulation — posture and rhythm, not hands and ramrods. (At scoring: static pose + a 0.05 m march bob only.) | `docs/DRESSING.md`; `scripts/main.gd` |
| Audio | **Present, fully procedural** — volley, artillery, ambient bed, generated by `tools/make_audio.py` (provenance in `AUDIO.md`), positional voices in-sim, mix muxed onto the delivered tapes; below War of Rights' per-weapon standard. (At scoring: no audio of any kind.) | `docs/DRESSING.md`; `AUDIO.md` |

---

## 1. Figure density in a battle frame

Period standard (the thing a viewer's eye is calibrated by, whether
they know it or not):

| Measure | Period / peer | Us | Source |
|---|---|---|---|
| Ranks in line of battle | 2 | 2 | Casey, *Infantry Tactics* (1862), ¶15: "The formation of a regiment is in two ranks" — via CivilWarTalk's transcription of Casey |
| Frontage allowance per man | 22 in (0.559 m) per file | 0.56 m per file | Period manual tradition (front of a man = 22 in, *Manual for Noncommissioned Officers and Privates*, citing 1911 Drill Regulations' lineage); ours: `scripts/main.gd`, line offset `l_file * 0.56` (was 0.62 at scoring; the dressing pass adopted the period 22 in) |
| Rank distance | 13 in breast-to-back | 0.9 m rank offset | Casey ¶17: "distance from one rank to another will be thirteen inches, measured from the breasts of the rear rank men to the backs… of the front rank men"; ours: `l_rank * 0.9` |
| Figures per historical man | 1:1 (WoR, per player); UG:G / GT / TW use scaled figures (below) | **1:3** | `docs/SCORE.md` |
| Implied brigade frontage, ~2,100-man brigade (Ward) | ~1,050 files × 0.559 m ≈ **587 m** of shoulder-to-shoulder line | 700 figures = 350 files × 0.56 m ≈ **196 m** | Computed from the two rows above; Ward header strength ~2,100, figures 700 |

**Peer scale choices (for context, not density):** GT's developer
blog states GT1 builds units from "company blocks" of 4 soldier
models in 2 ranks, limits a battle to "a few thousand" soldier
models, and renders a 1,000-man regiment with "way less than a
hundred models… some 40" — a **1:25** visual scale (dev blog,
Steam news for app 654890). NTW line infantry is **160 men per
unit** on the standard unit-size table (Honga unit database,
sourced from game data). UG:G units "represent a brigade scaled to
hundreds of men" (developer's own feature description, RPGWatch
repost) — its exact figure-to-man ratio is **UNVERIFIED**.

**Verdict:** our per-figure spacing is now the period figure
itself (0.56 m per file, adopted in the dressing pass); our
*density* is still not period. At 1:3, every line is
one-third as long and one-third as crowded as the line it names.
A 2,100-man brigade reads on screen as a ~700-man battalion's
frontage. This is the single most "bare"-looking number in the
build, and it is a scale choice, not a performance limit (see §8).

## 2. Units engaged simultaneously in a full-afternoon frame

| Game | Units / men simultaneously | Us | Source |
|---|---|---|---|
| UG:G | Full order of battle of both armies; campaign "eventually you will command **tens of thousands of troops** during battle"; >80 battles in the campaign pool | 17 units / 8,377 figures (≈14,700 men represented by the original nine; added formations per their headers) | UG:G field manual FM 01-01 (Steam CDN) and iOS guide; developer site: "includes the full order of battle" |
| GT | Battles reported at "some **50,000 men in both armies**" (player report — treat as indicative, not a spec); 20 stand-alone battles, 5 campaigns; infantry brigade max strength 3,000 in-game | as above | Steam store page (features); Steam community battle report; GT manual figures quoted in Steam discussions (brigade 3,000 / cavalry 2,500 / artillery 250 recruits) |
| NTW | **20 units per army**; line infantry 160/unit ⇒ ≈3,200 infantry-equivalents per full army, ≈6,400 both sides in a 1v1 | as above | TWCenter unit-representation threads computing 160×20=3,200; Honga unit data (160 men) |
| S2 | **20 units per army** (40 with large-army control); melee infantry 160 on Huge (160/120/80/40 by size setting) | as above | Developer Q&A (Jack, TWCenter): "Melee infantry 160/120/80/40…"; multiple guides: 20-unit cap |
| WoR | **400 players** in one battle (current Steam description); officially supported cap raised 300→350 in Update 195 (2024-06-27), then 400-player support in Update 199 (2025-05-28, cited by Wikipedia) | as above | Steam store page ("engagements consisting of 400 players"); Update 195 patch notes |

**Verdict:** on *figures actually rendered*, we are competitive —
8,377 figures beats an NTW 1v1 (≈6,400 at 160×40 is the same order;
a single NTW army is ≈3,200) and dwarfs GT1's "few thousand models"
cap. On *units and men represented*, we are an order of magnitude
under the direct peer: UG:G fields both armies' full OOB over four
days; we field 17 of the July-2 southern sector's formations — the
eight named in the original scoring (Benning, G. T. Anderson,
Wofford, Graham, Humphreys, Willard, McGilvery, 1st Minnesota)
have since been blocked, and the formations still unblocked are
named in `docs/SCORE.md` with their reasons (De Trobriand, Weed,
Anderson's division/Hill, Ayres' Regulars, Crawford's Reserves).
Our frame is a sector; theirs is a battle.

## 3. Terrain dressing density

| Measure | Peer | Us | Source |
|---|---|---|---|
| Named/placed landscape features | UG:G: "every major location, house, ridge and hill depicted" (developer claim, uncounted — count **UNVERIFIED**) | **23** features, each with provenance + confidence grade | UG:G Steam page; ours: `README.md`, `data/landscape_1863.json` |
| Trees | Peer counts per km²: **UNVERIFIED** for all four peers (no published count found) | **1,495** (489 woodlot + 1,006 orchard at historic 8 m orchard spacing) over a 10,275 × 14,434 m DEM (≈148 km²) ⇒ ≈10 trees/km² averaged over the whole DEM, but concentrated in the sector's woodlots/orchards — a sector-only per-km² figure cannot be derived from the repo's records and is not claimed | `README.md` |
| Fences/walls | Period field: ~160 miles of fences/walls stood on the Gettysburg field (research report S1, quoted in our landscape data) | **841** instanced fence sections | `README.md`; `data/landscape_1863.json` (Emmitsburg Road fence provenance) |
| Structures | WoR: 47 historically accurate skirmish areas across Antietam/South Mountain/Harpers Ferry (count of *areas*, not buildings) | **5 farms** named in the landscape layer | WoR Steam page; ours: `README.md` |

**Verdict:** honestly unscorable as a density race — no peer
publishes trees/fences/structures per km², and inventing those
numbers is exactly what this benchmark refuses to do. What *is*
scorable: our dressing is 23 features on a 148 km² sheet of real
terrain, i.e. the contested southern sector carries fences, two
classes of trees and five farms, and everything outside the named
features is bare DEM. Peers ship a fully dressed, art-directed map
(UG:G: satellite + historical-map blend as a finished art style).
The gap is *coverage and finish*, not a countable density deficit.
Since the original scoring, ground cover has landed inside the
contested sector (9,000 wheat instances in the Wheatfield, 3,400
grass, 1,500 scrub tufts — `docs/DRESSING.md`); the coverage gap
outside the named sector stands as scored.

## 4. Smoke & atmosphere

| Measure | Period / peer | Us | Source |
|---|---|---|---|
| Smoke persistence (period reality) | Black powder: ~56% of the charge expelled as solid particulates; smoke "totally obscuring the designated target after about fifteen minutes" of cannonade in still air (Park Service guide account, CivilWarTalk artillery thread); Brown University exhibit: black powder "quickly generates a smoky haze, obscuring the view of the front lines" | **Present** — per-volley puffs lingering and drifting, hanging banks over engaged lines, ground-haze sheets along Plum Run (`docs/DRESSING.md`); persistence is artistic, not a measured match to the period ~15-minute figure. (At scoring: **0** — no smoke, no dust, no muzzle effects; depth fog explicitly off.) | Nosworthy/Hess synthesis and Guelzo, *Gettysburg: The Last Invasion* (visibility "reduced to almost nil" once infantry engaged); ours: `docs/DRESSING.md` |
| In-game smoke | WoR: reviewers and store copy cite drifting smoke as a core mechanic-feel ("Bullet drop, drifting smoke and slow reloads make each shot matter"); GT/UG:G/TW all render volley and artillery smoke (existence verified in reviews/gameplay records; persistence time in seconds **UNVERIFIED** for every peer) | **Present** — billboard sprites; soft puffs can show their discs at grazing angles, no volumetric shadowing | WoR Yamood review summary of Steam description; peer persistence: UNVERIFIED; ours: `docs/DRESSING.md` |
| Dust / march effects | Peer values **UNVERIFIED** | Ground-haze sheets present; no dedicated march-dust system | — |

**Verdict:** this was the dimension where "doesn't seem like a
battle" was literally true. A July-2 frame without powder smoke is
a frame no period account describes: after the first volleys the
historical battlefield *disappeared* into smoke banks. Every peer
renders smoke; at scoring we rendered none, with fog disabled —
air clearer than a parade ground's (peers ≥1, us 0). The dressing
pass has since shipped smoke (puffs, banks, haze): the air now
says "battle". What remains unproven is persistence and density
against the period account — whether our smoke obscures like the
record's fifteen-minute banks is unmeasured, not established.

## 5. Animation states per figure

Minimum rubric set: march / fire / load / fall / rout.

| Game | States verified | Us | Source |
|---|---|---|---|
| WoR | At least: march (incl. double-quick), aim/fire, **2 distinct musket reload variations** (2nd added in Update 166 specifically to match the period manual of arms), kneel reload, melee (sword + rifle-club), artillery drill as separate steps (sponge / insert / ram / prime / fire / push — 6+ interactions), fall/wound states. Count of distinct states ≥10, exact total **UNVERIFIED** | **3 of 5 rubric states, all boneless** (march sway/pitch; ~21 sim-second fire/load cycle; fall state) — at scoring: 0 cycles, static pose + 0.05 m march bob | WoR Update 166 & 169 patch notes (SteamDB); ours: `docs/DRESSING.md` |
| UG:G | Units move in line/column, exchange gunfire, melee, rout (morale breaks and retreats are core systems) — state *existence* verified; per-figure cycle count **UNVERIFIED** (top-down sprites/figures at army scale) | 3 of 5 (boneless) | UG:G manual (morale, retreat, fire systems); developer features; ours: `docs/DRESSING.md` |
| NTW / S2 | Full motion-captured sets: march, fire by rank/platoon, reload, melee, fall, rout — existence verified across reviews and the games' published ability lists (fire-and-advance, square, etc.); exact cycle count **UNVERIFIED** | 3 of 5 (boneless) | Honga unit data (abilities lists); TWCenter; ours: `docs/DRESSING.md` |
| GT | Company-block models animate march/fire; per-figure state count **UNVERIFIED** | 3 of 5 (boneless) | GT dev blog (company-block system); ours: `docs/DRESSING.md` |
| **Us** | — | **march: sway/pitch (boneless); fire/load: a ~21 sim-second cycle rippling per-figure; fall: present (fallen fractions grow over 30 sim-minutes to per-unit caps); rout: none (no morale exists)** = **3 of 5** rubric states, none skeletal. (At scoring: 0 of 5.) | `docs/DRESSING.md`; `scripts/main.gd`; `docs/SCORE.md` (no combat adjudication) |

**Verdict:** 0 of 5 at scoring, against a field where even the
most abstract peer (UG:G) visibly fires, breaks and runs. The
dressing pass brought 3 of 5 — march, fire/load, fall — all
boneless: posture and rhythm, not hands and ramrods, and a close
camera can see it. Rout remains absent because morale does not
exist. A static-posed figure that translates is a counter on a
map, not a soldier; ours now at least move like a line at work —
this remains the second thing a viewer's eye catches, after smoke.

## 6. Audio

| Game | Audio | Us | Source |
|---|---|---|---|
| UG:G | Music + battle sound (volleys, artillery); sound/music levels are in the shipped Options | **Present, procedural** | UG:G manual / iOS guide (Options: music/sound levels); ours: `AUDIO.md` |
| GT | Original soundtrack of period music + drum & fife (41 traditional tunes across two soundtrack volumes); review: "the rumble of cannonades and musketry giving battles life" (mixing criticised) | **Present, procedural** (no period music) | Steam store page; grandtactician.com; Cultured Vultures review; ours: `AUDIO.md` |
| NTW / S2 | Full CA sound design: volleys, artillery, ambient, music (no published track/effect count — **UNVERIFIED** as a count) | **Present, procedural** (no music) | General published record; count UNVERIFIED; ours: `AUDIO.md` |
| WoR | Positional 3D voice, weapon and artillery sounds per weapon (patch notes routinely fix/add per-weapon firing sounds, e.g. buck-and-ball), menu music tracks | **Present, procedural** (positional; not per-weapon) | WoR Update 166 patch notes; ours: `AUDIO.md` |
| **Us** | — | **Present: volleys, artillery, ambient bed — fully procedural, generated in-repo (`tools/make_audio.py`, provenance `AUDIO.md`), positional in-sim, muxed onto the delivered tapes. No period music; not per-weapon.** (At scoring: 0 channels; our clips were silent.) | `docs/DRESSING.md`; `AUDIO.md` |

**Verdict:** 0 against 4 of 4 at scoring. Silence is the cheapest
gap to start closing and the one a video viewer notices in the
first second — a battle video with no sound reads as a screen
recording of a diorama. The dressing pass closed the silence with
a fully procedural bed (volley, artillery, ambient); the remaining
gap is per-weapon fidelity and period music.

## 7. Camera language & UI legibility

Evidence standard here is our own playtest record (ROCKS), because
that is what "legibility" means measured instead of asserted.

| Measure | Peer | Us | Source |
|---|---|---|---|
| Command/camera language | UG:G: drag-arrow movement ("hold down the mouse and swipe your troops… arrow indicating their route"), unit self-alignment, armies' strength bar, per-unit morale/condition readouts at a glance | Free-fly WASD/QE only; one agency button; pause/replay/scrub/speed panel | GameWatcher preview; UG:G manual; ours: `README.md` run instructions |
| Cold-visitor outcome | Peers ship tutorials/onboarding (UG:G interactive tutorial in main menu; GT 1.0 added tutorials + in-game field manual) | **0 of 4** persona visitors would return (run 01); seeing-player confusion **0.733** mean, enjoyment 0.467 (run 02), re-measured after the discoverability work: confusion **0.33** (run 03) / **0.40** (run 04), enjoyment 0.68 / 0.70 — but run 04's seat read and recited the controls without ever firing one (comprehension without actuation) | UG:G manual; PCGamesN on GT 1.0; ours: `playtest/RUN-2026-12-27-01.md`, `RUN-2026-12-27-02.md`, `RUN-2026-12-27-03.md`, `RUN-2026-12-28-04.md` |
| Charted UI rocks | — | **R-1** no narrator — **closed**: the narrator now stands inside the scene (ASK THE NARRATOR panel, key N; `docs/NARRATOR-IN-VISIT.md`); **R-3** no stances/orders — visitor can only fly; **R-10** controls undiscoverable — **dented, not struck**: orders board + orientation flight + clickable verbs shipped, confusion fell to 0.33–0.40, but run 04's cold seat comprehended without actuating (0 named-control fires); **R-11** UI text firehose — board component **fixed** (served text/step 1,552 → 826 in run 04), rock stands reshaped; **R-2 reshaped**: the battle exists but nothing routes a cold player to it | `playtest/ROCKS.md` |

**Verdict:** our camera is a drone, not a battle camera: no
director cuts, no named-place jumps in the visit's first minute,
no unit-follow (the Rider stance is design-only, `docs/APPLICATION.md`).
Peers lead with an army-level view where every unit's state is
legible at a glance; our own measured record at scoring said a
cold visitor could not discover how to move, could not ask what
they were looking at, and would not return (0/4). Since then the
narrator has entered the visit, the orders board and orientation
flight shipped, and confusion fell to 0.33–0.40 — but actuation,
a cold player actually firing a named control unaided, remains
unproven (run 04: comprehension without actuation). This
dimension is still not close.

## 8. Performance

| Game | fps @ resolution @ hardware | Us | Source |
|---|---|---|---|
| **Us** | **172.9 avg / 165.0 min @ 1280×720**, Thor (Jetson AGX Thor, Godot 4.4.1 Vulkan Forward+), dressed full field: 8,377 figures + landscape + smoke + audio, full-field orbit route. Same-night undressed baseline on the same route: 181.9 avg / 180.0 min (dressing cost ≈5%). Earlier points: 114.2 avg / 102.0 min under heavier fleet load at 4,920 figures; 194.6 avg / 174 min with 500 figures; splat route measured separately (271k splats 94.3 fps → 4.34M splats 24.2 fps) | — | `docs/DRESSING.md`; `README.md`; `docs/SPLAT-BENCH.md` |
| UG:G / GT / NTW / S2 / WoR | **UNVERIFIED** — no peer publishes an fps figure at a stated resolution on stated hardware in a primary source found for this benchmark. (WoR's Update 195 notes only that the last 50 players from 350→400 cost too much client performance "when not using the latest and greatest of hardware" — a qualitative admission, not a number.) | — | WoR Update 195 patch notes; absence recorded honestly for the rest |

**Verdict:** the one dimension we win outright, and the win is
the headroom that paid for §§1, 4 and 5: the dressing pass spent
≈5% of frame (181.9 → 172.9 avg on the same route) to buy smoke,
animation, audio and 3,457 more figures, and the floor never
threatened the 60 fps requirement. Tripling figure density (to
1:1) is affordable *on this evidence* until a re-benchmark says
otherwise — the 165.0 fps dressed minimum is the number to
defend, and every further increment should be measured against it.

## 9. Combat & agency (context dimension — why "game" was in the judgement)

| Measure | Peer | Us | Source |
|---|---|---|---|
| Combat resolution | All four peers resolve fire, casualties, morale and rout continuously | **None** | `docs/SCORE.md`; peer manuals/store pages |
| Decisions available to the visitor | UG:G: every unit, every minute; GT: army + nation; NTW/S2: 20 units in real time; WoR: your own body in the line | **1** decision, one unit, one magnitude (+2 min), window closes at 18:28 | `docs/AGENCY.md` |

---

## Worst gaps (ranked by what a viewer's eye notices first)

1. **No smoke, no atmosphere (§4).** Their number: every peer
   renders powder smoke; the period reality is a field "totally
   obscuring" its targets after ~15 minutes of cannonade and
   visibility "reduced to almost nil" once infantry engages.
   Our number at scoring: **0** smoke, **0** dust, fog disabled.
   A clean-air Gettysburg was the first and largest falseness in
   any frame — before density, before animation, the *air itself*
   said "not a battle." The dressing pass followed the fix order
   (per-volley puffs, artillery banks, ground haze); what remains
   of this gap is persistence and density against the period
   account, unmeasured — absence is closed, fidelity is open.

2. **Silent, static figures — no audio (§6) and 0 of 5 animation
   states (§5).** Their number: WoR ships 2 period-correct reload
   variations plus a 6-step artillery drill and per-weapon sound;
   GT ships 41 period tunes plus cannonade/musketry; UG:G and TW
   ship full volley/artillery sound and firing, falling and
   routing figures. Our number at scoring: **0 audio channels, 0 animation
   cycles** — figures glided in one pose with a 0.05 m bob, and
   nothing ever fired, loaded, fell or ran. In video this read
   in the first seconds: a silent diorama being flown over.
   The dressing pass followed the fix order (procedural audio
   bed, fire/load cycle, fall state). What remains: per-weapon
   audio fidelity, period music, skeletal figures, and rout —
   the last of these waits on morale existing at all.

3. **Line density at 1:3 scale (§1) compounded by an undiscoverable
   camera (§7).** Their number: period line = 2 ranks at 0.559 m
   per file, so a ~2,100-man brigade fronts ≈587 m; UG:G fields
   both armies' full OOB ("tens of thousands"). Our number:
   700-figure brigades fronting ≈217 m — one-third the men,
   one-third the frontage, on a field where 8+ brigades are not
   yet blocked — presented through a camera whose own playtest
   record is confusion **0.733**, **0 of 4** visitors returning,
   and rocks R-1/R-3/R-10/R-11 standing. The eye sees thin,
   short lines *and* no way to be led to the parts of the battle
   that do exist. Since scoring: the eight unblocked brigades
   are blocked (17 actors), spacing is the period figure, the
   orientation flight shipped, and confusion fell to 0.33–0.40 —
   the open half is actuation (a cold player firing a named
   control unaided, unproven in run 04) and the 1:3 scale itself.
   Fix order: raise figure scale toward 1:1 in the contested
   sector (performance headroom is measured: 172.9 avg / 165.0
   min dressed at 720p), and close R-10's actuation half.

**Unverified peer figures (complete list):** UG:G exact
figure-to-man ratio; all peers' terrain-dressing counts per km²;
all peers' smoke persistence in seconds; NTW/S2/WoR/GT exact
per-figure animation-cycle counts; NTW/S2 audio asset counts;
all peers' fps at stated resolution/hardware. Each is marked
UNVERIFIED in its section above rather than filled in.

**Sources (primary/published):** UG:G Field Manual FM 01-01
(Steam CDN) and developer site ultimategeneral.com; GT Steam
store page, grandtactician.com, GT dev blog "New Unit System"
(Steam news, app 654890), GT manual figures via Steam discussions;
NTW/S2 unit data via Honga unit database and developer Q&A on
TWCenter; WoR Steam store page and Updates 166/169/195 patch
notes (SteamDB); Casey, *Infantry Tactics* (1862) ¶15/¶17;
Guelzo, *Gettysburg: The Last Invasion*; Brown University
firearms exhibit; CivilWarTalk artillery thread (Park Service
guide account). Our numbers: this repo only, as cited per row.
