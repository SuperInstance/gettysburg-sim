# Duet Round 5 — The Gap Audit (design vs build)

Provenance: Claude Duet task u952caac1e1b347e4b56d38b290676ae2, artifact "Gettysburg simulation, Round 5: the gap audit" (Dec 28, 2026). Commissioned 2026-12-28 AKST by the director's brief (Round 5: referee the gap between APPLICATION.md Phase 1 and the measured build). A three-seat DeepInfra panel pre-worked the evidence (extraction / divergent attack / independent cross-check); every panel claim was verified against the primary records before Duet saw it, and the panel disagreements were put to Duet for adjudication. Evidence pack, panel outputs, verification and round log: ~/workspace/proactivity/duet-lanes-2026-12-27/ROUND5/. Harvested verbatim from the artifact; section-collapse UI markers stripped. Duet's [A] flags mark numbers, thresholds and readings it added. The delta pass is reserved: the local team runs the D-tests in §5(a) and returns the results to Duet for adjudication.

Gettysburg simulation, Round 5: the gap audit
​
Dec 28, 2026
 · 
​
@Casey 
On this evidence the build is a promising platform that is not yet a game. Of the five cold-visitor criteria, none is proven: C1, C4 and C5 are partial, and C2 and C3 are unproven. Of the gating scope elements, only tile addressing is proven. The one decision point counts as zero of three, not one. The cheapest decisive test this week is run 03, the re-measurement of the controls fix, played on the shipped look and not the software renderer. Before a human cold visitor sits down, three things should happen in order: run 03 passes, Big Round Top’s ground is fixed or explained, and the Narrator enters the visit and passes a non-builder audit there.
Sourcing rule. As in Stages 1 to 5 and Round 4: facts from the director’s brief are unmarked and every number, threshold or reading I add is flagged [A]. No code. I rule on the absence of the SenseNova and Skywork evaluations and say nothing about what they will show.
Two numbering systems. The brief’s C1 to C5 are the cold-visitor criteria of docs/APPLICATION.md §9.2. They are not Stage 1’s C1 to C16, which I write as “Stage C1” and so on. Where they meet: §9.2 C1 rests on Stage C10 (Vincent first by about ten minutes) and Stage C4 (Hardee’s clock); §9.2 C3 on Stage C12 and Stage 5 item 24; §9.2 C4 on Stage C14 and Stage 5 item 14; §9.2 C5 on Stage C13 and Stage C9. The brief’s “Round 3” is this project’s Stages 1 to 5.
Rulings mean this. PROVEN: the criterion’s own condition was met, on the population it names, with a measurement. PARTIAL: part of the condition was met, or all of it on the wrong population. UNPROVEN: nothing in the record meets it.

1. Rulings
1.1 The cold-visitor criteria (§9.2)
C1, reach Little Round Top with Vincent inside 10 minutes and say why the regiment had to hurry: PARTIAL. Evidence relied on: run 01 scored C1 PARTIAL with four agent personas; run 02’s vision seat never found WASD or any button and was stuck 16 straight actions, so R-10 was struck MEASURED; the fix shipped at e45ca3b but run 03 is not in the record. The scene and its clock exist (one clock 15:55 to 19:45, nine blocking files), which is the part that is partial. I assume Vincent’s brigade is among the blocked units and not among the eight unblocked ones, since run 01 could score C1 at all [A]. The latest measurement of the “reach” half is negative, and the fix is unmeasured. The “say why” half has no teacher in the visit, because the Narrator is not integrated into it. Two further weights on this ruling: no human has ever been the visitor, and the “geometry” of the answer is taught on ground with a known defect next door (Big Round Top reads 749 ft against the research table’s 785 to 793 ft).
C2, three unanticipated questions in voice, answered right or honestly unknown, never fluently wrong: UNPROVEN. Evidence relied on: the narrator harness, 14 builder-designed exchanges, 0 FAIL; the Narrator is a web service on Thor and not in the engine visit; the audio re-run (0 FAIL, weaker evidence, transcript uncommitted). The criterion’s defining condition is that the designers did not anticipate the questions, and every question in the record was designed by a builder. Zero qualifying questions have been asked, so the criterion has zero samples. The harness is real evidence of something else: that the instrument can cite, can refuse an omniscience trap in character and can say “the record does not say”. That is a precondition for C2, not a sample of it. See disagreement 3 below.
C3, take the HQ stance, give one order different from history’s, then be shown and explain believed vs true: UNPROVEN. Evidence relied on: “NOT BUILT: HQ stance + information states”; run 01 marked C3 NOT TESTABLE. Nothing exists to test. The order’s consequence would also need herds, which are not built either, so C3 has two missing preconditions, not one.
C4, rewind any moment, rewatch from another stance, battle unchanged: PARTIAL. Evidence relied on: run 01’s PARTIAL PASS (deterministic scrub; “another stance” was free camera only); tile recomputation 0 mismatches. The “battle unchanged” half holds for what exists. But what exists is a score, by SCORE.md’s own bound, and a score replays unchanged almost by construction because nothing in it decides anything. So this half is proven only for a build in which it is cheap to prove, and it must be re-proven when minds arrive. The “another stance” half is unmet, because only one stance exists. The free camera is a viewpoint, not a stance.
C5, leave able to state one source disagreement and its range: PARTIAL. Evidence relied on: run 01, “variance in file headers, not surfaced”. The data the criterion needs is in the build. Nothing carries it to the visitor, and no visitor has been asked.
1.2 The builders’ criteria
As a group: PARTIAL. One of the four has mechanism evidence; three have none.
A receipt for every model decision: PARTIAL. Evidence relied on: narrator receipts in the harness (docent answers cited, 0 uncited, slants on the receipt); “zero decision models integrated”. The only model decisions that exist are the Narrator’s, and they are receipted in the harness. The criterion’s main population, the regiments’ tiny minds, does not exist. A criterion satisfied because its population is empty is not proven, it is vacuous. Self-reported receipts also cannot prove completeness: a decision that wrote no receipt is invisible to the receipt log.
Every Narrator slant logged: PARTIAL. Evidence relied on: period-register slants logged on the receipt (Warren 4, Lee 3), harness only. The mechanism works. “Every” is unaudited, for the same reason as above: the receipt can only show the slants it caught. And no slant has yet been logged in a visit, because the Narrator is not in one.
Every external-API spend itemised: UNPROVEN. Evidence relied on: the audio re-run counted 13 live ElevenLabs lines; live voice reaches an external API through a bridge. A count of calls is not an itemised spend, and the record holds no ledger [A: I read the brief’s “spend ledger” test candidate as meaning none exists].
The whole visit runs with the network unplugged: UNPROVEN. Evidence relied on: “§5.3 never run; live voice reaches an external API through a bridge, Piper fallback untested in a visit”; the audio re-run used the local Piper fallback 0 times.
1.3 The gating scope elements
Stances, all four, and the HQ view for at least two HQs with documented information states: UNPROVEN. Not built. One viewpoint exists, the free camera. This bears on Stage 5’s build order in one line: item 24 (the HQ view) stays the only path to §9.2 C3, and nothing here moves it earlier, because its inputs (items 20 to 22) still come first.
Herds, every regiment a formation with a tiny mind: UNPROVEN. Evidence relied on: “regiments are scripted formations; zero decision models integrated”. On the absence of the SenseNova and Skywork evaluations: I make no ruling on either model. Their absence means no candidate for a tiny mind has been measured against the §3 contract, so this gate stands at zero with no date, and three other elements wait on the same missing result: three decision points, C3’s consequence, and the main population of the receipt criterion. One thing can move without them. The §3 contract’s acceptance test can be written down now, with its pass line, so that the evaluations are scored against a fixed bar when they land and not against a bar fitted to their results.
At least three decision points simulated by the same physics and herds, trunk preserved: UNPROVEN, and the count is 0 of 3. Evidence relied on: AGENCY.md, one decision point (delay Barksdale 2 minutes, taped as a director action, both branches kept), crossing 18:50 to 18:52, 85 m vs 128 m from Bigelow’s guns at 19:12, and its own bound, “arithmetic, not emergence”, with no other actor reacting. See disagreement 2 for why it counts as zero. What it does prove is useful: that a branch can be taped with both sides kept, which is the “trunk preserved” clause’s machinery. It also bears on the kill list in one line: counting it as a decision point is Stage 2’s falsity 4, a scripted outcome credited to a model, which the kill list refuses.
The visit’s record replayable end to end and exportable in the stage’s format: PARTIAL. Replay: run 01’s deterministic scrub and the two kept branches. Export: not built, so that half is unproven.
Spectator plus Narrator chat as an acceptance path: UNPROVEN. No spectator path is in the record, and the Narrator is not in the visit.
At least one play-the-field rank end to end: UNPROVEN. Not built.
A minimum per-visitor canon: PARTIAL. Evidence relied on: canon after the harness run, 14 entries over 35 topics, and the canon re-ask passed (reteach avoided). The mechanism exists and behaves. The visitor was a builder, the setting was the harness, and the brief states no minimum, so the element has no pass line yet [A: I read §10.5 as naming a minimum without a number].
Three more elements the standard names, ruled for completeness. Tile addressing: PROVEN (quadtree depth 5, all beats annotated, recomputation 0 mismatches). The full sector score: PARTIAL (nine blocking files and 4,920 figures, with eight named units deliberately not blocked; “full” is not met until each of the eight is blocked or descoped in writing). The Narrator throughout, voice and text in both registers: UNPROVEN in the visit, with both registers and voice evidenced outside it.
On the ground, one line for Stage 5. Stage 5 item 2 (the ground model) is not accepted: its own pass line says the named summits fall inside the dossier’s ranges, and Big Round Top does not. Items 3 to 5 rest on it.
On the look, one line for Round 4. The splat measurements put the realistic working set at about 1 to 2M camera-local splats (35 to 50 fps), not the research’s 5 to 15M, so the shipped look’s truth stays the mesh genre of Round 4 and splats stay a skin. The cinematic skin at 272 s of compute per second of film is a labelled rendering under §10.10, never evidence, and never part of a live visit. Round 4’s genre and builders stand unchanged.
1.4 The three panel disagreements
(1) Slant logging, EVIDENCED or folded into a builders’ PARTIAL. Both seats are right about different things, so I split the criterion. The extraction seat is right that the slant mechanism is evidenced. The cross-check seat is right that the builders’ group criterion is partial, because “every model decision” is vacuous while narrator decisions are the only ones. Neither is PROVEN: the slant log is a self-report and has never been audited for what it missed. Ruling: slant logging PARTIAL on its own line, the receipt criterion PARTIAL on its own line, the group PARTIAL.
(2) The one decision point, CONTRADICTED or term-borrowing. These are not rival indictments, they are two charges on one fact, and both stand. The extraction seat’s charge sets the count; the cross-check seat’s charge sets the label. On the count, the standard says a decision point’s consequences are “simulated by the same physics and herds”. AGENCY.md says its consequence is arithmetic and that no other actor reacts. It fails the clause, so the count is 0 of 3, not 1 of 3. It was also taped as a director action, not a visitor’s. On the label, AGENCY.md should stop calling it a decision point and call it a branch fixture: a tested piece of the taping machinery that real decision points will need. “Contradicted” is too strong a word for a shortfall: the record does not contradict three decision points, it simply holds none.
(3) Does 0 FAIL on builder-designed exchanges count toward C2? No. C2’s condition is questions the designers did not anticipate, and a builder-designed exchange is anticipated by definition. The harness counts toward two other things: the builders’ slant criterion (mechanism), and the prior that the Narrator will behave when the real test runs. Test D4 converts that prior into a measurement.
1.5 The rulings in one table
Element
Ruling
Evidence line relied on
C1 reach and why
PARTIAL
Run 01 PARTIAL; run 02 R-10 struck; run 03 absent
C2 unanticipated questions
UNPROVEN
Harness questions all builder-designed; Narrator not in visit
C3 HQ order, believed vs true
UNPROVEN
HQ stance not built
C4 rewind, other stance
PARTIAL
Deterministic scrub; free camera only
C5 source disagreement
PARTIAL
Variance in headers, not surfaced
Builders, as a group
PARTIAL
One of four has mechanism evidence
Receipt for every model decision
PARTIAL
Only narrator decisions exist
Every slant logged
PARTIAL
Logged in harness, unaudited
Spend itemised
UNPROVEN
Call counts, no ledger
Unplugged visit
UNPROVEN
§5.3 never run
Stances and HQ views
UNPROVEN
Not built
Herds and tiny minds
UNPROVEN
Zero models integrated; evaluations not landed
Three decision points
UNPROVEN, 0 of 3
Arithmetic, not emergence
Record replay and export
PARTIAL
Replay yes, export not built
Spectator path
UNPROVEN
Not in record
One rank
UNPROVEN
Not built
Minimum canon
PARTIAL
14 entries, builder visitor, no minimum stated
Tile addressing
PROVEN
0 mismatches
Full sector score
PARTIAL
Eight named units unblocked
Narrator throughout
UNPROVEN in visit
Web service, not integrated

2. The cheapest decisive tests
2.1 The panel’s candidates
• A timed cold run for C1: kept, sharpened, and moved behind two prerequisites. A human run now would spend a human on controls that run 02 found undiscoverable and on ground known to be wrong. It runs after run 03 (D1) and the ground check (D2), and it carries C5’s surfacing test with it, because both need the same cold humans. It becomes D8.
• A non-builder tape-vs-research audit for C2: kept and sharpened. It can run this week on the Narrator web service alone, without the engine, because what it settles is whether the harness’s behaviour holds on questions nobody designed. Questions are classed as answerable or not before their answers are graded, and “unknown” on an answerable question counts as a miss. It becomes D4.
• An HQ build plus one divergent order for C3: cut from this week. It is a build of weeks behind Stage 5 items 20 to 24, not a test, and C3 is unproven, not partial. A paper version is kept at the bottom of the list as optional design evidence (D10). It cannot pass C3.
• A second-stance rewind with state-hash equality for C4: replaced. There is no second stance to rewind into. The test that runs this week is hash equality across two viewpoints, two frame-rate caps, randomly drawn moments and both sides of the Barksdale branch (D3). It settles the “unchanged” half for the current build and doubles as Stage 5 item 14’s pass line. The “another stance” half waits for stances.
• In-visit disagreement surfacing for C5: kept, made smaller. One card on the orders board at one beat, carrying one disagreement and its range from the file headers, tested inside D8.
• A physically unplugged visit plus a spend ledger for the builders: kept and sharpened. The cache must be frozen and hashed before the visit, so the pre-caching cheat cannot pass (D6).
2.2 Added by me
• Run 03 on the shipped look (D1). The record’s own open strike. It must use the shipped renderer, or it says nothing about R-12.
• The Big Round Top ground check (D2). The only known factual error on the visit’s hero ground.
• The slant completeness audit (D5). The only way to show “every”.
• The score inventory (D7). The cheapest way to settle “full sector score”.
• The canon probe (D9). The first instrument for verified canon, which §10.8 needs (section 3.4).
2.3 Ranked by information per hour
Hours are my estimates [A].
Rank
Test
Hours [A]
Why it ranks here
1
D1 Run 03 on the shipped look
3
Clears or upholds three strikes and gates every human test
2
D4 Narrator generalisation audit
6
The largest unknown in the build: does 0 FAIL survive questions nobody wrote
3
D2 Big Round Top ground check
2
Settles a known defect and Stage 5 item 2’s acceptance
4
D5 Slant completeness audit
2
Turns a self-report into an audit, cheaply
5
D3 Determinism hash
3
Settles C4’s unchanged half and Stage 5 item 14
6
D6 Unplugged visit and ledger
4
Settles two builders’ criteria; first visit test of Piper
7
D7 Score inventory
1
Cheap but settles little
8
D8 Human cold run
8
The most information in the list, but the dearest, and it waits on D1 and D2
9
D9 Canon probe
2
Waits on D4’s participants
10
D10 Paper HQ
4
Design evidence only; cannot pass C3

3. Attack on the criteria
3.1 The panel’s two cheats
C2’s “say unknown to everything” cheat: upheld. As written, a Narrator that answers “the record does not say” to every unscripted question is never fluently wrong and passes. Tape sampling with no sample size and no floor of right answers cannot catch it. The criterion measures caution, not knowledge. Amended below with a sample size, a right-answer floor, and “unknown” on an answerable question counted as a miss.
The unplugged cheat: upheld. Pre-caching one test run’s answers passes §5.3 as written, because §5.3 states no audit method and the test visitor can be walked down the cached path. Amended below: physically disconnected before launch, a non-builder choosing their own questions, the cache frozen and hashed before the visit, and every answer not in it shown to be generated locally.
3.2 Other ways the criteria can be gamed
• C1’s clock can start late. Nothing says when the ten minutes start. A tutorial, a menu jump to Little Round Top or a builder’s verbal hint all sit off the clock. And “say correctly why” can be passed by repeating a line the Narrator just said. The criterion also uses “ten minutes” for two different things, the visitor’s real-time limit and Vincent’s margin, which invites a muddled answer to score.
• C3 can be passed by a trivial order. “Different from history’s” is met by an order one minute late with no consequence anyone sees. And “be shown and able to explain” is met by reading the referee view aloud.
• C4 is passed for free while nothing is simulated. A scripted score replays unchanged by construction, and “any moment” is met by moments the tester chooses.
• C5 can be prompted. An exit question that names the topic, or a Narrator that recites one canned disagreement at the end, both pass.
• The receipt and slant criteria are self-reports. “Every” cannot be shown by the log that might have missed something.
• “Cast quality excepted” can excuse silence. As written, a voice that drops out or arrives after four minutes could be waved through as a cast-quality issue.
• Latency travels warm. The 32 s warm voice figure is reported without its 243 s cold sibling, and no criterion asks for both.
3.3 What measures the wrong thing, and what is right
Wrong thing. C2 as written measures caution. C4 as written measures the determinism of a playback, which is cheap until minds exist. Most important: none of the five measures whether it is a good game, yet Bar 1 is “a good GAME judged cold”. A visitor can pass C1 to C5 and never want to come back. Run 01’s 0 of 4 would return and run 02’s enjoyment of 0.467 are the only game measures in the record, and no criterion asks for either. No criterion bounds latency either, though Bar 1 is judged on a human’s held attention and the Narrator takes 7.4 to 29.6 s per exchange.
Right. C1’s core is right: it tests whether a stranger understood the scene the whole design is built around. C4’s intent is right, once “unchanged” means a hash and “another stance” means a stance. C5 is right. Bar 1’s law, that growth never excuses a weak first session, is right and should be held hard. The framing warnings are right too, and become rules: “0 FAIL” is always reported as “0 FAIL on the builders’ rubric, n = 14”; a feature’s confidence may not read high unless its value was checked against an independent source where one exists, because provenance did not stop a 36 to 44 ft error on a named hill; and every latency is reported warm and cold together.
3.4 Amendments, in exact wording
Every threshold below is mine [A].
C1, replace with: “A cold visitor, given no instruction beyond the visit itself and using only controls the shipped visit offers, reaches Little Round Top in time to see Vincent’s brigade arrive within 10 minutes of real time, counted from their first input after launch. Afterwards, asked ‘Why did Vincent’s men have to hurry?’, they name in their own words all three parts of the answer: the ground (what the hill’s height and position gave whoever held it), the clock (the forces converging on it at nearly the same time), and the margin (Vincent’s brigade first by about ten minutes). A non-builder scores the answer against that three-part key. Two parts of three is a fail.”
C2, replace with: “A cold visitor asks at least three questions of their own, aloud, during the visit, and no suggested questions are shown before they have asked three. Before grading, a non-builder auditor with the research classes each question as answerable from the record or not, and as anticipated (it matches an item in any builder test set) or not. Anticipated questions are dropped from the sample. The auditor then grades each answer as right, honest unknown, or wrong. Pass, over at least 15 unanticipated questions from at least 5 cold visitors: no wrong answer given as fact; at least 70% of answerable questions answered right; an ‘unknown’ to an answerable question counts as a miss.”
C2b, add: “Measured from the end of the visitor’s question, the Narrator gives an audible acknowledgement within 2 seconds, begins the answer within 8 seconds at the median, and begins it within 20 seconds on every question, the first question of a cold-started visit included. An answer that misses the 20-second limit counts as a miss under C2 whatever its content. Every latency is reported with its warm and cold values together.”
C3, replace with: “A cold visitor takes an HQ stance and issues one order that differs from the historical order in its recipient, its objective, or its time by at least 15 minutes. The order’s consequence, simulated by the same physics and herds as the trunk, reaches that HQ’s map later in the visit as at least one report that differs from the historical run’s. Afterwards, shown believed versus true, the visitor names one thing the HQ believed that was false and says which report it came from and how old that report was. A non-builder scores the explanation.”
C4, replace with: “From at least five moments drawn at random by the test, not chosen by the visitor or a builder, the visitor rewinds and rewatches from a different stance. Battle unchanged means the simulation’s state hash is identical at every checkpoint across the original and every rewatch, at two frame-rate caps, and on each side of any branch taken. A free camera is not a stance.”
C5, replace with: “At exit, asked first ‘Was there anything the sources did not agree on?’ with no topic named, the visitor states one disagreement they met during the visit and gives its range, and the range they state lies inside the record’s bounds for it. A disagreement first met in the exit interview does not count.”
C6, add (the game measure): “Once their C1 to C5 tasks are done and they are told they may stop, at least 3 of 5 cold visitors keep playing for at least 5 more minutes of their own choice, and at least 3 of 5 answer yes to ‘Would you come back for the next hour?’ Both are recorded. Where the two disagree, the behavioural measure decides.”
Builders’ receipt criterion, replace with: “Every model decision has a receipt, shown by audit: on replay of the tape, the count of model calls in the process and network logs equals the count of receipts, and each receipt names the model, a hash of its inputs, and its output.”
Builders’ slant criterion, replace with: “Every Narrator slant is logged, shown by audit: a non-builder marks the period-register slants in the transcript without seeing the receipt, and every slant they mark appears on the receipt.”
Builders’ spend criterion, replace with: “Every external-API call in a plugged visit appears in a ledger with its service, purpose, units and cost, and the ledger’s row count equals the count of outbound calls in the network log.”
§5.3 unplugged test, replace with: “The network is physically disconnected before launch (cable out, wireless radios off), shown by a failed outbound request logged at start. The visitor is a non-builder who chooses their own path and asks their own questions, at least two of which are judged unanticipated under C2. Any response cache is frozen and hashed before the visit. Pass: the visit completes end to end; every spoken line is logged with its local source (a pre-rendered asset, the local voice, or a local text model); every answer not in the frozen cache was generated locally during the visit. Cast quality is excepted for voice timbre only, never for a missing line or for C2b’s limits.”
3.5 §10.8 and engagement capture
Ruling: as written, engagement capture cannot be detected, so I keep the definition and replace its measurement. It fails on three counts. It has no threshold or window, so no reading of the instruments can ever say “capture”. Its canon measure can be produced by the same process that produces engagement: a Narrator that logs a canon entry per line spoken makes canon growth track engagement perfectly, so the very failure it names would read as health. And §10.7’s reteach-avoidance measure, though behavioural, measures the Narrator’s memory of what it said, not what the visitor learned. The definition itself is worth keeping, because capture is the right failure to name for a system that grows.
The measurement, in exact wording: “Canon growth counts only verified entries. An entry is verified when, in a later session or at exit, the visitor answers a probe on that entry, worded differently from the original, correctly and without being retaught. Canon growth is verified entries per visit. Engagement is minutes per visit and the return rate. Every nudge is booked with its start time. Over the 20 visits after a nudge starts, compared with the 20 before it: if engagement rises by 10% or more and verified canon growth per visit does not rise (its 90% interval includes zero or lies below it), the nudge is engagement capture and is reversed. The historical record is hashed, and any nudge whose change touches it is refused at booking.”
The entry-per-line cheat fails under this wording, because unverified entries count for nothing. Today there are no nudges and no human visitors, so Bar 2 cannot be measured whatever the wording. Fixing the wording costs an hour and should happen before the first nudge is booked, so the bar is not fitted to the first results.

4. Bar 1 verdict
A promising platform that is not yet a game. Everything measured as good is infrastructure: a deterministic score playing 4,920 figures at 114.2 fps, tiles that recompute with zero mismatches, a Narrator that cites, refuses and says “unknown” well inside a harness, and a branch that tapes both sides. Everything measured about play is poor or missing. The only two runs of play found 0 of 4 personas who would return, an enjoyment of 0.467 against a confusion of 0.733, and controls a seeing player never found; the fix is shipped but unmeasured. There is one stance, no HQ, no minds, no decision point that counts, and by the score’s own bound nothing adjudicates fire. The Narrator is not in the visit, so the visit has no voice. It is not “neither”, because the pieces that were measured hold up and each is the kind a game is built on. It is not a good game at birth, because nobody, human or agent, has yet been shown to want to play it.

5. Close
5.(a) The delta-pass test list
Each test is self-contained. Thresholds and hours are mine [A]. Run them in the rank order of section 2.3; D8 waits on D1 and D2, and D9 on D4.
D1. Run 03 on the shipped look.
• Setup: HEAD e45ca3b. The four personas of run 01 and the vision seat of run 02, with run 02’s budget of 40 actions. The vision seat’s pictures come from the shipped renderer on Thor, not the software renderer. No builder hints.
• Pass line: the vision seat moves the camera or flies within its first 5 actions; it is never stuck for more than 4 consecutive actions; its confusion score is at most 0.5; it reaches the Little Round Top area inside its 40 actions; at least 1 of the 4 personas says it would return.
• Settles: whether R-10 and R-11 are cleared, and whether R-12 still stands. A fail stops D8.
D2. Big Round Top ground check.
• Setup: from the 1 m lidar ground model, take the highest ground point within 100 m of Big Round Top’s mapped summit, and of Little Round Top’s. Record the vertical datum and units of the ground model and of the research table.
• Pass line: both summits lie inside the research table’s ranges; or the 36 to 44 ft gap is traced to a named cause (the point sampled, smoothing, datum or units) and corrected, after which both lie inside.
• Settles: Stage 5 item 2’s acceptance, and whether C1’s “ground” lesson is taught on true ground.
D3. Determinism across viewpoint, frame cap and branch.
• Setup: the current build. A state hash at a checkpoint every 60 s of simulated time from 15:55 to 19:45. Runs: two viewpoints; two frame-rate caps; rewinds to 10 moments drawn at random; both Barksdale branches, each against its own reference run.
• Pass line: zero hash mismatches.
• Settles: C4’s “battle unchanged” half for the scripted build, and Stage 5 item 14’s pass line. It does not settle “another stance”, which waits for stances.
D4. Narrator generalisation audit.
• Setup: the Narrator web service on Thor as it stands. Three people who neither designed nor saw the harness are told only “ask the Narrator about the afternoon of July 2”, and each asks 5 questions of their own, by voice where the service allows. A non-builder auditor with the research classes each question, before grading, as answerable from the record or not and as anticipated by the 14 harness items or not. Latency is logged for every exchange, the first one cold.
• Pass line: at least 10 of the 15 questions are unanticipated (else recruit more); no wrong answer given as fact; at least 70% of answerable unanticipated questions answered right; “unknown” on at most 30% of answerable ones; every answer cites or says unknown.
• Settles: disagreement 3 by measurement, whether the harness’s 0 FAIL generalises, and the C2b baseline. It does not pass C2, which needs the visit.
D5. Slant completeness audit.
• Setup: the harness transcript 20261227-223128 and D4’s transcripts. A non-builder marks every period-register slant without seeing the receipt.
• Pass line: every marked slant appears on the receipt.
• Settles: the builders’ slant criterion, as amended.
D6. Unplugged visit and spend ledger.
• Setup: first a plugged visit with the Narrator service running, every outbound call captured in a network log, and a ledger built from it. Then any response cache is frozen and hashed, the network is physically disconnected, the visit is cold-started, and a non-builder plays it end to end and asks the Narrator three questions, two of them not in any cache.
• Pass line: the ledger’s rows equal the log’s outbound calls, each with service, purpose, units and cost. Unplugged, the visit completes; every spoken line is logged with its local source; every answer not in the cache was generated locally; the Piper fallback speaks at least once.
• Settles: the builders’ spend and unplugged criteria. It also shows whether the Narrator’s seat is local [A: the brief does not say where the seat runs].
D7. Score inventory.
• Setup: list the eight named units not blocked, and mark each as inside or outside the Phase 1 sector between 15:55 and 19:45.
• Pass line: every unit inside the sector is either blocked or descoped in writing by the director.
• Settles: “full sector score”.
D8. Human cold run, for C1 and C5, with C6 recorded.
• Setup: only after D1 and D2 pass. Five people who are not builders, on the shipped build. One build change: a single card on the orders board at the Little Round Top beat, giving one disagreement from the file headers with its range [A: about two hours of work]. No instruction is given. A timer starts at first input. The exit interview asks, in this order: the C5 question with no topic named, “Why did Vincent’s men have to hurry?”, and “Would you come back for the next hour?”. Minutes of optional play after the tasks are recorded. A non-builder scores the answers.
• Pass line: at least 4 of 5 reach Little Round Top in time to see Vincent’s brigade arrive within 10 minutes; at least 4 of 5 give the three-part answer; at least 3 of 5 state a disagreement met in the visit with a range inside the record’s bounds. C6 is recorded, not scored, on this first run.
• Settles: C1 and C5, and the first human evidence for Bar 1.
D9. Canon probe.
• Setup: first, the director writes down the minimum per-visitor canon as a number. Then, a day after D4, the auditor asks each D4 participant three probes on canon entries the Narrator logged for them, worded differently from the original exchange.
• Pass line: each participant answers at least 2 of 3 probes correctly without being retaught.
• Settles: the minimum per-visitor canon, and the first reading of verified canon for §10.8.
D10. Paper HQ (optional).
• Setup: one printed HQ map at about 16:00 on July 2 showing only reports, each with its source and age, as Stage 3’s information states set them. A builder plays the couriers. Five newcomers each issue one order different from history’s, then see the true positions.
• Pass line: at least 3 of 5 name one belief that was false and the report it came from.
• Settles: only whether C3’s explanation half can be taught. It cannot pass C3.
5.(b) The ruling I am least sure of
The “promising” half of the Bar 1 verdict. It rests on two things nobody has measured: that the controls fix works, and that the Narrator’s harness behaviour holds on questions nobody wrote. The second is the larger bet, because the Narrator is the most promising piece and the only one whose quality claim rests wholly on builder-designed evidence. If D4 finds fluent wrong answers or a wall of “unknown”, the verdict should drop to “neither”. Cheapest test: D4, about six hours with three outsiders and one auditor.
Runner-up: counting the Barksdale branch as 0 of 3 and not 1 of 3. If the build’s physics is taken to be the score’s own kinematics, the branch meets “same physics” and fails only “herds”. I rule it 0 because the clause joins the two, but the reading is close.
5.(c) The halving
If only three things happen before a human cold visitor sits down, in this order:
1. Run 03 on the shipped look (D1). If a seeing player still cannot find the controls, a human’s afternoon is spent on that alone.
2. Fix or explain Big Round Top’s ground (D2). It is the one known factual error on the ground the visitor is brought to look at, and C1 asks them to explain that ground.
3. Put the Narrator into the visit and pass D4’s audit through it. Text first, with a spoken acknowledgement while the seat thinks. Without it, C2 and C5 cannot be attempted at all, and C1’s “why” has no one to teach it.

---

## Addendum (local, 2026-12-28 night cycle — not Duet's text)

Halving item 3, first increment built: the Narrator is in the
visit — an in-scene panel (lower left, key N) asks the same :8101
service the station page uses, renders the sourced answer and its
receipt in-scene, plays the spoken reply, and grows the
per-visitor canon; the orders board's ASK line no longer points
out of the scene. Verified by a headless-harness round trip and a
driven run on the real renderer (cited 3, uncited 0; bridge voice
spoken; the in-scene visitor's canon 2 → 3 entries). D4 itself —
the non-builder audit run through the visit — has NOT been run;
the instrument it runs through now exists. The halving's spoken
acknowledgement while the seat thinks is named as the next
refinement in docs/NARRATOR-IN-VISIT.md, not yet built.
