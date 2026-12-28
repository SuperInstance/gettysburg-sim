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
| 15:55–19:32 | Graham (USA) | `gb/unit/usa/iii-corps/birney/graham` | The Peach Orchard angle: holds the salient's corner along the Emmitsburg Road from Sickles' advance; the angle breaks under Barksdale at 18:48 (Graham wounded and captured); remnants rally behind the Plum Run line |
| 15:55–19:40 | Humphreys (USA) | `gb/unit/usa/iii-corps/humphreys` | Three brigades blocked as one actor (a recorded simplification): the Emmitsburg Road line from Sickles' advance, too long and both flanks in the air; rolled up from the left and driven back to Cemetery Ridge by dark |
| 16:00–18:45 | Law (CSA) | `gb/unit/csa/longstreet/hood/law` | Hood's left; Houck's Ridge, the Den's support, the repeated attempts on Little Round Top; holds the ridge line by evening. (Law succeeds the wounded Hood in division command — a note, not a movement.) |
| 16:00–18:40 | Robertson (CSA) | `gb/unit/csa/longstreet/hood/robertson` | Hood's right; drifts east of the intended axis; takes Devil's Den with Benning ~16:30–17:00; pushes toward Big Round Top |
| 16:02–18:45 | Benning (CSA) | `gb/unit/csa/longstreet/hood/benning` | Hood's second line behind Robertson; takes Devil's Den with him ~16:30–17:00; fights up Houck's Ridge into the Valley of Death and holds the ridge line |
| 16:08–18:45 | G. T. Anderson (CSA) | `gb/unit/csa/longstreet/hood/gt-anderson` | Hood's second line behind Law; up the Plum Run valley toward the Wheatfield's southern edge and the foot of Little Round Top; Anderson wounded in the evening fighting |
| 16:16–16:30 | Vincent, lead regiment (USA) | `gb/unit/usa/v-corps/barnes/vincent` | Warren's diversion: Taneytown Road to Little Round Top's southern crest, ~10 minutes ahead of the Confederates |
| 16:20–18:50 | 20th Maine (USA) | `gb/unit/usa/v-corps/barnes/vincent/20th-maine` | The brigade's left, the army's left; refuses its flank against Oates; the bayonet charge — **time disputed by ~an hour across sources (~18:00–19:00); the score uses a labelled central reading, 18:35** |
| 16:55–18:50 | Kershaw (CSA) | `gb/unit/csa/longstreet/mclaws/kershaw` | McLaws' first line: Emmitsburg Road, Rose Woods, Stony Hill, into the Wheatfield |
| 17:15–18:45 | Semmes (CSA) | `gb/unit/csa/longstreet/mclaws/semmes` | McLaws' second line, through Rose Woods into the Wheatfield; Semmes mortally wounded in that ground |
| 18:02–19:40 | Wofford (CSA) | `gb/unit/csa/longstreet/mclaws/wofford` | McLaws' reserve, last in: down the Wheatfield Road into Caldwell's flank, drives him back to the Wheatfield Road line, and on to Plum Run — the deepest Confederate advance in the sector |
| 18:22–19:35 | Caldwell (USA) | `gb/unit/usa/ii-corps/caldwell` | Four brigades blocked as one actor (a recorded simplification): sweeps the Wheatfield, loses Cross and Zook, is flanked by Wofford and driven back to the Wheatfield Road line. Timing disagreement on the record in the file header |
| 18:28–19:40 | Barksdale (CSA) | `gb/unit/csa/longstreet/mclaws/barksdale` | The afternoon's hinge: Pitzer's Woods → the Peach Orchard angle (~18:48) → across Trostle (Sickles falls ~19:00–19:30) → short of Plum Run. **The agency unit** (docs/AGENCY.md) |
| 18:52–19:35 | McGilvery (USA) | `gb/unit/usa/artillery-reserve/mcgilvery` | The Plum Run gun line: ~30 guns of the Artillery Reserve assembled in the valley; receives Barksdale's advance ~19:12; the afternoon ends behind it. Figures are the line's crews and drivers — see the file header for the basis |
| 18:56–19:40 | Willard (USA) | `gb/unit/usa/ii-corps/hays/willard` | The counterattack: off Cemetery Ridge, across Plum Run into Barksdale's spent advance; Willard killed in it; holds the Trostle lane line at last light |
| 19:00–19:40 | 1st Minnesota (USA) | `gb/unit/usa/ii-corps/gibbon/harrow/1st-minnesota` | Hancock's order: 262 men charge alone into the Plum Run bottom and buy ~15 minutes; ~82% casualties — the record's number, carried in the file header, not adjudicated by the score |

**The D7 eight are blocked** (2026-12-28, Duet R5 test D7's settling
action — docs/D7-BLOCKING.md): Benning and G. T. Anderson (Hood),
Wofford (McLaws), Graham at the Peach Orchard, Humphreys along the
Emmitsburg Road, Willard's counterattack, McGilvery's Plum Run gun
line, the 1st Minnesota. The score now stands at **17 actors, 8,377
figures** (was 9 actors, 4,920 figures).

**Still not blocked, and named so their absence is a decision, not
an oversight:** De Trobriand's brigade (Birney) in the Rose
Woods/Stony Hill ground — inside the Wheatfield fight's western
half, a future file; Weed's brigade (Ayres) on Little Round Top —
its fight is inside Vincent's and the 20th Maine's ground and would
double-block the hill; Anderson's division (Hill) — its echelon
(Wilcox, Wright) attacks the centre along the Emmitsburg Road north
of Humphreys' line, outside this score's southern sector; Ayres'
Regulars and Crawford's Pennsylvania Reserves — their Plum Run
counterattack lands at and after the window's edge (~19:45 to dark)
and belongs to the evening score if one is written. Regiments inside
blocked actors (Oates' 15th Alabama inside Law's, Berdan's
Sharpshooters inside Ward's) stay inside them.

**Conventions.** Figures at 1 per 3 men from each header's strength,
capped at 700 per actor (Vincent's lead regiment keeps its original
500 from the blocking test). All times are the research report's
central readings and carry its ±20–30 min source variance, except
where a header states a wider dispute. Sources: the research report
(`gettysburg-simulation-research`, S2 OOB / S3 timeline / S5
historiography) throughout; per-file headers carry the specifics.
