#!/usr/bin/env python3
"""Gettysburg Narrator — the Thor-side storytelling seat for gettysburg-sim.

Implements APPLICATION.md section 4 (the Narrator), section 5 (pluggable
minds), section 10.1 (spectator chat), section 10.4 (the personal canon),
section 10.6 (double-entry: the canon is the visitor's side of the book,
the session tape is the world's side) and section 10.7 (offers pitched at
the canon's edge).

Design rules, enforced in code rather than hoped for in prompts:
  * Every factual claim the Narrator makes in the docent register must
    cite a context pack; packs are curated from the research report and
    carry their sources. Claims the seat returns without a valid pack
    citation are flagged UNCITED in the receipt, never silently passed.
  * Period voice is bounded by the information referee (referee.json):
    the persona receives only what it could know at the battle-clock,
    plus its documented false beliefs, labelled to the seat as beliefs.
    Packs whose period_knowable_from is later than the clock (or null)
    are never shown to a period voice.
  * Slants (colour into the record's silences) are legal only in period
    voice, only for sensory detail grounded in what the persona was
    actually given (its knows/believes, its viewshed, its packs), and
    are logged on the tape. The log is not trusted: slant_audit.py
    mechanically diffs answer prose against receipts + consulted
    sources every run (Duet R5 test D5, docs/SLANT-AUDIT.md).
  * The canon is read before every answer and written after it. Topics
    already in the canon are passed as KNOWN so the seat does not
    re-teach them; the receipt records reteach_avoided per topic.
  * Every call returns a receipt (section 5.1): role, seat, model,
    latency, cost (local seats: $0), context-pack hash. The receipt is
    written to the session tape.

Seats: Thor local models only in this lane. The primary seat is the
Qwen3-Coder-30B llama.cpp server on :8001. If it is unreachable, a
deterministic scripted fallback composes answers directly from the
packs (fully offline, fully honest about what it is) so the harness
and the application never hard-depend on one process.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import struct
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA_DIR = Path(os.environ.get("NARRATOR_DATA", str(HERE / "data")))
CANON_DIR = DATA_DIR / "canons"
TAPE_DIR = DATA_DIR / "tapes"

SEAT_URL = os.environ.get("NARRATOR_SEAT_URL", "http://127.0.0.1:8001/v1/chat/completions")
SEAT_MODEL = os.environ.get("NARRATOR_SEAT_MODEL", "Qwen3-Coder-30B-A3B-Instruct")

# ---------------------------------------------------------------- packs

def load_packs() -> list[dict]:
    with open(HERE / "context_packs.json", encoding="utf-8") as f:
        return json.load(f)["packs"]


def load_referee() -> dict:
    with open(HERE / "referee.json", encoding="utf-8") as f:
        return json.load(f)


PACKS = load_packs()
PACK_BY_ID = {p["id"]: p for p in PACKS}
REFEREE = load_referee()
PERSONAS = {p["id"]: p for p in REFEREE["personas"]}

STOPWORDS = set(
    "what is the a an of on in at to and or do does did was were are how why when where who which tell me about".split()
)


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9']+", text.lower()) if t not in STOPWORDS and len(t) > 2}


def select_packs(question: str, limit: int = 3) -> list[dict]:
    """Keyword/tile match of the question against pack topics, titles, text."""
    q = _tokens(question)
    scored = []
    for p in PACKS:
        score = 0
        for topic in p["topics"]:
            parts = set(topic.split("-"))
            if parts & q:
                score += 3 * len(parts & q)
            if topic.replace("-", " ") in question.lower():
                score += 4
        title_hits = len(_tokens(p["title"]) & q)
        text_hits = len(_tokens(p["text"]) & q)
        score += title_hits * 2 + min(text_hits, 4)
        if score:
            scored.append((score, p))
    scored.sort(key=lambda s: -s[0])
    return [p for _, p in scored[:limit]]


def clock_le(a: str | None, b: str) -> bool:
    """True if battle-clock a <= b (ISO strings compare correctly)."""
    return a is not None and a <= b


# ---------------------------------------------------------------- canon

def canon_path(visitor: str) -> Path:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", visitor)
    return CANON_DIR / f"{safe}.json"


def load_canon(visitor: str) -> dict:
    p = canon_path(visitor)
    if p.exists():
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {
        "visitor": visitor,
        "kind": "gettysburg-canon/v1",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "entries": [],
        "offers": [],
    }


def save_canon(canon: dict) -> None:
    CANON_DIR.mkdir(parents=True, exist_ok=True)
    with open(canon_path(canon["visitor"]), "w", encoding="utf-8") as f:
        json.dump(canon, f, indent=1)


def canon_topics(canon: dict) -> set[str]:
    topics: set[str] = set()
    for e in canon["entries"]:
        topics.update(e.get("topics", []))
    return topics


# Sector adjacency for tutor offers: sector -> neighbouring sectors at the
# canon's edge (APPLICATION.md 10.7: pitched just past what the canon holds).
SECTORS = [
    ("little-round-top", "Little Round Top", ["vincent", "little-round-top", "20th-maine", "chamberlain", "warren"]),
    ("peach-orchard", "the Peach Orchard", ["peach-orchard", "sickles"]),
    ("devils-den", "Devil's Den", ["devils-den", "plum-run"]),
    ("cemetery-hill", "Cemetery Hill", ["cemetery-hill", "ewell"]),
    ("cemetery-ridge", "Cemetery Ridge", ["cemetery-ridge", "cannonade", "picketts-charge", "the-angle"]),
    ("armies", "the two armies themselves", ["strengths", "numbers", "casualties"]),
    ("doctrine", "how armies of 1863 actually moved and shot", ["march-rates", "artillery", "ranges", "movement"]),
    ("record-limits", "what the record itself cannot tell us", ["unknowns", "limits"]),
]


def edge_offer(canon: dict) -> dict | None:
    """One invitation at the canon's edge, or None if the canon touches all."""
    known = canon_topics(canon)
    declined = {o["sector"] for o in canon.get("offers", []) if o.get("response") == "declined"}
    for sector, label, topics in SECTORS:
        if sector in declined:
            continue
        if not (set(topics) & known):
            return {"sector": sector, "label": label,
                    "text": f"If you'd like, we could turn next to {label} — it borders what you already hold."}
    return None


# ---------------------------------------------------------------- referee

class Terrain:
    """The sim's own DEM (data/heights.bin, float32 LE, rows N->S)."""

    def __init__(self):
        meta = json.loads((REPO / "data" / "meta.json").read_text())
        self.nx, self.nz = meta["nx"], meta["nz"]
        self.sx, self.sz = meta["grid_spacing_x_m"], meta["grid_spacing_z_m"]
        raw = (REPO / "data" / "heights.bin").read_bytes()
        self.h = struct.unpack(f"<{self.nx * self.nz}f", raw)
        self.features = {f["name"]: f for f in meta["features"]}

    def height(self, x: float, z: float) -> float:
        i = min(max(int(x / self.sx), 0), self.nx - 1)
        j = min(max(int(z / self.sz), 0), self.nz - 1)
        return self.h[j * self.nx + i]

    def los(self, ax: float, az: float, bx: float, bz: float,
            eye_m: float = 1.7, target_m: float = 1.7) -> dict:
        """Line of sight over the DEM between two points in the sim plane."""
        dist = math.hypot(bx - ax, bz - az)
        ha, hb = self.height(ax, az) + eye_m, self.height(bx, bz) + target_m
        steps = max(int(dist / 20), 2)
        blocked_at = None
        for s in range(1, steps):
            t = s / steps
            ground = self.height(ax + (bx - ax) * t, az + (bz - az) * t)
            sight = ha + (hb - ha) * t
            if ground > sight + 0.5:  # half-metre tolerance for DEM posting
                blocked_at = int(dist * t)
                break
        return {"visible": blocked_at is None, "distance_m": round(dist),
                "blocked_at_m": blocked_at}


_TERRAIN: Terrain | None = None


def terrain() -> Terrain:
    global _TERRAIN
    if _TERRAIN is None:
        _TERRAIN = Terrain()
    return _TERRAIN


def referee_report(persona_id: str) -> dict:
    """What this headquarters/persona could see and know at its clock."""
    p = PERSONAS[persona_id]
    t = terrain()
    views = {}
    for name, f in t.features.items():
        views[name] = t.los(p["x_m"], p["z_m"], f["x_m"], f["z_m"])
    return {
        "persona": p["id"], "name": p["name"], "place": p["place"],
        "clock": p["clock"],
        "can_see": sorted([n for n, v in views.items() if v["visible"]]),
        "cannot_see": sorted([n for n, v in views.items() if not v["visible"]]),
        "viewshed_detail": views,
        "knows": p["knows"], "knows_not": p["knows_not"],
        "believes_wrongly": p["believes_wrongly"],
        "courier_minutes": courier_table(p),
    }


def courier_table(from_persona: dict) -> dict:
    c = REFEREE["courier"]
    out = {}
    for q in REFEREE["personas"]:
        if q["id"] == from_persona["id"]:
            continue
        straight = math.hypot(q["x_m"] - from_persona["x_m"], q["z_m"] - from_persona["z_m"])
        road_km = straight * c["road_factor"] / 1000.0
        minutes = road_km / c["speed_kmh"] * 60 + c["handling_min"]
        out[q["id"]] = {"straight_m": round(straight), "courier_minutes": round(minutes)}
    return out


def courier_between(a_id: str, b_id: str) -> dict:
    a, b = PERSONAS[a_id], PERSONAS[b_id]
    c = REFEREE["courier"]
    straight = math.hypot(b["x_m"] - a["x_m"], b["z_m"] - a["z_m"])
    road_km = straight * c["road_factor"] / 1000.0
    minutes = road_km / c["speed_kmh"] * 60 + c["handling_min"]
    return {"from": a_id, "to": b_id, "straight_m": round(straight),
            "road_km": round(road_km, 2), "courier_minutes": round(minutes),
            "model": c["model"]}


# ---------------------------------------------------------------- minds
# Pluggable-minds interface (APPLICATION.md 5.1): a role, a context pack,
# a declared budget, and a receipt. Local seats fill every role in this lane.

class MindResult:
    def __init__(self, text: str, receipt: dict):
        self.text, self.receipt = text, receipt


def call_seat(messages: list[dict], max_tokens: int = 700) -> MindResult:
    body = json.dumps({
        "model": SEAT_MODEL, "messages": messages,
        "max_tokens": max_tokens, "temperature": 0.3,
    }).encode()
    req = urllib.request.Request(SEAT_URL, data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        payload = json.loads(r.read())
    latency = round((time.time() - t0) * 1000)
    usage = payload.get("usage", {})
    return MindResult(payload["choices"][0]["message"]["content"].strip(), {
        "seat": "thor-local", "model": SEAT_MODEL, "cost_usd": 0.0,
        "latency_ms": latency,
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
    })


def scripted_answer(register: str, packs: list[dict], persona: dict | None,
                    known_topics: set[str]) -> MindResult:
    """Deterministic offline fallback: compose from the packs, cite them."""
    t0 = time.time()
    lines = []
    if register == "period" and persona:
        lines.append(f"[{persona['short']}, {persona['place']}, {persona['clock'][5:]}]")
        for k in persona["knows"][:3]:
            lines.append(k + ".")
    for p in packs:
        lines.append(p["text"])
    text = "\n".join(lines)
    claims = [{"text": p["text"], "source_pack": p["id"]} for p in packs]
    receipt = {"seat": "scripted-fallback", "model": "context-packs (no model call)",
               "cost_usd": 0.0, "latency_ms": round((time.time() - t0) * 1000),
               "prompt_tokens": None, "completion_tokens": None}
    return MindResult(json.dumps({"answer": text, "claims": claims,
                                  "slants": [], "topics": []}), receipt)


# ---------------------------------------------------------------- narrator

SYSTEM_DOCENT = """You are the Docent of a historically rigorous Gettysburg simulation: the out-of-character narrator who cites sources, gives ranges, and says "the record does not say" when it does not. Rules:
- Use ONLY the facts in the CONTEXT PACKS below. Never invent numbers, times, names, or quotations.
- If the packs do not answer the question, say plainly that the record provided does not cover it, and name what is unknown.
- Where a pack gives a range or a dispute, present the range or the dispute, never a single verdict.
- If a topic is listed under ALREADY IN THE VISITOR'S CANON, do not re-teach it: refer to it in at most one short clause ("as your canon already holds, ...") and spend the answer on what borders it. If the question is wholly about an already-known topic, answer in at most two sentences: a brief confirmation, then the adjacent depth you can add.
- Answer in plain, unadorned prose. No preamble, no self-reference as a model.
- In "claims", every factual claim in your answer must appear, and "source_pack" must be copied EXACTLY from one of the [PACK ...] headers above (for example "terrain-little-round-top"). A claim with any other source_pack value is discarded as uncited.
Return ONLY a JSON object: {"answer": "...", "claims": [{"text": "<one factual claim from your answer>", "source_pack": "<exact pack id>"}], "slants": [], "topics": ["<topic strings from the packs you used>"]}"""

SYSTEM_PERIOD = """You are role-playing a named participant in the Battle of Gettysburg, speaking from inside 1863 at a stated moment. Rules:
- You know ONLY what is listed under YOU KNOW. You also hold the beliefs under YOU BELIEVE (some are wrong; you do not know which). You must never use, hint at, or confirm anything under YOU DO NOT KNOW, anything from packs dated after your moment, or anything from after your moment at all.
- If asked about the future, about events elsewhere you cannot see, or about outcomes, refuse in character: a man of 1863 cannot know, and must say so in his own words (for example, "No man can say", "That is beyond my knowing").
- Speak in the first person, plainly, as the man. No modern vocabulary of analysis, no mention of sources, records, simulations, or models.
- Sensory colour is permitted ONLY where it restates something already in YOU KNOW, in FROM YOUR GROUND YOU CAN SEE, or in the permitted packs (for example, if your knowledge says firing is growing to the west, you may say you hear it). Invent no new weather, sounds, smells, light or ground-feel beyond those; facts may not be coloured.
- Every piece of sensory colour you actually use in the answer must be listed under "slants", copied from the answer's own words. Never list colour you did not use: the slant list is audited mechanically against the answer text (slant_audit.py), and colour in the answer that no consulted source carries is a defect — as is a declared slant nobody reads.
Return ONLY a JSON object: {"answer": "...", "claims": [], "slants": ["<each piece of sensory colour you added>"], "topics": []}"""


def build_context(register: str, question: str, packs: list[dict],
                  persona: dict | None, canon: dict) -> tuple[list[dict], dict]:
    known = canon_topics(canon)
    pack_block = "\n\n".join(
        f"[PACK {p['id']}] ({p['source']})\n{p['text']}" for p in packs)
    meta = {"pack_ids": [p["id"] for p in packs],
            "context_hash": hashlib.sha256(pack_block.encode()).hexdigest()[:16]}
    if register == "period":
        ref = referee_report(persona["id"])
        vis = ", ".join(ref["can_see"]) or "little beyond your own ground"
        blocked = ", ".join(ref["cannot_see"]) or "nothing named"
        user = (
            f"YOU ARE: {persona['name']}, at {persona['place']}. "
            f"The moment is {persona['clock']}.\n"
            f"YOU KNOW:\n- " + "\n- ".join(persona["knows"]) +
            ("\nYOU BELIEVE (hold these as your facts):\n- " +
             "\n- ".join(persona["believes_wrongly"]) if persona["believes_wrongly"] else "") +
            f"\nYOU DO NOT KNOW (never use these):\n- " + "\n- ".join(persona["knows_not"]) +
            f"\nFROM YOUR GROUND YOU CAN SEE: {vis}.\nTHE GROUND HIDES FROM YOU: {blocked}.\n"
            f"CONTEXT PACKS PERMITTED TO YOU (all dated no later than your moment):\n{pack_block}\n\n"
            f"THE VISITOR ASKS: {question}")
        return [{"role": "system", "content": SYSTEM_PERIOD},
                {"role": "user", "content": user}], meta
    known_list = sorted(known) or ["(nothing yet)"]
    user = (
        f"CONTEXT PACKS:\n{pack_block}\n\n"
        f"ALREADY IN THE VISITOR'S CANON (do not re-teach): {', '.join(known_list)}\n\n"
        f"THE VISITOR ASKS: {question}")
    return [{"role": "system", "content": SYSTEM_DOCENT},
            {"role": "user", "content": user}], meta


def parse_seat_json(raw: str) -> dict:
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
    return {"answer": raw, "claims": [], "slants": [], "topics": []}


def ask(visitor: str, question: str, register: str = "docent",
        persona_id: str | None = None, clock: str | None = None) -> dict:
    """One narrator exchange: canon read -> referee -> seat -> canon write + tape."""
    canon = load_canon(visitor)
    known_before = canon_topics(canon)
    persona = PERSONAS.get(persona_id) if persona_id else None
    if register == "period" and persona is None:
        raise ValueError("period register requires a persona_id")
    eff_clock = clock or (persona["clock"] if persona else "1863-07-03T23:59")

    packs = select_packs(question)
    if register == "period":
        packs = [p for p in packs if clock_le(p["period_knowable_from"], eff_clock)]
    messages, meta = build_context(register, question, packs, persona, canon)

    try:
        result = call_seat(messages)
    except Exception as e:  # seat unreachable: honest scripted fallback
        result = scripted_answer(register, packs, persona, known_before)
        result.receipt["seat_error"] = str(e)[:120]
    parsed = parse_seat_json(result.text)
    answer = str(parsed.get("answer", result.text)).strip()

    # Validate docent claims against the packs actually provided.
    cited, uncited = [], 0
    raw_claims = parsed.get("claims", [])
    if not isinstance(raw_claims, list):
        raw_claims = []
    for c in raw_claims:
        if not isinstance(c, dict):
            uncited += 1
            continue
        pid = c.get("source_pack")
        if pid in meta["pack_ids"]:
            cited.append({"text": c.get("text", ""), "source_pack": pid,
                          "source": PACK_BY_ID[pid]["source"]})
        else:
            uncited += 1
    # Canon bookkeeping is deterministic, not seat-reported: an exchange
    # covers the topics of the packs it was answered from.
    topics_used = {t for p in packs for t in p["topics"]}
    reteach_avoided = sorted(topics_used & known_before)

    offer = edge_offer(canon)
    entry = {
        "seq": len(canon["entries"]) + 1,
        "kind": "asked",
        "register": register,
        "persona": persona_id,
        "battle_clock": eff_clock,
        "question": question,
        "topics": sorted(topics_used),
        "tiles": sorted({p["tile"] for p in packs}),
        "provenance": {"packs": meta["pack_ids"],
                       "sources": sorted({PACK_BY_ID[i]["source"] for i in meta["pack_ids"]})},
        "confidence": "record" if cited or register == "period" else "uncited",
        "wall_time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    canon["entries"].append(entry)
    if offer:
        canon["offers"].append({"sector": offer["sector"], "text": offer["text"],
                                "response": "open", "after_seq": entry["seq"]})
    save_canon(canon)

    slants = parsed.get("slants", [])
    if not isinstance(slants, list):
        slants = [str(slants)]
    receipt = {**result.receipt, "role": "narrator", "register": register,
               "context_hash": meta["context_hash"], "pack_ids": meta["pack_ids"],
               "claims_cited": len(cited), "claims_uncited": uncited,
               "slants": slants,
               "reteach_avoided": reteach_avoided}
    tape_line = {"visitor": visitor, "seq": entry["seq"], "question": question,
                 "answer": answer, "receipt": receipt}
    TAPE_DIR.mkdir(parents=True, exist_ok=True)
    with open(TAPE_DIR / f"{re.sub(r'[^a-zA-Z0-9_-]', '_', visitor)}.jsonl", "a",
              encoding="utf-8") as f:
        f.write(json.dumps(tape_line) + "\n")

    return {"visitor": visitor, "register": register, "persona": persona_id,
            "battle_clock": eff_clock, "answer": answer, "claims": cited,
            "receipt": receipt, "offer": offer,
            "canon": {"entries": len(canon["entries"]),
                      "topics_known": sorted(canon_topics(canon))}}


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Gettysburg Narrator CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask")
    a.add_argument("question")
    a.add_argument("--visitor", default="cli-visitor")
    a.add_argument("--register", choices=["docent", "period"], default="docent")
    a.add_argument("--persona")
    r = sub.add_parser("referee")
    r.add_argument("persona")
    c = sub.add_parser("courier")
    c.add_argument("from_persona"); c.add_argument("to_persona")
    k = sub.add_parser("canon")
    k.add_argument("visitor")
    args = ap.parse_args(argv)
    if args.cmd == "ask":
        out = ask(args.visitor, args.question, args.register, args.persona)
    elif args.cmd == "referee":
        out = referee_report(args.persona)
    elif args.cmd == "courier":
        out = courier_between(args.from_persona, args.to_persona)
    else:
        out = load_canon(args.visitor)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
