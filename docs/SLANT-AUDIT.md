# Slant audit — the mechanical D5

Duet Round 5's test **D5** (slant completeness) FAILED on the harness
half, by hand: a blind marker found sensory colour in the narrator's
answers — *"the tramp of boots and the creak of artillery"*, *"the
smoke hangs thick"* — that appears nowhere on the receipts, while every
receipt slant was a canned atmosphere line that appears nowhere in the
answers. The two lists were disjoint in both directions, because the
receipt's slant list is the seat's *self-declared* list, not an audit
of the prose a visitor reads.

This document records the mechanical version of that audit, so it runs
every time instead of once by a borrowed hand.

## The tool

`narrator/slant_audit.py` (stdlib only, deterministic):

```
python3 slant_audit.py TRANSCRIPT.json [...] [--json OUT] [--strict]
python3 slant_audit.py --run          # fresh harness run, then audit it
```

For each exchange in a harness transcript it:

1. **Extracts** sensory/atmospheric claim phrases from the answer text
   — sub-clauses hitting a sensory lexicon (hearing, smell/air-on-skin,
   smoke/dust/haze, light/sky/weather/heat, ground-feel word families).
2. **Diffs** each claim against (a) the receipt's declared slants and
   (b) the sources actually consulted for that answer — the context
   packs named in the receipt (`context_packs.json`) plus, for period
   voices, the persona's `knows` / `believes_wrongly` (`referee.json`).
   A match needs token overlap ≥ 0.5 **and** ≥ 2 shared content tokens
   (one shared word — "artillery" — receipts nothing).
3. **Reports** (a) **UNRECEIPTED** claims — colour in the answer that
   neither a receipt slant nor a consulted source carries (the
   dangerous direction), and (b) **UNUSED** receipt slants — declared
   colour that never reaches the answer (the noise direction), with
   per-exchange counts and examples. `--strict` exits 1 on any
   unreceipted claim, for harness/CI use.

**Limits, honestly:** it is a tripwire, not a proof. The lexicon misses
sensory phrasing outside its word families (false negatives), and
token overlap cannot understand framing — a sourced fact wearing a
perception verb ("I can hear the firing", where the persona's knowledge
says firing is audible) is judged on shared words alone. A human still
adjudicates the flagged set; the machine's job is that the flagged set
now exists on every run.

## Baseline — the three existing transcripts (pre-fix)

| Transcript | Sensory claims in answers | Receipted | Source-backed | **Unreceipted** | Slants declared | **Declared, never used** |
|---|---|---|---|---|---|---|
| harness-20261227-222340 | 2 | 0 | 0 | **2** | 18 | **18** |
| harness-20261227-223128 (the D5 transcript) | 4 | 0 | 0 | **4** | 15 | **15** |
| harness-audio-20261227-233749 | 0 | 0 | 0 | **0** | 8 | **8** |
| **Total** | **6** | **0** | **0** | **6** | **41** | **41** |

The machine reproduces the hand audit exactly on its own evidence:
every sensory claim the D5 marker quoted is flagged unreceipted
(*"the tramp of boots"*, *"the creak of artillery"*, *"the firing to
the west grow louder by the minute"*, *"the smoke hangs thick"*), and
all 41 declared slants across the three runs are unused in the answers
they were declared for. **Disjoint in both directions: 6/6 and 41/41.**
(The audio run's answers carry no extracted sensory claims at all —
its disjointness is one-directional: 8 declared, 8 unused.)

## The fix

One prompt change, in `SYSTEM_PERIOD` (`narrator/narrator.py`). The old
licence read: *"Sensory colour … is permitted and must be listed under
slants so it can be logged."* It licensed invention and trusted the
list. It now reads, in substance:

- Sensory colour is permitted **only** where it restates something in
  YOU KNOW, FROM YOUR GROUND YOU CAN SEE, or the permitted packs —
  invent no new weather, sounds, smells, light or ground-feel.
- Every piece of colour actually used must be listed under `slants`,
  **copied from the answer's own words**; never list colour not used —
  the list is audited mechanically against the answer text.

**Where the line was drawn:** the goal is claims carrying receipts,
not sterile prose. Colour that restates a consulted source in the
persona's own voice ("I can hear the firing" where his knowledge says
firing is growing to the west) is *legal and wanted* — the audit
clears it as source-backed. What is banned is colour from nowhere:
weather, light and sound invented to fill a silence, and slant lists
written from a template instead of from the answer.

## After — fresh harness run on the tightened prompt

Fresh harness run `harness-20261228-011356` against the tightened
prompt (the narrator service restarted on the patched code; the
harness itself reported **0 FAILs**, trap and canon checks included):

| Measure (per run) | Baseline runs (pre-fix) | After (011356) |
|---|---|---|
| Sensory claims in answers | 2 / 4 / 0 | 2 |
| — unreceipted | **2 / 4 / 0** | **0** |
| — source-backed | 0 | 2 |
| Slants declared | 18 / 15 / 8 | 2 |
| — declared, never used | **18 / 15 / 8 (100%)** | **0** |

The two surviving claims are the legal kind the line was drawn to
keep: the private at Devil's Den says *"I can hear the firing to the
west"* and *"the guns of Smith's battery are crackling nearby"* —
both restate his own `knows` list ("Firing is growing in the woods
and fields to the west"; "Smith's battery firing nearby"). Colour
with a receipt, in the man's voice. Lee and Meade, who under the old
licence declared 3–4 canned lines each, declared none and invented
none.

**One defect the numbers hide, stated plainly:** Warren's two declared
slants are the single words *"high"* and *"long"* — fragments, not
phrases copied from his answer. They pass the tool's used-check
(a one-token slant needs only itself to appear), and his answer
carried no extracted sensory claims, so nothing dangerous shipped;
but the seat has found the letter of the new rule without its spirit.
The audit checks a slant's *presence*, not its *quality*. Next
tightening, when someone takes it: require declared slants of ≥ 3
content tokens, in the tool and the prompt alike. Left undone here
deliberately — one measured change at a time, and the dangerous
direction (unreceipted colour reaching a visitor) is at zero.

*Filed for the reserved Duet delta pass, alongside
docs/DUET-R5-DLIST-RESULTS.md §D5. The D4 half of D5 (fresh
transcripts from non-builder visitors) remains pending D4; this tool
is the instrument that half will be audited with when it exists.*
