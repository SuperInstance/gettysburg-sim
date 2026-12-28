# Gettysburg Live — the sim, streamed

**https://gettysburg.cocapn.ai/live** — the real simulation, running on the
Thor's NVIDIA GPU, driven from any browser (iPad, ProArt, phone). Same Basic
Auth as the rest of the site. Built 2026-12-28 under Casey's direction
("Build the Thor-to-iPad stream — full game on the iPad").

## The stack

A twin of the foundry-live rig, supervised by `gettysburg-live.service`
(system unit, `Restart=always`, boot-enabled) running
`~/gettysburg-live/live_start.sh` on the Thor:

- Xvfb `:98` at 1600×1000 — Godot 4.4.1 ARM64 runs the current build there.
  The renderer is the real device, verified in the log:
  `Vulkan 1.4.329 - Forward+ - Using Device #0: NVIDIA - NVIDIA Thor`.
  (Xvfb does not force llvmpipe here — Vulkan renders on the GPU and only
  presentation goes through the virtual display.)
- `x11vnc -display :98 -rfbport 5902` → `websockify --web /usr/share/novnc
  6082` → the gate (`~/gettysburg-gate/gate_proxy.py`) serves `/live/*`
  behind the site Basic Auth: `/live` 302s to the noVNC client with
  `path=live/websockify&autoconnect=true&resize=scale`, static noVNC files
  are HTTP-proxied, and the WebSocket leg goes through a raw bidirectional
  tunnel added to the gate for this route. cloudflared carries it to the
  public address unchanged.
- A watchdog loop in `live_start.sh` relaunches Godot if it exits.

## Driven proof (2026-12-28)

A minimal RFB-over-WebSocket client on the VM connected through the gate
(auth → WS tunnel → websockify → x11vnc → Godot), pulled full frames, and
clicked terrain at (1000, 600):

- Frame 1: the sim live at the 19:45 mark, orders board up, HUD reading
  "FPS 20 — NVIDIA Thor", narrator panel in scene.
- The click fired the ground verb; the Godot log receipt:
  `GROUND click at (-302.2048, 157.9754, 2591.586) -> vantage "Little Round
  Top crest" sees=false dist_m=367.6 controls_fired={ "ground:Little Round
  Top crest": 1 }` — the clicked point was visible from no vantage, so per
  design the eye flew to the nearest (Little Round Top crest) with
  `sees=false` recorded honestly.
- Frame 2: the view from the crest, label in frame, HUD "FPS 18".

One leg is not machine-verified: the final public wss hop from the VM was
blocked by an unanswered egress-approval prompt, so the proof ran through
the same gate over an SSH tunnel (every component except Cloudflare's edge,
which already carries the site's verified HTTPS traffic). A human opening
/live in a browser is the last tap-through.

## Costs and compromises

- Resident cost on the Thor: the Godot process holds the dressed build
  (~2 GiB RSS class) plus its GPU share; MemAvailable stayed ≈44 GiB with
  the stream up alongside the model services.
- Frame rate in the streamed, contended state measured 18–20 fps at
  1600×1000 (the 141.8 fps after-number was the uncontended 1280×720
  benchmark on a calm box; sibling lanes were loading the GPU during the
  proof). One driver at a time; VNC compression softens fine detail.
- The sim clock runs while the stream is up (it is the game, not a tape).

## Side repair filed with this build

The front-door `index.html` on disk was found truncated mid-CSS
(2,778 bytes, no body) — the gate was serving a blank page skeleton. It was
rebuilt complete (hero, tapes, gallery, ground-control pair, narrator panel
wired to `/ask`, and the /live entry card) and the truncated file kept as
`frontdoor/index.html.truncated-bak`; the pre-live gate is
`gate_proxy.py.bak-live`.
