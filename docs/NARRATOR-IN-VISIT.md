# The Narrator in the visit — first increment

*Built in the night cycle of 2026-12-28 AKST, answering Duet
Round 5's halving list, item 3: "Put the Narrator into the visit
and pass D4's audit through it." This is the first half of that
sentence. D4 itself has not been run; what stands now is the
instrument it will run through.*

## What a visitor can now do

Standing in the scene, without leaving it, the visitor can ask
the Narrator a question and be answered — in text, with sources,
and aloud.

- **The panel.** A headquarters panel, ASK THE NARRATOR, sits at
  the lower left of the scene (`scripts/narrator_panel.gd`, added
  to the same UI layer as the clock panel and the orders board).
  Key **N** brings the visitor to it from anywhere in the visit —
  it lets go of the mouse and puts the cursor in the question
  field. A Hide button folds it to a small tab in the same corner.
- **Three preset questions**, each put to the live service before
  it was shipped here and answered from the record: why Vincent
  had to hurry; what can be seen from Little Round Top; where the
  sources disagree. Below them, a free-text field and an Ask
  button for the visitor's own questions.
- **One narrator, not two.** The panel sends its question to the
  same service the station page uses — `POST /ask` on the
  narrator service (:8101), the same seat, the same context
  packs, the same referee. The answer is rendered in-scene with
  its cited sources, the seat's receipt (seat, latency, claims
  cited and uncited, slants logged), and the visitor's canon
  count.
- **The spoken reply plays in-scene.** The panel asks with
  `voice: true`; when the service returns a voice receipt, the
  panel fetches the file and plays it — the crystallised asset
  pack first, the ElevenLabs bridge second, local Piper last,
  exactly voice.py's order. MP3 (pack, bridge) and WAV (Piper)
  are both decoded in the panel. When no voice comes back, the
  panel says so plainly and the text stands as the whole answer.
- **Per-visitor canon applies as it does on the station.** The
  panel keeps one persistent visitor id per machine in
  `user://narrator_visitor.txt` and sends it with every question,
  so the canon the service keeps for that visitor grows across
  visits, in-scene exactly as on the station page.
- **The orders board tells the truth now.** Its ASK line no
  longer sends the visitor out of the scene: it names the panel
  at lower left (key N), and keeps the station page as the
  Narrator's other door.

The register in-scene is the docent. The endpoint defaults to
`http://127.0.0.1:8101` — the authoritative deployment is the
Thor-side scene (§10.11), where the service is local — and the
`NARRATOR_URL` environment variable points the panel at another
host (e.g. `http://192.168.0.78:8101` for a build running
elsewhere on the LAN).

## Verification — driven, twice

**Headless harness** (the trial rig's scratch project; a
SceneTree script loads the real main scene, finds the panel, and
asks through the panel's own `_ask()`): the round trip completed
end to end — answer rendered in the panel (cited 2, uncited 0,
seat 23,322 ms), the bridge voice fetched (455,618 bytes),
decoded, played and finished, and a fresh in-scene visitor's
canon stood at 2 entries.

**Driven run on the real renderer** (standalone build on the
Thor, Vulkan, on the foundry Xvfb display; the panel's first
preset clicked with xdotool — no test hooks in the shipped
code): the answer rendered in-scene at 17:23 on the battle
clock — cited 3, uncited 0, seat 30,856 ms under the night's
load; voice `bridge (elevenlabs-bridge)`, 458,962 bytes, played
and finished; the same visitor's canon reached 3 entries.
Captures: `narrator-in-visit-panel.png` and
`narrator-in-visit-answer.png` in the first-look folder.

Two defects were found by driving, not by reading:

1. **The panel's first placement overlapped the orders board.**
   Under the board at lower right, the two translucent cards
   collided — the board is taller than the space beneath it.
   The panel moved to the lower left, its subtitle was shortened
   and its answer area reduced until the whole card clears the
   clock panel above it. The shipped position is the driven one.
2. **The editor route was not available to drive with.** The
   Godot editor wedged in the NVIDIA driver (D-state) on this
   box that night, and the Thor rebooted twice; the MCP play
   route died with the first editor. The drive therefore used
   the standalone build and xdotool on the same display — the
   shipped code path throughout, but not the editor's play
   button. The headless harness above is the second witness.

## What remains for D4

- **D4 itself**: the generalisation audit — non-builder
  questions, classed answerable-or-not before grading, "unknown"
  on an answerable question counting as a miss — run *through
  the visit*, now that the visit has a door for it. The
  participants and the grading are the remaining work; the
  instrument is this panel.
- **The spoken acknowledgement.** The halving's own words were
  "text first, with a spoken acknowledgement while the seat
  thinks". This increment shows the thinking state in text and
  the reply arrives whole; under load the seat took ~31 s, so
  the acknowledgement is not decoration — it is the next
  refinement, named here rather than faked.
- **The period register in-scene.** Period answers need a
  persona, and choosing one is a stance decision the visit does
  not have yet; the station page keeps the period voices until
  it does.
- **A typed question was verified by the harness path, a preset
  by the driven run.** The free-text field and the presets share
  the same `_ask()`; a driven run that types its question
  letter by letter is still owed, and is cheap now that the
  drive rig works.
