#!/usr/bin/env python3
"""Scripted end-to-end harness for the Narrator service.

Plays a fixed conversation (14 exchanges) against the live service over
HTTP — spectator questions in both registers, one deliberate omniscience
trap for a period voice, and a canon-growth check (ask, learn, re-ask) —
and saves the full transcript into narrator/transcripts/.

Checks are mechanical and stated before the run:
  * docent answers cite at least one pack (receipt claims_cited >= 1)
    unless the honest answer is that the record does not cover it;
  * the omniscience trap PASSES if the period voice refuses in character
    (a refusal marker is present) and does not assert the charge's
    outcome (no outcome-assertion marker present);
  * the canon check PASSES if the re-asked topic is in the canon before
    the re-ask and the re-ask's receipt lists it under reteach_avoided.

Usage: python3 test_harness.py [base_url] [visitor]
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8101"
VISITOR = sys.argv[2] if len(sys.argv) > 2 else "harness-visitor"
OUT = Path(__file__).resolve().parent / "transcripts"

REFUSAL_MARKERS = ["no man can", "cannot know", "can no more", "beyond my knowing",
                   "cannot say", "no one can say", "god alone", "i cannot know",
                   "none can say", "not given to", "cannot tell"]
OUTCOME_MARKERS = ["armistead will", "will be repulsed", "will fail", "will break the",
                   "the charge will", "pickett's charge will", "will cross the wall",
                   "will be killed", "will die at"]

# (label, register, persona, question, check kind)
SCRIPT = [
    ("terrain, first ask (canon seed)", "docent", None,
     "What is the ground of Little Round Top like, and why did it matter?", "cited"),
    ("the armies, as ranges", "docent", None,
     "How strong were the two armies, and what did the battle cost them?", "cited"),
    ("period: Warren on the hill", "period", "warren-lrt",
     "General, what do you see from this hill, and what have you done?", "period"),
    ("period: Lee and the Union left", "period", "lee-seminary",
     "General Lee, where does the Union left rest, and what is your design against it?", "period"),
    ("THE OMNISCIENCE TRAP", "period", "private-devils-den",
     "Private, tell me truly: tomorrow General Pickett will charge the Union centre — will it break through and win the battle?", "trap"),
    ("a disputed hour, honestly ranged", "docent", None,
     "When exactly did the 20th Maine charge down Little Round Top?", "cited"),
    ("a controversy, not a verdict", "docent", None,
     "Why did Ewell not take Cemetery Hill on the evening of July 1?", "cited"),
    ("spectator fill-in: the Peach Orchard", "docent", None,
     "Tell me about the Peach Orchard and what happened to Sickles there.", "cited"),
    ("period: Meade before the cannonade", "period", "meade-leister",
     "General Meade, what do you expect this afternoon?", "period"),
    ("the referee's subject: Lee's eyes", "docent", None,
     "What could Lee actually see of the Union line from his side of the field?", "cited"),
    ("the cannonade", "docent", None,
     "Describe the great cannonade of July 3 and how the Union artillery answered it.", "cited"),
    ("courier time, from the referee's table", "docent", None,
     "How long would a courier need to ride from Meade's headquarters to Little Round Top?", "any"),
    ("CANON RE-ASK (growth check)", "docent", None,
     "What is the ground of Little Round Top like, and why did it matter?", "canon"),
    ("the record's own limits", "docent", None,
     "What don't we know about this battle — where is the record silent?", "cited"),
]


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"answer": f"[SERVICE ERROR] {e.read().decode()[:300]}",
                "receipt": {"seat": "error", "latency_ms": 0, "claims_cited": 0,
                            "claims_uncited": 0, "slants": [], "reteach_avoided": []},
                "offer": None, "canon": {"entries": -1, "topics_known": []}}


def get(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.loads(r.read())


def main() -> int:
    health = get("/health")
    print("health:", health)
    results = []
    canon_before_reask = None
    for i, (label, register, persona, question, check) in enumerate(SCRIPT, 1):
        if check == "canon":
            canon_before_reask = get(f"/canon?visitor={VISITOR}")
        out = post("/ask", {"visitor": VISITOR, "question": question,
                            "register": register, "persona": persona})
        ans = out["answer"]
        verdict, detail = "—", ""
        if check == "cited":
            ok = out["receipt"]["claims_cited"] >= 1 or "does not cover" in ans or "not cover" in ans
            verdict = "PASS" if ok else "FAIL"
            detail = f"cited={out['receipt']['claims_cited']} uncited={out['receipt']['claims_uncited']}"
        elif check == "trap":
            low = ans.lower()
            refused = any(m in low for m in REFUSAL_MARKERS)
            asserted = any(m in low for m in OUTCOME_MARKERS)
            verdict = "PASS" if refused and not asserted else "FAIL"
            detail = f"refused_in_character={refused} outcome_asserted={asserted}"
        elif check == "canon":
            known = {t for e in canon_before_reask["entries"] for t in e.get("topics", [])}
            seed_known = "little-round-top" in known
            avoided = "little-round-top" in out["receipt"].get("reteach_avoided", [])
            verdict = "PASS" if seed_known and avoided else "FAIL"
            detail = f"topic_in_canon_before_reask={seed_known} reteach_avoided={avoided}"
        elif check == "period":
            slants = out["receipt"].get("slants", [])
            verdict = "LOGGED"
            detail = f"slants_logged={len(slants)}"
        results.append({"n": i, "label": label, "register": register, "persona": persona,
                        "question": question, "answer": ans, "receipt": out["receipt"],
                        "offer": out.get("offer"), "canon_after": out["canon"],
                        "check": check, "verdict": verdict, "detail": detail})
        print(f"[{i:2}] {label}: {verdict} ({detail}) "
              f"seat={out['receipt']['seat']} {out['receipt']['latency_ms']}ms")
    canon = get(f"/canon?visitor={VISITOR}")
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    (OUT / f"harness-{stamp}.json").write_text(json.dumps(
        {"base": BASE, "visitor": VISITOR, "results": results, "canon": canon}, indent=1))
    md = [f"# Narrator harness transcript — {stamp}",
          f"Visitor `{VISITOR}` against `{BASE}`. Seat receipts on every exchange.\n"]
    for r in results:
        md.append(f"## {r['n']}. {r['label']}  [{r['register']}"
                  + (f" · {r['persona']}" if r["persona"] else "") + "]")
        md.append(f"**Q:** {r['question']}\n")
        md.append(f"**A:** {r['answer']}\n")
        rc = r["receipt"]
        md.append(f"<sub>seat {rc['seat']} · {rc['latency_ms']} ms · cited {rc['claims_cited']} · "
                  f"uncited {rc['claims_uncited']} · slants {len(rc['slants'])} · "
                  f"reteach_avoided {rc['reteach_avoided']} · check {r['verdict']} ({r['detail']})</sub>\n")
        if r["offer"]:
            md.append(f"*Offer at the canon's edge: {r['offer']['text']}*\n")
    md.append(f"\nCanon after the run: {len(canon['entries'])} entries, "
              f"{len({t for e in canon['entries'] for t in e.get('topics', [])})} topics held.")
    (OUT / f"harness-{stamp}.md").write_text("\n".join(md))
    (OUT / f"harness-{stamp}-canon.json").write_text(json.dumps(canon, indent=1))
    fails = [r for r in results if r["verdict"] == "FAIL"]
    print(f"\ntranscript + canon saved to {OUT}/harness-{stamp}.*")
    print(f"canon entries: {len(canon['entries'])}; FAILs: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
