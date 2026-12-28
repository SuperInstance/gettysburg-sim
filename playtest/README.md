# Playtest — agent cold-visitors for the Gettysburg application

The Phase-1 application (docs/APPLICATION.md, "The Afternoon of July 2") is
playtested by **scripted cold-visitor personas run on Thor local seats** —
the playground's casting/adjudication/chart machinery (synergy
`NOTES/2026-12-27-the-playground.md`) pointed at our own build.

## Shape

- **Personas** (`personas/*.md`) — four visitors with distinct tastes: the
  **buff** (accuracy is the game), the **skeptic** (assumes a film with
  buttons; the canary seat), the **wanderer** (knows nothing, follows
  beauty), the **rank-climber** (wants a job and a ladder, not a flyover).
  Each plays a session *following its taste*, never a checklist.
- **Sessions** — a persona plays the build **as it exists** (`manifest.json`,
  verified from the repo each time the manifest is refreshed): the real
  functional probe (Godot benchmark, blocking parse) plus stage directions
  drawn from the build's actual behaviour. When a persona reaches for a
  surface that doesn't exist yet, the direction says so plainly and the
  persona reacts — that reaction is the sounding that charts the rock.
- **Seats (tiered, playground §5)** — cheap first: Thor llama.cpp
  Qwen3-Coder-30B (:8001) plays three personas. **One mid-tier canary**:
  Ollama `qwen4:35b-a3b` (:11434) plays the skeptic and adjudicates every
  session — where the canary's reading diverges from the cheap bench's
  behaviour, the chart believes the canary.
- **Adjudication** — every session is scored against APPLICATION §9.2's
  five cold-visitor criteria (statuses derived from the manifest + probe,
  so they move as lanes land surfaces), plus per-persona fun verdicts:
  return? linger? stall? — with **verbatim complaints preserved**, never
  summarised away. Fun is also judged against canon growth (§10.7/§10.8):
  a persona held but taught nothing earns a **CAPTURE warning**.
- **Chart of rocks** (`ROCKS.md`) — every struck hazard located by
  scene/tile/seat/conditions with the strike quoted as evidence and the
  safe water named. Re-runs check charted rocks first; a rock clears only
  on repeated passing replays under stated conditions.

## Run it (on the Thor, from the repo root)

```
python3 playtest/run_playtest.py --probe --run-id 2026-12-27-01
```

Outputs: `sessions/<persona>.jsonl` (full tapes), `results-<run-id>.json`,
`ROCKS.md` (struck section regenerated), and a hand-filed
`RUN-<run-id>.md` report per round.

## Honest limits

- Personas play against the manifest + probe, not inside the live 3D scene
  — no seat can yet drive Godot's camera. What they judge is the build's
  real contents and behaviour, in words. When a narrator harness or a
  scriptable client lands, personas plug into it at the same session
  script's `attempt` points.
- A persona's "learning" is what it *states* it learned, checked by the
  adjudicator against the session — a proxy for canon growth, labelled as
  one, not a measurement of a human mind.
