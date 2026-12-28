#!/usr/bin/env python3
"""Slant audit — the mechanical version of Duet R5 test D5.

D5 failed by hand: a blind marker found sensory colour in the narrator's
answers that appears nowhere on the receipts, and every receipt slant was
a canned atmosphere line that appears nowhere in the answers. The receipt's
slant list is the seat's self-declared list, not an audit of the prose.

This tool audits the prose. Given a harness transcript (the JSON written
by test_harness.py / run_harness_audio.py), for every exchange it:

  1. extracts sensory/atmospheric claims from the ANSWER text
     (deterministic phrase extraction over a sensory lexicon — hearing,
     smell, smoke/dust/air, light/sky/weather, ground-feel);
  2. diffs each extracted claim against (a) the receipt's declared
     slants and (b) the sources actually consulted for that answer —
     the context packs named in the receipt (context_packs.json) and,
     for period voices, the persona's knows / believes_wrongly lists
     (referee.json);
  3. reports (a) UNRECEIPTED sensory claims — in the answer, matched by
     neither a receipt slant nor a consulted source (the dangerous
     direction: colour a visitor reads that nothing carries), and
     (b) UNUSED receipt slants — declared on the receipt, never used in
     the answer (the noise direction: a log of colour nobody read).

Matching is token-overlap (stopword-stripped content tokens; a claim
matches a source/slant when the overlap coefficient
|A n B| / min(|A|, |B|) >= --threshold, default 0.5).

LIMITS, stated plainly: this is a tripwire, not a proof. The lexicon
misses sensory phrasing outside its word families (false negatives),
and perception-verb framing of sourced fact ("I can hear the firing"
where the source says firing is audible) can be flagged or cleared by
token overlap alone, with no understanding. A human still adjudicates
the flagged set; the tool's job is that the flagged set is now produced
by a machine, every run, instead of by a borrowed auditor once.

Usage:
  python3 slant_audit.py TRANSCRIPT.json [TRANSCRIPT.json ...]
  python3 slant_audit.py --run [--base URL]   # fresh harness run, then audit it
Options: --json OUT, --threshold F, --strict (exit 1 if any unreceipted)
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- lexicon
# Word families that mark a clause as sensory/atmospheric colour.
SENSORY_PATTERNS = [
    # hearing
    r"\b(?:i can hear|i hear|i could hear|can be heard|to be heard|hear the|heard the|sound of|sounds of|the sound|tramp of|creak|rumble|rattl\w+|clatter|echo\w*|thunder of|roar of|din of|crackl\w+|crash of|booming|the firing|musketry)\b",
    # smell / air on the body
    r"\b(?:smell of|smell|scent of|stings? (?:the|my) eyes|thick with|fills? the air|filled the air|lingers? in the air|hangs? (?:thick|heavy|low)|smoke hangs|air is thick|air shimmer\w*)\b",
    # smoke, dust, haze as atmosphere (not as a sourced event noun alone)
    r"\b(?:smoke (?:hangs|drifts|rolls|rises|hanging)|dust (?:hangs|drifts|rises|hanging)|haze|mist (?:hangs|drifts|rises))\b",
    # light, sky, weather, heat
    r"\b(?:sun (?:casts|beating|beats|is setting|sets|shines|sinks)|long shadows|casting long|paints? the sky|painting the sky|sky is|sky was|overcast|gray clouds|grey clouds|scattered clouds|clouds drift|dull light|summer heat|heat (?:makes|of the day)|the heat|warm from|red and gold)\b",
    # ground/body feel
    r"\b(?:beneath my (?:boots|feet)|beneath his (?:boots|feet)|hard and dry|soft with dirt|loose and rocky|firm (?:and dry|from)|hard and rocky|the ground beneath)\b",
]
SENSORY_RE = re.compile("|".join(f"(?:{p})" for p in SENSORY_PATTERNS), re.IGNORECASE)

STOP = set(
    "the a an of and or to in on at from with by is are was were it its this that "
    "i my me we our he she they his her their can could do does not no as be been "
    "have has had will would shall should there here than then so such into over "
    "under about across before after".split())


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z']+", text.lower()) if t not in STOP and len(t) > 2}


def overlap(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def matches(a: set[str], b: set[str], threshold: float) -> bool:
    """Overlap at/over threshold AND at least 2 shared content tokens
    (a single shared word — 'artillery' — must not receipt a claim)."""
    return len(a & b) >= min(2, len(a)) and overlap(a, b) >= threshold


def extract_claims(answer: str) -> list[str]:
    """Sensory claim phrases: sub-clauses of the answer that hit the lexicon."""
    claims = []
    sentences = re.split(r"(?<=[.!?])\s+", answer.strip())
    for sent in sentences:
        if not SENSORY_RE.search(sent):
            continue
        # split into sub-clauses so one long sentence yields its colour
        # phrases, not the whole sentence
        parts = re.split(r"[,;]|\s+and\s+(?=(?:i|the|a|it|there)\b)", sent)
        hits = [p.strip(" .") for p in parts if SENSORY_RE.search(p)]
        claims.extend(h if len(h) > 12 else sent.strip() for h in (hits or [sent.strip()]))
    # de-dup, keep order
    seen, out = set(), []
    for c in claims:
        k = c.lower()
        if k not in seen:
            seen.add(k)
            out.append(c)
    return out


# ---------------------------------------------------------------- sources
def load_sources() -> tuple[dict, dict]:
    packs = {}
    cp = HERE / "context_packs.json"
    if cp.exists():
        packs = {p["id"]: p["text"] for p in json.loads(cp.read_text())["packs"]}
    personas = {}
    rf = HERE / "referee.json"
    if rf.exists():
        for p in json.loads(rf.read_text())["personas"]:
            personas[p["id"]] = " ".join(p.get("knows", []) + p.get("believes_wrongly", []))
    return packs, personas


def audit_transcript(path: Path, threshold: float, packs: dict, personas: dict) -> dict:
    data = json.loads(path.read_text())
    results = data.get("results", [])
    exchanges = []
    tot = {"claims": 0, "receipted": 0, "source_backed": 0, "unreceipted": 0,
           "slants_declared": 0, "slants_unused": 0}
    for r in results:
        answer = r.get("answer", "")
        receipt = r.get("receipt", {}) or {}
        slants = [str(s) for s in receipt.get("slants", []) or []]
        consulted = [packs[pid] for pid in receipt.get("pack_ids", []) if pid in packs]
        if r.get("persona") in personas:
            consulted.append(personas[r["persona"]])
        consulted_tokens = [tokens(t) for t in consulted]
        slant_tokens = [tokens(s) for s in slants]
        answer_tokens = tokens(answer)

        claim_rows = []
        for c in extract_claims(answer):
            ct = tokens(c)
            best_slant = max((overlap(ct, st) for st in slant_tokens), default=0.0)
            best_src = max((overlap(ct, st) for st in consulted_tokens), default=0.0)
            ct_slant = [st for st in slant_tokens if matches(ct, st, threshold)]
            ct_src = [st for st in consulted_tokens if matches(ct, st, threshold)]
            if ct_slant:
                verdict = "receipted"
            elif ct_src:
                verdict = "source-backed"
            else:
                verdict = "UNRECEIPTED"
            claim_rows.append({"claim": c, "verdict": verdict,
                               "slant_overlap": round(best_slant, 2),
                               "source_overlap": round(best_src, 2)})
        unused = [s for s, st in zip(slants, slant_tokens)
                  if not matches(st, answer_tokens, threshold)]
        ex = {"n": r.get("n"), "label": r.get("label"), "register": r.get("register"),
              "persona": r.get("persona"), "claims": claim_rows,
              "slants_declared": slants, "slants_unused": unused}
        exchanges.append(ex)
        tot["claims"] += len(claim_rows)
        tot["receipted"] += sum(1 for c in claim_rows if c["verdict"] == "receipted")
        tot["source_backed"] += sum(1 for c in claim_rows if c["verdict"] == "source-backed")
        tot["unreceipted"] += sum(1 for c in claim_rows if c["verdict"] == "UNRECEIPTED")
        tot["slants_declared"] += len(slants)
        tot["slants_unused"] += len(unused)
    return {"transcript": path.name, "totals": tot, "exchanges": exchanges}


def render(report: dict) -> str:
    t = report["totals"]
    lines = [f"== {report['transcript']}",
             f"   sensory claims in answers: {t['claims']} "
             f"(receipted {t['receipted']}, source-backed {t['source_backed']}, "
             f"UNRECEIPTED {t['unreceipted']})",
             f"   receipt slants declared: {t['slants_declared']} "
             f"(never used in the answer: {t['slants_unused']})"]
    for ex in report["exchanges"]:
        for c in ex["claims"]:
            if c["verdict"] == "UNRECEIPTED":
                lines.append(f"   [UNRECEIPTED] ex.{ex['n']} ({ex['persona'] or ex['register']}): "
                             f"\"{c['claim']}\" (slant {c['slant_overlap']}, source {c['source_overlap']})")
        for s in ex["slants_unused"]:
            lines.append(f"   [UNUSED SLANT] ex.{ex['n']} ({ex['persona'] or ex['register']}): \"{s}\"")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Mechanical D5 slant audit")
    ap.add_argument("transcripts", nargs="*", type=Path)
    ap.add_argument("--run", action="store_true",
                    help="run test_harness.py first, then audit its new transcript")
    ap.add_argument("--base", default="http://127.0.0.1:8101")
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 when any unreceipted claim is found")
    args = ap.parse_args(argv)

    paths = list(args.transcripts)
    if args.run:
        before = set((HERE / "transcripts").glob("harness-*.json"))
        subprocess.run([sys.executable, str(HERE / "test_harness.py"), args.base],
                       check=False)
        after = sorted((HERE / "transcripts").glob("harness-*.json"))
        new = [p for p in after if p not in before and "canon" not in p.name]
        if new:
            paths.append(new[-1])
    if not paths:
        ap.error("give at least one transcript (or --run)")

    packs, personas = load_sources()
    reports = [audit_transcript(p, args.threshold, packs, personas) for p in paths]
    for rep in reports:
        print(render(rep))
    grand = {k: sum(r["totals"][k] for r in reports) for k in reports[0]["totals"]}
    print(f"== TOTAL across {len(reports)} transcript(s): {grand}")
    if args.json:
        args.json.write_text(json.dumps(
            {"totals": grand, "reports": reports}, indent=1))
        print(f"json written to {args.json}")
    return 1 if (args.strict and grand["unreceipted"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
