# Genre smith on the Thor — selftests, first mint, first placement

Round 4's builders were written and self-tested by Duet on bpy 4.2.0. This file is
the Thor-side record (2026-12-28): the four `--selftest`s under the fleet's
Blender 4.0.2, the first production mint through the Part C pipeline, and the
first engine placement with a before/after capture pair. Gate clearance for
running the builders on the Thor: Casey, 2026-12-28 00:19 AKST.

## 1. Selftests under Blender 4.0.2 — 4/4 PASS, zero drift

Every builder's internal selftest passed (determinism in-process, clamp probe,
unknown-parameter rejection), and every headline receipt **matches the 4.2.0
table in `assets/genre/round4-genre-smith.md` exactly** — same triangle counts,
same geometry hashes. The geometry kernel is pure Python, as Duet predicted;
there is no 4.2 → 4.0 drift to characterise, cosmetic or structural.

| Builder | Config (seed 1863) | 4.2.0 expected | 4.0.2 measured | Verdict |
|---|---|---|---|---|
| fence_wall | worm, 60 m | 1,168 tris, `e3119bdf5710c3ab` | 1,168 tris, `e3119bdf5710c3ab` | identical |
| fence_wall | worm, seeds 1/2/3 | 1,152 / 1,176 / 1,216 tris | 1,152 / 1,176 / 1,216 tris | identical |
| fence_wall | post_rail / stone (1863) | class B / class A | 880 tris B / 1,860 tris A, genre_ok | pass |
| napoleon | in battery, Union | 4,784 tris, `0101ca0ecc17178e`, tube 565.7 kg | 4,784 tris, `0101ca0ecc17178e`, 565.7 kg | identical |
| napoleon | limbered, Confederate | 571.9 kg tube check | 4,656 tris, 571.9 kg | pass |
| farmstead | stone house, 5 bays | 2,314 tris, `2bc87846131d91a0` | 2,314 tris, `2bc87846131d91a0` | identical |
| farmstead | stone, seeds 1/2/3 | 2,314 / 2,302 / 2,278 tris | 2,314 / 2,302 / 2,278 tris | identical |
| orchard | peach block 8×10 | 54,810 tris, `e352590bf17c16f5`, canopy top 4.21 m | 54,810 tris, `e352590bf17c16f5`, top 4.21 m | identical |
| orchard | witness oak | 8,710 tris, 21.0 m | 8,710 tris, 21.0 m | identical |

Invariant-block hashes on 4.0.2 (for the Part C gate's adopted list):
fence_wall `b2cf5d4afd8073ee` · napoleon `caff012dc9081299` ·
farmstead `70acc6575d49bfc7` · orchard `f0563585b2b0b1b8`.

**The code is now "run on 4.2.0 AND verified on 4.0.2".**

## 2. First mint — Emmitsburg Road fences (east side)

Per Duet's sequencing (fences first), the first production mint is the
landscape layer's own road fence:

- **Feature:** `emmitsburg-road-fence-east`, `data/landscape_1863.json` —
  room `gb/room/emmitsburg-road`, tile `gb/q21021`. Polyline of 4 points,
  **989.8 m** in the sim's metre grid.
- **Provenance, stated plainly:** confidence **low**. The layer's authority
  line governs: this line is a *first-cut placement from the research report's
  geography (S1/S4), NOT a digitisation of the Warren 1868-69 or Bachelder
  1876 sheets*. The registry line carries that wording, so the guess can
  never pass for a survey (Stage 2 falsity 2). Independence: `unclassified`.
- **Seed (M3):** `int(sha256("emmitsburg-road-fence-east")[:8], 16) % 2**31`
  = **312618798**.
- **Parameters (C1 mapping):** "Fence along the Emmitsburg Road" →
  `fence_type=post_rail`, `sturdiness=0.85`; all else builder defaults.
- **Mint (M4), Blender 4.0.2 on the Thor:** receipt `genre_ok: true`,
  `clamped: []` — accepted. Readout: **crossing class C, 3 minutes under
  fire, `throw_down: false`** — the sturdy road fence that had to be climbed
  or torn apart panel by panel, which is what the record says this fence was
  for Barksdale (Jul 2) and Pickett (Jul 3). Geometry: **326 instances,
  14,992 tris (15.1 tris/m), hash `e10092e1008e6ba7`**.
- **Registry:** the line is in `assets/genre/registry.jsonl` (builder sha
  `053db77862a523ee`, invariant hash `b2cf5d4afd8073ee`, Blender 4.0.2).
  Sidecar + GLB live on the Thor at `assets/genre/minted/` (untracked —
  geometry is a cache; M6 regeneration from the registry line is the record).

## 3. First placement + before/after captures

Placement followed E2's instanced route: the sidecar's 326 instance
transforms became one `MultiMeshInstance3D` per prototype (5 prototypes),
each instance draped onto the DEM at its own anchor via the sim's
`ground_height`. Builder-local → world mapping: `(bx, by, bz) → (bx, bz, −by)`
with the up-axis rotation angle unchanged (the glTF Y-up conversion the
master document records). Captures were made in a scratch copy of the
project on the Thor's real display (the live clone and other lanes'
uncommitted work were not touched; the scratch rig reuses the build's
clean-capture discipline — no HUD, no pins, 16:30 sun):

- BEFORE: the build's code-built fence sections on this line
  (841 sections field-wide). 
- AFTER: the code-built sections for this one feature removed
  (512 sections field-wide) and the genre mint placed on the same line.

| Capture | File |
|---|---|
| Before | `~/workspace/gettysburg-firstlook/genre-fence-before.png` (1600×900) |
| After | `~/workspace/gettysburg-firstlook/genre-fence-after.png` (1600×900) |

Read honestly: the genre fence is a visibly different object — a continuous
post-and-rail line with full rails running the whole stretch, where the
code-built sections read as sparse low rails dissolving into posts. Three
caveats, all on the record: (1) the minted fence renders **dark** — these are
the builder's raw materials; the R1 texture pass has not run yet, by design
(geometry first, surface is the refine step). (2) The framing is a wide
establishing shot ~140 m from the line; a close hero pair is still owed.
(3) A farm name label (Sherfy Farm) appears in both frames — the scratch
rig suppressed scene labels but not the farm labels baked into `_add_farm`;
equal in both frames, noted as a rig gap for the next capture round.

## 4. The [A] shopping list — what the archive pass must corroborate

Every number below is currently the smith's estimate, flagged [A] in the
master document and in the builders' PARAMS. Duet's own sequencing stands:
**one archive day (HABS drawings, Gardner/O'Sullivan photographs) before the
first hero mint**, and the fence crossing *order* inside the sourced 1–3 min
band is a stopwatch question (~20 reenactors), not an archive one.

**Fences/walls:** worm height band 1.15–1.60 m · rail length 3.0–3.7 m ·
rail thickness ~0.11 m · panel angle 15–35° · end jitter ≤5 cm · disrepair
0–30% · wall height 0.5–1.4 m, batter 0.55–0.85 · budgets (112 tris/panel,
40 tris/m of wall) · the class mapping inside the 1–3 min crossing band.

**Farmstead:** house 9–14 × 6.5–10 m · roof pitch 35–45° · sash 0.95×1.60 m
(ground) / 0.95×1.45 m (upper) · ground floor raised ~0.35 m · barn
18–30 × 11–15 m · forebay 1.5–2.5 m · house-to-barn 20–95 m · the ≥1 m
bank-fall rule · 30,000-tri hero budget.

**Napoleon:** bronze density 8,700 kg/m³ and the 8% tube-mass tolerance ·
57-in wheels, 14 spokes, 60-in track · limber 6 yd behind the trail in
battery · 8 m horse-team zone · muzzle-swell-by-army distribution.

**Orchard:** peach spacing 4.5–6.5 m, trunk 0.5–0.9 m, height 3–5 m ·
apple spacing 8.5–12.5 m, trunk 1.0–1.8 m, height 5.5–9 m · witness
crown spread 0.5–1.5× height, ~1 m DBH per 22 m of height · planting
error 0.25 m · per-tree tri budgets.

Until the archive pass upgrades them, every one of these stays [A] wherever
it is repeated — in the registry, in the docs, and in any variant a local
model proposes at the Part C gate.
