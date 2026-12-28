#!/usr/bin/env python3
"""Server-side speech-to-text for the Gettysburg Narrator (APPLICATION.md
6.2 local route, 10.11 voice-to-voice station).

transcribe(raw_bytes, suffix) -> receipt dict:
  converts the browser's clip (webm/opus, mp4/aac, wav, ogg) to 16 kHz
  mono WAV with ffmpeg, then hands it to a persistent faster-whisper
  worker (stt_worker.py, voxlock-ab venv, local base model). The
  worker stays loaded between calls, so the per-call cost is the
  transcription, not the model load. Receipts carry per-leg timing so
  the station page can show the round trip honestly.

ElevenLabs STT is the mana route (6.2) and is NOT wired here: the
key lives in the VM vault, and this box never holds it — the same
reason voice.py's TTS bridge exists. If a bridge /stt appears, this
module gains a first route the way voice.py did; until then the
local route is the route, and it is proven technology on this fleet
(Radio Room v1: faster-whisper base, 0.13 s warm for 5 s of speech).
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("NARRATOR_DATA", str(HERE / "data"))) / "stt"
WORKER_PY = os.environ.get(
    "NARRATOR_STT_PYTHON",
    str(Path.home() / "voxlock-ab" / ".venv" / "bin" / "python"))
WORKER = HERE / "stt_worker.py"

_lock = threading.Lock()
_proc: subprocess.Popen | None = None
_banner: dict = {}


def _ensure_worker() -> None:
    global _proc, _banner
    if _proc is not None and _proc.poll() is None:
        return
    _proc = subprocess.Popen(
        [WORKER_PY, str(WORKER)], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, text=True)
    _banner = json.loads(_proc.stdout.readline())


def transcribe(raw: bytes, suffix: str = ".webm") -> dict:
    """One push-to-talk clip in, a transcript + timing receipt out."""
    t0 = time.time()
    DATA.mkdir(parents=True, exist_ok=True)
    stem = f"clip-{uuid.uuid4().hex[:10]}"
    raw_p = DATA / f"{stem}{suffix}"
    wav_p = DATA / f"{stem}.16k.wav"
    raw_p.write_bytes(raw)
    try:
        c0 = time.time()
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_p),
             "-ar", "16000", "-ac", "1", str(wav_p)],
            check=True, timeout=60)
        convert_ms = round((time.time() - c0) * 1000)
        with _lock:  # the worker is a single pipe; serialise honestly
            _ensure_worker()
            _proc.stdin.write(str(wav_p) + "\n")
            _proc.stdin.flush()
            out = json.loads(_proc.stdout.readline())
        out["convert_ms"] = convert_ms
        out["bytes"] = len(raw)
        out["total_ms"] = round((time.time() - t0) * 1000)
        out["worker"] = _banner
        return out
    finally:
        raw_p.unlink(missing_ok=True)
        wav_p.unlink(missing_ok=True)
