#!/usr/bin/env python3
"""Audio-on harness for the Narrator service.

Part A: the six scripted first-ten-minutes lines (APPLICATION.md 1.3,
as rendered in the asset pack) are spoken through POST /speak — the
placement rule says these must resolve from the pre-rendered assets.

Part B: the standard 14-exchange harness script (test_harness.SCRIPT)
is played against POST /ask with "voice": true, under a fresh visitor,
with the same mechanical checks as test_harness (citations, the
omniscience trap, the canon re-ask). The voice receipt of every
exchange is recorded: asset / bridge / piper / none.

Saves transcripts/harness-audio-<stamp>.json + .md beside the other
transcripts. Usage: python3 run_harness_audio.py [base_url] [visitor]
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_harness as th  # noqa: E402  (SCRIPT + markers; main is guarded)

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8101"
VISITOR = sys.argv[2] if len(sys.argv) > 2 else "harness-audio-visitor"
OUT = HERE / "transcripts"


def post(path: str, body: dict) -> dict:
    import http.client
    for attempt in (1, 2):
        req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except (http.client.RemoteDisconnected, ConnectionResetError):
            if attempt == 2:
                raise
            print("  (connection dropped — service restart? retrying once)")
            time.sleep(8)


def get(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.loads(r.read())


def main() -> int:
    print("health:", get("/health"))

    # ---- Part A: scripted first-ten-minutes lines through /speak
    manifest = json.loads((HERE / "assets" / "manifest.json").read_text())
    scripted = [l for l in manifest["lines"] if l["kind"] == "scripted-first-ten-minutes"]
    part_a = []
    for line in scripted:
        v = post("/speak", {"text": line["text"], "register": line["register"]})
        part_a.append({"id": line["id"], "voice_source": v["source"],
                       "file": v.get("file"), "ms": v["ms"]})
        print(f"[A] {line['id']}: {v['source']} ({v.get('file')})")

    # ---- Part B: the 14 exchanges, audio on
    results = []
    canon_before_reask = None
    for i, (label, register, persona, question, check) in enumerate(th.SCRIPT, 1):
        if check == "canon":
            canon_before_reask = get(f"/canon?visitor={VISITOR}")
        out = post("/ask", {"visitor": VISITOR, "question": question,
                            "register": register, "persona": persona, "voice": True})
        ans = out["answer"]
        v = out.get("voice", {"source": "missing"})
        verdict, detail = "—", ""
        if check == "cited":
            ok = out["receipt"]["claims_cited"] >= 1 or "does not cover" in ans or "not cover" in ans
            verdict = "PASS" if ok else "FAIL"
            detail = f"cited={out['receipt']['claims_cited']} uncited={out['receipt']['claims_uncited']}"
        elif check == "trap":
            low = ans.lower()
            refused = any(m in low for m in th.REFUSAL_MARKERS)
            asserted = any(m in low for m in th.OUTCOME_MARKERS)
            verdict = "PASS" if refused and not asserted else "FAIL"
            detail = f"refused_in_character={refused} outcome_asserted={asserted}"
        elif check == "canon":
            known = {t for e in canon_before_reask["entries"] for t in e.get("topics", [])}
            seed_known = "little-round-top" in known
            avoided = "little-round-top" in out["receipt"].get("reteach_avoided", [])
            verdict = "PASS" if seed_known and avoided else "FAIL"
            detail = f"topic_in_canon_before_reask={seed_known} reteach_avoided={avoided}"
        elif check == "period":
            verdict = "LOGGED"
            detail = f"slants_logged={len(out['receipt'].get('slants', []))}"
        results.append({"n": i, "label": label, "register": register, "persona": persona,
                        "question": question, "answer": ans, "receipt": out["receipt"],
                        "voice": v, "check": check, "verdict": verdict, "detail": detail})
        print(f"[B{i:2}] {label}: {verdict} ({detail}) voice={v['source']}")

    canon = get(f"/canon?visitor={VISITOR}")
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    (OUT / f"harness-audio-{stamp}.json").write_text(json.dumps(
        {"base": BASE, "visitor": VISITOR, "scripted_voice": part_a,
         "results": results, "canon": canon}, indent=1))
    md = [f"# Narrator harness (audio on) — {stamp}",
          f"Visitor `{VISITOR}` against `{BASE}`. Voice route on every line.\n",
          "## Part A — scripted first-ten-minutes lines (via /speak)"]
    for a in part_a:
        md.append(f"- {a['id']}: **{a['voice_source']}** ({a['file']})")
    md.append("\n## Part B — the 14 exchanges (via /ask, voice on)")
    for r in results:
        md.append(f"## {r['n']}. {r['label']}  [{r['register']}"
                  + (f" · {r['persona']}" if r["persona"] else "") + "]")
        md.append(f"**Q:** {r['question']}\n")
        md.append(f"**A:** {r['answer']}\n")
        md.append(f"<sub>check {r['verdict']} ({r['detail']}) · "
                  f"voice {r['voice']['source']} ({r['voice'].get('file')})</sub>\n")
    (OUT / f"harness-audio-{stamp}.md").write_text("\n".join(md))
    (OUT / f"harness-audio-{stamp}-canon.json").write_text(json.dumps(canon, indent=1))

    fails = [r for r in results if r["verdict"] == "FAIL"]
    from collections import Counter
    routes = Counter([a["voice_source"] for a in part_a] +
                     [r["voice"]["source"] for r in results])
    print(f"\ntranscript saved to {OUT}/harness-audio-{stamp}.*")
    print(f"voice routes over {sum(routes.values())} lines: {dict(routes)}")
    print(f"canon entries: {len(canon['entries'])}; FAILs: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
