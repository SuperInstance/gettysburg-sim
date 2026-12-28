#!/usr/bin/env python3
"""
Gettysburg Sim — agent playtest harness (playtest/).

Plays the CURRENT build with scripted cold-visitor personas, adjudicates the
sessions against the Phase-1 acceptance criteria (docs/APPLICATION.md §9.2,
§10.7 tutor criterion, §10.8 engagement-capture guardrail), and charts the
rocks (playground note: every adjudicated failure becomes a charted rock,
located by scene / seat / conditions, with the strike as evidence).

Design rules, from synergy NOTES/2026-12-27-the-playground.md:
- Personas follow their TASTE, not a checklist (personas/*.md).
- Cheap seats first, ONE mid-tier canary per run (§5.5: the canary exists to
  diverge from a unanimous cheap bench). Here: cheap = Thor llama.cpp
  Qwen3-Coder-30B (:8001); canary = Thor Ollama qwen4:35b-a3b (:11434).
  The canary plays THE SKEPTIC and adjudicates all sessions.
- Personas play against the build MANIFEST (manifest.json) — what exists
  today, verified from the repo — never against the design document.
  Absent surfaces are charted as rocks, not counted as harness failures.
- Verbatim persona complaints are preserved (adjudicator must copy the
  complaint sentence exactly from the transcript).
- Fun is judged against canon growth (§10.8): a persona held but taught
  nothing is a CAPTURE warning, recorded as such.

Usage (on the Thor, from the repo root):
    python3 playtest/run_playtest.py [--probe] [--run-id 2026-12-27-01]

Outputs: playtest/sessions/<persona>.jsonl, playtest/results-<run-id>.json,
playtest/ROCKS.md (regenerated; cleared rocks from earlier charts are kept
by hand — the script only writes the STRUCK section between markers).
"""

import argparse, json, os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

LLAMA_URL = "http://127.0.0.1:8001/v1/chat/completions"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
CANARY_MODEL = "qwen4:35b-a3b"

PERSONA_SEATS = {  # persona -> seat ("cheap" | "canary")
    "buff": "cheap",
    "wanderer": "cheap",
    "rank-climber": "cheap",
    "skeptic": "canary",   # the canary plays the hardest seat
}

# Session script: stage directions describing the application AS BUILT.
# "attempt" names the manifest surface the turn tries to use (None = present).
SESSION_TURNS = [
    {"attempt": None, "text":
     "THE APPLICATION, as it exists today: it opens with a short "
     "self-flown camera pass over the field — wide, then down toward the "
     "crest of the smaller round hill — under captions that show one "
     "flight and name the one decision you will get. Top right sits a "
     "headquarters orders board listing every verb: flight keys, GO TO "
     "buttons for three places, a hold-to-fly pad, the time controls, and "
     "where the Narrator lives (a station page outside this scene). Real "
     "terrain fills the screen — ridges, a valley, roads, fences, farms, "
     "orchards. Labels name the places: Cemetery Hill, Cemetery Ridge, "
     "Little Round Top, Big Round Top, Seminary Ridge, Devil's Den, the "
     "Peach Orchard, Plum Run, the farms. Nine brigade columns are on "
     "the field — some four thousand nine hundred figures, guns in six "
     "batteries. The clock reads 16:00, 2 July 1863; the afternoon runs "
     "to 19:45. What do you do first, and what are you looking at?"},
    {"attempt": None, "text":
     "You watch the brigade below the smaller round hill — Vincent's — "
     "march: west across the Emmitsburg Road, south through the saddle, "
     "then up the southern slope, shaking out from a column into a "
     "two-rank line as it climbs, ending facing southwest on the crest "
     "at about 16:30. All around it the rest of the afternoon is moving "
     "on its own beats — Hood's brigades stepping off to the west, "
     "Kershaw and Barksdale coming on, the 20th Maine marching to the "
     "same hill, Caldwell later; smoke hangs where lines meet. Nothing "
     "in the scene has explained who these men are or why Vincent had "
     "to hurry. React."},
    {"attempt": "narrator", "text":
     "You try to ask a question — out loud first, then looking for any way "
     "to type one, here inside the scene. There is no narrator, no voice "
     "button, no chat box anywhere in this scene. The orders board tells "
     "you the Narrator answers questions at a station page outside the "
     "scene — a different place, in a browser, not here where you are "
     "standing. Nothing in the scene answers you. React to that, in "
     "character."},
    {"attempt": None, "text":
     "You find the time controls: pause, a scrub slider, replay, speeds "
     "up to 240x. You drag back to 16:19 and watch the climb again from "
     "low on the slope. The brigade does exactly the same thing, step "
     "for step — the record does not change under you. React."},
    {"attempt": "rest_of_war", "text":
     "You go looking for the rest of the war — yesterday's fight on "
     "July 1, tomorrow's charge on July 3, Meade's headquarters, the "
     "cavalry. None of it is in this build. One afternoon — 2 July, "
     "15:55 to 19:45, one sector — is the whole application so far. "
     "React."},
    {"attempt": "stances", "text":
     "You try to take a part in it — issue an order different from history's, "
     "or step in at a rank and do a job: serve a gun, carry a litter, survey "
     "a road for the engineers. There is exactly one decision on offer — "
     "a director's button that holds Barksdale's brigade back two "
     "minutes — but no headquarters to stand in, no orders of your own "
     "to give, and no posts to take. The camera only flies. React."},
    {"attempt": None, "text":
     "Session over. Answer plainly, still as yourself: (1) Would you come "
     "back tomorrow — and for what, exactly? (2) List the facts about the "
     "battle you actually learned today, if any. (3) Give your single "
     "sharpest complaint as ONE sentence I can quote word for word."},
]

# Candidate rocks keyed to manifest surfaces. A rock is charted when a
# persona actually strikes it (the session turn that attempts the surface).
ROCK_DEFS = {
    "narrator": {
        "title": "No Narrator in the scene — the spectator's questions are answered somewhere else",
        "scene": "First ten minutes, step 5 ('Ask anything') / spectator mode (§10.1)",
        "tile": "sector/little-round-top",
        "conditions": "Any visitor whose first instinct is a question — the core loop's 'ask' verb has no object inside the scene; the Narrator exists only at the station page outside it.",
        "safe_water": "APPLICATION §4/§10.5(2): Narrator seat inside the visit with record-grounded answers or honest 'unknown'; spectator chat is a Phase-1 acceptance path. The station-page Narrator (live since 2026-12-27) is the seat — not yet in the room.",
    },
    "rest_of_war": {
        "title": "One afternoon is the whole war — July 1 and July 3 are not in the build",
        "scene": "Free exploration after the afternoon's beats",
        "tile": "sector/* (the July 2 sector only)",
        "conditions": "Any visitor who finishes the afternoon and looks for yesterday's fight, tomorrow's charge, or the wider battle.",
        "safe_water": "APPLICATION §9.1: the July 2 sector score is now blocked in full (run 04 refresh — this rock replaces run 01's rest_of_sector, whose ground has been built). July 1 / July 3 are later phases, named absent rather than implied.",
    },
    "stances": {
        "title": "No stances, no orders, no ranks — the visitor can only fly",
        "scene": "Play-the-field (§10.2) / headquarters criterion §9.2(3)",
        "tile": "sector/little-round-top",
        "conditions": "Any visitor who tries to act instead of watch — order-givers and rank-climbers strike it first and hardest.",
        "safe_water": "APPLICATION §10.5(3): at least one play-the-field rank working end-to-end; headquarters stance with playable branches at decision points. The one director decision (delay Barksdale) is a button on the clock panel — it is not a stance and does not clear this rock.",
    },
}


def http_json(url, payload, timeout=600):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def chat(seat, messages, max_tokens=320, temperature=0.8):
    if seat == "canary":
        out = http_json(OLLAMA_URL, {"model": CANARY_MODEL, "messages": messages,
                                     "stream": False, "think": False,
                                     "options": {"temperature": temperature,
                                                 "num_predict": max_tokens}})
        return out["message"]["content"].strip()
    out = http_json(LLAMA_URL, {"messages": messages, "max_tokens": max_tokens,
                                "temperature": temperature})
    return out["choices"][0]["message"]["content"].strip()


def functional_probe(run_godot):
    probe = {"blocking": {}, "godot": {}}
    path = os.path.join(REPO, "blocking", "vincent_lrt.blocking")
    beats, verbs, times = [], set(), []
    for line in open(path):
        line = line.strip()
        m = re.match(r"^(\d+):(\d+)\s+(\w+)", line)
        if m:
            times.append(int(m.group(1)) * 60 + int(m.group(2)))
            verbs.add(m.group(3)); beats.append(line)
    probe["blocking"] = {"beats": len(beats), "verbs": sorted(verbs),
                         "monotonic": times == sorted(times),
                         "span_min": float(times[-1] - times[0]) if times else None}
    if run_godot:
        godot = os.path.expanduser("~/godot/Godot_v4.4.1-stable_linux.arm64")
        bench = os.path.expanduser(
            "~/.local/share/godot/app_userdata/Gettysburg Sim — Blocking Test/benchmark.txt")
        if os.path.exists(bench):
            os.remove(bench)
        try:
            subprocess.run(["xvfb-run", "-a", godot, "--path", REPO,
                            "--resolution", "1280x720", "--", "--benchmark"],
                           capture_output=True, timeout=240)
            txt = open(bench).read().strip() if os.path.exists(bench) else ""
            m = re.search(r"avg_fps=([\d.]+) min_fps=([\d.]+)", txt)
            probe["godot"] = {"ran": bool(m),
                              "avg_fps": float(m.group(1)) if m else None,
                              "min_fps": float(m.group(2)) if m else None,
                              "mode": "xvfb-run headless, 1280x720, --benchmark"}
        except Exception as e:  # probe failure is data, not a harness crash
            probe["godot"] = {"ran": False, "error": str(e)}
    return probe


def criteria_from_manifest(manifest, probe):
    present = {s["surface"] for s in manifest["present"]}
    c = []
    c.append({"id": 1, "criterion": "Reach Little Round Top with Vincent's regiment in 10 min and say why it had to hurry",
              "status": "PARTIAL",
              "basis": "The movement IS the build and plays end-to-end (probe: blocking %s beats, godot ran=%s). But 'say why' needs the telling — in the scene there is a clock, a beat label and the orders board; the reason lives in the blocking file's comments, the README, and the station-page Narrator, not in the visitor's ear in-scene." % (
                  probe["blocking"].get("beats"), probe["godot"].get("ran"))})
    c.append({"id": 2, "criterion": "Ask three unanticipated questions in voice; answers right from the record or honestly unknown",
              "status": "NOT TESTABLE" if "narrator" not in present else "TESTABLE",
              "basis": "The Narrator answers at the station page (voice + typed, record-grounded, per-visitor canon) but is not inside the scene; criterion 2 asks for asking in the visit, so it remains untestable in-scene (manifest.absent: narrator, voice)."})
    c.append({"id": 3, "criterion": "Take headquarters stance, issue a different order, be shown belief vs truth",
              "status": "NOT TESTABLE" if "stances" not in present else "TESTABLE",
              "basis": "No stances, orders, or ranks in the build (manifest.absent: stances). The build's single decision (delay Barksdale, button/key B) is a director action, not a headquarters stance."})
    c.append({"id": 4, "criterion": "Rewind any moment and rewatch from another stance without the battle changing",
              "status": "PARTIAL PASS",
              "basis": "Pause/scrub/replay are built and the blocking is deterministic (same steps every replay). 'Another stance' is only the free camera — stances absent."})
    c.append({"id": 5, "criterion": "Leave able to state one source disagreement and its range",
              "status": "PARTIAL",
              "basis": "The +/-20-30 min variance is on the clock label and documented in the blocking header and README; the station-page Narrator can state a disagreement, but nothing in the scene does."})
    return c


ADJUDICATOR_SYSTEM = (
    "You are the playtest adjudicator for a Gettysburg simulation. You judge "
    "ONE persona's session transcript against the record. Be exact and "
    "unsparing. Output EXACTLY these six lines, nothing else:\n"
    "RETURN: YES|NO|MAYBE - one clause why\n"
    "LINGER: where the persona lingered, or NONE\n"
    "STALL: where the persona stalled or scoffed hardest, or NONE\n"
    "LEARNED: the facts about the battle the persona states they learned, "
    "separated by ';' — or NONE\n"
    "CAPTURE: WARNING if the persona was held/entertained but learned "
    "essentially nothing (engagement without canon growth), else NONE — "
    "plus one clause\n"
    "COMPLAINT: the persona's sharpest complaint copied WORD FOR WORD from "
    "the transcript (their final answer contains one meant for quoting) — "
    "in double quotes")


def adjudicate(persona, turns):
    transcript = "\n\n".join(
        ("APPLICATION: " + t["direction"]) if t["role"] == "app"
        else (persona.upper() + ": " + t["text"]) for t in turns)
    out = chat("canary", [{"role": "system", "content": ADJUDICATOR_SYSTEM},
                          {"role": "user", "content": transcript}],
               max_tokens=500, temperature=0.3)
    verdict = {}
    for line in out.splitlines():
        m = re.match(r"^(RETURN|LINGER|STALL|LEARNED|CAPTURE|COMPLAINT):\s*(.*)$", line.strip())
        if m:
            verdict[m.group(1).lower()] = m.group(2).strip()
    verdict["raw"] = out
    return verdict


def write_outputs(results, struck, run_id):
    with open(os.path.join(HERE, "results-%s.json" % run_id), "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    lines = ["# CHART OF ROCKS — gettysburg-sim playtest",
             "",
             "Every adjudicated failure is a rock: located by scene/tile, with the",
             "strike as evidence and the safe water named (playground discipline).",
             "Re-runs check charted rocks FIRST. A rock is cleared only when replays",
             "under stated conditions pass it repeatedly — clearing is earned, and",
             "cleared rocks stay on the chart, marked cleared-with-conditions.",
             "",
             "## Struck — run %s" % run_id, ""]
    n = 0
    for surface, hits in struck.items():
        d = ROCK_DEFS[surface]; n += 1
        lines += ["### R-%d — %s" % (n, d["title"]),
                  "- **Scene:** %s" % d["scene"],
                  "- **Tile:** `%s`" % d["tile"],
                  "- **Conditions:** %s" % d["conditions"],
                  "- **Safe water:** %s" % d["safe_water"],
                  "- **Struck by:** %s" % ", ".join(sorted({h["persona"] for h in hits})),
                  "- **Strike (verbatim, %s):**" % hits[0]["persona"], "",
                  "> " + hits[0]["quote"].replace("\n", " "), ""]
    lines += ["## Standing soundings (from the record, not struck this run)", "",
              "- **Big Round Top ground corrected (D2, 2026-12-28).** The ground "
              "is now the USGS 3DEP 1 m lidar DEM: grid max within 100 m of the "
              "summit 779 ft vs the research table's 785–793 — the residual is "
              "the 512x512 grid's, and D2's verdict (FAIL on the pass line's "
              "letter, referred to the Duet delta pass) stands in "
              "docs/DUET-R5-DLIST-RESULTS.md.",
              "- **The 1863 landscape is a first cut.** Fences, woodlots, farms "
              "and orchards placed from the research report, each feature "
              "carrying provenance + confidence — not a digitisation of the "
              "period sheets (Warren/Bachelder). The genre smith's archive "
              "pass is still owed (docs/GENRE-SMITH-THOR.md).",
              "- **Cheap-seat confabulation (seat rock, run 2026-12-27-01).** The "
              "buff persona, played by the cheap seat, invented the facts it then "
              "scoffed at (a different corps, a different place, a pace computed "
              "from the 30x playback speed). Its structural strikes (no narrator) "
              "stand; its factual scoffs FAIL verification against the record. "
              "Rule adopted: a persona's factual claims are checked against the "
              "research before anything is charted as a build rock — personas are "
              "witnesses, and witnesses confabulate.", ""]
    with open(os.path.join(HERE, "ROCKS.md"), "w") as f:
        f.write("\n".join(lines))
    print("Wrote results-%s.json and ROCKS.md (%d rocks struck)" % (run_id, n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true", help="run the Godot benchmark probe")
    ap.add_argument("--readjudicate", action="store_true",
                    help="re-run adjudication over existing sessions/*.jsonl")
    ap.add_argument("--run-id", default=time.strftime("%Y-%m-%d-01"))
    args = ap.parse_args()

    manifest = json.load(open(os.path.join(HERE, "manifest.json")))

    if args.readjudicate:
        prior_path = os.path.join(HERE, "results-%s.json" % args.run_id)
        prior = json.load(open(prior_path)) if os.path.exists(prior_path) else {}
        probe = prior.get("probe") or functional_probe(False)
        criteria = prior.get("criteria") or criteria_from_manifest(manifest, probe)
        results = {"run_id": args.run_id, "probe": probe, "criteria": criteria,
                   "personas": {}, "readjudicated": True}
        struck = {}
        for persona, seat in PERSONA_SEATS.items():
            turns = [json.loads(l) for l in
                     open(os.path.join(HERE, "sessions", persona + ".jsonl"))]
            app_turns = [t for t in turns if t["role"] == "app"]
            persona_turns = [t for t in turns if t["role"] == "persona"]
            for a, p in zip(app_turns, persona_turns):
                if a.get("attempt"):
                    struck.setdefault(a["attempt"], []).append(
                        {"persona": persona, "quote": p["text"]})
            verdict = adjudicate(persona, turns)
            results["personas"][persona] = {"seat": seat, "verdict": verdict}
            print("== %s re-adjudicated: %s" % (persona, verdict.get("return")))
        write_outputs(results, struck, args.run_id)
        return

    probe = functional_probe(args.probe)
    criteria = criteria_from_manifest(manifest, probe)

    os.makedirs(os.path.join(HERE, "sessions"), exist_ok=True)
    results = {"run_id": args.run_id, "probe": probe, "criteria": criteria,
               "personas": {}}
    struck = {}  # surface -> [{persona, quote}]

    for persona, seat in PERSONA_SEATS.items():
        card = open(os.path.join(HERE, "personas", persona + ".md")).read()
        messages = [{"role": "system", "content": card}]
        turns = []
        for step in SESSION_TURNS:
            messages.append({"role": "user", "content": step["text"]})
            # The closing turn carries the return verdict, the learned list,
            # and the quotable complaint — it needs a bigger budget (run 01's
            # skeptic was truncated mid-answer at 300 and never delivered
            # its complaint; charted in RUN-2026-12-27-01).
            reply = chat(seat, messages,
                         max_tokens=600 if step is SESSION_TURNS[-1] else 300,
                         temperature=0.85)
            messages.append({"role": "assistant", "content": reply})
            turns.append({"role": "app", "direction": step["text"],
                          "attempt": step["attempt"]})
            turns.append({"role": "persona", "text": reply})
            if step["attempt"]:
                struck.setdefault(step["attempt"], []).append(
                    {"persona": persona, "quote": reply})
        verdict = adjudicate(persona, turns)
        results["personas"][persona] = {"seat": seat, "verdict": verdict}
        with open(os.path.join(HERE, "sessions", persona + ".jsonl"), "w") as f:
            for t in turns:
                f.write(json.dumps(t, ensure_ascii=False) + "\n")
        print("== %s (%s) done: %s" % (persona, seat, verdict.get("return")))

    write_outputs(results, struck, args.run_id)


if __name__ == "__main__":
    main()
