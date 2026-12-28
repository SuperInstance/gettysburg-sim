# Godot MCP Pro — Trial Record

**Date:** 2026-12-27/28 (AKST) · **Tool:** Godot MCP Pro Free Edition v1.30.3 (youichi-uda/godot-mcp-pro) · **Editor:** Godot 4.4.1-stable (official, linux.arm64) · **Box:** Thor · **Project:** a scratch copy of this repo (`~/mcp-trial-20261228/project` on the Thor) — the live clone was not modified by the trial.

**Verdict: ADOPT the Free Edition into the live clone.** The full loop — inspect, open, play, drive input, screenshot, edit, checkpoint-restore — works against this project on our exact Godot build. Details and the honest failures below.

## The download, done clean

First attempt (earlier tonight) died before setup: two writers raced one path and corrupted the zip, then an execution-risk flag stopped it. Casey cleared the flag ("Go ahead — process both", 2026-12-27 23:57 AKST). This run used governor discipline: one writer, one fresh path, no retries against the same file.

- Asset: `godot-mcp-pro-free-v1.30.3.zip` from the v1.30.3 GitHub release
- Size: **38,129,098 bytes** (matches the release listing)
- SHA256: `8975d0587b91338dca3d7851afe3e19c9f005dd112e350ef0609323d62337b58`
- `unzip -t`: OK. Record kept on the Thor at `~/mcp-trial-20261228/download/RECORD.txt`.

## Setup and doctor

`node server/build/setup.js setup --project <scratch> --client claude-code --yes` — clean, non-interactive: plugin copied to `addons/godot_mcp`, enabled in `project.godot`, `.mcp.json` written, its own pre-change backup taken.

`doctor` before the editor opened: every check ok except "editor: this project is not open in Godot" (info). **Doctor with the editor open: all checks ok** — node, deps, server (v1.30.3, 63 tools, ~163 ms start), project, plugin, config, ports, and *"editor: connected in 1003 ms and answered (Godot 4.4.1-stable (official))"*.

## The proof loop (MCP calls, driven by a minimal stdio client)

Passed:

- `check_connection` — connected on port 6505; server identified the project and the Godot build.
- `get_project_info` — full project dump (incl. the plugin's three autoloads it registers for game inspection/input/screenshots).
- `open_scene` (`res://scenes/main.tscn`) and `get_scene_tree` — the real scene tree, read live from the editor.
- `get_editor_screenshot` — 1854×1011 editor capture saved.
- `play_scene` — the game runs from the editor.
- `simulate_key` — explicit press/release of `KEY_W` confirmed sent and received by the running game.
- `get_game_screenshot` — 1280×720 in-game capture saved: the field at 16:10 on 2 July, orders board up, units on the ground. (This is the frame the playtester personas never got to see properly.)
- `get_game_scene_tree` — the *running* game's tree, including nodes the score builds procedurally at runtime.
- `stop_scene` — clean stop.
- `add_node` — added `MCP_TRIAL_MARKER` (Node3D) to the main scene; verified present in the editor's tree; `save_scene` wrote it.
- **Checkpoint/undo** — the plugin had taken an automatic at-start checkpoint ("Before the AI's changes", 190 files, content-addressed objects + `files.json` index). The pre-edit `main.tscn` was extracted from the checkpoint store (zstd frame behind a 9-byte header), decompressed, and verified **byte-identical to this repo's original `scenes/main.tscn`**, then restored on disk. Caveat, recorded plainly: in the Free Edition the *in-editor* restore is the History tab's job — a human click — because the Free Edition gives the AI no undo tool; the editor keeps its in-memory scene until then. The checkpoint content itself is proven good.
- `get_output_log` / `get_editor_errors` — readable; zero editor errors across the trial.

Failed, honestly:

- `simulate_key` in **duration-hold mode** (`KEY_W`, 1.5 s) timed out on the release confirmation (31.5 s) on the first attempt, while the game was still busy loading under heavy fleet load; the play session had ended by the next call. With a 25 s settle after `play_scene`, explicit press/release worked first try. Lesson: pace input after play on a loaded box; prefer explicit press/release over duration-hold.
- The first editor launch aborted on a Vulkan device-init error because another lane's Godot benchmark had the GPU at that moment. Relaunched once the GPU freed; no further trouble. Contention, not compatibility.
- `get_input_actions` returns empty for this project — the sim reads raw keys in code and defines no InputMap actions, so `simulate_action` has nothing to bite on. `simulate_key` is the working input route until/unless the project adopts named actions.

## What this gives the world lane that file-writing doesn't

- **Live scene truth.** File lanes infer the scene from text; MCP reads the editor's actual tree — and the *running* game's tree, including runtime-built nodes no file describes.
- **Playable verification.** An agent can start the game, press the keys a visitor would press, and look at the result — screenshots of both the editor and the game, on demand. The capture rig the first-look lane hand-built (scratch copies, display juggling, ffmpeg grabs) collapses into two tool calls.
- **Undoable edits.** Every AI change sits behind an automatic checkpoint of the whole project; a bad edit is a restore, not an archaeology dig.
- **Errors as data.** Editor errors and the output log are readable in the same loop that made the change — the fix-verify cycle closes without a human relaying console text.

## What it doesn't change

- **Git stays the record.** Checkpoints are a safety net, not history; the plugin's own docs say the same. Work still lands as commits in this repo, reviewed the same way.
- **File discipline stays.** Bulk construction (score files, data, generated assets) is still better written as files by lanes; MCP is the hands and eyes in the editor, not a replacement for the build.
- **A human still owns the editor seat.** The plugin serves the editor that is open; it does not conjure one. On the Thor that means a display session and a GPU that isn't fully borrowed by another lane.

## Security posture

The MCP server listens only on 127.0.0.1 (ports 6505–6509) and has **no password**: anything that can reach those ports on the box can run code in the project. That is acceptable on the Thor exactly as far as the box's own SSH discipline extends, and no further — do not port-forward it, do not run it with a non-localhost HTTP host flag, and treat "who has a shell on the Thor" as "who can drive the editor". The server is PolyForm Shield (source-available, free for our use; our games are ours); the editor plugin is MIT. No account, no telemetry (vendor claim, consistent with everything observed: all traffic stayed on localhost).

## The paid full version ($15) — Casey's call, nothing bought

Its relevant extras for this project are bug replay (record input, replay after a fix, get pass/fail with pictures) and repeatable test scenarios — which would slot directly into the playtest harness beside `playtester`. The rest (project analysis, export automation, one-call builders) is convenience, not capability we lack. Recommendation: buy it only when the playtest loop wants scripted regression runs badly enough to name the day; the Free Edition covers the build-and-look loop proven here. Not needed for adoption.

## Adoption notes

- Install into the live clone the same way: `setup --project <clone> --client claude-code --yes`; keep the extracted package folder somewhere durable on the Thor (client configs point at its absolute path).
- Trial estate on the Thor: `~/mcp-trial-20261228/` (verified download + record, package, scratch project, per-phase MCP logs `log-phase{A,B,C,D,E}.json`, step logs). The scratch project's two trial screenshots (`mcp_trial_editor.png`, `mcp_trial_game.png`) live in the scratch project root.
- Access note: tonight the Thor's Oracle-tunnel SSH was wedged (banner timeouts under load); the trial was driven over the LAN via the Orin (`ssh thor-lan` from the Orin). The MCP work itself is all localhost on the Thor and was unaffected.
