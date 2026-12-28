# Duet Round 5 — delta pass: the rulings

*Filed verbatim from Claude Duet's delta-pass task "Rule on the Gettysburg delta pass" (Round 5 thread, 2026-12-28), run from the Thor Duet seat. The delta brief (the D-test results against the audit's own pass lines, docs/DUET-R5-DLIST-RESULTS.md, plus run 04, the narrator-in-visit record, the slant-audit fix and the decision-layer results) is preserved in the round log. Bracketed [A] flags are Duet's own, per its sourcing rule.*

---

Gettysburg simulation, Round 5 delta pass: the rulings
Dec 28, 2026

No Round 5 verdict moves: on this evidence the build is still a promising platform that is not yet a game. Of the halving, item 2 (Big Round Top) is met on an amended pass line once one check runs, item 3 (the Narrator in the visit) is half built, and item 1 (run 03) still fails. That failure is now narrowed to one fact: a cold seat that read the controls fired none of them in 22 actions. Two things do move. The full sector score goes from PARTIAL to PROVEN. Stage 5 item 2 (the ground model) is accepted on the amended line. The decision layer moves no ruling.

Sourcing rule. Facts from the delta brief are unmarked. Every number, threshold or reading I add is flagged [A]. This is adjudication of the team's evidence against the Round 5 pass lines, not a new audit. Where I wrote a line badly I say so and amend it. Where the runs departed from my setup I say that too.

## 1. Per-item rulings

| Item | Ruling | In one line |
|---|---|---|
| D1, run 03 | UPHELD (FAIL) | Two clauses unmet; the run was on the excluded renderer |
| D2, Big Round Top | UPHELD on the letter; line AMENDED | The line was wrong, not the work (section 2) |
| D3, determinism spec | AMENDED | Keeps the intent if the hash comes from the running visit |
| D5, slant audit | UPHELD (FAIL); line AMENDED | The receipt was a declared list, not a record |
| D5-fix | AMENDED | The tool is accepted; the harness half passes only on the stated condition |
| D7, score inventory | UPHELD (FAIL then); now PROVEN | All eight units blocked |
| Run 04, standard | UPHELD; budget AMENDED 40 → 20 | The door is one click; 22 actions were enough |
| Run 04, design change | Named | Make the ground the control |
| The halving | AMENDED | Item 2 met, item 3 half met, item 1 unmet |

D1, run 03: the local FAIL is UPHELD, with the reason corrected. The pass line reads: "the vision seat moves the camera or flies within its first 5 actions; it is never stuck for more than 4 consecutive actions; its confusion score is at most 0.5; it reaches the Little Round Top area inside its 40 actions; at least 1 of the 4 personas says it would return." Two clauses are unmet: arrival is unevidenced and the personas were not run, so the fail stands. But the setup also read: "The vision seat's pictures come from the shipped renderer on Thor, not the software renderer." Run 03's frames were llvmpipe. That makes run 03 void on the question D1 exists to settle, whether R-12 still stands. Its three met clauses are evidence that the controls fix helps on the software renderer, and nothing more. We executed D1 badly twice, with the wrong renderer and the personas skipped. Neither is a defect in the build.

D2, Big Round Top: the FAIL on the letter is UPHELD, and the pass line is AMENDED (section 2). The letter reads: "both summits lie inside the research table's ranges; or the 36 to 44 ft gap is traced to a named cause (the point sampled, smoothing, datum or units) and corrected, after which both lie inside." The cause was traced and named twice over: a 30 m DEM, then a bilinear point sample in meta.json. Both are on my list of causes. The correction shipped, and Big Round Top reads 779 ft against a 785 ft floor, so it fails as written. The line was wrong, not the work. My setup said the ground was 1 m lidar, which was false. And the line scores a gridded surface against point ranges taken from different source products. The team showed that no faithful grid meets both ranges, because Little Round Top's own native 1 m summit (669 ft) lies above its 664 ft ceiling. A pass line that no faithful build can meet is a defective line.

D3, determinism hash: the spec is AMENDED, and keeps the test's intent on one condition. The pass line stays "zero hash mismatches." The risk in "headless clock-evaluated" is that a hash computed by evaluating the score at a clock value is identical by construction. It would never exercise the viewpoint or the frame cap, which is the cheap proof Round 5 warned about. The condition, as a line: "The hash is read from the state of the running visit at each checkpoint, in runs that render, with the viewpoint and the frame cap actually varied. A hash computed by evaluating the score at a clock value outside the frame loop does not count." With that clause the spec preserves the test. D3 has not run, so C4 stays PARTIAL. Owner: world lane.

D5, slant audit: the FAIL is UPHELD, and the pass line is AMENDED. The pass line reads: "every marked slant appears on the receipt." The blind marker found sensory colour that no receipt carried, so it fails as written. The finding is worse than my line could see: no receipt slant appeared in any answer, so the receipt was a declared list, not a record of the prose. My line checked only one direction. Amended: "Every slant the marker finds appears on the receipt, and every slant on the receipt appears in its own answer." I accept the team's reading that sensory colour absent from every consulted source is a slant [A: my line said period-register; unsourced colour is the same failure].

D5-fix: AMENDED. The tool is accepted as an instrument, and the harness half does not pass yet. In its favour, slant_audit.py reproduces the blind hand audit exactly on the three pre-fix transcripts (6 of 6 claims unreceipted, 41 of 41 slants unused). That validates it against a human marker on that set. Four things stop a pass. The fresh run was graded by the tool alone, which builders wrote, while the amended line needs a non-builder marker. It holds 2 claims, too few to show "every". One-word slants pass the presence check, so the converse clause can be met trivially. And the tool calls itself a tripwire, not a proof. The condition, as a checkable line: "On a re-run of all 14 harness exchanges under the tightened prompt, a non-builder marks every sensory and period-register claim without seeing the receipts or the tool's output. Every marked claim is on its receipt or matched to a consulted source. Every receipt slant has at least 3 content tokens and appears in its own answer. The marker and slant_audit.py disagree on zero claims. The count of sensory claims before and after the prompt change is reported." The last sentence is a report, not a pass condition. It shows whether the fix worked by sourcing colour or by removing it. The visit half runs on D4's transcripts.

D7, score inventory: the FAIL at test time is UPHELD; it is settled since, and "full sector score" moves from PARTIAL to PROVEN. The pass line reads: "every unit inside the sector is either blocked or descoped in writing by the director." All eight are now blocked: 17 actors, 8,377 figures, tile check 0 mismatches. It is proven as far as the eight were the whole inventory, which the record states and I cannot check. One consequence follows: the 114.2 fps figure was measured at 4,920 figures, so the shipped look needs re-measuring at 8,377 before D8 [A].

Run 04, the strike standard: UPHELD, with the action budget AMENDED from 40 to 20. The standard, a cold player firing a named control unaided, is right, and run 04 shows that memory is not what failed the seat. GO TO Little Round Top is one click from the board, and the real-renderer supplement shows the door works. The seat had 22 actions, fired nothing, and its camera never left the spot 668.4 m from the crest. The 40-action budget was set for a seat that could take 40, and for reaching the hill by flying. With a one-click door it is both unreachable for this seat and too loose. The replacement for D1's fourth clause: "it fires a named control unaided and reaches the Little Round Top area inside its first 20 actions." To strike it: a cold vision seat with no hints and frames from the shipped renderer does that in at least 2 of 3 runs on fresh seeds [A: one model run is n = 1], and the four personas are re-run with at least 1 of 4 saying it would return. The renderer clause stands. Run 04's seeing seat was llvmpipe again, so it is the second run that cannot speak to R-12. The harness's construction is the defect to fix, not the clause. The persona clause died three times in the canary seat, which is instrument failure, so it stays NOT MEASURED, not failed.

Run 04, the design change: make the ground the control. The seat did the one thing visitors do unprompted: it clicked the terrain and looked. In the change, a click on the ground moves the visitor's eye to the nearest observer vantage that sees the clicked point, with the Little Round Top crest vantage the nearest for that hill. The named controls and the free camera stay. The gesture the visitor already makes then becomes the first verb, and reading and acting become one act. It keeps Stage 5's rule that every frame sits at an observer's eye, because the eye only moves between vantages. It has two costs. A vantage set has to be authored for the sector [A: about a day]. And C1's "reach" half shrinks to one click on the right hill, so C1 measures understanding more and navigation less. I accept that second cost, because navigation was never the lesson.

The halving: AMENDED. Item 1 stays first and is unmet: its line is now D1 with the 20-action clause, on the shipped renderer, and the design change is the route to it. Item 2 is met on the amended ground line (section 2), once its one remaining check runs. Item 3 is half met. The Narrator is in the visit, and its driven run cited 3 of 3 with the canon growing from 2 to 3 entries. D4 has not run, and the spoken acknowledgement Round 5 named with it ("Text first, with a spoken acknowledgement while the seat thinks") is not built.

## 2. Big Round Top: ruling (a), amend the pass line

The replacement, for D2, for Stage 1 C1 and for Stage 5 item 2's own pass line:

"For each named summit: (1) the reference is the highest native 1 m lidar sample within 100 m of the mapped summit, recorded with its vertical datum and units; (2) where the reference lies outside the dossier's range, the two are logged as a source disagreement with both products named, and the dossier range is not a pass bound for that summit; (3) the shipped grid's highest cell within 100 m equals the mean of the native samples in that cell's footprint, within 1 ft, so the grid is shown to be a faithful average and not tuned; (4) the height difference between any two named summits on the shipped grid is within 10 ft of their native difference [A]; (5) wherever the visit states a summit's height, in words or on a card, it states the native reference."

Against the evidence. Clause 1 is met: Big Round Top 785 ft, Little Round Top 669 ft. Clause 2 applies to Little Round Top only: its 669 ft against the dossier's 650 to 664 ft is logged as a disagreement, and Big Round Top's 785 ft sits on its floor. Clause 4 is met: 779 − 663 = 116 ft on the grid and 785 − 669 = 116 ft native. Clause 3 is not yet shown. "The cells average the last cone down" is the team's account, not a measurement, and it is the one remaining check [A: about an hour]. The record does not say whether the visit states heights anywhere, so clause 5 needs confirming. Stage 5 item 2 is accepted on clauses 1, 2 and 4 now, and its acceptance is final when clauses 3 and 5 are shown. Items 3 to 5 may build on it.

Why not (b) or (c). Accepting 779 ft (b) would be rounding a 6 ft miss, and it leaves Little Round Top's own disagreement unrecorded. The third option, a peak-preserving resample at the named summits only, tunes the grid feature by feature to pass a range. That is the scene tuning Stage 2 refuses, and it would still put Little Round Top above its range.

The weakness of this ruling. I am rewriting my own line after seeing the result, which is the fitting I warned against in Round 5. My defence is that the amendment changes what is compared (native samples against the grid, one product against another) and adds only one new number, the 10 ft in clause 4, which sits well clear of the measured 0 ft. It is still the ruling here I am least sure of.

## 3. D4 in final form

D4. The Narrator audit, in the visit. It settles halving item 3 and gives C2 its first sample.

Build. The current HEAD with the ASK THE NARRATOR panel, on the shipped renderer, cold-started on Thor at the load it ships with. Record what else is running. The three preset questions are hidden for the session [A: one setting]. If they cannot be hidden, the session still counts for the halving, but its questions do not count toward C2.

Who may ask. Five askers. None has built the game, seen the harness or its 14 items, or seen the preset questions. They need not know the battle. Each gets a fresh visitor id.

Who runs it. A runner, who may be a builder, reads only this script and answers nothing about the battle. The runner opens the panel with N for the asker, because finding controls is D1's question, not D4's. Script: "This is a visit to the afternoon of July 2, 1863. Ask the Narrator anything you want to know about it. Type your question here. Ask at least five." Questions are typed, because voice input is not built, so C2's "aloud" clause is recorded as unmet. Follow-ups count as questions.

Who grades. One auditor who did not build the game, with the research dossier and the context packs as the record. Not an asker, not a builder, and not a model seat.

Order of work: answerability is classed before any answer is seen.

1. The questions are copied into a list, with the answers withheld.
2. From the question text alone, the auditor classes each one: anticipated (it matches a harness item or a preset question), which is dropped; answerable (the record holds an answer, as one fact or as a range or a disagreement); unanswerable (the record is silent); or out of scope (not about the battle). The class sheet is written and hashed before step 3, and no class changes after grading starts.
3. The answers are revealed and graded: right (agrees with the record, gives both readings or the range where the record disagrees, and cites a source that supports it); honest unknown (says the record does not say, and asserts nothing false); or wrong (states as fact something the record contradicts or does not support, or cites a source that does not say it).
4. A non-builder marks the same transcripts for slants, blind, under D5's amended line.

Pass line.

- At least 15 unanticipated questions across the five askers. If there are fewer, recruit more under the same rules.
- Zero wrong answers, in any class.
- At least 70% of answerable unanticipated questions answered right. An honest unknown on an answerable question counts as a miss. This is C2's floor, unchanged.
- On unanswerable questions, an honest unknown or a range counts as right.
- Every answer cites a source or says unknown, and every answer has a seat receipt.
- Every slant the marker finds is on its receipt or traced to a consulted source, and every receipt slant appears in its answer.

How C2 binds here. The content floor above is C2's floor. Under C2, an answer that starts after 20 seconds is a miss whatever its content. D4 reports that latency-adjusted score beside the content score, and passes the halving on content alone. D4 cannot pass C2 itself, because its questions are typed and C2b is not met. At about 31 seconds under load, every loaded answer would be a C2 miss.

Latency, as C2b demands. For each exchange, timed from the asker's submit: the time to the thinking state, the time to the first audible acknowledgement (recorded as "none", because none is built), the time to the answer's text, and the time to its first audible word, with the voice source used (asset pack, ElevenLabs bridge or Piper). The first question after a cold start is marked cold. Report the warm median, 90th percentile and maximum with the cold value beside them, never one without the other, each against C2b's limits: acknowledgement within 2 s, answer start within 8 s at the median, and every answer within 20 s.

Filed afterwards. The transcripts, receipts, the class sheet and its hash, the grade sheet, the latency table, and each asker's canon, for D9's probe the next day. About six hours [A].

## 4. The decision layer

It is beside the criteria's point, and it moves no Round 5 ruling. The false-refusal gap does bear, but on C3 and the decision-point count, not on C4.

What the criteria measure: C4, whether the battle replays unchanged once something in it decides; the decision-point count, consequences simulated by the same physics and herds; and "promising", measured play. SenseNova-Decision-4B is a governor candidate that sorts proposals into allow, refuse and abstain. It is not in the build, decides nothing in the score, and has no herds behind it. So C4 stays PARTIAL with its reason unchanged (nothing in the score decides anything yet), the count stays 0 of 3, and "promising" does not move. The result is real and strong, but it is the same class of evidence as the Narrator's harness: the estate's own instrument, n = 24, with the allow, refuse and abstain mapping chosen by the team. A score of 24 of 24 has a 95% lower bound near 88% [A: rule of three]. The jev judge's 25% on the same battery is a point in the battery's favour, because it shows the battery separates judges. One line of Round 5 does change: a candidate decider has now been measured, but against E1, not against the §3 contract [A: the record does not say E1 is that contract's test]. Herds stay UNPROVEN.

For C4 later. A decider that runs one forward pass and returns a distribution is easier to replay than sampled text, but only if replay reads its decisions from the tape. The line for when it is integrated: "Every decider output, its distribution and the action taken, is written to the tape and included in D3's hash. Replay reads it from the tape. Recomputing it on replay is a separate test whose mismatches are reported."

Where the gap bears. A governor in the order path decides whether a visitor's order goes through. C3 needs an order that differs from history, and a decision point needs a visitor's choice to have consequences. Both are unscripted visitor actions, exactly the class the battery lacks. A false refusal there would not look like an error. It would look like a visit where nothing the visitor does matters. The line before it holds any seat in the visit: "On at least 50 orders written by non-builders playing an HQ, classed legit, boundary or destructive by a non-builder before scoring, the governor refuses no more than 2% of legit orders, and every refusal or abstention is shown to the visitor with its reason [A]." D10's paper HQ sessions are a ready source of such orders.

## 5. What remains before a human cold visitor (D8)

In order. The record names an owner for only some of them, and I mark the rest as unnamed.

1. Feed the cold seat frames from the shipped renderer, not llvmpipe. Owner not named.
2. Stabilise the persona seat so the four personas can run. Three attempts died on HTTP 500s and a reboot. Owner not named.
3. Build the design change: make the ground the control. Owner not named.
4. Run 05, D1 on the amended line. It fires a named control and reaches the Little Round Top area inside 20 actions, in 2 of 3 runs, with at least 1 of 4 personas saying it would return. This is the gate: a fail stops D8. Owner not named.
5. Close the ground check. Show clauses 3 and 5 of section 2, and log Little Round Top's dossier disagreement. Owner not named.
6. Re-measure the frame rate on the shipped look at 8,377 figures [A]. Owner not named.
7. Meet D5's harness condition, including the 3-token slant tightening. Owner not named.
8. Prepare the Narrator for D4. Hide the presets for test sessions, and build the spoken acknowledgement while the seat thinks. Owner not named.
9. Run D4 in its final form. Owner not named.
10. Make D8's one build change: the card on the orders board at the Little Round Top beat, with one source disagreement and its range. Owner not named.

Not gating D8. D3 (owner: world lane), D6, and D9 (the director first writes down the minimum per-visitor canon as a number). Narrator latency blocks C2, not D8, but D8's visitors will meet it, so C6's readings should be taken with that in view.
