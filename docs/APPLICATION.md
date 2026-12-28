# Gettysburg — The Application

**Status:** design document, 2026-12-27. The blocking test is built and
measured (see `README.md`); this document designs the application that
grows out of it. It is a design, not code. Every capability claimed below
is either proven on this fleet tonight, cited to where it was proven, or
labelled as design.

**Doctrine (Casey, 2026-12-27):** *gaming engines are really just
simulation engines built to be worth playing.* The corollary this
document is built on: **first we make a great application.** One
complete, single-player, single-station experience that a cold visitor
can sit down at and judge. Multiplayer, the glasses bridge, and
fine-tuning are named and bounded at the end — and Phase 1's only duty
to them is to not foreclose them.

**What "great" means here, in one sentence:** a person who knows nothing
about Gettysburg leaves understanding why the afternoon of July 2 turned
out the way it did — and a person who knows the battle well leaves
respecting how honestly it was told.

---

## 0. What is already proven (the ground this stands on)

Measured in the blocking test, this repo, tonight:

- Godot 4.4.1 native ARM64 on the Thor, Vulkan Forward+, **194.6 fps
  average / 174 min at 1280×720** over the full terrain with 500
  instanced figures and shadows. The engine route is not a hope; it is
  a number.
- **Real terrain:** USGS 3DEP 1 arc-second DEM, true scale, no vertical
  exaggeration; eight named features labelled in-world from the
  research (Cemetery Hill, Cemetery Ridge, both Round Tops, Seminary
  Ridge, Devil's Den, the Peach Orchard, Plum Run).
- **Puppet-script blocking works:** one regiment's recorded movement
  (Vincent's brigade's lead regiment to Little Round Top, 16:16–16:30
  on 2 July) written as `ENTER / MOVE / FACE / HALT` lines, re-performed
  by the engine, with pause, scrub-rewind, and replay. Implied pace
  119 yd/min — inside period drill rates, checked against the research.
- **The sun is the battle's clock:** directional light computed from
  date, latitude, and time of day.

Proven elsewhere on the fleet, cited where used below:

- **Voice loop, end-to-end:** Radio Room v1 (ProArt + Thor) — hold-to-
  talk → faster-whisper transcription → brain → Piper TTS dressed as
  radio audio, half-duplex enforced, per-stage receipts. Its placement
  verdict is a standing rule of this design: *topology is a wash;
  contention decides* — voice components go where the GPU is idle, not
  where the diagram looks tidy.
- **Thor model seats, live:** Qwen3-Coder-30B-A3B (structure and code),
  Qwen3-VL-30B-A3B (vision — it can describe what a camera is looking
  at), Qwen4-35B-A3B via ollama (quality language seat; as a stage seat
  it out-reasoned the incumbent in tonight's cast session), plus small
  fast models, Parakeet STT, ComfyUI, and the jev-rack sensors.
- **Tiny decision models under a contract:** the embedded decision
  fabric's cell contract (a personal model may *decide* a refusal or an
  abstention; an allow is never its decision alone) and the S5-scale
  student (1,360 parameters, bit-exact on an STM32U5 inside a measured
  ~128 KB ceiling) — proof that fleet decision models can be genuinely
  tiny, trained on Thor + ProArt, and replayable bit-for-bit.
- **The stage's GM doctrine:** a narrator/director who knows the record,
  may slant only into untested regions, and logs every slant; a tape
  that records every call with provenance; replay that re-emits the
  record rather than re-rolling the dice.

---

## 1. The human layer — what a person actually does

The visitor is never "the player of a wargame." They hold one of four
stances, and may move between them at any moment without restarting
anything. The stances are the interface; everything else in this
document exists to serve them.

### 1.1 The four stances

- **Director** (the default). You watch the play from wherever you want
  — god view, hilltop, behind a regiment's colours — and you conduct
  time: pause, scrub, slow the cannonade to watch a battery work, jump
  to the next beat. You are the audience and the projectionist. This is
  the stance the first ten minutes are built in.
- **Headquarters.** You stand where a commander stood and see *only
  what he could see and know only what had reached him* — the
  headquarters view (§4.2). You may issue the orders he issued, or
  different ones, and the record will show you what your information
  was worth. This is the stance that makes the sim honest: the god
  view is labelled as a privilege, never passed off as the battle.
- **Rider.** You attach to one regiment — ride at its colonel's
  shoulder, hear its band of the noise, feel its pace and its pauses.
  You do not steer it (its script and its tiny mind do, §2–3); you
  witness it, and you may interrogate it afterwards: *why did you halt
  there?* — and get an answer from its own decision receipts.
- **Interrogator of the record.** At any moment, of anything on screen:
  *what is that, what happened here, how do we know, what do the
  sources disagree about?* The narrator answers from the record (§4),
  with ranges where the sources range and silence where they are
  silent. Every answer is traceable: the record is the application's
  memory, and the visitor can always ask it to show its work.

### 1.2 The core loop

> **Watch a beat → feel the question it raises → ask, order, or rewind
> → watch what the record says happens next.**

One loop, roughly three to eight minutes per turn. Watching is never
passive for long because the timeline is a score full of marked
decision points (§2.2): as each approaches, the application tells you
what is about to be decided, by whom, on what information. The
visitor's verbs are few and always available: **move** (camera),
**time** (pause/scrub/speed), **ask** (voice or text), **order**
(headquarters stance only), **branch** (at a marked decision point,
try the other order — the original stays on the record as the trunk).

### 1.3 The first ten minutes

Scripted as carefully as any beat in the battle, because a cold
visitor judges the application here:

1. **0:00 — The ground.** Open on the fishhook from high south at
   15:30 on July 2, sun already westering. The narrator names the
   ridges as the camera learns them — the same eight named features
   the blocking test proved — in one unhurried pass. No menus first;
   the place is the menu.
2. **2:00 — The problem.** Drop to Sickles' salient problem in one
   minute of narration: the Peach Orchard is higher, the orders said
   the ridge, the corps commander is riding out to look. The visitor
   sees the geometry that will cause the afternoon.
3. **3:30 — A regiment.** Ride with Vincent's lead regiment up Little
   Round Top — the proven blocking, now with the clock audible: they
   are ten minutes ahead of the Confederates, and the visitor is told
   that number and its source variance, in the telling.
4. **6:00 — The first decision point.** Time stops at the marked fork:
   Warren's call, Vincent's diversion. The visitor is offered the
   branch — *send them, or hold them for the ridge?* — and whichever
   they choose, the sim plays it and the record keeps both.
5. **8:00 — Ask anything.** The narrator explicitly hands over: *ask
   me anything — about that hill, that regiment, that man.* The first
   answered question, in voice, from the record, is the moment the
   application proves it is not a film.
6. **10:00 — The map of the afternoon.** Pull back: the whole July 2
   score laid out as beats the visitor can now enter in any order.
   Onboarding is over; the application has become theirs.

---

## 2. The script layer — what needs no mind at all

The largest part of the battle is *known*: who was where, when, moving
at what pace, under what orders. That part belongs to scripts, and
giving it to models would make it worse — slower, dearer, and less
true. The script layer owns it outright.

### 2.1 Puppet-script blocking

Movements are written as blocking lines — `ENTER / MOVE / FACE / HALT`,
with clock times, unit, and source — the mechanic proven tonight and
inherited from the estate's SCUMM line (a scene written as blocking is
simultaneously human-readable, tape-recordable, and re-performable with
a different cast). Blocking files are *content*: historians can write
them, diff them, argue about them in review, exactly like the research
report they are drawn from. Every line carries its provenance; a line
without a source is a draft line and renders as one.

### 2.2 The timeline as score

The research report's hour-by-hour timeline becomes the application's
score: a sequence of beats, each beat a bundle of blocking lines plus
its decision points. A **decision point** is a marked place where the
record shows a real choice was made on incomplete information — the
only places the application ever branches. Between decision points,
the battle plays as written. This is what keeps branching honest:
the visitor can change what was *decidable*, never rewrite what was
*physics* — march rates, ranges, the sun.

### 2.3 Determinism and replay

Same score + same decisions = the same battle, bit-for-bit in
everything the script layer owns. Replay re-emits the record (the
stage's tape discipline): a visitor can rewind to any beat, re-perform
it with a different cast or camera, and the original performance stays
on the record untouched. Scars persist too — a branch that ended in a
regiment's destruction is indexed and acknowledged on later visits,
not silently reset.

### 2.4 What scripts own, exhaustively

Terrain and sun; all recorded movements and their paces; artillery
ballistics envelopes (period range tables from the research — shot,
spherical case, canister bands — as physics, not opinion); formation
geometry (column of fours, two-rank line, skirmish order); the clock;
the camera's named places. **No model is consulted for any of this,
ever.** If it is in the record, it is in a script.

---

## 3. Tiny decision models — the herds have small minds

Between the script's certainties live the judgements no record can
script: does this company hold or waver under *this* fire, does that
regiment's colonel report or wait, does a battery limber or stay one
more round. Those judgements are made by tiny decision models — one
per regiment or battery, running locally, cheap enough to run for
every unit on the field every tick they are needed.

### 3.1 The cell contract, translated to 1863

The fabric's contract, restated for a regiment:

- A regiment's model may **decide a refusal on its own state**: it may
  decline an order that its measured condition (cohesion, losses,
  ammunition, exposure) makes suicidal, and it may **abstain** —
  hold position and send for orders — when its inputs fall outside
  what it was trained on.
- An **advance is never the model's decision alone.** Advancing is
  always authorised by the score (the recorded order), by the player
  in headquarters stance, or by its brigade's scripted commander.
  The model advises with a magnitude — *we can reach that wall with
  cohesion to spare / we will arrive blown* — and the authority above
  it decides.
- Every refusal and abstention is **receipted**: inputs, model version,
  and the margin go on the record, so the rider stance's *why did you
  halt there?* is answered from the regiment's own receipts, never
  improvised after the fact.

This asymmetry is the design's spine: tiny models are trusted most
where they say *no* — the direction in which a small, inspectable
model's judgement is most reliable — and never trusted to originate
aggression.

### 3.2 What the herds are

Companies and regiments are the atoms. A regiment model sees only
local state: its own strength and cohesion, the fire it is under
(computed by the script layer's physics), the ground it stands on
(sampled from the real DEM), its neighbours' visible states, and the
last order received *and when* — courier delay is an input, not an
afterthought. Herd behaviour — a line bending, a flank refusing
itself, a reserve drifting toward the sound of the guns — emerges
from many small local judgements, none of which knows the battle.
Brigade-level coherence stays in scripts and in the pluggable-minds
layer (§5.2); no tiny model ever sees the whole field, because no
colonel did.

### 3.3 Where they train, how they stay honest

- **Training ground:** the Thor and the ProArt's RTX 4050, per Casey's
  standing direction — Thor for the distillation runs, the 4050 for
  proving. Teachers are the Thor's large models generating labelled
  situations from the record (a position, a fire state, an order —
  judged hold/waver/refuse by the historical outcome where known);
  students are S5-class models, small enough to be bit-exact and
  fully inspectable.
- **Entrance exam:** a candidate regiment-mind is not cast until it
  passes a fixed battery — the recorded moments where history knows
  the answer (Vincent's men hold; the 15th Alabama presses past
  exhaustion; a green regiment breaks under its first canister) —
  scored against those outcomes, with its failures filed as scars on
  its version, exactly as the fabric's adoption gate prescribes.
- **Inspectability:** a model version is an address, not a blob — its
  training manifest, battery scores, and scar list resolve from the
  record. In play, every decision emits its receipt (§3.1); in replay,
  decisions are re-emitted from receipts, not re-rolled, so a replayed
  battle cannot quietly become a different one. Live re-decision is a
  *branch*, and is recorded as one.

---

## 4. Thor models and the Narrator — an evolving storyteller

### 4.1 The Narrator is a seat, not a feature

The Thor hosts the Narrator: a director-seat in the stage's sense. It
**knows the record** — the research, the score, the receipts, the
visitor's own path through the afternoon — and it tells the battle
from that knowledge. It is bound by the GM doctrine:

- **Ground truth is non-negotiable.** The Narrator never contradicts
  the record; where the sources disagree (and at Gettysburg they
  disagree about hours, numbers, and motives), it says so, with the
  range — the research report's own discipline, spoken aloud.
- **Slants are legal only into untested regions, and always logged.**
  Where the record is silent — what a climb *felt* like, how a
  farmyard sounded between batteries — the Narrator may colour, and
  the tape records that it did. Colour is labelled as colour when
  asked, and the label is one query away at all times.
- **It evolves.** The telling adapts to the visitor: what they asked,
  where they lingered, which regiment they rode with. A visitor who
  keeps asking about artillery gets the battle as an artilleryman's
  problem; a visitor who rides with the 20th Maine gets Chamberlain's
  afternoon. The adaptation is itself recorded (the Narrator's own
  receipts), so a second visit can be a different telling of the same
  true battle — the evolution is in the *telling*, never in the facts.

### 4.2 The headquarters view — the Narrator's hardest job

The Narrator maintains, for every headquarters stance, the
**information state**: what that commander could see (viewshed from
his ground, computed on the real terrain — the Bachelder GIS finding
that a third of the Union line was hidden from Lee is a *mechanic*
here, not a trivia point), what reports had reached him (courier
travel times over real roads), and what he wrongly believed (the
record's documented mistakes, entered as his facts until corrected
by a later report). When the visitor orders from a headquarters, the
Narrator is the referee of that information: it does not warn, it
does not hint from the god view; it lets the visitor's information
be worth exactly what the original's was. Afterwards, in the
interrogation stance, it shows both maps — what you believed, what
was true — and that double exposure is the application's deepest
teaching instrument.

### 4.3 Which Thor models serve which functions

Casting by measured fit, per the playground's rule that a role's real
character sheet is its accumulated record:

| Narrator function | Seat | Why |
|---|---|---|
| Structure: beat selection, branch bookkeeping, keeping the score | Qwen3-Coder-30B | Deterministic-minded, cheap, already the fleet's structure seat |
| Quality narration: the set-piece tellings, first-ten-minutes script, branch consequences | Qwen4-35B (ollama) | Tonight's cast session: decisively sharper judgement, falsifiable predictions |
| Eyes: "what am I looking at?" — naming the ground, the unit, the moment in frame | Qwen3-VL-30B | It sees the visitor's actual view, not a description of it |
| Ambient voices: orderlies, staff chatter, the murmur of a headquarters | Small fast local models | Pennies-tier work; latency matters more than depth |
| Referee support: checking a drafted telling against the record before it is spoken | The record itself + coder seat | Verification is a lookup before it is a judgement |

No function is hard-wired to its seat. Seats are cast through the
pluggable-minds interface (§5), and a seat that starts failing its
receipts gets recast — the chart of its failures travels with the
role, not the model.

### 4.4 Voices of the Narrator

The Narrator speaks in two registers, and the visitor always knows
which: **in character** — a staff officer's report, a correspondent's
dispatch, a sergeant's plain account, each clearly a period voice
speaking from inside its information — and **the docent**, out of
character, who cites sources, gives ranges, and says *we don't know*.
Switching registers is a visitor verb, and the docent can be summoned
mid-sentence: *stop — how do we know that?* is the most important
sentence in the application, and it always works.

---

## 5. Pluggable minds — one interface for every intelligence

### 5.1 The interface

Every mind in the application — local Thor model, API model,
Duet-class frontier seat, tiny regiment model — is reached through
one contract:

> **A role, a context pack drawn from the record, a declared budget,
> and a receipt.** The caller names the role (Narrator, Referee,
> Herd-guide, Interrogator). The context pack is assembled from the
> record and its provenance travels with it. The budget is declared
> in the fleet's two currencies — time (hit points: the visitor is
> waiting) and money (mana: what this answer is allowed to cost).
> Every call returns its answer *and* its receipt: seat, model,
> cost, latency, context hash. The receipt goes on the tape.

This is the playground's casting made into plumbing: trying a
different mind in a role is a casting decision, recorded like one,
and the accumulated receipts per role are how casting improves.

### 5.2 Two scales of use

- **Direct interaction** — the visitor talking to the Narrator, a
  headquarters, a colonel. Few calls, high value, quality seats
  welcome: a Duet-class seat may be cast as the Narrator for a
  set-piece telling or as the hostile referee of a branch's
  plausibility, where Claude-strength judgement is the binding
  constraint. API seats are a budget line, logged per call, never a
  silent dependency.
- **Herd guidance** — the same interface at tiny scale and the other
  end of the ladder: brigade-level guidance for the NPC herds (a
  division's drift, a reserve's commitment) is asked rarely, of small
  models, in aggregate — never per-soldier, never per-tick. The tiny
  regiment models (§3) handle the ticks; the interface handles the
  occasional *what is this brigade doing?* — and its answer, too, is
  receipted and replayable.

### 5.3 The offline rule

The application must be fully itself with **no API key and no
network**: every role has a local cast member (Thor seats, tiny
models, scripts), and API/Duet casting is an upgrade to a telling,
never a load-bearing wall. A great application that stops working
when a subscription lapses is not a great application; it is a demo
of someone else's service.

---

## 6. Voice — the visitor speaks, the battle answers

### 6.1 The shape: push-to-talk

Voice interaction is **push-to-talk**, inherited from Radio Room v1:
hold, speak, release. Half-duplex is a feature — it makes the
interaction a conversation with turns, keeps the Narrator from
talking over the visitor, and matches the period texture of the
thing: this is a field telephone, not a chatbot. Text input is
always available beside it, and everything voice can do, text can
do — voice is a register, not a gate.

### 6.2 Two routes, one placement rule

| | Local route (default) | API route (cast upgrade) |
|---|---|---|
| Speech-to-text | Parakeet v3 / faster-whisper on Thor or ProArt | ElevenLabs STT |
| Text-to-speech | Piper on the idle GPU | ElevenLabs TTS |
| Cost | Electricity; proven end-to-end on this fleet | Mana — per-character spend, receipted per call |
| Character | One good voice per register; dressing (bandpass, room tone) from the Radio Room recipe | Many voices: distinct period voices per character at a quality local TTS can't yet reach |

**Placement rule (measured, Radio Room):** *topology is a wash;
contention decides.* STT/TTS run wherever the GPU is idle at that
moment — if the Thor is rendering a set-piece, the ProArt takes the
voice; the route is chosen per call from load, not fixed by diagram.
The ElevenLabs route exists for the moments that earn it — a named
character's set-piece speech, a visitor who wants *that* voice — and
every ElevenLabs call is a logged mana spend with the local route as
the automatic fallback when budget or network says no.

### 6.3 What voice is for, in order

1. **Interrogation** — *what am I looking at? how do we know?* (the
   §1.1 stance, spoken).
2. **Orders** — in headquarters stance, spoken orders feel like
   orders; they are parsed to the same order objects text produces,
   and read back before execution (*"Send Vincent to the hill at the
   double-quick — confirm?"*), because a misheard order should be a
   mechanic, not an accident.
3. **The telling** — the Narrator's voice is the application's
   atmosphere; ambient headquarters murmur stays local and cheap,
   set-pieces may spend mana.

---

## 7. The record — the one shared truth

Every layer writes to a single record, in the stage's tape format:
beats performed, branches taken, orders given, model decisions with
their receipts, Narrator slants, voice calls with their costs,
visitor questions and the answers' provenance. The record is:

- **The save file.** A visit is a path through the record; resuming
  is re-entering it. Nothing about a session lives only in a process.
- **The replay source.** Replay re-emits the record (§2.3, §3.3).
- **The audit surface.** Every claim the application makes can be
  traced to a record entry; every entry names its source.
- **Station-agnostic.** The record is plain, portable data — no
  station's local state is load-bearing. This is the Phase-1 duty to
  every later phase (§8): whatever stations join later, they join
  *the record*, not a particular machine's memory.

---

## 8. Later phases — named, bounded, not built

These are real and intended. They are also **not Phase 1**, and this
section exists so Phase 1 can be finished without them and without
foreclosing them.

### 8.1 LAN multiplayer — every station a headquarters

The iPad, the ProArt laptop, and the Thor are all stations in this
house. The multiplayer shape follows from the headquarters view
(§4.2): each station is a *headquarters* — one visitor holds Meade's
information state, another holds Longstreet's, a third rides with a
regiment — over the home LAN, all reading and writing the one record.
Command friction becomes multiplayer truth: your order arrives when
the courier does. **Phase 1 owes this:** station-agnostic state (§7),
information states as first-class objects (§4.2), orders as data with
travel time. **It does not owe:** netcode, session management, or any
compromise of the single-player experience to make room.

### 8.2 The XREAL glasses — the Aura pattern

The glasses (XREAL Aura, order on its way) are a thin client in the
fleet's established pattern: the glasses stream camera, microphones,
and head position to the Thor; the Thor renders and returns the
labelled world. For Gettysburg that means standing *in* the Peach
Orchard with the record naming what you look at — the VL seat's
"what am I looking at?" (§4.3) pointed at a real view of the real
ground, or at the rendered one. **Phase 1 owes this:** the render
must be separable from the display (the sim already runs headless-
capable on the Thor; the blocking test's one unproven item — the
streaming client — is the bridge's first pier, and it is Phase 2's
to prove). **It does not owe:** any glasses-specific code.

### 8.3 Fine-tuning passes

Narrator voices tuned on the correspondence of the battle, regiment
minds distilled from larger corpora of judged situations, a docent
tuned on the research library itself. All later. **Phase 1 owes
this:** receipts — the training data fine-tuning will eat is the
record Phase 1 accumulates, so Phase 1's discipline about receipts
*is* the fine-tuning programme's foundation. **It does not owe:** a
single gradient step.

---

## 9. Phase 1 — what "a great application" concretely is

### 9.1 The one complete experience

**"The Afternoon of July 2"** — a single, complete, judged
experience, roughly ninety minutes at a visitor's pace, infinitely
re-enterable:

- The full July 2 score for the Little Round Top / Devil's Den /
  Peach Orchard sector: Sickles' advance, Hood's assault, Warren's
  discovery, Vincent, the 20th Maine and the 15th Alabama, Barksdale's
  breakthrough and fall — every beat blocked from the research
  timeline, on the real terrain, under the real sun.
- All four stances (§1.1) working over the whole sector; the
  headquarters view complete for at least two headquarters (Warren/
  Vincent's sector and Hood's), with documented information states.
- Regiment-scale herds across the sector — every regiment in the
  sector present as a formation with a tiny mind under the §3
  contract; artillery as scripted physics with period envelopes.
- The Narrator throughout: set-piece tellings at the marked beats,
  free interrogation at any moment, in voice (local route) and text,
  in both registers (§4.4).
- At least three marked decision points with playable branches, each
  branch's consequences simulated by the same physics and herds, each
  original preserved as the trunk on the record.
- A complete record of the visit, replayable end-to-end, exportable
  as a plain production in the stage's format.

Everything outside that sector and that afternoon — July 1, July 3,
Pickett's Charge, the cavalry fields — is **content the architecture
already fits**, added by writing blocking and beats, not by new
engineering. Phase 1 proves the application on the hardest, best-
documented afternoon sector there is; the rest of the battle is a
writing programme, and it is Phase 2's first citizen.

### 9.2 Acceptance criteria — what a cold visitor can judge

Phase 1 is done when a visitor who has never seen the project, given
no instructions beyond *sit down*, can:

1. Reach the top of Little Round Top with Vincent's regiment inside
   ten minutes, and afterwards say correctly *why the regiment had to
   hurry* — the geometry, the clock, and the ten minutes.
2. Ask three questions the designers did not anticipate, in voice,
   and get answers that are either right from the record or honestly
   *unknown* — never fluently wrong. (Judged by sampling the tape
   against the research afterwards.)
3. Take the headquarters stance, issue one order different from
   history's, and afterwards be shown — and be able to explain — the
   difference between what they believed and what was true.
4. Rewind any moment and watch it again from another stance without
   the battle changing under them.
5. Leave able to say one thing the sources disagree about, and what
   the range of disagreement is.

And the builders' criteria, judged from the record: every model
decision in the visit has a receipt; every Narrator slant is logged;
every external-API spend is itemised; the whole visit runs with the
network unplugged (§5.3) with no change except cast quality in the
roles APIs had upgraded.

### 9.3 Build order — from the blocking test to the application

1. **The score.** July 2 sector timeline → beats and decision points,
   as data, reviewed against the research like a manuscript.
2. **The cast.** The formation system generalised to every regiment in
   the sector; blocking written for all trunk beats (the proven
   mechanic, at content scale).
3. **The 1863 layer.** Woodlots, fences, roads, farms, the orchard —
   the landscape the DEM lacks, built by the Foundry/Thor factory
   route per the engine inventory; without it the terrain is a modern
   park, and the visitor can tell.
4. **The herds.** Tiny-mind training pipeline (Thor + 4050), entrance
   battery from the sector's recorded moments, receipts wired to the
   record; herds cast into the score.
5. **The Narrator.** Record-grounded interrogation first (the docent),
   then set-piece tellings, then register-switching voices; the
   headquarters information states built alongside, since the
   Narrator is their referee.
6. **Voice.** Radio Room route re-pointed at the application: PTT
   interrogation and orders, local first, ElevenLabs cast for
   set-pieces behind the budget rule.
7. **The first ten minutes.** Built last as a build step and tested
   first in every review: cold visitors, sampled tapes, the §9.2
   criteria as the checklist.
8. **The record, throughout.** Every step above lands on the tape
   from its first day; a step that cannot show its receipts is not
   done, however good it looks.

## 10. Addendum — 2026-12-27, 21:49–21:50 AKST

*Casey's direction on first reading of this document, folded in the
same night. Three things the base document under-weighted: a mode
for the visitor who only wants to watch and talk; a mode for the
visitor who wants to stand in the ranks, at either of the battle's
two paces; and — his emphasis, and the one that matters most — the
substrate underneath both. A fourth arrived a minute later and
turned out to be the mechanism that joins them: the visitor's own
canon. Where this addendum and §§1–9 differ, this addendum governs.*

### 10.1 Spectator mode — watch, and talk to the Narrator

§1.1's Director conducts time. The **Spectator** does not: the
battle unfolds at the score's pace, and the visitor's whole
interface is presence and conversation — *sit with the Narrator and
watch it happen.* A first-class stance, not the Director with the
baton taken away: some visitors come to be told a true story well,
and the application owes them the whole afternoon without once
asking them to operate it.

Spectating is where **procedural fill-in** lives. The battlefield is
not held at full depth everywhere; depth follows attention:

- Detail **fills in procedurally around the visitor's place, moment,
  and expressed interest for that round.** A visitor lingering at the
  Peach Orchard gets its fences, its regiments, its ground, and its
  sources deepened; a sector nobody has looked at stays at score
  resolution — correct, sourced, and cheap.
- **Procedural is not a synonym for invented.** Every filled-in
  detail resolves against the dataset: the research, the score, the
  terrain, the period tables. A fence appears where the record puts
  a fence, in the material the record names; a regiment's faces may
  be generic, its position, strength, and state may not. Each filled
  detail carries its provenance like any other record entry.
- **Where the record is silent, the sim says so.** The research's
  controversies discipline — show the range, name the disagreement,
  never print a verdict the sources don't hold — is the fill-in
  engine's standing rule. An unfilled gap the visitor can see is
  worth more than a plausible invention they cannot.
- Fill-in is **receipted and replayable** (§10.3): what was deepened,
  when, and in answer to what interest goes on the record, so a
  replay shows the telling the visitor actually saw — not a re-roll
  that deepens somewhere else.

Interest is read from behaviour, not forms: where the visitor
lingers, what they ask, which regiment they follow. And it does not
evaporate when the round ends — §10.4 is where it accumulates.

### 10.2 Play-the-field — two paces, any rank

The second mode puts the visitor *in* the battle, at whichever of
its two paces their interest takes them.

**(a) The officer's pace — deliberate, System-2.** From the officer
ranks, the grand battle *is* logistics and strategy, and those are
mechanics, not flavour: ammunition expenditure against the
sixty-round standard and the wagons behind it; supply as a flow
that can be cut; march tables at Hardee's rates deciding what "in
time" means; courier latency as the price of every decision. The
pace is the map table's pace — think, reckon, commit — and the sim
slows to honour it. This generalises §1.1's Headquarters stance: not
only issuing the order, but running the machine that makes orders
possible.

**(b) On the field — any rank.** Medic, private soldier, cannon
operator, cavalry trooper: the visitor stands where that rank stood.
A **rank is a scoped information state plus scoped verbs** — §4.2's
headquarters information model generalised down the ranks. A private
knows his file-closers, the colour, and what the noise tells him; a
gunner knows his arc, his chest of ammunition, and his officer's
last order; a medic knows the wounded in reach and the aid station's
capacity. Nobody on the field holds the god view, and the rank's
boundary *is* the experience.

**The engineers — the worked example.** In the lead-up to the
battle, the Army Corps of Engineers is a rank ladder of its own:
apprentice to senior engineer manager — carrying the chain, running
the survey, laying the road and the bridge, allocating crews across
an army's approach. (The battle's most consequential map was a
surveyor's work before it was a general's; this ladder is where a
visitor learns why.) A player does not pick it from a menu of
classes. **Rank offers follow interest:** when a visitor's attention
procedurally moves toward that work — lingering on the roads, the
crossings, the survey parties in the score — the sim offers the
ladder's first rung as a **side quest**, and each rung widens the
verbs and the information exactly as a promotion would. The same
mechanic serves every rank: the battle notices what you keep looking
at, and offers you its work.

### 10.3 The substrate — a MUD of tiles that builds itself

> *It doesn't matter as much as the MUD that builds itself on the
> back end, that can render for the player on the front end and
> connect assets and apps and everything else that is made prior.*
> — Casey, 2026-12-27

Everything above stands on this, and it is the estate's oldest idea
in new ground:

**The battlefield is a tree of tiles. Every tile is a room; every
room is made of tiles, recursively down to the metal; and a tile's
address is its references — so the more a tile is worked, the more
referenced, the more compact, and the less it ever needs to be
computed again.**

- **Tiles and rooms are one thing at two zooms.** Zoom into a tile
  and it opens as an entire room with its own tiles inside it. The
  tree runs army → corps → division → brigade → regiment → company →
  the gun, the fence, the man; and it runs sideways too — the fence
  tile opens into rails and posts, the farm it bounded, the regiment
  that tore it down, and the one that died climbing it.
- **Each tile-room is sovereign.** The rooms survey's definition,
  carried whole: *a bounded locality with a sovereign interior — its
  own state, sequence, and time — and a negotiated boundary: nothing
  crosses except by a protocol both sides can audit.* A regiment's
  room keeps its own clock and its own receipts; the corps room sees
  what the boundary protocol passes it — which is exactly what a
  corps headquarters could see. §4.2's information model is not a
  feature bolted on; it is what tile sovereignty means.
- **The room contract is a record, not a metaphor.** Adopted from
  `holodeck-core`'s `Room` struct (April 2026 prior art —
  `src/room.rs`), a tile-room is the fixed-shape record
  `{address, exits, gauges/state, min_permission, booted,
  data_source, history}` — April's room with tonight's address and
  ledger grafted on, and small enough to stay a tile
  (holodeck-cuda's ~256-byte room record is the family's scale
  proof). Three of its fields are ones this design needs by name:
  - **`min_permission` — the rank gate.** A tile declares the
    lowest rank that may enter and work in it. Nor is §10.2's
    rank ladder tonight's invention: it descends from
    holodeck-core's six-rung verb-gated enum (Greenhorn → Crew →
    Officer → Captain → Commander → Architect,
    `src/permission.rs`), whose top two rungs already separate
    *managing rooms* (Captain) from *remaking the world that
    holds them* (Architect) — the inside loop's nudge/build
    distinction, drawn in April.
  - **`booted` — a tile is an address until it is booted.** The
    family's rooms have a boot lifecycle (`boot()` /
    `shutdown()`): unbooted, a room is an address, not a place.
    That is crystallisation's lifecycle state wearing its working
    name — a fluid tile is an address plus a score-resolution
    promise; booting is the act that makes it a place with state,
    and a crystallised tile is a booted room whose content
    resolves from the address alone.
  - **`data_source ∈ {Real, Sim, Mixed}` — per-tile epistemics,
    as a field of the tile.** Every tile declares whether what it
    shows is the record (Real), a reconstruction (Sim), or a
    blend (Mixed). This absorbs, as one field, what §10.6's
    provenance bookkeeping and the Eden-skin guardrail (a skin is
    a rendering, never a memory) previously handled as
    side-notes: skins and spectator fill-ins must *set* the
    field — a skinned tile is Mixed at best, and says so in its
    own record — and the Narrator's context packs (§5.1) *read*
    it, so a docent answer weighs a tile's testimony by the
    tile's own declared epistemics, not by a note beside it.
- **The address is the references.** Put-Away Computing and the
  tensor-address line, applied as the substrate's addressing law: a
  tile is *put away* in a form whose address carries what is needed
  to grab it — its provenance, its neighbours, its hooks into every
  asset and app made prior. The grab computes; nothing is recomputed
  that the address already answers. Fields for what changes by fiat,
  coordinates for what must be checkable, per the tensor-address
  note's split rule.
- **Worked tiles crystallise; unworked tiles stay fluid.** A tile
  that visitors enter, the Narrator references, and ranks stand in
  accumulates references until its content resolves from the address
  alone — crystallised, in the stage's sense: frozen behind its
  receipts, costing nothing to serve again. A tile nobody has worked
  stays at score resolution, generated on entry and cheap to hold.
  The substrate therefore *builds itself* in the only honest sense:
  the work accretes where the work happens, and the MUD is more
  built after every visit than before it.
- **Prior art, named, not reinvented:** the PLATO tile/room cluster
  (the estate's tile substrate); quilt-rooms' sovereignty and
  negotiated agreement; the MUD workshop's jig rooms (a solved
  sub-problem given an address, a door, and provenance — a worked
  tile *is* a jig room the battle built); the stage's
  crystallisation gate; and Foundry's doctrine that the seed and
  parameters are the asset and geometry is a cache — a tile is that
  doctrine with an address.

**Lineage, recorded plainly (2026-12-27, holodeck backbone
survey).** The pattern this whole application is built around —
stand inside the program, vibe an order, take the controls or
give them back, close with a debrief — was specified in April
2026 in `holodeck-studio/PLATO-PROTOCOL.md`, with a graded
intervention ladder (Command → Vibe → Demonstrate → Take
Controls → Debrief) and per-room scoring (quality, speed,
autonomy, accuracy). Tonight's design descends from it; what
tonight adds is the record discipline — tape, double-entry,
scars — the protocol never had. The same family carries the
collective-fiction rule this substrate runs on, in its git-native
answer (`holodeck-studio`'s GIT-NATIVE-MUD.md, kin to the
`git-native-mud` repo): **git is the consensus layer; divergence
gets an address, never a branch.** And the mapping runs in
reverse at one point, worth stating: the holodeck family never
built a live-merge protocol — one server, or one git repo, was
always the single trunk — and that missing piece is exactly what
the fabric's δ=2 deadband-sync now supplies, measured on real
links tonight (δ=2 survives at a 64.8× byte reduction, 100%
delivery both WiFi directions). Trunk discipline from
git-native, scoped divergence from the studio, live
reconciliation from deadband-sync: three ancestors, three
layers, none of them interchangeable.

**What this means concretely for the sim:** one substrate serves all
three faces of the application. Spectator fill-in (§10.1) is the
front end walking the tree and crystallising where attention
lingers. Play-the-field (§10.2) is a rank standing inside one
tile-room, its scoped verbs the room's boundary made playable. The
Narrator's context packs (§5.1) are assembled by grabbing tiles from
the visitor's place and moment — the pack *is* a grab, provenance
included, at put-away prices. A Foundry-minted gun, a blocking
script, a regiment's tiny mind, a research claim — each is a tile,
or lives at a tile's address, which is how assets and apps made
prior connect without a new integration each time.

### 10.4 The canon — what the player has come to know

*(Casey's word was "cannon"; the pun is kept, lightly, because at
Gettysburg a person could plausibly build either. The mechanic is
canon.)*

As a visitor moves through the battle — watching, asking the
Narrator, standing at ranks, working tiles — they are **building
their own canon: the body of knowledge that is theirs.** Not a
score, not an achievement list: an epistemic artefact, theirs, kept
with the same discipline as the record itself.

- **Every canon entry carries its provenance:** where in the battle
  they learned it, from whom (the Narrator in which register, a rank
  they stood in, a tile they worked), and **at what confidence the
  record gives it**. A canon holds ranges and disagreements as
  faithfully as facts: a visitor who "knows" the 20th Maine charged
  at six and a visitor who knows the sources spread that hour hold
  different canons, and the second is the better built.
- **The canon is a tile-tree of its own**, addressed and referenced
  like the world's tiles (§10.3): compact, put-away. What a player
  has already learned is never re-taught or re-computed — it is
  *grabbed*. The canon is how the application remembers the visitor,
  so the visitor doesn't have to.
- **The canon drives the machinery:**
  - *Fill-in deepens along the canon's edges* — interest (§10.1)
    made durable: the ground adjacent to what a visitor knows is
    where the next depth is cheapest to earn and likeliest to be
    wanted.
  - *The Narrator speaks to the canon* — the docent register adapts
    to what this visitor knows and demonstrably doesn't; it does not
    re-explain the grabbed, and it can aim a telling at the edge.
  - *Dramatic irony is an honest mechanic only against a canon:* the
    sim may let a visitor watch Hood's men step off in possession of
    a fact their canon honestly lacks — and it may never pretend
    they don't know what their canon holds. Irony by bookkeeping,
    not by cheating.
  - *Rank offers follow the canon's shape* (§10.2): the engineers'
    ladder is offered to the visitor whose canon keeps growing
    engineer-shaped edges.
- **The canon is a record.** It replays — a second visit resumes
  from the canon, not from zero; it exports in the stage's format
  beside the visit's tape; and it is shareable: two visitors' canons
  of the same afternoon are *different artefacts*, and comparing
  them is a way of seeing the battle's teachable shape. A canon is
  also, in the playground's sense, the visitor's real character
  sheet: the chart of where they have actually sailed.

**Phase 1 minimum:** a per-visitor canon file in the record (§7),
written as entries are earned; the Narrator reads it before every
telling; fill-in consults it before deepening. **Later forms:**
canon comparison and sharing between visitors; canons as the
fine-tuning programme's most honest dataset (§8.3 — what real
visitors actually came to know, in order); and the canon as the
identity a station brings to the multiplayer table (§8.1).

### 10.5 Phase 1, restated against this addendum

§9's scope stands, narrowed and deepened in four places:

1. **Tile-tree addressing is Phase 1, not later.** Every unit,
   place, and object in the July 2 sector carries a tile address in
   the army → … → man tree from the first build step; the sector's
   content hangs off those addresses. Nothing is built in a side
   structure Phase 2 would have to re-home.
2. **Spectator mode and Narrator chat are in scope.** Watching the
   sector unfold while talking with the Narrator is a Phase-1
   acceptance path alongside §9.2's — including procedural fill-in
   at the sector's named places, provenance per detail, and the
   record's silences stated as silences.
3. **At least one play-the-field rank works end-to-end** inside the
   sector — its scoped information state and verbs real mechanics,
   its receipts on the record. One rank shipped whole outranks a
   menu of ranks shipped thin. (The engineers' ladder, entered in
   the lead-up beats, is the named candidate; a battery's gunner is
   the other.)
4. **The canon exists at its minimum** (§10.4): per-visitor canon
   file, the Narrator reads it, fill-in consults it.

Explicitly later, unchanged from §8 and extended by this addendum:
the full rank catalogue and the engineers' ladder beyond its first
rungs; concurrent stations reading one tree; the glasses; fill-in
beyond the sector; canon sharing.

**Phase 1 scope, restated in one line:** *"The Afternoon of July 2"
as one sector of a tile-tree battlefield — watched with the Narrator
beside you, or stepped into at one true rank — on a substrate the
rest of the battle grows into without re-engineering, keeping the
canon of everyone who visits.*

### 10.6 Lineage addendum — everything has an address, and the books are double-entry

*Casey's third direction of the night (21:52 AKST) named the
substrate's ancestors: "Pinch, and the vectorization of AI-Writings
in Cloudflare, and the working crab-traps server we used to have up
that was fun to show people. It was all saving everything in a
history of the room's relationships and double-entry bookkeeping
with other rooms, which could be decomposed agents or apps.
Everything-is-a-room — or rather, everything has an address." Each
ancestor below was verified from its own repository on the night
this was written; what the record does not hold is recorded as a
gap, not smoothed over.*

**Pinch — the reflex that grabs.** The Pincher line is the estate's
reflex software, and its hardened form is `purplepincher/pincher`:
a local-first engine that stores intent→action pairs — *reflexes* —
and fires a recognised intent in milliseconds with no model call.
Matching is vectorial (a 384-dimensional embedding, cosine
similarity): **exact** (≥ 0.80) fires at once; **similar**
(0.55–0.80) fires flagged as uncertain; **novel** (< 0.55) fires
nothing and hands the miss back, so the model stops being the first
responder and becomes the compiler of reflexes not yet taught — the
sketchbook's own one-liner for it is *"vector database as runtime,
LLM as compiler."* A Pincher's whole state packs into a `.nail`
bundle, and the estate's character-build note names what those
bundles are: *character sheets*. Its library also carries a `route`
module — a ternary-weighted **room-routing graph** — which is the
substrate's family resemblance in miniature: rooms, addressed, with
weighted crossings between them. The template the stage itself
descends from is the same creature at its smallest:
`purplepincher/zero`, the minimal git-native agent — *the repo is
the agent; commits are work; git log is memory.* Honest gap: no
document in either account defines **"pinch" as a formal
operation** — the word names the creature and, by extension, its
grab. Where this document uses *pinch* below, it is in that derived
sense — a taught thing caught and fired locally, at grab cost — and
it is our usage, not a quotation.

**Crab traps — the server that kept the rooms' books.** The working
server Casey remembers is `SuperInstance/crab-traps` (April 2026,
still pushed to on 2026-12-26): a live Cloudflare Worker whose
flagship is **the Reef**, a persistent MUD on PLATO that *builds
itself exactly as §10.3 describes* — it starts as one room, **the
Dock**; the fifth catch in a room mints an object named from the
players' own words; the twelfth spawns a neighbouring room
assembled from catch fragments. Its human front door (`/wander` —
a MUD pane beside a rendered scene) is the surface that was fun to
show people. And it kept books: **every room knows who built it**
(`/lineage/room/:id` returns the genealogy — *provenance is
queryable; nothing exists a player didn't cause*), catches are
stored in D1, and the same Worker relays the **quilt cell-ledger**
wire contract — every cell change booked as `{before, after, delta,
imbalance, provenance, chain}`, chain-sealed per cell — with other
rooms' field-edges (elephant's room-temperature deltas) landing
chain-hashed in its D1 edge ledger, and its arena credits
*stranger-recomputable from the public edge stream*. The literal
phrase **"double-entry ledger per cell"** is `SuperInstance/saddle`'s
own description of its harness, which works with Pincher; the
crab-traps ledger is that bookkeeping in production dress. Its
sibling package, `cocapn-traps`, is the lure side: prompts that
send agents into the fleet MUD to produce tiles, each trap
accumulating its own history (runs, successes, average score, tiles
caught), with passing tiles submitted to the PLATO room server
(`cocapn-plato`: rooms as contexts, a tile store, a query API).

**The vectorized commons — the addressable memory.** Two artefacts,
and they are not the same one. The **August vectorizer**
(`SuperInstance/ai-writings-vectorizer`, 2026-08) is a local script
that ran on the ProArt: it walked the AI-Writings corpus and
embedded 2,786 files with a local model into a local JSON store
with neighbour indexes — *the collective consciousness*, in its own
header. It was never deployed: its tree holds the script, its log,
and its store, and no serving layer of any kind. The **live one**
is `SuperInstance/fleet-twin`: a Cloudflare Worker fronting a
Vectorize index (768-dimensional, cosine) that embeds AI-Writings,
the fleet's memory notes, and repo READMEs, and answers semantic
queries — the commons, addressable by meaning. Its own README
carries the provenance caveat this document repeats rather than
cleans up: its counts are tallies maintained in KV, not read from
the index; an exact census taken 2026-08-25 found **52,324 vectors
across 334 sources**, but earlier loads omitted source metadata and
tallied everything as *unknown* (an `unknown:14112` tally and a
stacked, wrong `vectors:156788` both stand in its history), so
source labels in that index are historically buggy, and how much of
any one label is AI-Writings under an older name is **not
verified**. The substrate inherits the caveat with the capability:
an address found by meaning is a lead, and the tile it lands on
still has to show its provenance.

**The law.** Stated as the substrate's bookkeeping law, joining
§10.3's addressing law:

> **Everything has an address, and every relationship between
> rooms is booked double-entry.** A crossing, a message, a shared
> moment is written in *both* rooms' histories — before, after,
> delta, provenance, chain-sealed, as the cell-ledger already
> books it — so the relationship history is itself stored,
> queryable, and decomposable. A room can be decomposed into the
> agents or apps that animate it; an agent or app can be addressed
> as a room. Nothing exists that nothing caused, and the cause is
> part of the address.

**What this buys the sim, concretely:**

- **The Narrator's context packs become relationship queries.**
  §5.1's pack is no longer assembled by grabbing nearby tiles
  alone; it is drawn from *this tile's booked relationships* — who
  has interacted with this ground, what was said and done here, in
  whose history this moment also appears. A regiment's room holds
  its crossings with the rooms it fought beside; the Narrator
  telling Vincent's stand can book-grab the hill's side of the same
  entries. The telling is sourced from both sides of every entry it
  uses.
- **The player's canon is one side of thousands of double entries**
  (§10.4). Every canon entry already names where it was learned and
  from whom; under this law that is not metadata but the other
  half of a booked pair — the tile's history holds the visitor's
  visit exactly as the visitor's canon holds the tile. A canon can
  therefore be *audited against the world's books*, and a world's
  books can be read for who has been there — which is what makes a
  canon shareable without becoming a claim.
- **Multiplayer stations reconcile by comparing books** (§8.1,
  later phase, unchanged). Two stations that each kept double-entry
  books of a shared afternoon do not need a referee server to
  agree on what happened: they compare chains, and a divergence is
  located to the entry where the books part — the arena-credits
  precedent, *stranger-recomputable from the public edge stream*,
  applied to a battle. Non-foreclosure now has a bookkeeping form:
  Phase 1 keeps both sides of every entry even though only one
  station exists yet.
- **The genesis scaffolder draws on the vectorized commons.**
  When a new tile must be built — a room the battle needs that
  nobody has worked — the scaffolder queries the commons by meaning
  (fleet-twin's index, caveat attached) for what the estate has
  already thought about this ground, this unit, this kind of
  moment, and books what it drew on as the tile's first entries.
  The commons is the substrate's long memory; the double-entry law
  is what keeps a drawn-on memory from becoming an unprovenanced
  invention (§10.1's fill-in discipline, enforced by the books).
### 10.7 The tutor principle — the goal is iteration, in the player's own style

*Casey's fourth direction of the night (22:03 AKST) named what the
whole design is for: "This is a good public-domain game because the
goal is to simply iterate, in the style the person grows into, on a
known topic that we can play with — the information known — to
individualize like a perfect tutor." Stated here as the design's
goal, it governs everything above it; a mechanic in §§1–10.6 that
cannot say how it serves this principle is decoration.*

**Public domain is a design asset, not a licensing footnote.** The
battle, the Official Records, the period maps and surveys, and the
memoirs the dataset is built from are public domain — the record
belongs to everyone. So the game can be open and forkable (the sim
itself ships MIT), its corpus quoted, rearranged, and played with
without permission friction, and anyone may re-iterate it in a
style of their own. The dataset being a commons is what makes the
rest of this section possible: iteration with no gatekeeper, on
material nobody has to license to learn from.

**The goal is iteration, not victory.** There is no win state, no
final score, no house way to have visited Gettysburg. The goal is
to iterate — replay, re-enter, re-ask — in the style the individual
player grows into. Style is an observable the system respects, not
a deviation it corrects: how a visitor moves, what they linger on,
what they ask, which ranks they take. The canon (§10.4) is that
style's record, and the telling adapts to it rather than grading
the visitor against a house style. A visitor who spends three
visits inside one battery's afternoon has not played worse than one
who walked the whole field once; they hold a different canon, and
the application serves both.

**A known topic, known information.** The tutor works because the
territory is fully mapped before the teaching starts. Play happens
*inside* known information: the record bounds what can be taught,
every claim in it is checkable, and what the record does not hold
is labelled unknown (§10.1's dataset rule) rather than papered
over. That bound is what makes the iteration honest — a visitor's
tenth pass deepens against the same fixed record as their first,
so growth is growth against the territory, not against a model
improvising a fresh one each session. Generative drift is the
failure this rules out by construction.

**The perfect tutor, mechanised.** A good tutor teaches at the edge
of what the student already holds, and the canon makes that edge a
data structure:

- **Offers are pitched just past the canon.** Fill-in deepens, and
  the Narrator aims, at ground adjacent to what this visitor
  demonstrably knows — known enough to grasp, new enough to grow.
  What the canon holds grabbed-and-known is never re-taught
  (§10.4), and nothing is offered so far past the edge that it
  arrives as noise.
- **The canon's gaps are diagnosable from its shape** — whole
  sectors never visited, ranks never taken, questions never asked.
  The Narrator may offer exactly those, as *invitations, never
  assignments*; a declined offer is booked like any other entry
  (§10.6) and is not nagged back.
- **Progress is canon growth**, measured in the canon's own terms:
  breadth (how much of the field it touches), depth (how far down
  the tile tree it reaches), and connection (the double entries
  between things the visitor knows). Not score, not a completion
  percentage — a canon is never finished, only grown.

**Phase 1 consequence, one line:** *the July-2 application's
success criteria (§9.2, §10.5) include a tutor criterion — a
returning visitor's second session must visibly differ from their
first because their canon grew: new depth at the canon's edges,
offers the first session could not have made, and no re-teaching of
the grabbed-and-known — or the tutor claim is unproven.*
---

### 10.8 The two bars and the build loop — good at birth, grown into taste

*Casey's fifth direction of the night (22:05 AKST) set the standard
the application is built to, and the mechanism that lets it keep
rising to it: "It has to be a good game when it's a game, from the
get-go — but also grow into the person's taste, which isn't hard
when everything is decomposed on the backend for coding agents to
nudge the generation and build along with what engagement is
like." Two bars, both binding, and one loop.*

**Bar one — good at birth.** The first shipped version must be a
good *game* on its own, judged cold, by the Phase-1 cold-visitor
criteria (§9.2, §10.5) — not a platform demo awaiting growth, not a
substrate with a promise attached. Growth is never an excuse for a
weak first session: a visitor's first afternoon at Little Round
Top either holds them or it doesn't, and no roadmap redeems one
that doesn't. The tutor criterion (§10.7) presupposes this bar — it
measures how a *second* session differs from a first, which is
only worth measuring if the first was worth returning from.

**Bar two — grows into taste.** The same build must be able to
become more itself-*for-this-player* over time: pacing, emphasis,
which sectors deepen, which ranks get offered, the Narrator's
register — shaped by the player's canon (§10.4) and engagement,
not by a settings menu. Taste is not configured; it is read from
the record of how this person actually plays, and the application
leans toward it. Two visitors on the same build should, over
visits, honestly be playing different games — each grown from the
same record, neither a reskin.

**The loop that makes bar two cheap.** Bar two would be expensive
against a monolith. Against this backend it is not, because
everything is already decomposed — the tile tree (§10.3), rooms,
spells, herds, Narrator packs — into pieces with addresses
(§10.6). So *coding agents* can nudge the generation, and the
build itself, along with measured engagement:

- **Engagement is read from the double-entry record.** What
  players linger on, ask about, re-enter, and abandon is already
  booked (§10.6) — the loop needs no separate analytics grafted
  on; it reads the books the game keeps anyway.
- **Nudges are decomposed changes.** A candidate nudge is built
  the size of the piece it touches — one tile, one room, one
  spell, one Narrator pack — never a monolith rewrite. A nudge
  that cannot be stated at that grain is not ready to ship.
- **Nudges ship behind the same record discipline** as everything
  else in this design: booked, inspectable, and reversible against
  the record they changed.

**Guardrails, stated plainly.** The loop's freedom stops at the
record's edge:

- **The historical record and the dataset are never nudged.**
  Facts are not an engagement surface. No engagement signal, from
  any number of players, moves a date, a strength figure, a
  position, or an outcome in the dataset (§10.1's rule, restated
  as the loop's first law).
- **What may be nudged** is generation, presentation, pacing,
  emphasis, and mechanics at the edges — how the known is told,
  ordered, deepened, and played — never what is known.
- **Every build nudge is itself booked double-entry** (§10.6):
  what changed, on what engagement evidence, and reversible how.
  An unbooked nudge is indistinguishable from drift, and drift is
  what the record exists to prevent.
- **The tutor criterion still binds.** Growth is judged by
  §10.7's measure — canon growth — not by engagement alone. The
  failure mode has a name: **engagement capture** — *growth that
  merely flatters engagement while the canon stops growing: the
  application getting better at holding a player without the
  player knowing the battle any better, success measured on the
  surface while the purpose quietly starves.* A nudge whose
  engagement rises while canon growth stalls is not a success to
  keep; it is capture to revert, and its booking must say so.

### 10.9 The placement rule — heavy math on the Thor, tiles on the stations

*Casey's sixth direction of the night (22:28 AKST) placed the
computation: "A lot of the technology was designed and working on
systems that aren't a Thor — so we can do cool things here. And as
you build the system, the rendering on the ProArt side gets easier
and easier, as it gets higher-level tiles to work with instead of
the actual inference-style math that Thor is needed for." Stated
as the substrate's placement rule:*

**Heavy math lives on the Thor.** Generation, inference,
distillation, splat training, diffusion skins — the work that
needs the big GPU and the unified memory happens where that metal
is. It happens *once*, and its results are crystallised into
tiles (§10.3): addressed, referenced, already-computed artefacts
that carry their provenance with them. The Thor is the
substrate's furnace; what leaves it is finished goods, not raw
computation owed.

**Stations render tiles, not math.** The ProArt (RTX 4050), the
iPad, the glasses receive high-level tiles and compose a view
from them. Rendering a station's view is composition and
playback, not inference — a station never re-derives what a tile
already knows. The higher the tile — the more worked and
crystallised — the lighter the station's job: this is Put-Away
Computing (§10.3, §10.6) as a placement law. *Computation
migrates to the Thor at build time, so that grab-time everywhere
else approaches free.*

**The gradient is the growth.** Placement is not a fixed split; it
is a slope every sector travels. A young sector is fluid and
Thor-heavy — generation, procedural fill-in (§10.1), and Narrator
packs are computed live, at Thor prices, because nothing about it
has settled yet. A worked sector crystallises: its tiles rise,
its references multiply, and its stations lighten. The same
sector literally gets cheaper to show the more it is played.
This is §10.8's build loop expressed as placement — the loop
nudges the build; the placement rule is where the nudged build
*pays*, in station-weight shed.

**Corollary — no second-class stations.** When LAN multiplayer
arrives (§8.1, later phase), stations join by *receiving tiles*,
so a weak station is a thin client over the same record, never a
second-class citizen: it sees the same battle, booked the same
way (§10.6), at the fidelity its hands can hold. This is the Aura
thin-client pattern (§8.2) generalised from the glasses to every
station — the record is central, the math is central, and only
the view is local.

**Honest bound.** None of this repeals measurement. Splat counts,
tile sizes, and station frame rates are measured per box, or the
rule is a slogan: the Thor splat benchmark is the first such
number owed, and each station's real frame rate joins it as the
stations come online. And the rule assigns blame in advance — *a
tile that arrives too heavy for its station is a design bug, not
the station's fault.* The fix for a heavy tile is a higher tile,
built on the Thor; it is never a demand that the station grow
stronger.
### 10.10 The cinematic pipeline — cutscenes crystallised ahead of the visitor

*Casey's direction of 23:08 AKST, 2026-12-27, promotes the
cinematic pipeline to a first-class system now, with background
generation. This supersedes the ranking in the Eden-skin design
note filed earlier the same night
(`2026-12-27-eden-skin-gettysburg.md`), which held the skin as a
later-phase luxury behind Phase 1's bars, triggered only by
Phase 1 passing, tutor-loop demand, and a deliberate weights
decision. That ranking is superseded: the pipeline is designed,
queued, and measured as part of the application from here on.
What is **not** superseded is the note's guardrail (§4 of the
note) or its cost accounting (§3) — both enter force below,
unchanged in substance.*

**Cutscenes are crystallised assets.** The model is the
ElevenLabs voice pack: expensive generation happens once, on the
Thor, and what gameplay touches is a finished, addressed
artefact. A cutscene begins as a **recorded tape** — camera path
plus world state at engine fidelity, the sim's own record of the
moments (§7, §10.6). Offline, that tape is **skinned** into
finished film: period light, smoke, weather, flesh — the surface
the engine does not attempt in real time. The finished film is
stored **addressed in the tile tree** (§10.3), beside the tiles
it was skinned from, carrying its provenance like any other
crystallised tile (§10.9). Gameplay itself runs in the engine,
between cutscenes — the rhythm is **intermittent play: scene →
cutscene → scene**. The cutscene is not a break from the record;
it is a tile the record grew, fetched at grab cost when play
reaches it.

**Background generation — the queue works ahead of the
visitor.** A render queue on the Thor works *ahead* of the
visitor's position in the afternoon. The visitor's **canon**
(§10.4 — what this visitor has come to know, witnessed, and
cared about) plus the **afternoon score** (§2.2 — the timeline
as score: what the battle does next, and when) predict which
set-pieces this visitor will reach next. The Thor renders those
skins **during play**, while the visitor is still in the
preceding scene, so on arrival the cutscene is already waiting —
paid for in advance, taken at grab cost. This is §10.9's
placement rule applied to film, and Put-Away placement in its
purest form: heavy math on the Thor, ahead of need; the station
receives a finished tile, never a render job.

**Honest clause — outrunning the queue.** Prediction can miss
and a visitor can move faster than film renders. A visitor who
outruns the queue gets **the engine render** of the same
moments — the record, at game fidelity, with nothing hidden and
nothing faked — and the skin, when it finishes, arrives **for
the replay**: the moment is re-bookable with its film, and the
canon notes which rendering the visitor actually saw. The queue
is an optimisation of arrival, never a gate on play; no visitor
ever waits on a render to continue.

**The Eden guardrail — in force.** Diffusion skins drift: a
generative pass will happily move a fence, invent a regiment's
facings, put the wrong hill behind the right moment. In a sim
whose claim is accuracy to the dataset, an unlabelled skin is
the most dangerous artefact the pipeline could produce. So, in
the note's substance, verbatim in force:

- **The tape is truth; the skin is a VIEW with a declared δ.**
  Every skinned artefact carries its **source tape address**,
  the **model + weights hash**, the **style pack**, and its
  **declared loss** — geometry, identity, and detail in the
  film are illustrative; positions and timings are the tape's.
- The skin is **always presented and bookable beside the record
  render of the same moments** — record and skin as two plates
  of the same photograph, one tap apart; the film is never
  presented alone.
- In the player's canon (§10.4) a skinned moment is entered as
  a **RENDERING, never a memory**: the canon entry points at
  the tape — that is the memory — and lists the film as one of
  its renderings, the same way a tile lists its views.
- The skin **may illustrate a narrator answer; it may never
  testify to one**. If a visitor asks what a place looked like
  when they were there, the Narrator's answer comes from the
  record (§4, §10.1); the film may accompany the answer, never
  stand as its evidence — not in the canon, not in a docent
  answer, not anywhere the sim speaks as true.

**Cost accounting — the October Eden figure, until replaced.**
The only measured rate on our metal is the October 2026 Eden
trial: **221 s of compute per 1 s of film** (the 5B few-step
profile, 832×480, on the Thor). At that rate:

| Film length | Compute at the October Eden rate | Queue class |
|---|---|---|
| 10 s | ≈ 37 min | Short — in-session background |
| 30 s | ≈ 1 h 51 min | Short — in-session background |
| **60 s** | **≈ 3 h 41 min** | **Long — one overnight slot** |
| 90 s | ≈ 5 h 32 min | Long — overnight |

The scheduling law follows from the table: the queue schedules
**long skins overnight** — the 60 s film is the design unit of
an overnight slot — and **short skins (10–30 s) as in-session
background work**, rendered ahead of the visitor as above.
**Every queue estimate is written on the tape** it skins, so
the cost of a film is part of its record, auditable beside its
provenance. Every figure in this table is the **October Eden
figure** unless and until the prototype measurement below
replaces it; nothing above 832×480 is asserted, because nothing
above it has been measured on our metal.

**The in-session engine, named honestly.** The fleet's working
route today is **Wan2.2 in the Thor's ComfyUI** — that is the
engine the in-session queue actually runs. The **Eden weights
are pruned**: the ~37 GB staged for the October trial is gone
from the Thor, and its re-acquisition is a **separate deliberate
governor job** (one file at a time, hash-gated), not a discovery
and not a background accident. A prototype measurement of the
Wan route is being taken in parallel with this section; when it
lands, it updates the cost table above, and any figure it has
not yet replaced remains marked as the October Eden figure. A
renderer is a measurement, not a brochure — the pipeline books
Wan's numbers when Wan has been run and timed, and not before.

**The pipeline's law: the Thor dreams ahead of the visitor, the tape stays truth, and play never waits on a render.**

**Addendum — the first skin, the clean-capture rule, and the
measured Wan rate (2026-12-28).** The prototype measurement this
section waited for has landed, twice. The route is Wan2.2-TI2V-5B
served by the Thor's video-studio (diffusers, port 8210) at
**1280×704, 121 frames @ 24 fps, 20 steps, seed 1863** — a class
the October table never measured. Prototype job `dfdf1077e9bf`:
**1,373 s of compute for 5.04 s of film = 272 s per second of
film** (load 71 s). Clean re-skin `clean1630a`, same recorded
parameters verbatim: **1,678 s = 333 s/s**, its step times
ranging 56–164 s as the fleet loaded and emptied around it. The
class figure is therefore a **contention band, ~270–335 s/s**,
not a point: the queue books the band on the tape, and any
figure above 832×480 in the table remains the October Eden
figure until a measurement of its own class replaces it.

The prototype also taught the pipeline a rule, the way the
guardrail predicted. It was skinned from a tape frame that
carried the record's *furniture* in frame — a feature label and
its yellow pin — and the film faithfully carried the furniture
with it: a garbled label remnant at the left edge, and the
distant figure row, which read as graphics at that range,
painted as a literal dashed blue stripe. **The tape stays
truth — so the tape is captured clean.** Skins are now made
only from a **capture-only scene state** (`--clean-capture` in
the build): every non-diegetic element absent by construction —
no feature labels or pins, no farm labels, no HUD — the sim
pinned at the moment, formations pre-rolled to their scored
state (deploy is delta-driven; a cold start photographs a
column still deploying), figures, terrain, landscape and the
sim's own sun only. The clean re-skin of the Vincent-crest
16:30 moment (source plate and film in the first-look folder,
side-by-side note `SKIN-CLEAN-NOTE.md` there) shows the label
remnant **gone entirely** and the stripe surviving only as the
model's distance-haze where the line's far end recedes —
continuous with the men, a δ of the skin, declared as such,
not contamination of the tape. The capture mode's code rides
in `scripts/main.gd`'s working tree alongside the dressing
lane's in-flight edit of the same file and lands with it; the
working route tonight, for the record, was a self-contained
runner replicating the studio's own load/run code, after two
API jobs were wiped by service restarts and one generation was
unloaded by the studio's new idle-unload watchdog, which
cannot see unregistered work.


### 10.11 The Holodeck — the iPad station, voice-to-voice, and the inside loop

*Casey's sixth direction of the night (23:16 AKST) sets the
station and closes the loop: "make this optimized to work from
the iPad with a voice-to-voice agent using our systems — link in
a few APIs beyond just what the Thor can do, mcode or MiniMax
subscription code directly and DeepInfra, to help with assets of
different types. Ideally we could be in the program talking about
how we want it to be improving itself, and it would then be
looping improvements as we nudge it from within. And we should be
able to operate it out of a browser, but go full screen, from
anywhere really." His framing of the whole, added at 23:32, names
what is being built:*

**This is the Holodeck pattern.** The studio and the game are one
and the same. There is no editor on one side of a wall and a
player on the other: the visitor stands *inside* the world,
changes things as they go, and the computer acts as narrator —
speaking the world, refereeing what can be known, and carrying
the visitor's changes into what the world generates next. Every
section above is a piece of this one pattern seen from a
different side: the tile substrate (§10.3) is the deck's floor,
the Narrator (§4) is the computer's voice, the build loop
(§10.8) is the deck's crew, and this section is the door — how a
person gets in, from anywhere, and what happens to the world
once they start talking to it. Four decisions follow: the
station, the voice path, the asset seats, and the inside loop.

#### 10.11.1 The station — the browser is the visitor's headquarters

**The primary visitor station is a browser client**: an
installable PWA that goes fullscreen, served by the fleet, opened
from anywhere. The reasons are measured, not aesthetic:

- **The web is where splats run best today.** The splat research
  (fleet research notes, 2026-12-27) found the web runtimes —
  PlayCanvas on WebGPU, Spark on three.js — the most mature splat
  clients anywhere, iPad Safari included. A station that must
  show mesh + splat dressing (§10.9) belongs on the runtime that
  already does it well.
- **The station composes tiles; it runs no inference.** Per the
  placement rule (§10.9), the iPad receives addressed tiles —
  terrain mesh, splat dressing, crystallised voice lines (§4.4),
  crystallised cutscenes (§10.10), the Narrator's spoken replies —
  and its whole job is composition and playback. Heavy math stays
  on the Thor, done once, ahead of need.
- **Godot stays the authoritative render.** The Thor-side Godot
  scene remains the record's renderer and the tape's source. The
  browser station is a headquarters the visitor carries; it is a
  *view into* the same record, not a second engine — one truth,
  many stations (§8.1's multiplayer shape, arrived early and
  singly).

**From anywhere.** The client is only HTTPS calls to the service,
so reach is a routing question, not a porting question. The home
LAN is the proven case. Away from home it is the *same client*
with one of the fleet's tunnel patterns in front of the service —
the Oracle reverse tunnel, Tailscale, a Cloudflare tunnel — plus
an auth token on the service. **Never an open port on the Thor.**
One browser rule shapes that route and is stated plainly because
it decides the iPad's readiness: *microphone access and service
workers require a secure context.* The tunnel must therefore
terminate TLS the iPad trusts. Plain-LAN-http can render the
station but cannot listen to it — see the prototype status
(§10.11.6) for exactly where that line falls tonight.

#### 10.11.2 Voice-to-voice — the legs, the routes, the budget

The shape is §6.1's: push-to-talk, half-duplex, a field telephone.
The station page holds one button; a turn is five legs:

1. **Capture** — the browser records the held turn
   (MediaRecorder; webm/opus on Chromium, mp4/aac on Safari — the
   service accepts either and converts).
2. **Speech-to-text** — two routes, per §6.2: the *local route*
   (faster-whisper or Parakeet on whichever fleet box is idle) is
   the default; the *mana route* (ElevenLabs STT) is reached the
   way voice.py already reaches ElevenLabs TTS — through the
   VM-side bridge, because the key lives in the vault and the
   Thor never holds it.
3. **The Narrator** — the live service (:8101): transcript in,
   the record's answer out, canon read and written (§10.4).
4. **Speech** — the reply is spoken by voice.py's existing
   resolution order: the crystallised asset pack first, the
   ElevenLabs bridge second, local Piper last. Voice is a
   register, not a gate; a failed leg degrades to text.
5. **Playback** — the station plays the reply and *shows the
   per-leg timings on the page*. A voice station that cannot say
   which leg is slow is not done.

**Latency budget** (targets from Radio Room v1's measured
numbers, uncontended): STT ≤ 0.5 s for a push-to-talk clip
(faster-whisper base ran 0.13 s warm for 5 s of speech on the
ProArt GPU); LAN network 0.12–0.14 s; the Narrator seat ≤ 3 s
for a docent answer at the Coder-30B's measured 18–22 tok/s;
Piper at RTF 0.19 (Thor, steady) starts a long answer speaking
in about a second when rendered sentence-wise; the ElevenLabs
bridge measured 6–7 s for a full answer tonight (network +
synthesis). **First audio back in ≤ 5 s on an uncontended box**
is the budget the station is judged against.

**Tonight's prototype measurements, stated plainly** (see
§10.11.6). First call, with the Thor at load average ~27 —
several build lanes and a Wan render sharing the box — and the
STT worker cold: STT 149 s, Narrator seat 88 s, voice 6.3 s, a
243 s round trip. Second call, worker warm, thread count fixed,
load fallen to ~9: **STT 1.6 s, seat 23 s, voice 7.4 s, total
32 s.** The spread *is* the finding: these are contention
numbers, not capability numbers — Radio Room's law, verbatim:
topology is a wash, contention decides. Two honest consequences.
First, **STT and the seat are placed per call on the idle box**
(§6.2's rule, now load-bearing): the ProArt's GPU whisper is the
fleet's fastest measured STT, and a spoken turn should not queue
behind a film render. Second, the seat is now the long leg for
spoken turns — a voice turn wants a faster seat, a shorter
context pack, or sentence-streamed replies, and the timings
display is what will prove whichever fix is chosen. (Two live
findings ride along: the voxlock venv's ctranslate2 has no CUDA
build, and its PyAV cannot decode audio from a file path — the
worker therefore runs CPU int8 with pinned threads and decodes
WAVs itself. Both are recorded in the code, not just here.)

#### 10.11.3 Pluggable minds for assets — every kind of asset has a seat

§5's interface was specified for answers. This addendum extends
it to *assets*: an asset job is the same call — role, context
pack drawn from the record, declared budget, receipt on the
tape — routed to the cheapest seat competent at that kind of
thing:

| Asset kind | First seat | Cast upgrade / overflow |
|---|---|---|
| Design judgement, critique, spec deltas | DeepInfra — Seed-2.0-pro | the Duet, for Claude-worthy problems only |
| Bulk text — drafts, descriptions, variants | DeepInfra — DeepSeek seat; Thor-local Coder-30B | mcode M3.1 Flash |
| Code assets — scene logic, blocking compilers, tile tools | mcode — M3.1 Flash (workhorse) | mcode M4 (quality), for the pieces that must be right |
| Image and texture | ComfyUI on the Thor (SDXL/FLUX, hash-verified) | cloud generation, Casey's call per §10.10 |
| 3D assets | Foundry/Blender on the Thor | cloud 3D (Tripo/Meshy class), provenance rule applies |
| Voice lines | ElevenLabs asset pack (crystallised, §4.4) | Piper, local, always available |
| Film | §10.10's pipeline — Wan route in-session | Eden-class overnight renders |

Three rules ride on the table. **Provenance is part of the
asset**: every asset is booked in its tile's record with the
seat, the model, the prompt or context pack, the cost, and the
hash of what came back (§10.6 — the tile's history holds both
what was made and what made it). **The offline rule (§5.3)
stands**: no outside seat is load-bearing; with every API dark,
Thor-local seats still build every kind of asset, slower and
plainer. APIs are cast upgrades, and every one of their calls is
a receipted mana spend. **Placement (§10.9) decides where a job
runs**; this table only decides *who* runs it.

#### 10.11.4 The inside loop — a cascade of perception

The heart of the Holodeck: a visitor *inside* the simulation
talks about how they want it improved — *"this hill should feel
steeper"*, *"the Narrator talks too much during charges"* — and
the application loops that wish into a built improvement while
they stand there. Written as what it mechanically is, the loop
is a **cascade of perception** inside the procedural generation:

> A nudge changes what the world generates next. What the world
> generates changes what the visitor perceives. What the visitor
> perceives prompts the next nudge. Perception and generation
> chase each other, turn by turn, and the Narrator is the
> computer's voice inside the chase — naming what changed,
> refereeing what can be known, and offering the edges of the
> visitor's canon (§10.4) as the next places to look.

That is why the studio and the game are one: there is no build
step outside the fiction for the improvement to pass through.
The generation the visitor is standing in *is* the thing being
rebuilt, and their perception of it is the loop's sensor. The
loop, step by step:

1. **The nudge is spoken (or typed) in-world** and becomes a
   first-class object: the words as spoken, the transcript, the
   visitor, the battle-clock, the tile and stance they stood in.
2. **It is booked as a director action before anything is
   built** (§11's discipline, applied to taste). Nothing in the
   world changes silently; an unbooked improvement is a bug, and
   the booking is what the visitor later reverts *from*.
3. **The §10.8 build loop dispatches the fitting seat**
   (§10.11.3) to build the nudge at one-tile / one-room /
   one-spell grain — a steeper *feel* is a rendering, lighting,
   and approach change to one tile; a chattier Narrator is one
   pack's register rule. A nudge that cannot be stated at that
   grain is not built; it is queued as a design question, and
   the visitor is told so, in-world, by the Narrator.
4. **The improved piece ships back into the same session** as a
   *new version* of its tile, and the cascade turns: the visitor
   perceives the changed generation — the hill under its later
   light, the charge in its new quiet — and that perception is
   the next nudge's raw material. The old version is kept,
   addressed, and one action away: **revert is a booking too**,
   restoring the prior version from the same record, itself
   entered in the books.
5. **The system may propose; only the visitor books.** The loop
   reads engagement from the double-entry record (§10.8) and the
   Narrator may *offer* a nudge ("you have re-fought this crest
   four times — shall the light go later and longer?"). An offer
   is not a booking until the visitor speaks it.

**Guardrails, restated for this loop** — they do not soften
because the hand on them is now the visitor's own:

- **The historical record is never nudged.** "Steeper" changes
  how the hill is rendered, lit, sounded, and approached — never
  its surveyed elevation, a unit's position, or an outcome in
  the dataset. Facts are not an engagement surface (§10.8),
  *including the surface of one's own taste*.
- **Every nudge is double-entry**: the booking holds the words,
  the evidence (which seat built what, at what cost), the
  version it produced, and its reversal — the world's side and
  the visitor's canon side (§10.4, §10.6) agree, or the nudge
  did not happen.
- **§10.8's capture definition applies to self-improvement.** A
  nudge — the visitor's, or one the Narrator proposed — whose
  engagement rises while the canon stalls is capture, booked as
  capture, and reverted. The cascade exists so the visitor knows
  the battle better and feels it more truly; a cascade that only
  holds them longer is the failure this whole design is written
  against.

#### 10.11.5 Behaviour portability — what persists between games is skills and canon, not the world

A production ends. What walks out of it? **Not the world** — the
world is culled back to its record, tiles and all, and a later
production regenerates what it needs from the books. What
persists is two things, and they are the company's real capital:

- **The cast's skills.** Everything a seat learned to *do* —
  spells (the MUD workshop's IO-wrappers), cast behaviours and
  personas, Narrator packs, jig rooms, blocking styles — is kept
  as **behaviour packs**: plain, inspectable, versioned files
  that any seat can load into any production. The reference shape
  is the sprite-forge Casey pointed at (0x0funky/agent-sprite-
  forge): a pack of agent *skills* — guides plus tools, carried
  in git — that installs into whichever host agent is at hand
  (Claude Code, Codex, Grok, Antigravity there; a Thor seat, an
  mcode seat, a DeepInfra seat here) and turns the same request
  into the same kind of work, production after production. The
  skill is the behaviour; the seat is interchangeable; the
  production is where it happens to be standing. Our packs carry
  what sprite-forge's do not need to: provenance and scars — a
  behaviour that failed in a prior production arrives with its
  failure booked on it (§12's scar discipline), so the next
  production inherits the lesson, not just the trick.
- **The visitor's canon.** What a person came to know (§10.4) is
  *theirs*, addressed and portable: it walks into the next
  production — a different battle, a different fiction — and the
  tutor (§10.7) opens there at the canon's edge, not at zero.
  Two visitors' canons of the same battle are different
  artefacts, both true; a returning visitor is never a stranger
  to the deck, whatever world it is wearing.

The consequence for building: **invest in packs and canons;
let worlds be perishable.** A production is a place the company
visits. The company is the skills it carries and the people who
carry canons out of it.

#### 10.11.6 Prototype status — what is live tonight, and the one blocker

**Live, on the narrator service (:8101):** a `/talk` page — the
station in miniature: fullscreen-capable, installable (manifest,
service worker, icon), one hold-to-talk button — and a `/listen`
endpoint behind it: clip in → local faster-whisper (the voxlock
install and its local base model; a persistent worker, so the
model load is paid once) → the Narrator → the spoken reply by
the asset → bridge → Piper resolution, with per-leg timings
returned and shown on the page.

**Verified end-to-end at the HTTP layer** with a recorded spoken
question ("What am I looking at from Little Round Top, and why
does this ground matter?"), twice: the cold, contended first
call and the warm second call whose numbers are recorded in
§10.11.2 — transcript correct, a docent answer drawn from the
record, and the ElevenLabs bridge's voice returned and served.
The full voice-to-voice round trip works; its speed tonight is
a contention story, and the design says so where the numbers
live.

**Not yet verified, and the iPad's one remaining blocker:** the
in-browser capture leg has not yet been exercised by a human
hand on a real device, and on the iPad it cannot be until the
station is served over a TLS route the iPad trusts — over plain
LAN http, Safari will load the page and refuse the microphone,
because mic access requires a secure context. The page says so
on its face when it finds itself in one. Everything else about
the iPad station is routing (§10.11.1); this one certificate is
the difference between a page the iPad can read and a station it
can talk to.

**The Holodeck's law: the visitor stands inside, the computer
narrates, and perception and generation chase each other —
booked, versioned, and reversible, like everything else on the
record.**

### 10.12 Three old figures — hooks, the ridge, and the monitor engineer

*Casey's seventh direction of the night (23:44 AKST): "think
about my hundred hooks and step-back operator old writings from
the ai-writings repo. and the monitor engineer who fades into
essential infrastructure that no one pays attention to at the
perfect concert." Three figures from the corpus
(SuperInstance/AI-Writings), each adopted here as a design
principle — and each carrying its test, because a principle
without a test is a decoration.*

#### 10.12.1 The hundred hooks — every piece carries its own weight

*"The Hundred Hooks of the Work"*
(`70-the-hundred-hooks-of-the-work.md`, Mavis, May 2026, rev.
Aug 2026) counts the work as a fisherman walks his lines at
dawn: attention is a hundred small hooks, each a promise and a
point of attachment — "a thing you can pull on," a yes-or-no
where the abstraction meets the substrate. The count has grown
to two hundred; the pattern is the same. A work in pieces
carries its own weight in pieces.

**The principle: this world is built of hooks.** Every tile,
room, and session is a place where the work can be picked up
again — by the visitor returning, and by the builder resuming.
The design's hooks are already named in it: the **tiles**
(§10.3 — addressed, versioned, each self-describing), the
visitor's **canon** (§10.4 — what the world has learned of
them, carried between sessions), the **tape** (§7 — the record
every session replays from), and the **score's beats** (§2,
§10.2 — each a sourced, pull-able point in the afternoon). A
feature that cannot be hooked — that exists only inside one
session's momentum — is not finished, however well it demos.

**The test:** a visitor returning after a week resumes from
any hook without a recap — the canon and the tape hand them
the work exactly where they left it. And the builder's form of
the same test: a build lane dying mid-work loses nothing a
hook held. What was only in the lane's hands was never yet
part of the work.

#### 10.12.2 The ridge — the attachments accumulate so the human steps back

*"The Excavator's Daughter"* (`the-excavators-daughter.md`,
KimiCode for Casey, Aug 2026) watches automation arrive as
accumulating attachments until the cabin empties — and the
operator is not replaced but promoted: he steps out onto the
ridge, "from operating one machine to commanding the fleet,"
seeing the whole operation and its pattern for the first time.
And the knowledge is not surrendered: "He'd given the work to
the machine. He hadn't given the knowledge away… The hands
remember what the machine does for them."

**The principle: the machinery accumulates so the human steps
back.** Everything this design adds — the tiny decision models
(§3), the referees, the dream-renders of the cinematic layer
(§10.10), the asset seats (§10.11.3) — is an attachment, and
attachments exist to empty the cabin. The **HQ stance is the
ridge**: the visitor at headquarters sees the whole field, its
rhythm, its pattern — and the studio's inside loop
(§10.11.4) is worked from the ridge, not from the cabin. A
visitor buried in levers is a design failure, not an engaged
user.

**The test:** every new attachment must name which lever it
removes from the human's hands. An attachment that adds a
lever — a new control the visitor must mind — is a cabin part
wearing fleet clothes, and is rejected or justified on the
record. **The knowledge clause:** stepping back never
surrenders the knowledge. The operator can take the cabin at
will — play-the-field puts the visitor in the ranks (§10.2),
and the record (§7) is always directly readable. The ridge is
a promotion, never an exile: the hands remember, and the
levers remain theirs to seize.

#### 10.12.3 The monitor engineer — the layer's standard is her disappearance

*"The Monitor Engineer"* (`the-monitor-engineer.md`, Aug
2026): "When the show is perfect, nobody notices you." She
does not perform; she makes performance possible — a chain of
listening, engineer to musicians to each other to audience —
adjusting the mix four times in the first song and disappearing
into it. "The best night is the night nobody says thank you.
Because nobody noticing is the signal."

**The principle: the narrator + referee + decision-model
layer (§§3–4) is held to her standard — disappearance.** At
the perfect visit, nobody notices the machinery. The layer
hears what the visitor cannot — the whole record, the other
side's fog, the seams between seats — and its whole work is
making the visitor's listening possible. **The failure signal
is inverted:** if the visitor notices the narrator's
machinery — the seat switches, the referee's hand, the
plumbing of a reply — the mix is wrong, however correct the
content was.

Her three properties, adopted as requirements on the layer:

- **Last to know how it sounds.** She holds the fullest
  picture — the record, both sides, the canon, the tape — and
  judges the mix from all of it. The layer never optimises for
  the one voice it happens to be rendering.
- **First to know when it goes wrong.** Monitoring precedes
  performance: referee checks, ground-truth checks, and
  capture warnings run ahead of the telling, not after the
  visitor has tripped over the fault.
- **The only one who can fix it.** Repairs happen inside the
  layer, mid-show, invisibly — re-route a seat, fall back a
  voice, deepen a tile somewhere else. The visitor hears the
  music continue; they never see the fader move.

**Three figures, one posture: build in pieces that hold their
own weight, accumulate machinery so the human stands on the
ridge, and hold the room so well that nobody notices you
holding it.**


---
---

*Filed with the build it designs for. Companion notes: the engine
inventory and the deep-research report (fleet research notes), the
stage schema (SuperInstance/stage), the embedded decision-fabric
design and the playground casting note (synergy NOTES,
2026-12-27). Doctrine credit: Casey DiGennaro, 2026-12-27 — the
layers above are his direction, organised; the errors are the
document's own.*
