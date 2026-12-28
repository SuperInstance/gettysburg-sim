#!/usr/bin/env python3
"""Gettysburg Narrator service — HTTP front door for the Godot application
and for humans. Stdlib only. Default port 8101 (NARRATOR_PORT).

  GET  /                 the plain web test harness (one page, no build)
  GET  /health           {"status": "ok", "seat": ...}
  POST /ask              {"visitor", "question", "register": "docent"|"period",
                          "persona": <persona id, required for period>,
                          "voice": true (optional)}
                         -> the narrator.ask result, receipt included;
                            with "voice", a voice receipt (voice.py:
                            asset -> bridge -> piper -> none)
  POST /speak            {"text", "register"} -> a voice receipt
  POST /listen           raw audio body (webm/mp4/wav/ogg); query params
                         visitor, register, persona -> voice-to-voice:
                         STT (stt.py) -> narrator.ask -> voice.speak,
                         with per-leg timings (APPLICATION.md 10.11)
  GET  /talk             the fullscreen voice station page (talk_page.py)
  GET  /manifest.webmanifest, /sw.js, /icon.svg   the PWA shell
  GET  /voice/<file>     spoken audio (assets/ pack or data/voice/)
  GET  /referee?persona=<id>     the information referee's report for a persona
  GET  /courier?from=<id>&to=<id>
  GET  /canon?visitor=<id>       the visitor's canon file
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrator  # noqa: E402
import voice  # noqa: E402
import stt  # noqa: E402
import talk_page  # noqa: E402

PORT = int(os.environ.get("NARRATOR_PORT", "8101"))

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Gettysburg Narrator — test harness</title>
<style>body{font-family:Georgia,serif;max-width:44em;margin:2em auto;padding:0 1em;background:#f4efe4;color:#222}
#log div{margin:.8em 0;padding:.6em .8em;border-radius:6px}
.q{background:#e3dcc8}.a{background:#fff;border:1px solid #cbb}
small{color:#666}select,input,button,textarea{font:inherit}
textarea{width:100%}</style></head><body>
<h1>The Narrator of Gettysburg</h1>
<p><small>A test harness for the Thor-side narrator service. Docent cites the
record; period voices know only what their moment allows. Your canon grows
with every question.</small></p>
<label>Visitor <input id="visitor" value="web-visitor"></label>
<label>Register <select id="register"><option>docent</option><option>period</option></select></label>
<label>Persona <select id="persona">
<option value="">—</option><option value="warren-lrt">Warren at Little Round Top, Jul 2 15:45</option>
<option value="lee-seminary">Lee at Seminary Ridge HQ, Jul 2 15:30</option>
<option value="private-devils-den">A private at Devil's Den, Jul 2 16:00</option>
<option value="meade-leister">Meade at the Leister house, Jul 3 12:30</option></select></label>
<textarea id="q" rows="3" placeholder="Ask about the ground, the armies, the hour..."></textarea>
<button onclick="ask()">Ask</button>
<div id="log"></div>
<script>
async function ask(){
  const body={visitor:visitor.value,question:q.value,register:register.value,persona:persona.value||null};
  log.insertAdjacentHTML('afterbegin','<div class="q"><b>You:</b> '+q.value+'</div>');
  const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const d=await r.json();
  let h='<div class="a"><b>'+(d.register==='period'?'Period voice':'Docent')+':</b> '+d.answer;
  if(d.claims&&d.claims.length)h+='<br><small>Sources: '+[...new Set(d.claims.map(c=>c.source))].join('; ')+'</small>';
  if(d.receipt)h+='<br><small>seat '+d.receipt.seat+' · '+d.receipt.latency_ms+' ms · cited '+d.receipt.claims_cited+' · uncited '+d.receipt.claims_uncited+' · slants logged: '+d.receipt.slants.length+'</small>';
  if(d.offer)h+='<br><i>'+d.offer.text+'</i>';
  h+='<br><small>Canon: '+d.canon.entries+' entries · '+d.canon.topics_known.length+' topics held</small></div>';
  log.insertAdjacentHTML('afterbegin',h); q.value='';
}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, indent=1).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        qs = parse_qs(u.query)
        try:
            if u.path == "/":
                body = PAGE.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/health":
                self._json({"status": "ok", "service": "gettysburg-narrator",
                            "seat_url": narrator.SEAT_URL, "seat_model": narrator.SEAT_MODEL})
            elif u.path == "/talk":
                body = talk_page.TALK_PAGE.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/manifest.webmanifest":
                body = talk_page.MANIFEST.encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/manifest+json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/sw.js":
                body = talk_page.SW.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/javascript")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/icon.svg":
                body = talk_page.ICON.encode()
                self.send_response(200)
                self.send_header("Content-Type", "image/svg+xml")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/referee":
                self._json(narrator.referee_report(qs["persona"][0]))
            elif u.path == "/courier":
                self._json(narrator.courier_between(qs["from"][0], qs["to"][0]))
            elif u.path == "/canon":
                self._json(narrator.load_canon(qs.get("visitor", ["web-visitor"])[0]))
            elif u.path.startswith("/voice/"):
                p = voice.resolve_file(u.path[len("/voice/"):])
                if p is None:
                    return self._json({"error": "not found"}, 404)
                body = p.read_bytes()
                ctype = "audio/mpeg" if p.suffix == ".mp3" else "audio/wav"
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._json({"error": "not found"}, 404)
        except Exception as e:
            self._json({"error": str(e)}, 400)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/listen":
            return self._listen(u)
        if u.path not in ("/ask", "/speak"):
            return self._json({"error": "not found"}, 404)
        try:
            n = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(n) or b"{}")
            if u.path == "/speak":
                return self._json(voice.speak(req["text"], req.get("register", "docent")))
            out = narrator.ask(req.get("visitor", "web-visitor"), req["question"],
                                req.get("register", "docent"), req.get("persona"))
            if req.get("voice"):
                out["voice"] = voice.speak(out["answer"], out["register"])
            self._json(out)
        except Exception as e:
            self._json({"error": str(e)}, 400)

    def _listen(self, u):
        """Voice-to-voice: one recorded clip -> transcript -> the
        Narrator's answer -> the spoken reply, per-leg timings
        included (APPLICATION.md 10.11)."""
        import time as _time
        try:
            qs = parse_qs(u.query)
            n = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(n)
            ctype = (self.headers.get("Content-Type") or "").lower()
            suffix = (".webm" if "webm" in ctype else
                      ".mp4" if "mp4" in ctype or "m4a" in ctype else
                      ".ogg" if "ogg" in ctype else
                      ".wav" if "wav" in ctype else ".webm")
            t0 = _time.time()
            heard = stt.transcribe(raw, suffix)
            if heard.get("error"):
                return self._json({"error": "stt: " + heard["error"],
                                   "stt": heard}, 400)
            transcript = heard["text"]
            a0 = _time.time()
            out = narrator.ask(qs.get("visitor", ["talk-visitor"])[0],
                               transcript,
                               qs.get("register", ["docent"])[0],
                               (qs.get("persona", [None])[0] or None))
            narrator_ms = round((_time.time() - a0) * 1000)
            v0 = _time.time()
            out["voice"] = voice.speak(out["answer"], out["register"])
            voice_ms = round((_time.time() - v0) * 1000)
            out["transcript"] = transcript
            out["stt"] = heard
            out["timings"] = {
                "stt_ms": heard.get("total_ms"),
                "narrator_ms": narrator_ms,
                "voice_ms": voice_ms,
                "total_ms": round((_time.time() - t0) * 1000)}
            self._json(out)
        except Exception as e:
            self._json({"error": str(e)}, 400)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"gettysburg-narrator on :{PORT} (seat {narrator.SEAT_URL})", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
