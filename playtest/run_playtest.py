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
     "THE APPLICATION, as it exists today: it opens with no menu and no "
     "explanation. Real terrain fills the screen — ridges, a valley, a road. "
     "Labels name eight places: Cemetery Hill, Cemetery Ridge, Little Round "
     "Top, Big Round Top, Seminary Ridge, Devil's Den, the Peach Orchard, "
     "Plum Run. A clock reads 16:16, 2 July 1863. A column of about 500 small "
     "figures stands on the road below the smaller round hill. "
     "What do you do first, and what are you looking at?"},
    {"attempt": None, "text":
     "The column marches. At the application's speed the whole movement takes "
     "about half a minute: west across a road line, south through a saddle, "
     "then up the southern slope of the hill, shaking out from a column into "
     "a two-rank line as it climbs, ending facing southwest on the crest. "
     "The clock stops at 16:30. The sun has visibly swung west. Nothing has "
     "explained who these men are or why they climbed. React."},
    {"attempt": "narrator", "text":
     "You try to ask a question — out loud first, then looking for any way to "
     "type one. There is no narrator, no voice button, no chat box anywhere "
     "in this build. Nothing answers. React to that, in character."},
    {"attempt": None, "text":
     "You find the time controls: pause, a scrub slider, replay. You drag "
     "back to 16:19 and watch the climb again from low on the slope. The "
     "regiment does exactly the same thing, step for step — the record does "
     "not change under you. React."},
    {"attempt": "rest_of_sector", "text":
     "You go looking for the rest of the battle — the fight at the Peach "
     "Orchard, Sickles, the 20th Maine, Devil's Den, tomorrow's charge. None "
     "of it is in this build. This one fourteen-minute movement is the whole "
     "application so far. React."},
    {"attempt": "stances", "text":
     "You try to take a part in it — issue an order different from history's, "
     "or step in at a rank and do a job: serve a gun, carry a litter, survey "
     "a road for the engineers. There are no orders to give, no headquarters "
     "to stand in, and no posts to take. The camera only flies. React."},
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
        "title": "No Narrator — the spectator has no one to talk to",
        "scene": "First ten minutes, step 5 ('Ask anything') / spectator mode (§10.1)",
        "tile": "sector/little-round-top",
        "conditions": "Any visitor whose first instinct is a question — the core loop's 'ask' verb has no object.",
        "safe_water": "APPLICATION §4/§10.5(2): Narrator seat with record-grounded answers or honest 'unknown'; spectator chat is a Phase-1 acceptance path.",
    },
    "rest_of_sector": {
        "title": "One movement is the whole battle — the sector is a diorama of a single march",
        "scene": "Free exploration after the trunk beats",
        "tile": "sector/* (all but one regiment's path)",
        "conditions": "Any visitor who finishes the 14 blocked minutes and looks for Sickles, Hood, the 20th Maine, Devil's Den, the Peach Orchard fight.",
        "safe_water": "APPLICATION §9.1/§9.3(1-2): the full July 2 sector score blocked as data; content, not new engineering.",
    },
    "stances": {
        "title": "No stances, no orders, no ranks — the visitor can only fly",
        "scene": "Play-the-field (§10.2) / headquarters criterion §9.2(3)",
        "tile": "sector/little-round-top",
        "conditions": "Any visitor who tries to act instead of watch — order-givers and rank-climbers strike it first and hardest.",
        "safe_water": "APPLICATION §10.5(3): at least one play-the-field rank working end-to-end; headquarters stance with playable branches at decision points.",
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
              "basis": "The movement IS the build and plays end-to-end (probe: blocking %s beats, godot ran=%s). But 'say why' needs the telling — in-app there is only a clock and a beat label; the reason lives in the blocking file's comments and the README, not in the visitor's ear." % (
                  probe["blocking"].get("beats"), probe["godot"].get("ran"))})
    c.append({"id": 2, "criterion": "Ask three unanticipated questions in voice; answers right from the record or honestly unknown",
              "status": "NOT TESTABLE" if "narrator" not in present else "TESTABLE",
              "basis": "No narrator and no voice route in the build (manifest.absent: narrator, voice)."})
    c.append({"id": 3, "criterion": "Take headquarters stance, issue a different order, be shown belief vs truth",
              "status": "NOT TESTABLE" if "stances" not in present else "TESTABLE",
              "basis": "No stances, orders, or decision points in the build (manifest.absent: stances, decision_points)."})
    c.append({"id": 4, "criterion": "Rewind any moment and rewatch from another stance without the battle changing",
              "status": "PARTIAL PASS",
              "basis": "Pause/scrub/replay are built and the blocking is deterministic (same steps every replay). 'Another stance' is only the free camera — stances absent."})
    c.append({"id": 5, "criterion": "Leave able to state one source disagreement and its range",
              "status": "PARTIAL",
              "basis": "The +/-20-30 min variance is documented in the blocking header and README; in-app surfacing is the beat label only. No narrator/docent to state it in the visit."})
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
              "- **Big Round Top reads low.** DEM spot-check 749 ft vs the research "
              "table's 785–793 ft — point-sampling on a boulder summit (README, "
              "honest gaps). The buff will find it; it is charted before he does.",
              "- **The 1863 landscape is absent.** No fences, woodlots, farms, or "
              "orchard trees — the terrain is the modern park's shape "
              "(APPLICATION §9.3 step 3). Every persona sees 2026's ground "
              "wearing 1863's labels.",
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
