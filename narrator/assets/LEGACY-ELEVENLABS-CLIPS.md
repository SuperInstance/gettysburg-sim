# The old recorded lines, kept

Everything the narrator said before the MiniMax pass, saved here so
nothing is lost when the new voice replaces it.

These are the clips as they were recorded and shipped on
`feature/library-player` at `01789c0`: seventeen ElevenLabs lines
(eleven_multilingual_v2, voices George and Bill) and one MiniMax line
(s7, the part-3 closing). The manifest that goes with them is
`narrator/assets/manifest.json`, with each line's text, voice, bytes
and sha256.

The old period voices - h03-warren--period.mp3, h04-lee--period.mp3
and h09-meade--period.mp3 - are not on this branch: they were already
set aside on `legacy/period-general-clips` at `3924cf9`, with the
reason why they were replaced.

## The clips

| id | provider | file | bytes |
|---|---|---|---|
| s1-ground | ElevenLabs | s1-ground--docent.mp3 | 656238 |
| s2-problem | ElevenLabs | s2-problem--docent.mp3 | 405881 |
| s3-regiment | ElevenLabs | s3-regiment--docent.mp3 | 328558 |
| s4-decision | ElevenLabs | s4-decision--docent.mp3 | 311004 |
| s5-ask | ElevenLabs | s5-ask--docent.mp3 | 191886 |
| s6-map | ElevenLabs | s6-map--docent.mp3 | 217381 |
| s7-decision-closing | MiniMax | s7-decision-closing--minimax-docent.mp3 | 396550 |
| h01-lrt-terrain | ElevenLabs | h01-lrt-terrain--docent.mp3 | 458126 |
| h02-the-armies | ElevenLabs | h02-the-armies--docent.mp3 | 577662 |
| h03-warren | ElevenLabs | h03-warren--period.mp3 | 535866 |
| h04-lee | ElevenLabs | h04-lee--period.mp3 | 615696 |
| h05-private-omniscience-trap | ElevenLabs | h05-private-omniscience-trap--period.mp3 | 650387 |
| h06-20th-maine | ElevenLabs | h06-20th-maine--docent.mp3 | 301391 |
| h07-ewell-cemetery-hill | ElevenLabs | h07-ewell-cemetery-hill--docent.mp3 | 519566 |
| h08-peach-orchard | ElevenLabs | h08-peach-orchard--docent.mp3 | 514550 |
| h09-meade | ElevenLabs | h09-meade--period.mp3 | 506191 |
| h11-the-cannonade | ElevenLabs | h11-the-cannonade--docent.mp3 | 509117 |
| h14-record-limits | ElevenLabs | h14-record-limits--docent.mp3 | 400865 |

s4 is the cutscene's decision line. The MiniMax pass replaces it with
s7, the part-3 closing line.

## Why this branch exists

The new voice is one voice for every line, so every one of these clips
is replaced. This branch is the copy that is not replaced: the files
themselves, their import files, and the manifest that names them, with
the bytes and sha256 that say which file is which.
