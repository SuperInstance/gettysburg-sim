#!/usr/bin/env python3
"""Pluggable voice for the Gettysburg Narrator (APPLICATION.md 4.4, 6.2).

speak(text, register) resolves a spoken rendering in this order:

  1. ASSET  — the pre-rendered ElevenLabs pack in narrator/assets/
     (manifest.json). A line whose recorded text matches the requested
     text exactly (after normalisation) is served from the pack: the
     heavy math was done once, at build time, on the vault side; the
     station only plays back. This is the placement rule (10.9).
  2. BRIDGE — the VM-hosted ElevenLabs bridge (NARRATOR_TTS_BRIDGE,
     default http://127.0.0.1:8899, an SSH remote-forward to the Muse
     VM, where the key lives in the Secure Vault and is exchanged by
     the credential surrogate). The Thor never holds the key. Every
     bridge call is a logged mana spend on the bridge side.
  3. PIPER  — local Piper on this box (Radio Room venv + voices):
     ryan-medium for the period register, lessac-medium for the docent.
     Electricity only; the automatic fallback when the bridge is down.
  4. NONE   — text only. Never an error: voice is a register, not a gate.

Every resolution returns a receipt dict; rendered files land in
data/voice/ and are served by service.py at /voice/<file>. Asset files
are served from assets/ under the same route.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT_DIR = Path(os.environ.get("NARRATOR_DATA", str(HERE / "data"))) / "voice"
BRIDGE = os.environ.get("NARRATOR_TTS_BRIDGE", "http://127.0.0.1:8899")
PIPER_BIN = Path.home() / "radio-room-thor" / ".venv" / "bin" / "piper"
PIPER_VOICES = {
    "period": Path.home() / "radio-room-thor" / "voices" / "en_US-ryan-medium.onnx",
    "docent": Path.home() / "radio-room-thor" / "voices" / "en_US-lessac-medium.onnx",
}


def _norm(text: str) -> str:
    t = text.lower()
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("—", "-").replace("–", "-")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _asset_index() -> dict:
    idx = {}
    manifest = ASSETS / "manifest.json"
    if manifest.exists():
        for line in json.loads(manifest.read_text(encoding="utf-8"))["lines"]:
            idx[_norm(line["text"])] = line
    return idx


ASSET_INDEX = _asset_index()


def _via_bridge(text: str, register: str) -> bytes:
    body = json.dumps({"text": text, "register": register}).encode()
    req = urllib.request.Request(BRIDGE + "/tts", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def _via_piper(text: str, register: str, out: Path) -> None:
    model = PIPER_VOICES.get(register, PIPER_VOICES["docent"])
    subprocess.run([str(PIPER_BIN), "--model", str(model),
                    "--output_file", str(out)],
                   input=text.encode(), check=True, timeout=120,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def speak(text: str, register: str = "docent") -> dict:
    """Resolve one spoken line. Returns a voice receipt."""
    t0 = time.time()
    base = {"register": register, "chars": len(text)}

    hit = ASSET_INDEX.get(_norm(text))
    if hit:
        return {**base, "source": "asset", "file": hit["file"],
                "url": f"/voice/{hit['file']}", "voice": hit["voice_name"],
                "ms": round((time.time() - t0) * 1000)}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(_norm(text).encode()).hexdigest()[:12]

    try:
        audio = _via_bridge(text, register)
        name = f"bridge-{register}-{digest}.mp3"
        (OUT_DIR / name).write_bytes(audio)
        return {**base, "source": "bridge", "file": name,
                "url": f"/voice/{name}", "voice": "elevenlabs-bridge",
                "ms": round((time.time() - t0) * 1000)}
    except Exception as e:
        bridge_error = str(e)[:120]

    if PIPER_BIN.exists():
        name = f"piper-{register}-{digest}.wav"
        try:
            _via_piper(text, register, OUT_DIR / name)
            return {**base, "source": "piper", "file": name,
                    "url": f"/voice/{name}", "voice": "piper-local",
                    "bridge_error": bridge_error,
                    "ms": round((time.time() - t0) * 1000)}
        except Exception as e:
            return {**base, "source": "none", "bridge_error": bridge_error,
                    "piper_error": str(e)[:120],
                    "ms": round((time.time() - t0) * 1000)}
    return {**base, "source": "none", "bridge_error": bridge_error,
            "ms": round((time.time() - t0) * 1000)}


def resolve_file(name: str) -> Path | None:
    """Map a /voice/<file> name to a path in assets/ or data/voice/."""
    if "/" in name or ".." in name:
        return None
    for d in (ASSETS, OUT_DIR):
        p = d / name
        if p.exists():
            return p
    return None
