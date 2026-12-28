# Remote access — gettysburg.cocapn.ai

The iPad station route for the narrator's /talk voice page
(APPLICATION.md §10.11). Full record: `narrator/README.md`,
section "Remote access — the HTTPS route".

- **Address:** https://gettysburg.cocapn.ai/talk
- **Chain:** Cloudflare Tunnel (`gettysburg-narrator`, cloudflared
  system service on the Thor) → basic-auth gate proxy on
  127.0.0.1:8102 (`gettysburg-gate.service`) → narrator on
  127.0.0.1:8101 (`gettysburg-narrator.service`). A visitor meets the
  gate's sign-in prompt first; no narrator route is publicly
  reachable without it.
- **Why a tunnel:** a browser microphone requires a secure context.
  Plain LAN http loads /talk but cannot record; the tunnel gives the
  page a real certificate on a fleet hostname, reachable from any
  network.
- **Zone choice:** cocapn.ai — the fleet's game-hosting zone
  (scummvm-prototype.cocapn.ai precedent), short at the keyboard.
- **Status 2026-12-27:** staged and locally verified; goes live when
  the one-time `cloudflared tunnel login` zone authorization is done
  on the Thor (the fleet's API credentials cannot write DNS), then
  `~/gettysburg-gate/finish-tunnel.sh` finishes it in one run.
  Restart steps for all three services are in the narrator README.
