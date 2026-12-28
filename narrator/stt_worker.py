#!/usr/bin/env python3
"""Persistent faster-whisper worker for the narrator's /listen endpoint.

Runs under the voxlock-ab venv python (the fleet's proven faster-whisper
install) with the local base model — no download, no key. Protocol:
one WAV path per line on stdin, one JSON object per line on stdout.
First stdout line is the readiness banner. CPU int8 by default: the
base model on short push-to-talk clips is fast enough on the Thor's
14 Neoverse cores, and CPU keeps it off the contended GPU (placement
by contention, APPLICATION.md 6.2). Set NARRATOR_STT_DEVICE=cuda to
try the GPU.
"""
import json
import os
import sys
import time
import wave

import numpy as np


def read_wav(path):
    """Decode a 16 kHz mono 16-bit WAV (all stt.py ever hands us) to
    float32 samples. We pass an array, not a path, to faster-whisper:
    the voxlock venv's PyAV rejects the metadata_errors kwarg its
    faster-whisper passes when decoding from a file (found live,
    2026-12-27 — the array route is also what voxlock itself uses)."""
    with wave.open(path, "rb") as w:
        frames = w.readframes(w.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

MODEL = os.environ.get(
    "NARRATOR_STT_MODEL",
    os.path.expanduser("~/voxlock-ab/models/faster-whisper-base"))
DEVICE = os.environ.get("NARRATOR_STT_DEVICE", "cpu")


def main():
    from faster_whisper import WhisperModel
    if DEVICE == "cuda":
        model = WhisperModel(MODEL, device="cuda", compute_type="float16")
        compute = "float16"
    else:
        model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=12)
        compute = "int8"
    print(json.dumps({"ready": True, "device": DEVICE, "compute": compute,
                      "model": MODEL}), flush=True)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        t0 = time.time()
        try:
            segments, _info = model.transcribe(
                read_wav(line), language="en", beam_size=1, vad_filter=True)
            text = "".join(s.text for s in segments).strip()
            out = {"text": text, "device": DEVICE}
        except Exception as e:  # never kill the worker on one bad clip
            out = {"error": str(e)[:200], "device": DEVICE}
        out["ms"] = round((time.time() - t0) * 1000)
        print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
