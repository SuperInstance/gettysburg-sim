#!/usr/bin/env python3
"""The /talk station page (APPLICATION.md 10.11): a fullscreen-capable,
installable (PWA) voice-to-voice front door to the narrator service.

Press-and-hold the talk button -> the browser records (MediaRecorder)
-> POST /listen with the clip -> the service transcribes (local
faster-whisper), asks the Narrator, speaks the answer (asset pack ->
ElevenLabs bridge -> Piper) -> the page shows both texts and plays
the spoken reply. Per-leg timings are shown on the page: the round
trip is part of the record, not a spinner.

Secure-context note, stated on the page itself: browser microphone
access requires a secure context (https, or localhost). Served over
plain LAN http the page loads and its own typing box still works
(typed questions are answered in text, and the spoken reply can be
played from the answer), but
the talk button cannot open the mic — that is a browser rule, not a
service fault, and it is the one remaining step between this page
and the iPad (see 10.11).
"""

TALK_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#1c1a15">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<title>Gettysburg — Talk to the Narrator</title>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{font-family:Georgia,serif;background:#1c1a15;color:#ece5d3;display:flex;flex-direction:column;
padding:env(safe-area-inset-top) 1em env(safe-area-inset-bottom)}
header{display:flex;gap:.6em;align-items:baseline;flex-wrap:wrap;padding:.7em 0 .3em}
h1{font-size:1.25em;margin:0;font-weight:normal;letter-spacing:.02em}
small{color:#a99f86}
select{background:#2a271e;color:#ece5d3;border:1px solid #554e3a;border-radius:6px;font:inherit;padding:.25em}
main{flex:1;overflow-y:auto;padding:.4em 0}
#log div{margin:.7em 0;padding:.6em .8em;border-radius:8px;line-height:1.45}
.q{background:#33301f;text-align:right}
.a{background:#262319;border:1px solid #45402c}
footer{padding:.6em 0 .9em;display:flex;gap:.6em;align-items:stretch}
#talk{flex:1;font:inherit;font-size:1.15em;padding:1em;border-radius:12px;border:1px solid #6b6248;
background:#3a3524;color:#f2ead6;touch-action:none;user-select:none;-webkit-user-select:none}
#talk.rec{background:#7a2e22;border-color:#a5542f}
#talk:disabled{opacity:.45}
#fs{font:inherit;padding:0 1em;border-radius:12px;border:1px solid #554e3a;background:#2a271e;color:#ece5d3}
#status{min-height:1.2em;color:#a99f86;font-size:.9em;padding-bottom:.4em}
#typerow{display:flex;gap:.6em;padding-bottom:.6em}
#qtext{flex:1;font:inherit;font-size:1em;padding:.7em;border-radius:10px;border:1px solid #554e3a;background:#262319;color:#ece5d3;min-width:0}
#askbtn{font:inherit;padding:0 1.1em;border-radius:10px;border:1px solid #6b6248;background:#3a3524;color:#f2ead6}
.a audio{width:100%;margin-top:.45em}
</style></head><body>
<header>
<h1>Gettysburg — the Narrator</h1>
<label><small>Register</small> <select id="register"><option>docent</option><option>period</option></select></label>
<label><small>Persona</small> <select id="persona">
<option value="">—</option><option value="warren-lrt">Warren, Little Round Top</option>
<option value="lee-seminary">Lee, Seminary Ridge HQ</option>
<option value="private-devils-den">A private, Devil's Den</option>
<option value="meade-leister">Meade, Leister house</option></select></label>
</header>
<main id="main"><div id="log"></div></main>
<div id="status">Hold the button and speak. Release to send.</div>
<div id="typerow"><input id="qtext" type="text" placeholder="\u2026or type a question here" autocomplete="off"><button id="askbtn">Ask</button></div>
<footer>
<button id="talk">🎙 Hold to talk</button>
<button id="fs" title="Fullscreen">⛶</button>
</footer>
<script>
const $=id=>document.getElementById(id);
const talk=$('talk'), statusEl=$('status'), log=$('log');
let rec=null, chunks=[], stream=null;
const secure = window.isSecureContext;
if(!secure){ statusEl.textContent='Voice needs the secure (https) address: this page arrived over plain http, and browsers keep the microphone shut on http pages \u2014 nothing here is broken. Typing works right here, below.'; talk.textContent='\U0001F399 Hold to talk (needs https)'; }
async function ensureStream(){
  if(stream) return stream;
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia) throw new Error('the browser will not open the microphone on a plain-http page \u2014 it needs the secure https address. Type your question below instead.');
  stream = await navigator.mediaDevices.getUserMedia({audio:true});
  return stream;
}
talk.addEventListener('pointerdown', async e=>{
  e.preventDefault();
  try{
    const s=await ensureStream();
    chunks=[];
    rec=new MediaRecorder(s);
    rec.ondataavailable=ev=>{ if(ev.data.size) chunks.push(ev.data); };
    rec.onstop=send;
    rec.start();
    talk.classList.add('rec'); talk.textContent='● Listening… release to send';
    statusEl.textContent='Recording…';
  }catch(err){ statusEl.textContent='Microphone unavailable: '+err.message; }
});
['pointerup','pointerleave','pointercancel'].forEach(ev=>talk.addEventListener(ev, ()=>{
  if(rec&&rec.state==='recording'){ rec.stop(); }
  talk.classList.remove('rec'); talk.textContent='🎙 Hold to talk';
}));
async function send(){
  if(!chunks.length) return;
  const blob=new Blob(chunks,{type:rec.mimeType||'audio/webm'});
  statusEl.textContent='Transcribing and asking…';
  const qs=new URLSearchParams({visitor:'talk-visitor',register:$('register').value,persona:$('persona').value||''});
  const t0=performance.now();
  try{
    const r=await fetch('/listen?'+qs,{method:'POST',headers:{'Content-Type':blob.type},body:blob});
    const d=await r.json();
    if(d.error){ statusEl.textContent='Error: '+d.error; return; }
    const wall=Math.round(performance.now()-t0);
    log.insertAdjacentHTML('afterbegin','<div class="q"><b>You said:</b> '+d.transcript+'</div>');
    let h='<div class="a"><b>'+(d.register==='period'?'Period voice':'Docent')+':</b> '+d.answer;
    if(d.voice&&d.voice.url){ h+='<br><small>voice: '+d.voice.source+' · '+(d.voice.voice||'')+'</small>'; }
    h+='<br><small>stt '+d.timings.stt_ms+' ms · narrator '+d.timings.narrator_ms+' ms · voice '+d.timings.voice_ms+' ms · round trip '+wall+' ms</small></div>';
    log.insertAdjacentHTML('afterbegin',h);
    $('main').scrollTop=0;
    statusEl.textContent='Answered in '+(wall/1000).toFixed(1)+' s. Hold to talk again.';
    if(d.voice&&d.voice.url){ const a=new Audio(d.voice.url); a.play().catch(()=>{}); }
  }catch(err){ statusEl.textContent='Request failed: '+err.message; }
}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function askText(){
  const q=$('qtext').value.trim(); if(!q) return;
  $('qtext').value='';
  log.insertAdjacentHTML('afterbegin','<div class="q"><b>You asked:</b> '+esc(q)+'</div>');
  statusEl.textContent='Asking\u2026';
  const body={visitor:'talk-visitor',question:q,register:$('register').value,persona:$('persona').value||null,voice:true};
  const t0=performance.now();
  try{
    const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const d=await r.json();
    if(d.error){ statusEl.textContent='Error: '+d.error; return; }
    const wall=Math.round(performance.now()-t0);
    let h='<div class="a"><b>'+(d.register==='period'?'Period voice':'Docent')+':</b> '+esc(d.answer);
    if(d.voice&&d.voice.url){ h+='<br><small>voice: '+d.voice.source+' \u00b7 '+(d.voice.voice||'')+'</small><audio controls preload="none" src="'+d.voice.url+'"></audio>'; }
    h+='<br><small>round trip '+(wall/1000).toFixed(1)+' s</small></div>';
    log.insertAdjacentHTML('afterbegin',h);
    $('main').scrollTop=0;
    statusEl.textContent='Answered in '+(wall/1000).toFixed(1)+' s. Type another, or hold to talk.';
    if(d.voice&&d.voice.url){ const a=new Audio(d.voice.url); a.play().catch(()=>{}); }
  }catch(err){ statusEl.textContent='Request failed: '+err.message; }
}
$('askbtn').addEventListener('click',askText);
$('qtext').addEventListener('keydown',e=>{ if(e.key==='Enter') askText(); });
$('fs').addEventListener('click', ()=>{
  if(document.fullscreenElement) document.exitFullscreen();
  else document.documentElement.requestFullscreen().catch(()=>{ statusEl.textContent='Fullscreen not available in this browser/context.'; });
});
if('serviceWorker' in navigator){ navigator.serviceWorker.register('/sw.js').catch(()=>{}); }
</script></body></html>"""

MANIFEST = """{
  "name": "Gettysburg — Talk to the Narrator",
  "short_name": "Gettysburg",
  "start_url": "/talk",
  "display": "fullscreen",
  "background_color": "#1c1a15",
  "theme_color": "#1c1a15",
  "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}]
}"""

SW = """// Gettysburg station shell: cache the /talk page, never cache the record.
const C='gb-talk-v2';
self.addEventListener('install',e=>{ e.waitUntil(caches.open(C).then(c=>c.add('/talk'))); self.skipWaiting(); });
self.addEventListener('activate',e=>{ e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(u.pathname==='/talk'){ e.respondWith(fetch(e.request).catch(()=>caches.match('/talk'))); }
});
"""

ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" fill="#1c1a15"/>
<path d="M6 46 L26 22 L34 32 L42 18 L58 46 Z" fill="#c9b98a"/>
<circle cx="50" cy="12" r="5" fill="#e8ddba"/>
</svg>"""
