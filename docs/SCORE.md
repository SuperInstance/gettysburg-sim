# The Afternoon Score — July 2, 1863, the southern sector

The score is the set of puppet-script blocking files in `blocking/`:
one actor per file, one line per beat, every beat carrying its tile
address (docs/TILES.md) and its sourcing in the file header. The sim
plays all of them together on one battle clock, 15:55–19:45. It is a
*score*, not a simulation of combat: formations move, deploy, face and
halt where the record puts them; nothing here adjudicates fire or
casualties, and no beat claims more than its header sources.

| Beat window | Actor | Room | What the record says |
|---|---|---|---|
| 15:55–17:35 | Ward (USA) | `gb/unit/usa/iii-corps/birney/ward` | In line on Houck's Ridge from Sickles' advance; overwhelmed; the Den falls ~16:30–17:00; falls back to the Little Round Top line |
| 16:00–18:45 | Law (CSA) | `gb/unit/csa/longstreet/hood/law` | Hood's left; Houck's Ridge, the Den's support, the repeated attempts on Little Round Top; holds the ridge line by evening. (Law succeeds the wounded Hood in division command — a note, not a movement.) |
| 16:00–18:40 | Robertson (CSA) | `gb/unit/csa/longstreet/hood/robertson` | Hood's right; drifts east of the intended axis; takes Devil's Den with Benning ~16:30–17:00; pushes toward Big Round Top |
| 16:16–16:30 | Vincent, lead regiment (USA) | `gb/unit/usa/v-corps/barnes/vincent` | Warren's diversion: Taneytown Road to Little Round Top's southern crest, ~10 minutes ahead of the Confederates |
| 16:20–18:50 | 20th Maine (USA) | `gb/unit/usa/v-corps/barnes/vincent/20th-maine` | The brigade's left, the army's left; refuses its flank against Oates; the bayonet charge — **time disputed by ~an hour across sources (~18:00–19:00); the score uses a labelled central reading, 18:35** |
| 16:55–18:50 | Kershaw (CSA) | `gb/unit/csa/longstreet/mclaws/kershaw` | McLaws' first line: Emmitsburg Road, Rose Woods, Stony Hill, into the Wheatfield |
| 17:15–18:45 | Semmes (CSA) | `gb/unit/csa/longstreet/mclaws/semmes` | McLaws' second line, through Rose Woods into the Wheatfield; Semmes mortally wounded in that ground |
| 18:22–19:35 | Caldwell (USA) | `gb/unit/usa/ii-corps/caldwell` | Four brigades blocked as one actor (a recorded simplification): sweeps the Wheatfield, loses Cross and Zook, is flanked by Wofford and driven back to the Wheatfield Road line. Timing disagreement on the record in the file header |
| 18:28–19:40 | Barksdale (CSA) | `gb/unit/csa/longstreet/mclaws/barksdale` | The afternoon's hinge: Pitzer's Woods → the Peach Orchard angle (~18:48) → across Trostle (Sickles falls ~19:00–19:30) → short of Plum Run. **The agency unit** (docs/AGENCY.md) |

**Not blocked, and named so their absence is a decision, not an
oversight:** Benning and G. T. Anderson (Hood), Wofford (McLaws),
Graham's brigade at the Peach Orchard (its breaking is Barksdale's
18:48 beat, from the attacker's side), Humphreys along the Emmitsburg
Road, Willard's counterattack, McGilvery's Plum Run gun line, the 1st
Minnesota. Each is a future file; the format takes them without
structural change.

**Conventions.** Figures at 1 per 3 men from each header's strength,
capped at 700 per actor (Vincent's lead regiment keeps its original
500 from the blocking test). All times are the research report's
central readings and carry its ±20–30 min source variance, except
where a header states a wider dispute. Sources: the research report
(`gettysburg-simulation-research`, S2 OOB / S3 timeline / S5
historiography) throughout; per-file headers carry the specifics.
