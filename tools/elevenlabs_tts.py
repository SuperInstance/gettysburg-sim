#!/usr/bin/env python3
"""Standalone smoke test for the direct ElevenLabs path in voice_elevenlabs.py.

This is the Thor-side counterpart to the old bridge: it speaks a line straight
through the ElevenLabs API using the pack's two voices, exactly the code path
added to voice_elevenlabs.py. The API key is read from the environment only —
never from a file, never from argv, never printed.

Run (key from ~/.secrets/elevenlabs.env, value never shown):

    set -a; . ~/.secrets/elevenlabs.env; set +a
    python3 tools/elevenlabs_tts.py "Four score and seven years ago" docent
    python3 tools/elevenlabs_tts.py "..." period
    python3 tools/elevenlabs_tts.py --probe

The rendered mp3 lands in $NARRATOR_DATA/voice (default narrator/data/voice);
set NARRATOR_DATA to isolate the write. Prints a voice receipt, never the key.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "narrator"))
import voice_elevenlabs as voice  # noqa: E402


def probe() -> int:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        print("ELEVENLABS_API_KEY not set in the environment (it never comes from a file here).")
        return 1
    req = urllib.request.Request("https://api.elevenlabs.io/v1/voices",
                                 headers={"xi-api-key": key})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    ms = round((time.time() - t0) * 1000)
    voices = data.get("voices", [])
    print(f"key ok — {len(voices)} voices listed in {ms} ms")
    for v in voices:
        print(f"  {v.get('voice_id')}  {v.get('name')}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("text", nargs="?")
    ap.add_argument("register", nargs="?", default="docent", choices=["docent", "period"])
    ap.add_argument("--probe", action="store_true", help="list voices / check the key")
    a = ap.parse_args()
    if a.probe:
        return probe()
    if not a.text:
        ap.error("text is required (or pass --probe)")
    rcpt = voice.speak(a.text, a.register)
    print(json.dumps(rcpt, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
