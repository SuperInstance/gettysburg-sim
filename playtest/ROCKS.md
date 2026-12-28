# CHART OF ROCKS — gettysburg-sim playtest

Every adjudicated failure is a rock: located by scene/tile, with the
strike as evidence and the safe water named (playground discipline).
Re-runs check charted rocks FIRST. A rock is cleared only when replays
under stated conditions pass it repeatedly — clearing is earned, and
cleared rocks stay on the chart, marked cleared-with-conditions.

## Struck — run 2026-12-27-01

### R-1 — No Narrator — the spectator has no one to talk to
- **Scene:** First ten minutes, step 5 ('Ask anything') / spectator mode (§10.1)
- **Tile:** `sector/little-round-top`
- **Conditions:** Any visitor whose first instinct is a question — the core loop's 'ask' verb has no object.
- **Safe water:** APPLICATION §4/§10.5(2): Narrator seat with record-grounded answers or honest 'unknown'; spectator chat is a Phase-1 acceptance path.
- **Struck by:** buff, rank-climber, skeptic, wanderer
- **Strike (verbatim, buff):**

> I slap the screen. "What unit is this? What's the timeline? Who's moving and why?"  No response. I'm stuck in a simulation with no way to ask questions, no way to learn what's happening. The only clue is that I'm supposed to be at the Peach Orchard, but the pace is wrong and the formation is wrong.   I can't even tell what time it is—no clock or any way to check. The application is a complete black box. I need to find a way to understand what this is supposed to be showing me, but there's no menu, no help, no way to ask.  I'm about to give up on this whole thing. It's just a pretty display, not a simulation. I have no idea what this is supposed to represent. I'm just a Civil War buff who wanted to see an accurate portrayal of Gettysburg, not some unexplainable experiment. I can't play with no rules.

### R-2 — One movement is the whole battle — the sector is a diorama of a single march
- **Scene:** Free exploration after the trunk beats
- **Tile:** `sector/* (all but one regiment's path)`
- **Conditions:** Any visitor who finishes the 14 blocked minutes and looks for Sickles, Hood, the 20th Maine, Devil's Den, the Peach Orchard fight.
- **Safe water:** APPLICATION §9.1/§9.3(1-2): the full July 2 sector score blocked as data; content, not new engineering.
- **Struck by:** buff, rank-climber, skeptic, wanderer
- **Strike (verbatim, buff):**

> I'm absolutely furious now. This is a 14-minute movement? That's barely a tenth of the battle! The Peach Orchard fight lasted over an hour, and that's just one small part. I've walked this ground six times, studied the movements of the 1st Corps, the 20th Maine's stand, and the entire July 2nd action.  This app is a complete joke. It's just a 14-minute movement that's wrong in every way—wrong pace, wrong formation, wrong timing, and no explanation. It's not even a simulation of the battle, it's just a pretty display of what the developers think Gettysburg was like.  I wanted to see the real battle, not a 14-minute misrepresentation of it. The app is a fraud, claiming "historically accurate" when it's clearly based on the wrong timeline, wrong formations, and wrong pace. This is exactly what I warned about—when they claim accuracy but show nothing that matters. I'm done with this.

### R-3 — No stances, no orders, no ranks — the visitor can only fly
- **Scene:** Play-the-field (§10.2) / headquarters criterion §9.2(3)
- **Tile:** `sector/little-round-top`
- **Conditions:** Any visitor who tries to act instead of watch — order-givers and rank-climbers strike it first and hardest.
- **Safe water:** APPLICATION §10.5(3): at least one play-the-field rank working end-to-end; headquarters stance with playable branches at decision points.
- **Struck by:** buff, rank-climber, skeptic, wanderer
- **Strike (verbatim, buff):**

> I'm seething. I can't even participate! The camera just flies around like some kind of digital ghost, never letting me stand in the boots of a soldier or commander.  No headquarters to command from, no way to issue orders, no way to be part of this thing. I want to be at Little Round Top, or in the Peach Orchard, or at Devil's Den. I want to be a participant, not a spectator.  There's no agency, no choice, no way to engage with the real battle. This is just a scenic tour, not a simulation of what actually happened. The only "playing" I can do is watch someone else's interpretation of the battle.  I'm not even sure what I'm supposed to be judging, since I can't actually do anything. It's like being a passenger on a historical reenactment that's been pre-recorded.  This is a complete failure of imagination and execution.

## Standing soundings (from the record, not struck this run)

- **Big Round Top reads low — CORRECTED 2026-12-28 (Duet R5 test D2; docs/DUET-R5-DLIST-RESULTS.md §D2).** Was: DEM spot-check 749 ft vs the research table's 785–793 ft. The 749 was a bilinear point sample on a 30 m DEM whose own local max was 774 ft. The ground is now the USGS 1 m lidar DEM: grid max within 100 m reads **779 ft**, Little Round Top 663 ft (inside its 650–664 range), and the native 1 m summit sample is 785 ft, 27 m from the mapped point. Residual: 6 ft of summit cone averaged by the 20×28 m output cells, bounded and recorded in `data/meta.json`. D2 failed on its pass line's letter (both summits inside) and is referred to the delta pass; the 36–44 ft misreading the buff would have found is now 6 ft and written on the data.
- **The 1863 landscape is absent.** No fences, woodlots, farms, or orchard trees — the terrain is the modern park's shape (APPLICATION §9.3 step 3). Every persona sees 2026's ground wearing 1863's labels.
- **Cheap-seat confabulation (seat rock, run 2026-12-27-01).** The buff persona, played by the cheap seat, invented the facts it then scoffed at (a different corps, a different place, a pace computed from the 30x playback speed). Its structural strikes (no narrator) stand; its factual scoffs FAIL verification against the record. Rule adopted: a persona's factual claims are checked against the research before anything is charted as a build rock — personas are witnesses, and witnesses confabulate.

## Struck — run 2026-12-27-02 (playtester: a playing agent, see RUN-2026-12-27-02.md)

### R-10 — The controls that exist are undiscoverable
- **Scene:** First minute, any stance
- **Tile:** `sector/* (the whole visit)`
- **Conditions:** A cold player, human or agent, meeting the build without game habits. The only control hint is one line of small text ("Click scene to capture mouse - WASD/QE fly, Shift fast, Esc release"); mouse-capture flight is a gamer's convention, not a discoverable one.
- **Evidence (measured, not inferred):** Qwen3-VL first-timer, 24 actions: confusion 0.6–0.8 at every feelings check, the same sentence five times — "Still no clear way to interact or see what is happening." It clicked mid-screen four times, never pressed WASD, never touched a button, then waited 16 actions in a row (tool finding f1: stuck).
- **Safe water:** APPLICATION §9.2(1) cold-visitor test — the first ten minutes are scripted; the visit itself must teach its verbs in its first minute, in the scene, not in a hint line.
- **Struck by:** playtester seeing-player (run 02). Run 01's personas inferred its cousin (R-3); this is the measured strike.

### R-11 — The screen's text firehose exhausts an agent player
- **Scene:** Every step of a playtester session
- **Tile:** `sector/* (UI layer)`
- **Conditions:** Every place label and every brigade status line is re-served in full at every step. A 32k-context vision player filled its memory and ended at action 24 without ever playing. Human visitors meet the same wall as clutter, not exhaustion — same rock, softer landing.
- **Safe water:** serve state as deltas; a label or status line is news once, then only on change (the fleet's own deadband discipline, applied to our own UI).
- **Struck by:** playtester seeing-player (run 02).

### R-12 — Playtester's pictures are the software build's, not the shipped look's
- **Scene:** Any playtester Godot session on Linux
- **Tile:** `harness/playtester`
- **Conditions:** The hidden screen renders Compatibility on llvmpipe (~15 fps in run 02's frames) — no Forward+, no Thor GPU. Frame-rate or look claims from a playtester run describe the software renderer only; never compare them with the GPU numbers (162.8 headless / 194.6 desktop).
- **Safe water:** use playtester for behaviour, crashes and confusion — never for rendering verdicts. Rendering is judged from GPU captures (the first-look lane's method).
- **Struck by:** run 02 measurement (frame text: "FPS 15 — llvmpipe").

### Standing columns — playtester scores (append every run)

| Run | Player | Enjoyment | Confusion | Ended |
|---|---|---|---|---|
| 2026-12-27-02 | random | — (no opinion) | — | 40 actions, no crash |
| 2026-12-27-02 | Qwen3-Coder-30B (:8001) | — | — | 0 actions: 500 image input not supported |
| 2026-12-27-02 | Qwen3-VL-30B (:8002) | 0.467 | 0.733 | 24 actions: context exhausted; finding f1 stuck |
| 2026-12-27-03 | random | — (no opinion) | — | 60 actions, no crash |
| 2026-12-27-03 | Qwen3-VL-30B (:8002) | 0.68 | 0.33 | 19 actions: context exhausted; no stuck finding; no named control used |
| 2026-12-28-04 | random | — (no opinion) | — | 60 actions, no crash |
| 2026-12-28-04 | Qwen3-VL-30B (:8002) | 0.70 | 0.40 | 22 actions: context exhausted; no named control fired (the game's own log); Little Round Top non-arrival evidenced in the log |

### R-2 status after run 02 — reshaped, not cleared
The build now carries nine blocked movements and the player's screen showed Law, Robertson and Ward stepping off — the content R-2 demanded exists. The player never reached any of it (see R-10). R-2's remaining form: *the battle is there and nothing routes a cold player to it.* Cleared only when a cold player, agent or human, actually arrives at a second movement unaided.

### R-10 status after run 03 — dented, not struck
The fix shipped in `e45ca3b` (orders board with GO TO buttons and a
hold-to-fly pad, the 24-second orientation flight, the decision moved
off the strafe key). Run 03 (RUN-2026-12-27-03.md), same instrument,
same protocol: confusion 0.733 → 0.33, enjoyment 0.467 → 0.68, the
stuck finding gone (longest no-novelty streak 16 → 0), wait actions
17 → 0, and the player's own notes changed from "Still no clear way
to interact" (×5) to "the controls are intuitive". But in 19 actions
it pressed no key and clicked no named control — every click landed
on terrain; it flew by capture-and-look alone. The visit now teaches
its verbs; a cold player firing one unaided is still unproven. That
is the strike standard, and it has not been met.

### R-11 status after run 03 — standing, reshaped
The brigade-lines firehose is capped: one freshest line + a count by
default, key L for the full list (the served text confirms it). But
total served text per step rose 622 → 1,552 chars, because the new
orders board is re-served in full at every step — the firehose in a
better uniform. Sessions still end in memory exhaustion at ~19–24
actions; the dominant load is now the harness's per-step picture +
full-UI dump (~18k tokens/turn). Safe water, updated: the board
collapses to a one-line summary after its first serve — deadband
discipline applied to the board itself.

### R-10 status after run 04 — dented, not struck (comprehension without actuation)
The charted condition was a repeat run. Run 04 (RUN-2026-12-28-04.md)
ran the same instrument against the board-fold build: enjoyment
0.68 → 0.70, confusion 0.33 → 0.40 (inside the noise the tool warns
about), waits 0, longest no-novelty streak 1. The strike standard —
a cold player firing a named control unaided — was not met for the
second consecutive run, and this time the evidence is the game's
own log, not click coordinates: the new hidden state hook recorded
`controls_fired` empty at every one of the 22 steps, the camera's
position identical at every step (`gb/q21231`, 668.4 m from the
Little Round Top crest). The player's own words name the shape of
it: "clear instructions on how to control the view" — comprehension
without actuation. It read the board, recited the verbs, and only
ever clicked terrain and looked. R-10's remaining form: *the visit
teaches its verbs and a cold seeing player still does not fire
one.* The GO TO door itself is proven working — the lane's
real-renderer supplement clicked it and arrived (run record, R-12
below) — but a cold player has still never used it.

### R-11 status after run 04 — the board component fixed; the rock stands, reshaped
The charted fix shipped (`2cb6943`): the board folds to a one-line
summary at the handover and stays one click / key H away. Measured
in run 04's own serves: step 0 (full board) 1,752 chars, steps ≥2
mean **826 chars/step** against run 03's 1,552 — the board no
longer re-serves. The rock stands on what remains: 826 is still
above run 02's 622 (the rest of the UI tree plus the fuller
build's text), the seat's confusion peak is still a text-volume
complaint in its own words ("the sheer amount of text is making
it difficult to focus on the main objective"), and the session
still ends in memory exhaustion at ~22 actions — the dominant
load is the harness's per-step picture + remaining text against a
32k-context seat. Safe water, updated: apply the same deadband to
the remaining per-step text (the clock panel's static labels are
the next re-serve), and/or seat the seeing player on a
longer-context model so a run can reach the back half of its
budget.

### R-12 status after run 04 — the harness's pictures only; the build's look is now on record
The harness's frames remain llvmpipe by construction (the driver
spawns its own Xvfb + software GL) — behaviour and confusion only,
as charted. But run 04 filed the supplement D1's setup condition
asked for: the same build driven on the real renderer (launch log:
"NVIDIA Thor | API 1.4.329"; in-frame HUD "FPS 29–32 — NVIDIA
Thor"), with captures of the post-handover one-line board and of
the GO TO Little Round Top arrival (run04-real-*.png beside
RUN-2026-12-28-04.md's record in ~/workspace/gettysburg-firstlook/).
The shipped look is evidenced; the seeing seat still never sees
it. That gap is the harness's, and it is now measured from both
sides.

### Standing columns — run 05 additions (panel run; scores are the annex, behaviour is in the run record)

| Run | Player | Enjoyment | Confusion | Ended |
|---|---|---|---|---|
| 2026-12-28-05 p1 | Qwen3-VL-30B (:8002) strike ×3 | 0.84–0.86 | 0.09–0.10 | 20 actions ×3: no named control but Pause once; ground verb 0 fires; capture trap (R-13's parent) |
| 2026-12-28-05 p1 | Qwen3-VL assisted twin | 0.84 | 0.09 | 1 harness click, then 5 seat ground fires, arrived 354 m |
| 2026-12-28-05 p1 | Seed-2.0-pro (buff) | 0.93 | 0.05 | full visit: GO TO ×2, keys L/B/H, narrator ×6, arrived |
| 2026-12-28-05 p1 | DeepSeek-V4.1 (skeptic) | 0.42 | 0.31 | GO TO, keys, ground ×1, arrived 213 m (reported failure — legibility) |
| 2026-12-28-05 p1 | MiMo-V2.6-Pro (rank) | 0.36 | 0.54 | GO TO, keys H/B, ground ×2, crest tile; return NO (R-3) |
| 2026-12-28-05 replay | Qwen3-VL strike ×6 (two batches) | 0.79–0.83 | 0.10 | ground verb fired 6/6 runs; flights 3/6; arrival 1/6; D1 NOT MET |
| 2026-12-28-05 replay | persona-wanderer (Qwen3-VL) | — | — | GO TO + ground crest, arrived 132 m (phase 1: nothing, confabulated) |
| 2026-12-28-05 replay | Hy4 wanderer-free | — | — | full visit incl. key:B (phase 1: 20 waits, no input) |
| 2026-12-28-05 replay | MiMo rank | 0.34 | 0.48 | arrived 84 m, all verbs; return NO (R-3, third time) |

### R-12 status after run 05 — CLEARED, with conditions
Run 05 played through a purpose-built driver (playtester-protocol/1)
that launches the game itself under the panel's Xvfb on the Thor
GPU: every launch log reads "RENDERER video adapter: NVIDIA Thor |
API: 1.4.329", and the frames in the run record are the shipped
renderer’s. The condition: the clearance belongs to the panel
driver. The playtester CLI still spawns its own llvmpipe screen —
runs through it remain behaviour-only, as charted. The seeing seat
has now seen the shipped look; what it does with it is R-13.

### R-10 status after run 05 — the actuation half cleared for the panel; the strike seat stands apart
The run-04 form of the rock — *the visit teaches its verbs and a
cold seeing player still does not fire one* — was struck by the
capture trap (run record §diagnosis): the ground verb's input path
was dead in captured mouse mode, and the strike seat's first sky
click captured it every run. FIX-1 (click-while-captured releases
and acts), FIX-2/2c (ratchet guards; same-vantage clicks let a
flight land), FIX-3/3b (arrival and stay announcements, served in
the text the seats read) shipped and were driven-proven on the
real renderer, including the repo's --ground-test regressions
(Plum Run 354.1 m and crest resolutions identical to the pre-fix
proof). On the fixed build every panel seat actuated — buttons,
keys, the lever, the ground verb — except the strike seat unaided,
whose remaining failure is charted separately as R-13. R-10's
visit-side claim is cleared: the verbs are discoverable, reachable
in every mouse mode, and announced. What remains is not the
visit's teaching but one seat's adoption.

### R-11 status after run 05 — standing, reshaped again
The panel driver's serves carry the same UI dump as the harness's;
the additions run 05 made are captions (arrival/stay lines) that
earn their characters — they are the legibility the skeptic's
false failure report demanded. The strike seat's sessions still
end at the 20-action budget with its context managed by the
driver's compact history (no exhaustion failures in run 05's 20+
sessions — the driver serves one frame + compact history per
step, not the harness's full re-serve). The rock's remaining form
is the harness's, not the panel driver's: runs through the
playtester CLI still end in memory exhaustion at ~22 actions.

### R-3 status after run 05 — confirmed as the ceiling
The rank-climber, on a build where every verb works and it
arrived 84 m from the crest having pulled the decision lever,
returned NO for the third consecutive panel: "I clicked men,
ground, and orders and found only a lens looking back at me."
Its want is unchanged and verbatim across runs — a post to serve
(medic, gunner, pioneer) with work that counts. R-3 is no longer
an interface finding; it is the visit's content ceiling, and the
safe water stands as charted (§10.5(3)).

## Struck — run 2026-12-28-05

### R-13 — The seeing seat does not change its aim
- **Scene:** The D1 strike runs, fixed build (post FIX-1/2/3)
- **Tile:** `seat/qwen3-vl-30b` (a seat rock, like run 01's confabulation rock)
- **Conditions:** A cold seeing player whose click habit is the
  target's *picture* (skyline pixels) rather than its ground. On
  the fixed build every such click is answered — flight, enroute,
  or a stay whose reason is served in the player's own observation
  text ("That ground is already in your view… Click farther
  ground to fly", 15 serves in strike-1's confirmation record) —
  and the seat clicks the same pixel up to 18 more times. Given
  ONE demonstration click (assisted twin, both phases), the same
  seat adopts the verb, tours, and arrives.
- **Evidence:** run 05 strike batches on the fixed build: ground
  verb fired 6/6 runs, flights 3/6, LRT arrival 1/6; D1 (fire +
  arrival in ≥2 of 3 runs) NOT MET in either batch. Phase 1
  (pre-fix): 0 fires in 60 clicks — the capture trap, fixed; the
  residue is this rock.
- **Safe water:** two honest routes, neither built: (a) accept
  the seat's limit — D1 re-seated on a player that varies its aim,
  or judged on the assisted standard the IGG diagnostic implies;
  (b) a design decision, for a human to make, that a repeated
  stay escalates (the game stops taking "already in view" for an
  answer after N identical clicks). Building (b) silently to
  pass the metric would be theatre; it is charted, not smuggled.
- **Struck by:** strike-1/2/3 (Qwen3-VL-30B), run 05 replay +
  confirmation batches.
