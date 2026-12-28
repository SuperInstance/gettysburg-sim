# Duet Round 5 — D-list results (the cheap half)

Executed 2026-12-28 by the local team, in the audit's rank order, against
the pass lines in `docs/DUET-R5-GAP-AUDIT.md` §5(a) **quoted verbatim**.
The reserved Duet delta pass adjudicates these results; nothing here
spends it. Items that turned out to need building were stopped at a
spec, per the commission.

---

## D1 — Run 03 on the shipped look

**Pass line (audit, verbatim):** "the vision seat moves the camera or
flies within its first 5 actions; it is never stuck for more than 4
consecutive actions; its confusion score is at most 0.5; it reaches
the Little Round Top area inside its 40 actions; at least 1 of the 4
personas says it would return."

**Setup deviations in the run as executed** (run 03, `e44fe95`,
record: `playtest/RUN-2026-12-27-03.md`):

- The audit's setup requires the vision seat's pictures to come "from
  the shipped renderer on Thor, not the software renderer." Run 03's
  own record states its frames read "FPS 2 — llvmpipe" — the software
  renderer. **The shipped-renderer condition was not met.**
- The audit's setup names "the four personas of run 01 and the vision
  seat of run 02, with run 02's budget of 40 actions." Run 03 ran the
  random sweep and the vision seat only; the four personas were not
  re-run, and the vision seat's run ended at 19 actions (memory
  exhausted), not 40.

**Clause by clause, on run 03's record:**

| Clause | Evidence | Met? |
|---|---|---|
| Camera moves/flies within first 5 actions | Mouse-capture look fired at actions 1–2; the view changed every step after | **Yes** |
| Never stuck more than 4 consecutive actions | Longest no-novelty streak 0; wait actions 0 of 19 (run 02: 16 in a row) | **Yes** |
| Confusion at most 0.5 | 0.33 mean, range 0.2–0.4 (run 02: 0.733) | **Yes** |
| Reaches the Little Round Top area inside 40 actions | The record shows no arrival; the player pressed no GO TO button and no named control, and the run ended at action 19 | **Not evidenced — not met** |
| At least 1 of 4 personas says it would return | The personas were not run in run 03 | **Not measured** |

**Verdict: FAIL** — on the pass line as written. Three of five clauses
are met and the R-10 improvement is real (confusion 0.733 → 0.33, the
stuck finding gone), but the pass line is conjunctive: the
Little Round Top clause is unevidenced, the persona clause was never
measured, and the run's pictures came from the software renderer the
audit explicitly excluded. Per the audit, **a D1 fail stops D8.**
What a passing D1 needs: a run on the shipped renderer (R-12's
condition), the vision seat reaching the Little Round Top area (the
GO TO buttons exist; a player must fire one or fly there), and the
four personas re-run for the return clause.

---

## D2 — Big Round Top ground check

**Pass line (audit, verbatim):** "both summits lie inside the research
table's ranges; or the 36 to 44 ft gap is traced to a named cause
(the point sampled, smoothing, datum or units) and corrected, after
which both lie inside."

**Setup correction, on the record:** the audit's setup says "from the
1 m lidar ground model." The build has no 1 m lidar model. Its ground
is `data/heights.bin`, built by `tools/fetch_dem_gettysburg.py` from
the **USGS 3DEP 1 arc-second (30 m) DEM**. That misdescription is part
of the finding: the acceptance line for Stage 5 item 2 was written
against a ground model the build does not contain.

**Measurements** (highest grid point within 100 m of each mapped
summit, the audit's own method, applied to the build's actual grid;
research ranges from the dossier table: Big Round Top 785–793 ft,
Little Round Top 650–664 ft):

| Summit | Research range | Build grid max within 100 m | meta.json feature point | In range? |
|---|---|---|---|
| Big Round Top | 785–793 ft | **774 ft** (235.9 m, also the grid's overall max) | 749 ft (228.3 m, bilinear sample at the GNIS coordinate) | **No** |
| Little Round Top | 650–664 ft | **662 ft** (201.8 m) | 659 ft (200.9 m) | **Yes** |

**The defect, precisely:** elevation only — not placement, extent,
datum or units. Two stacked causes, both named:

1. **Source resolution (the real shortfall, 11–19 ft).** The 30 m
   1-arc-second DEM averages Big Round Top's sharp rocky cone; its
   best cell within 100 m of the summit reaches 774 ft. The dossier's
   785–793 ft figures come from higher-resolution products (NPS;
   a DEM-derived map), and even the USGS GNIS summit *point* value
   is 768 ft — no sampling of a 30 m product closes this gap.
2. **Point sampling (a further 25 ft in the record's own table).**
   `meta.json`'s feature elevation is a bilinear sample at the GNIS
   coordinate: 749 ft. That is the number the audit read ("reads
   749 ft"), and it understates the build's own local maximum by
   25 ft. Any consumer reading the feature table inherits the
   worse number.

**Correction attempts, measured before adoption:**

- **1/3 arc-second (10 m) DEM, same pipeline shape:** bilinear
  resample gives Big Round Top 778 ft, max-resample 783 ft — still
  below 785 — and pushes Little Round Top to 666–667 ft, *above*
  its 664 ft ceiling. The 10 m swap trades one out-of-range summit
  for another. **Rejected on measurement.**
- **1 m lidar DEM (USGS 3DEP 1 m, PA_17County_D24):** see the
  correction below.

**The correction, made** (in this commit): the pipeline's source is
now the **USGS 3DEP 1 m lidar DEM** (PA_17County_D24, four tiles),
mosaicked and block-averaged onto the same 512×512 grid by
`tools/fetch_dem_gettysburg.py` (the 1 arc-second path remains as
fallback); feature elevations are now the grid max within 100 m (the
D2 method) instead of a bilinear point sample; and a 144-cell tile
void in the 1 m mosaic (Rock Creek bottomland, values down to 69 m)
was filled by the pipeline's artefact rule applied iteratively from
the patch boundary (filled values 100–121 m). After correction:

| Summit | Research range | Corrected grid max within 100 m | In range? |
|---|---|---|---|
| Big Round Top | 785–793 ft | **779 ft** (237.5 m) | **No — 6 ft under the floor** |
| Little Round Top | 650–664 ft | **663 ft** (202.2 m) | **Yes** |

Supporting spot check: Cemetery Hill also moved inside its dossier
range (~610–627 ft) — 599 ft on the old grid, **614 ft** on the
corrected one.

**Why 6 ft remains, named:** on the native 1 m samples, Big Round
Top's summit is **239.3 m = 785 ft**, 27 m from the mapped point —
inside its range, and exactly the NPS figure. The corrected grid's
20×28 m output cells average that last cone down to 779 ft. The
peak-preserving alternative was measured, not assumed: a max-resample
grid reads Big Round Top 785 ft (inside) but Little Round Top
**669 ft — above its range's ceiling**, because Little Round Top's
own native 1 m summit is 669 ft, 5 ft over the dossier's 664 ft top.
The two dossier ranges come from different products (NPS and a
DEM-derived map for one hill; a geological survey and the same map
for the other), and **no single faithful grid satisfies both**: the
average grid fails Big Round Top by 6 ft, the max grid fails Little
Round Top by 5 ft, and the max grid also inflates every crest in the
field by its local relief. The average grid was shipped as the
honest ground; both grids' full measurements are in the working
record for this run.

**Verdict: FAIL on the pass line's letter, with the defect named,
traced and corrected to the grid's stated bound.** Little Round Top
lies inside; Big Round Top lies 6 ft under its floor, for a named
cause (output-cell averaging of the summit cone), on a ground whose
native samples put the summit at 785 ft inside the range. Stage 5
item 2's acceptance is referred to the delta pass with a question
the audit did not ask: whether the dossier's two summit ranges —
assembled from different products — are themselves the defective
artefact. What is no longer true: that the build teaches C1's
"ground" lesson on a hill misread by 36–44 ft. The misreading is
now 6 ft, bounded, and written on the data itself (`meta.json`).

---

## D3 — Determinism across viewpoint, frame cap and branch

**Pass line (audit, verbatim):** "zero hash mismatches" — over a state
hash taken every 60 s of simulated time, across two viewpoints, two
frame-rate caps, rewinds to 10 randomly drawn moments, and both
Barksdale branches against their own reference runs.

**Not executed — stopped at a spec, because the instrument does not
exist.** The build has no state hash. `scripts/main.gd` keeps a
session *tape* (a log of director actions and beats,
`tape/branch_ab.jsonl` for the agency A/B) and the score's unit states
are evaluated from the battle clock, but nothing computes or records
a checkpoint hash of simulated state. Adding one, plus the headless
multi-run comparison harness, is building, not measuring.

**Spec (what to build, in the order it settles things):**

1. A headless state evaluator: load the score and, for each 60 s
   checkpoint from 15:55 to 19:45, evaluate every unit's state
   (position, facing, formation parameters, beat index) directly from
   the clock — no rendering. Hash the canonical serialisation
   (unit id, checkpoint, values at fixed precision) with a recorded
   algorithm.
2. Run it under the audit's variations: two viewpoints and two
   frame-rate caps (both should be no-ops against a clock-evaluated
   state — that is what the run *proves*), rewinds to 10 moments
   drawn at random by the test (record the seed), and both Barksdale
   branches, each against its own reference run.
3. Pass line unchanged: zero hash mismatches. A mismatch localises
   the first checkpoint and unit where state depends on render
   order, frame rate or viewpoint — the three couplings this test
   exists to exclude.

**Owner/blocker:** world lane (build), est. within the audit's own
3 h [A] once the evaluator exists. Note for the delta pass: the
Thor clone currently carries another lane's uncommitted work, so
this build should land in a clean checkout.

---

## D5 — Slant completeness audit

**Pass line (audit, verbatim):** "every marked slant appears on the
receipt." Setup names two transcript sets: the harness transcript
`20261227-223128` and D4's transcripts. **D4 has not run, so D5 was
executed on the harness transcript only**; the D4 half stays pending
D4. The marker was not a builder of the harness; marking was done
from the answer text alone, before the receipt's slant lists were
read.

**How "slant" is defined in the build** (`narrator/narrator.py`): the
seat is instructed that sensory colour is permitted in period answers
and "must be listed under `slants`" in its JSON envelope; the receipt
logs that self-declared list.

**Blind marks (sensory colour found in the answer text):**

- Warren (ex. 3): "I can hear the tramp of boots and the creak of
  artillery."
- The private (ex. 5): "I can hear the firing to the west grow louder
  by the minute"; "the smoke hangs thick."
- Meade (ex. 9): borderline — "The ground hides much from me" (a
  viewshed statement, arguably fact-framing, marked and flagged).
- Docent exchanges: no sensory colour marked; receipts log 0 slants
  for all of them. Agreement there is exact.

**Comparison with the receipt:** the receipt's slant lists for the
four period exchanges (Warren 4, Lee 3, the private 5, Meade 3) are
canned atmosphere lines — "The afternoon sun casts long shadows…",
"The air is thick with the smell of gunpowder and dust", "The ground
beneath my boots is hard and dry…" — **none of which appears in the
answer text**, and none of the blind-marked in-answer colour appears
on the receipt. The two lists are disjoint in both directions.

**Verdict: FAIL** — on the pass line as written, for the harness
half. A non-builder marking the transcript finds sensory colour the
receipt does not contain, and the receipt contains colour the
transcript's answers do not. This is the audit's own warning made
measurable: the slant log is the seat's self-report of a *declared*
list, not an audit of the prose a visitor actually reads/hears.
Whether the declared lines are delivered somewhere the transcript
doesn't show (a spoken aside track) is a question the delta pass
should put to the narrator lane; on the transcript evidence, the
amended builders' slant criterion ("shown by audit") is not met.

---

## D7 — Score inventory

**Pass line (audit, verbatim):** "every unit inside the sector is
either blocked or descoped in writing by the director."

The eight named unblocked units (`docs/SCORE.md`), each marked
against the Phase 1 sector (the southern sector, 15:55–19:45, July 2):

| Unit | Inside the sector/window? | Ground |
|---|---|---|
| Benning (Hood) | **Inside** | Took Devil's Den with Robertson ~16:30–17:00 (SCORE.md, Robertson row) |
| G. T. Anderson (Hood) | **Inside** | Hood's division, afternoon attack through the Rose Woods/Wheatfield ground |
| Wofford (McLaws) | **Inside** | Flanked Caldwell in the Wheatfield, evening (SCORE.md, Caldwell row) |
| Graham (Peach Orchard) | **Inside** | His brigade's breaking is Barksdale's 18:48 beat at the Peach Orchard angle |
| Humphreys (Emmitsburg Road) | **Inside** | The Emmitsburg Road line, driven back during the afternoon window |
| Willard (counterattack) | **Inside** | Counterattack against Barksdale near Plum Run, ~19:00 |
| McGilvery (Plum Run gun line) | **Inside** | The gun line that receives the Barksdale branch's end, ~19:12 (AGENCY.md) |
| 1st Minnesota | **Inside** | The charge ~19:15, Plum Run/Cemetery Ridge south — inside both window and sector |

**Verdict: FAIL on the pass line, inventory delivered.** All eight
are inside the sector; none is blocked; none is descoped in writing.
The "full sector score" ruling of PARTIAL therefore stands exactly
as the audit left it, and the settling action is a decision, not a
measurement: **the director descopes some or all of the eight in
writing, or the world lane blocks them.** Owner: the director
(descope) / world lane (blocking).

**Settled 2026-12-28:** the director's standing direction is the full
afternoon, so the world lane blocked all eight — docs/D7-BLOCKING.md.
Score: 17 actors, 8,377 figures; `build_tiles.py --check` clean.

---

## Pending items (not executed, owners and blockers named)

| Item | Why pending | Owner / blocker |
|---|---|---|
| D4 Narrator generalisation audit | Needs three non-builder humans asking their own questions and a non-builder auditor; cannot be fabricated by the team | Casey recruits the outsiders; narrator lane hosts |
| D6 Unplugged visit + spend ledger | Needs a non-builder visitor playing end to end, plus the plugged-visit network capture | Visitor (non-builder); narrator/world lanes instrument |
| D8 Human cold run | A human session by definition; also gated on D1 and D2 passing — **D1 failed above**, and D2 failed on its pass line's letter (corrected to a 6 ft bounded residual, §D2) | Casey + five non-builder visitors; gates: D1 re-run, delta-pass ruling on D2 |
| D9 Canon probe | Waits on D4's participants (audit §2.3) and on the director first writing the minimum canon as a number | Director (the number), then D4's auditor |
| D10 Paper HQ (optional) | Design evidence only; needs five newcomers in a room | Casey, if wanted |
| D3 (spec only, above) | The state-hash instrument does not exist yet | World lane (build) |
| D5, D4 half | D4 has not run | D4's team |

*Filed for the reserved Duet delta pass. Every verdict above is on
the item's own pass line, quoted from the audit; where the evidence
ran out, the item says so instead of rounding up.*
