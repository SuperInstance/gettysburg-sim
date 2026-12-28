# The Narrator — a Thor-side seat for gettysburg-sim

The Narrator of `docs/APPLICATION.md` §4, built as a service the Godot
application can call, plus a plain web/CLI harness so it is playable
without the engine. Thor local models only: the primary seat is the
Qwen3-Coder-30B llama.cpp server on the Thor at `:8001`, cast through
the pluggable-minds interface (§5.1 — a role, a context pack, a declared
budget, a receipt). If the seat is unreachable, a deterministic scripted
fallback composes answers from the same packs and says so in its
receipt; the application never hard-depends on one process (§5.3).

## Run it

```sh
./run.sh                 # service on :8101 (NARRATOR_PORT to change)
python3 narrator.py ask "How strong were the two armies?" --visitor you
python3 narrator.py referee lee-seminary
python3 narrator.py courier meade-leister warren-lrt
python3 test_harness.py  # 14 scripted exchanges -> transcripts/
```

Web harness: open `http://<thor>:8101/` — one page, no build step.

## The pieces

- **`narrator.py`** — the core. `ask()` runs one exchange end to end:
  canon read → pack selection → information-referee gating → seat call →
  claim validation → canon write + session-tape line (the double entry of
  §10.6: the canon is the visitor's side of the book; the tape is the
  world's side).
- **`context_packs.json`** — every fact the Narrator may state, curated
  from the research report, each pack carrying its source and the
  earliest battle-clock at which a participant could know it
  (`period_knowable_from`; `null` = post-war knowledge, never shown to a
  period voice). Docent claims must cite a pack; uncited claims are
  counted in the receipt, never silently passed.
- **`referee.json` + the DEM** — the information referee (§4.2). Each
  persona has a position in the sim's own terrain plane, a knowledge
  boundary at a stated clock, and documented false beliefs. Viewsheds
  are computed live from `data/heights.bin`; courier times from a stated
  model (road factor 1.3, 10 km/h, 5 min handling — an assumption, in
  the open, next to Hardee's measured infantry paces).
- **The canon** — one JSON file per visitor under `data/canons/` (the
  sim's record shape: tile-addressed, provenance-carrying entries).
  Read before every answer (topics it holds are passed as KNOWN and
  recorded under `reteach_avoided`), written after. Tutor offers are
  rule-pitched at the canon's edge (§10.7): the first sector the canon
  does not yet touch, adjacent to what it holds, offered once as an
  invitation.
- **Registers** — `docent` (cites, ranges, names the unknowns) and
  `period` (a named persona, first person, bounded by the referee;
  sensory colour is permitted and logged as slants on the tape).

## API

| Route | What |
|---|---|
| `GET /` | web test harness |
| `GET /health` | service + seat identity |
| `POST /ask` | `{visitor, question, register, persona}` → answer, claims with sources, receipt, canon summary, edge offer |
| `GET /referee?persona=<id>` | viewshed + knowledge boundary + courier table for a persona |
| `GET /courier?from=<id>&to=<id>` | courier minutes between headquarters |
| `GET /canon?visitor=<id>` | the visitor's canon file |

## Proven vs not

Proven by `test_harness.py` (transcripts in `transcripts/`): 14
exchanges end to end against the live seat, docent citation discipline,
a period voice refusing an omniscience trap in character, and the canon
growing across a session with a re-ask recognised as already-known.
Not yet: voice (§6 — Radio Room routes plug in at the same interface),
Qwen-VL "eyes" casting, Qwen4 set-piece casting (the casting table is
the interface's, and this lane fills every role with the coder seat or
the scripted fallback), and Godot-side wiring.

## Voice station (/talk, /listen) — APPLICATION.md 10.11

-  — fullscreen, installable (PWA) voice page: hold the button, speak, hear the Narrator answer. Served by talk_page.py with /manifest.webmanifest, /sw.js, /icon.svg.
-  — raw audio body (webm/mp4/wav/ogg; query: visitor, register, persona). Server-side STT (stt.py + stt_worker.py: persistent faster-whisper worker, voxlock venv, local base model, CPU int8) -> narrator.ask -> voice.speak; the JSON reply carries transcript, answer, voice receipt, and per-leg timings.
- Browser mic requires a secure context: over plain LAN http the page loads but cannot record. The iPad needs the TLS/tunnel route (see APPLICATION.md 10.11.6).
