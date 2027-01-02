# Legacy: the three period general clips

**This branch keeps the three old narrator clips. It is the record of what was removed, not a line of work.**

Casey asked for the three period characterisations to be replaced by narrator lines. The old clips are kept here so that removed audio is never lost: they can be compared with the replacements, and they can be brought back.

| clip | id | register | bytes | sha256 |
|---|---|---|---|---|
| @@h03-warren--period.mp3@@ | h03-warren | period | 535866 | 751fb120de35da3ffd0e9e3b069547349e4a01aa984a47d98a2d4122c34c0a87 |
| @@h04-lee--period.mp3@@ | h04-lee | period | 615696 | e4d6e20fd059ac82924826e6b387647f01fe17c75987fb238ee76fb287ad9641 |
| @@h09-meade--period.mp3@@ | h09-meade | period | 506191 | 09b2d2568ec3635652e13f8be258a3c607772608b224259e320a9829baf12af0 |

## Why they are being replaced

All three were spoken in the first person, as the named man, with speech and thoughts the record does not hold. Two of them also carry a fact that is wrong:

* @@h04-lee--period.mp3@@ says "Hood's corps will move, followed by McLaws and Anderson". **Hood led a division, not a corps.** The score's own blocking files carry the divisions: Hood's Division held Law, Robertson, Benning and G. T. Anderson; McLaws' Division held Kershaw, Semmes, Barksdale and Wofford.
* @@h03-warren--period.mp3@@ and @@h09-meade--period.mp3@@ put invented speech and invented expectations in the mouths of Warren and Meade.

## Where the replacements are

The replacement texts are written and live in the scripts document, @@~/projects/gettysburg-audio-library-scripts.md@@, in the section "the three lines that replace h03, h04 and h09":

* @@h03-warren@@ — 374 characters, docent register
* @@h04-lee@@ — 386 characters, docent register
* @@h09-meade@@ — 398 characters, docent register

**No audio has been made for them.** Casey has not chosen the voice yet, so the clips do not exist and no voice service was called for them.

## Where these old clips were played

Nothing in the shipped game plays them. The only asset playback path is the opening cutscene, which uses the @@s@@ series, and the local narrator service's voice route, which matches an answer's text against the pack and serves the clip by name. The public site returns text only: the deployed worker has no voice leg.
