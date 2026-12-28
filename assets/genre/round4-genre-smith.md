# Gettysburg simulation, Round 4: the genre smith

**The 1863 asset grammar for the Emmitsburg Road corridor and the Peach Orchard salient (July 2, Phase 1).**

This document is the asset grammar of Stage 5's build item 3, "a draft 1863 layer". It has three parts: the genre guide (Part A), four Foundry builders in full (Part B), and the path from builder to engine with the adoption gate for local-model variants (Part C). It closes with the halving, the least-sure decision and pushback.

**Sourcing rule.** As in Stages 1 to 5: facts from the Round 4 scout digest are unmarked. Every fact or threshold I add is flagged **[A]**. Arithmetic is shown in place. An [A] stays an [A] wherever it is repeated, including inside the code, where each [A] number carries the flag in its comment.

**Test status, said plainly.** All four builders ran headless and passed their self-tests, but on **bpy 4.2.0, not Blender 4.0.2**. The bpy 4.0 wheel is no longer on PyPI and download.blender.org was closed to this session. The builders use only the Blender data API that exists unchanged in 4.0.2 (`meshes.new`, `from_pydata`, `foreach_set`, `uv_layers.new`, `calc_loop_triangles`, `objects.new`, collections, `export_scene.gltf`). No operators build geometry, so the geometry hash is computed from pure Python and should reproduce exactly on 4.0.2. The first act on the Thor is `--selftest` on each file under 4.0.2, comparing against the hashes in the table below. Until that passes, call the code "run on 4.2.0, untested on 4.0.2".

| Builder | Default receipt (seed 1863) | Seeds 1, 2, 3 | Determinism |
|---|---|---|---|
| fence_wall.py | worm, 60 m: 1,168 tris, 22 panels, hash `e3119bdf5710c3ab`, **crossing class A (1 min)**, height 1.40 m | 1,152 / 1,176 / 1,216 tris, class A | Same hash and tris in two separate processes, all four seeds; selftest also covers post_rail (class B) and stone (class A) |
| napoleon.py | in battery, Union: 4,784 tris (gun 3,152, limber 1,632), hash `0101ca0ecc17178e`, tube 565.7 kg vs digest 556.6 kg (+1.6%) | 4,784 tris each (pose varies) | Identical across processes; selftest covers limbered, Confederate (571.9 kg, +2.7%) |
| farmstead.py | stone house, 5 bays: 2,314 tris (house 2,000, barn 314), hash `2bc87846131d91a0`, house-to-barn 37.2 m | 2,314 / 2,302 / 2,278 tris | Identical across processes; selftest covers brick, 4 bays |
| orchard.py | peach block 8 x 10: 74 trees, 54,810 tris instanced, hash `e352590bf17c16f5`, canopy 0.82-4.21 m | 76 / 73 / 77 trees | Identical across processes; selftest covers apple block and witness oak (8,710 tris, 21.0 m) |

Every selftest also checks that an out-of-range value is clamped and recorded (and fails the genre check), and that an unknown parameter name (`barbed_wire`, `dolphins`, `roof_form`, `leaves`) is refused. glTF export ran from the Napoleon builder. I rendered each asset in Cycles to check that it reads right; those renders are for checking only and are not delivered.

**Where this implements earlier stages.**

- **Stage 5 item 3 (the draft 1863 layer):** this is its asset grammar. Every builder's placement parameters are filled from item 3's feature records, and every registry line carries the feature's source, date and independence class from day one, as item 3 requires.
- **Stage 5 item 4 (sightline tables):** the orchard builder reads canopy base, top and spread off the built geometry, which is the tree-height-per-class input item 4 freezes. Buildings export footprints and ridge heights for the same tables.
- **Stage 5 item 17 and Stage 1 C4 (1-3 min per fence or wall under fire):** the fence family's crossing readout. The band is the digest's and is an invariant clamp; the mapping inside it is mine [A].
- **Stage 5 item 26 and Stage 2 falsity 13 (detail by a published rule, never fame):** the detail rule in Part C, section C1, published here before any hero mesh is minted.
- **Stage 5 item 25 (the camera audit runs on the diffusion pass):** the texture pass may not bake light, smoke or shadow, because Stage 5 item 20 computes them.
- **Stage 2 falsity 2 and kill-list entry 2 (post-war surveys as 1863 truth):** builders never invent placement. Every PLACEMENT parameter comes from a feature record that carries its source and independence class, so a Bachelder-only feature stays visibly Bachelder-only in the registry.
- **Stage 2's ruling on C2:** "100% tagged" stays a floor; the tag (source, date, independence class) rides in the registry line of every minted instance.

---

# Part A: the genre guide

## A0. The law in one paragraph

The genre is **1863 Adams County, worked farmland in July**, not modern rural Pennsylvania and not a battlefield park. The seed and the parameters are the asset; geometry is a cache. A builder makes form; the texture pass makes surface; the 1863 layer says where. The genre fails in three recognisable ways, and every rule below guards one of them: it drifts **modern** (wire, silos, gambrels, park monuments), it drifts **generic** (clones, fantasy trees, showroom guns), or it drifts **decorative** (fences that look right but carry no simulation value). The digest names the last one as the commonest failure in Gettysburg games: fences are "the single most under-modelled terrain effect".

## A1. Rules for every family

**Never vary (invariants):**

| Rule | Reason | Source |
|---|---|---|
| True scale, metres, no vertical exaggeration | The world is true scale; crews and horses stand beside the gun | digest |
| Period maps over modern imagery | A satellite image is a worse source for this layer than Warren (1868-69) or Bachelder (1876) | digest |
| Placement comes only from the 1863 layer record, with its source tag | Surveys are interested sources; a builder that invents placement launders a guess into "the layer" | Stage 2 falsity 2 |
| Weathering is texture, not geometry | Weathered surfaces are a texture pass | digest |
| Leaves on, crops and grass in July | The sector is July 2 | digest |
| Material names are a fixed contract | The texture pass keys on them; renaming breaks the refine step silently | [A] |
| UVs are in metres (1 UV unit = 1 m) | Texture scale becomes a fact the texture pass can rely on | [A] |
| Randomness comes only from named per-part streams of the seed | Editing one part never reshuffles another; seed alone regenerates | [A] |
| Lighting, smoke and shadow are never baked | Stage 5 item 20 computes light and smoke; a baked shadow is clear air smuggled back in (Stage 2 falsity 3) | Stage 5, Stage 2 |
| Every simulation readout comes from the builder or the record, never from the mesh at run time | Geometry can be culled and regenerated; the simulation cannot depend on a cache | digest (doctrine) |

**Must vary:** no two neighbouring instances identical (each family names its axes below); variation drawn from the seed, never from global randomness.

**Forbidden in every family:** any modern object or material (wire, concrete, asphalt, metal roofing, plastic, paint lettering, power or telephone lines [A]); anything from the post-war battlefield park (monuments, markers, cast-iron gun carriages, avenues, iron railings, the park's interpretive fences presented as 1863 [A]); baked lighting; snow, blossom or autumn colour; signs or text of any kind.

## A2. Fences and walls (fence_wall.py)

Three period types are named in the digest: the Virginia rail (worm) fence as the default field fence; post-and-rail, specifically along the Emmitsburg Road, a named crossing obstacle; and stone walls, Cemetery Ridge's real strength ("the stone walls, fences, and artillery, not height"). About 160 miles of fences and walls stood across the battlefield (digest): 160 x 1,609.34 = **257,494 m**.

**Never vary:**

| Invariant | Reason | Source |
|---|---|---|
| Every fence and wall breaks formations | Measured effect the sim must honour | digest |
| Crossing costs 1-3 minutes under fire, never outside that band | Same | digest; Stage 5 item 17; Stage 1 C4 |
| Only the three named types; a new type is a new builder | The digest names three; a fourth needs a source | digest |
| Height, rail count and sturdiness are simulation inputs | They feed the crossing class | digest |
| Rails are riven (split), so their section is a wedge, never a round dowel or a sawn rectangle | Split from chestnut or oak logs | [A] |
| A worm fence stands on its own zig-zag, with no posts set in the ground | That is what lets troops throw it down by hand | [A] |
| Post-and-rail rails pass through mortises in set posts, never nailed to the face | Set posts are why the Emmitsburg Road fences had to be climbed | [A] |
| Stone walls are dry-laid fieldstone, battered (narrower at the top), irregular-topped, no mortar | Field walls built from cleared stone | [A] |
| Budgets: 112 triangles per worm panel or post-rail bay; 40 per metre of wall | A default worm panel advances (3.35 - 2 x 0.15) x cos 25 = 2.76 m, so 257,494 / 2.76 = ~93,000 panels if every metre were worm fence | arithmetic; budget [A] |
| A fence is instanced, never one merged mesh | Same arithmetic | [A] |

**Crossing class (the readout), mapping [A], band digest:**

| Type | Base | Adds | Class with default values |
|---|---|---|---|
| Worm | 1 min | +1 stake-and-rider; +1 sturdiness at or above 0.75 | A (1 min): can be thrown down |
| Post-and-rail | 2 min | +1 sturdiness at or above 0.6 | B (2 min); the Emmitsburg Road fences take sturdiness 0.85 and read C (3 min) |
| Stone wall | 1 min | +1 height at or above 1.0 m; +1 rail-topped | A (1 min) and "cover: wall" for the defender |
| Any type | | -1 when disrepair is 0.2 or more | Never below 1 or above 3 |

**Must vary:**

- Rail-by-rail irregularity: wedge shape, roll about its axis, end jitter up to 5 cm [A].
- Missing or fallen rails (disrepair 0-30%) [A]; the bottom rail is never missing.
- Zig-zag width through the panel angle, 15-35 degrees [A].
- Rail count adapting to height: worm fences are specified by **height** (1.15-1.60 m [A]), and the builder lowers the rail count when thick rails could not interleave at the corners; the receipt prints `rails_used`.
- Optional stake-and-rider on worm fences [A].
- Wall profile: irregular interior sections and crown, with canonical ends so segments tile; height 0.5-1.4 m, batter 0.55-0.85 [A].
- 2-6 prototype panels per fence, picked per instance from the seed.

**Forbidden (generic-asset tells):**

1. Barbed wire, woven wire, wire of any kind (barbed wire was patented in 1874 [A]).
2. Sawn dimensional rails, boards nailed to post faces, white paint (the horse-paddock fence).
3. Round, machine-turned or drilled posts and dowel rails (the modern two-rail landscape "split-rail").
4. A worm fence that zig-zags with identical panels, or follows a curve without corners.
5. Mortared walls, flat cap-stones, walls of uniform cut blocks.
6. Fence lines traced from modern parcel boundaries or satellite imagery (digest: period maps are better).
7. A fence with no crossing class in the registry: decoration is the failure the digest warns about.

## A3. Farmsteads (farmstead.py)

Every farmstead in the sector (Sherfy at the Peach Orchard, Wentz, Trostle, Codori, Rose, Rogers, Slyder, Weikert) is a micro-obstacle of one grammar: a stone or brick house, a barn, an orchard and fences (digest). The builder makes the house, the bank barn, the barnyard and the yard record; the orchard and field fences come from their own builders, minted from the same farm record.

**Never vary:**

| Invariant | Reason | Source |
|---|---|---|
| House walls stone or brick | The digest's grammar | digest |
| House + barn + orchard + fences per farm | Same | digest |
| Gable roofs only: no gambrel, no mansard, no hip | Gambrel barns and mansard houses are later forms in this county | [A] |
| Facade openings symmetric about the centre; three, four or five bays; four bays means two front doors | Georgian discipline of the Pennsylvania farmhouse | [A] |
| Window openings at six-over-six sash scale, 0.95 x 1.60 m ground floor, 0.95 x 1.45 m above | Period sash | [A] |
| Ground floor raised about 0.35 m, a stone step at each door | Same | [A] |
| Bank barn: masonry lower (stable) storey; frame or stone-ended upper storey; forebay cantilevered on the downhill side; earth bank to the threshing-floor doors on the uphill side | The Pennsylvania bank barn | [A] |
| Wood-shingle roofs | Same | [A] |
| House-to-barn centre distance 20-95 m | Yard layout | [A] |
| A bank barn needs a bank. If the lidar ground falls less than about 1 m across the barn's depth, the placement is flagged, not forced | Either the record is wrong or the ground was regraded after the war (Stage 5 item 2's uncertain ground) | [A] |
| Budget 30,000 triangles for house, barn and yard | Hero tier by count and distance, not fame (Stage 2 falsity 13) | [A] |

**Must vary:**

- House size 9-14 x 6.5-10 m, one or two storeys, 3/4/5 bays, roof pitch 35-45 degrees [A].
- Material per farm (a PLACEMENT fact, not a variant).
- One or two gable chimneys with seeded height; kitchen ell on a seeded side; optional plain porch [A].
- Shutters: about one pair in five closed, from the seed [A].
- Barn 18-30 x 11-15 m; one threshing floor under 25 m, two above; stone or frame gable ends (a PLACEMENT fact); forebay 1.5-2.5 m [A].
- Barnyard wall stone or board (PLACEMENT); barn anchor and heading from the ground model.

**Forbidden:**

1. Gambrel roofs, tower silos, metal roofs, lightning-rod arrays, weather-vane kitsch [A].
2. Hex signs, painted advertising on barns, painted farm names [A].
3. The red barn with white trim and white X-braced doors (modern Americana) [A].
4. Victorian work: turned porch spindles, sawn gingerbread, bay windows, two-over-two or large single-pane sash [A].
5. Concrete foundations, block outbuildings, poured barn ramps.
6. A bank barn on flat ground with a full-height wall all round (the lower storey vanishes into the terrain or floats).
7. Lawn-and-shrub yards; the yard is a working barnyard, lane and kitchen garden.
8. Any building added because "a farm should have one" (springhouse, smokehouse, wagon shed) without a feature record: the layer decides, not the builder.

## A4. The 12-pdr Napoleon and limber (napoleon.py)

The M1857 12-pdr "Napoleon" smoothbore: bronze tube, 1,227 lb, bore 4.62 in; the most-used gun of the war, on both sides (digest). The model needs the piece, its carriage, wheels, and the limber with its chest, at true scale, as one placed unit (digest).

**Never vary:**

| Invariant | Reason | Source |
|---|---|---|
| Bore 4.62 in (0.0587 m radius) | The piece | digest |
| Tube mass 1,227 lb = 1,227 x 0.4536 = 556.6 kg; the modelled tube must weigh within 8% | Built-in check: volume of the lathe profile x bronze density 8,700 kg/m3 [A]. Default: 565.7 kg with muzzle swell (+1.6%), 571.9 kg plain (+2.7%). A local model that reshapes the tube fails here | digest; density and tolerance [A] |
| Plain smoothbore bronze tube: no handles ("dolphins"), no reinforce bands, no rifling | A Napoleon is not a howitzer, a Parrott or a rifle | [A] |
| Single stock trail with short cheeks bolted alongside | US field carriage pattern; never a split trail | [A] |
| 57-in wheels, 14 spokes, track 60 in; the same wheel on gun and limber | Interchangeable field-artillery wheel | [A] |
| Gun + limber are one placed unit; true scale | digest | digest |
| In battery the limber stands 6 yd (5.49 m) from the trail; a 6-horse team zone of 8 m is reserved | Drill interval; team zone keeps horses and crew out of the gun | [A] |
| Frontage slot per gun: Union 80/6 = 13.3 to 100/6 = 16.7 yd; Confederate 55/4 = 13.75 to 70/4 = 17.5 yd | A placement readout, not geometry | digest (arithmetic) |
| Budget 30,000 triangles, gun + limber | Hero tier by distance: crews at arm's length | [A] |

**Must vary:** tube elevation 0-3 degrees and trail yaw +/-2.5 degrees drawn from the seed, limber parked +/-0.3 m off its mark, wheel spokes stopping at a seeded angle, chest lid open or closed, implements present or not, muzzle swell by army (Federal tubes mostly swelled, Confederate mostly plain [A]). Six guns of one battery are six seeds and never six clones.

**Forbidden:**

1. Handles on the tube; reinforce bands; a rifled bore; a breech band (the Parrott tell).
2. Pyramids of cannonballs beside a field gun (a monument-park image; field ammunition rode in the chests) [A].
3. The park's cast-iron display carriages presented as 1863 [A].
4. A black-painted tube, or polished showroom gold. Bronze patina is texture.
5. Split trails, rubber tyres, steel disc wheels, spoke counts other than 14.
6. A gun placed without its limber.

The limber's facing in battery (team toward the gun or away from it) is a SMITH parameter flagged low-confidence; see the closing section.

## A5. Orchard and witness trees (orchard.py)

The Peach Orchard is an orchard: trees in rows, worked trees, not forest. Witness trees are individual large hardwoods already mature in 1863; the Copse of Trees at the Angle was a small clump and an aiming point, "not a woodlot" (digest). Woodlots are a separate system and are not built here (digest).

**One grammar.** Every tree is a trunk, limbs carrying child limbs, and foliage at the tips. The form law differs per kind (the FORMS table, an invariant): open-centre peach, modified-leader apple, open-grown field hardwood.

**Never vary:**

| Invariant | Reason | Source |
|---|---|---|
| Leaves on | July 2 | digest |
| Orchard trees in a square grid in straight rows, hand-planting error 0.25 m | Worked orchard, not a scatter | digest ("rows"); grid and error [A] |
| Peach: open centre (no leader), trunk 0.5-0.9 m to the scaffolds, 3-5 m tall, spacing 4.5-6.5 m | Worked peach | [A] |
| Apple: modified leader, trunk 1.0-1.8 m, 5.5-9 m tall, spacing 8.5-12.5 m | Worked standard apple | [A] |
| Witness: open-grown form, low first limb, crown spread 0.5-1.5 x height, about 1 m diameter at breast height per 22 m of height | Field-grown, not forest-grown | [A] |
| Spacing is clamped to the species band, and the clamp is recorded | A peach block at apple spacing is a different orchard | [A] |
| Budgets by area: peach 1,200 tris per tree = 1,200 / 5.5^2 = 40 per m2; apple 1,800 / 10^2 = 18 per m2; witness 20,000 | Orchards are instanced by the thousand | [A] |
| Canopy base, top and spread come from the built geometry | Stage 5 item 4's sightline input | Stage 5 |

**Must vary:** 3-6 prototypes per block; per-instance rotation, 0.9-1.1 scale and position jitter; 0-15% missing trees; age 0.4-1.0; pruning quality (poorly worked trees grow water sprouts); witness height, spread and first-limb height.

**Forbidden:**

1. Forest trees (tall clear boles) in orchard rows, or orchard trees in a woodlot.
2. Blossom (April), autumn colour, bare winter limbs; carpets of ripe fruit (peaches ripen in August [A]).
3. Modern dwarf or trellised high-density orchards [A].
4. Conifers, palms or generic "game tree" lollipops in the orchard.
5. Today's mature Copse of Trees and its iron fence used for 1863 [A: the 1863 copse was smaller and the fence is post-war].
6. Perfect clones on a perfect grid with no gaps.

## A6. How each line is checked

| Kind of rule | Checked by | When |
|---|---|---|
| Invariant number or form | The INVARIANT block, hashed; a changed hash fails the gate | Gate step G1 |
| Range | `resolve()` clamps and records; any clamp fails `genre_ok` | Every mint |
| Built property (mass, height band, budget, separation, wheels on ground, crossing band) | The builder's `checks` dict in the receipt | Every mint |
| Determinism | `--selftest`: same seed twice, same hash | Gate step G2 |
| Unknown parameter | `resolve()` refuses it | Every mint |
| Forbidden tell in geometry | No parameter can produce it; a new parameter is a new file and goes to review | Gate step G3 |
| Forbidden tell in texture | Prompt table and negative prompts; contact-sheet look | Refine steps R1, R2 |
| Placement truth | The feature record's source and independence class; not the builder's job | Stage 5 items 3 and 6 |

---

# Part B: the builder code

Each file is complete and self-contained: same geometry kernel (pure Python, so the hash does not depend on Blender operators), its own PARAMS block, INVARIANT block, `build(seed, **overrides)`, receipt, selftest and command line. Run any of them as:

```
blender -b --factory-startup -P <builder>.py -- --seed 7 key=value ...
blender -b --factory-startup -P <builder>.py -- --selftest
blender -b --factory-startup -P <builder>.py -- --seed 7 --registry registry.jsonl --sidecar out.json --export out.glb \
        --source "Warren 1868-69" --source-date 1868 --independence unclassified
```

**How a local model reads these files.** PARAMS lists every parameter with its default, range and surface:

- **VARIANT:** a local model may set it inside the range.
- **PLACEMENT:** filled from the 1863 layer record by the registry; never invented.
- **SMITH:** only the genre smith changes it.

Everything between `# >>> INVARIANT` and `# <<< INVARIANT` is historical law and is hashed by the gate. Values outside a range are clamped and the clamp is recorded in the receipt, which fails `genre_ok`. Unknown names raise. Randomness comes only from `_stream(seed, "<part>")`.

**Origins and forward axes.**

| Builder | Origin | Forward |
|---|---|---|
| fence_wall | First point of the path, at grade | +X along the line (no facing) |
| farmstead | House front-wall midpoint at grade; barn has its own origin at the uphill door sill | +Y toward the road; barn +Y = forebay, downhill |
| napoleon | Ground under the gun's axle centre | +Y = direction of fire (in battery) or travel (limbered) |
| orchard | Trunk base (tree) or grid centroid (block), at grade | Rows along +X, rotated by `row_azimuth_deg`; trees have no facing |

Blender +Z up and +Y forward become Godot +Y up and -Z forward through the glTF exporter, so "forward" survives into the engine unchanged [A: the exporter's Y-up conversion].


## B1. fence_wall.py: worm fence, post-and-rail and stone wall, one family

File: `gettysburg/builders/fence_wall.py` (800 lines). Default receipt, as printed on bpy 4.2.0:

```
RECEIPT {"asset":"fence_wall","checks":{"breaks_formation":true,"budget":true,"height_band":true,"minutes_in_digest_band":true},"clamped":[],"crossing":{"advance_m":2.764,"breaks_formation":true,"class":"A","cover":"none","height_m":1.4,"minutes_under_fire":1,"rails_used":7,"throw_down":true,"zigzag_width_m":1.289},"genre_ok":true,"hash":"e3119bdf5710c3ab","instances":22,"params":{"disrepair":0.05,"fence_type":"worm","length_m":60.0,"post_height_m":1.4,"post_rails":4,"post_spacing_m":3.05,"prototypes":4,"rail_jitter_m":0.02,"rail_length_m":3.35,"rail_thickness_m":0.11,"stake_and_rider":false,"sturdiness":0.5,"wall_base_width_m":0.75,"wall_batter":0.7,"wall_height_m":0.85,"wall_rail_topped":false,"worm_angle_deg":25.0,"worm_height_m":1.4,"worm_rails":7},"path_length_m":60.0,"proto_tris":424,"seed":1863,"tris":1168,"tris_per_m":19.5}
```

Selftest result: `SELFTEST fence_wall PASS`

```python
"""
fence_wall.py -- FOUNDRY BUILDER: field fences and walls, 1863 Adams County genre
Gettysburg simulation, Round 4 (genre smith). Blender 4.0.2 (bpy). Units: metres.

ONE FAMILY, THREE TYPES (fence_type):
  worm      -- Virginia rail ("worm") fence, split rails zig-zagged, the default field fence  (digest)
  post_rail -- post-and-rail, rails through set posts: the Emmitsburg Road fences          (digest)
  stone     -- dry-laid fieldstone wall, optionally rail-topped                             (digest)
They share placement along a line and a crossing-cost readout, because the simulation treats
every one of them as a line that breaks formations and costs minutes to cross (digest: 1-3 min
under fire). THE READOUT IS THE ASSET'S REASON TO EXIST. Geometry is a cache of it.

ORIGIN / AXES: origin = first point of the path, at grade. The path runs in local XY.
  Default path: a straight line from (0,0) along +X. +Z up. "Forward" for a fence = +X along
  the line; the fence has no facing. Through the glTF exporter (+Y up) Blender +X stays Godot +X.

HOW TO RUN (headless):
  blender -b --factory-startup -P fence_wall.py -- --seed 7 fence_type=post_rail length_m=90
  python fence_wall.py --seed 7 ...              (if the bpy module is installed)
  ... --selftest                                  (determinism, budget, clamp probe)
  ... path='[[0,0],[40,5],[90,5]]'                (a real polyline from the 1863 layer)
  ... --sidecar out.json --registry registry.jsonl --source "Warren 1868-69" --independence unclassified
It prints ONE line:  RECEIPT {...}  with seed, params used, triangle count, geometry hash and
the crossing-cost class.

GEOMETRY DISCIPLINE (why this file looks the way it does):
  ~160 miles of fences and walls (digest) = 160 x 1609.34 = 257,494 m. A default worm panel
  advances (3.35 - 2 x 0.15) x cos25 = 2.76 m along the line (the receipt prints advance_m), so
  257,494 / 2.76 = ~93,000 panels if every metre were worm fence. So:
  (1) a fence is NEVER one big mesh. The builder mints a few PROTOTYPE panels (or bays, or
      wall segments) and places them as INSTANCES; the sidecar's transform list feeds a Godot
      MultiMeshInstance3D. In Blender the instances are linked duplicates (shared mesh data).
  (2) each prototype has a hard triangle budget (PANEL_TRI_BUDGET, WALL_TRI_BUDGET_PER_M).
  (3) the simulation reads the crossing readout from the polyline record, never from the mesh.
  (4) wear, moss, lichen, bark, rot and stone colour are the TEXTURE pass, not geometry.

FOR THE LOCAL MODEL THAT WILL EDIT THIS FILE LATER (read this first):
  * You MAY change values of parameters marked "VARIANT" in PARAMS, inside their ranges.
  * "PLACEMENT" parameters come from the 1863 layer (Warren / Bachelder feature records via the
    registry). Do not invent them; leave defaults alone.
  * "SMITH" parameters and everything between the INVARIANT markers are historical law.
    Do not edit them. The adoption gate hashes the INVARIANT blocks and rejects any change.
  * resolve() clamps every value into range and RECORDS the clamp in the receipt. A variant
    whose receipt shows a clamp is rejected at the gate: stay inside the ranges.
  * Unknown parameter names raise an error. Add a parameter only in a new builder file that
    goes through the gate as a new asset.
  * Randomness: always draw from _stream(seed, "<part name>"), never from global random, so that
    changing one part does not reshuffle the others and the same seed gives the same asset.
"""

import bpy
import math
import random
import json
import hashlib
import sys
import os
from contextlib import contextmanager

ASSET = "fence_wall"
BUILDER_VERSION = "1.0.0"
DEFAULT_SEED = 1863

# ----------------------------------------------------------------------------------------------
# PARAMS: name -> (default, range or [choices], SURFACE, source / reason)
#   SURFACE: VARIANT   = a local model may set it, inside the range
#            PLACEMENT = set from the 1863 layer record; never invented
#            SMITH     = only the genre smith changes it; the range itself is an invariant clamp
# ----------------------------------------------------------------------------------------------
PARAMS = {
    "fence_type":        ("worm", ["worm", "post_rail", "stone"], "PLACEMENT", "digest: the three named period types"),
    "length_m":          (60.0, (3.0, 400.0), "PLACEMENT", "length of the default straight path; a real path overrides it"),
    # --- worm (Virginia rail) fence ---
    "rail_length_m":     (3.35, (3.0, 3.7), "VARIANT", "[A] split rails of 10-12 ft"),
    "worm_angle_deg":    (25.0, (15.0, 35.0), "VARIANT", "[A] panel angle to the fence line; sets the zig-zag width"),
    "worm_height_m":     (1.40, (1.15, 1.60), "VARIANT", "[A] a 'lawful' worm fence stood about 4-5 ft; sim input (digest: height)"),
    "worm_rails":        (7, (6, 10), "VARIANT", "[A] rails per panel; sim input (digest: rail count)"),
    "rail_thickness_m":  (0.11, (0.09, 0.14), "VARIANT", "[A] riven rails roughly 4-5 in across"),
    "stake_and_rider":   (False, (False, True), "VARIANT", "[A] crossed stakes at the corners holding a top rider rail"),
    # --- post-and-rail ---
    "post_spacing_m":    (3.05, (2.4, 3.2), "VARIANT", "[A] about 10 ft bays"),
    "post_height_m":     (1.40, (1.20, 1.60), "VARIANT", "[A] post height above grade; sim input (digest: height)"),
    "post_rails":        (4, (3, 5), "VARIANT", "[A] rails mortised through the posts; sim input"),
    # --- stone wall ---
    "wall_height_m":     (0.85, (0.50, 1.40), "VARIANT", "[A] dry fieldstone field walls, mostly waist height or lower"),
    "wall_base_width_m": (0.75, (0.50, 1.10), "VARIANT", "[A] base width of a dry wall"),
    "wall_batter":       (0.70, (0.55, 0.85), "VARIANT", "[A] top width / base width: dry walls taper"),
    "wall_rail_topped":  (False, (False, True), "VARIANT", "[A] a single rail on short posts set along the wall top"),
    # --- condition (all types) ---
    "sturdiness":        (0.5, (0.0, 1.0), "PLACEMENT", "state of repair; sim input (digest: sturdiness). Emmitsburg Road: set high"),
    "disrepair":         (0.05, (0.0, 0.3), "VARIANT", "share of rails missing or fallen (geometry); rot and moss are texture"),
    "rail_jitter_m":     (0.02, (0.0, 0.05), "VARIANT", "hand-laid irregularity of rail ends"),
    "prototypes":        (4, (2, 6), "VARIANT", "prototype variants minted per fence (instancing pool)"),
}

# >>> INVARIANT: fence law (hashed by the adoption gate; do not edit)
CROSS_MIN_MINUTES = 1          # digest: fences cost 1-3 minutes to cross under fire
CROSS_MAX_MINUTES = 3          # digest: same; the readout can never leave this band
BREAKS_FORMATION = True        # digest: fences break formations. Every type, every instance.
PANEL_TRI_BUDGET = 112         # [A] per worm panel or post-rail bay (instanced by the tens of thousands)
WALL_TRI_BUDGET_PER_M = 40     # [A] per metre of stone wall
RAIL_OVERHANG_M = 0.15         # [A] worm rails run past the corner where they cross
WORM_MIN_PITCH_FACTOR = 1.6    # [A] rails of two panels interleave at a corner: pitch >= 1.6 x rail thickness
GROUND_GAP_M = 0.05            # [A] bottom rail rests on a corner stone or chunk, not in the soil
WALL_SEGMENT_M = 2.0           # [A] stone wall instancing unit
WORM_HEIGHT_BAND = (1.10, 1.70)  # [A] genre check on the built height
WALL_HEIGHT_BAND = (0.45, 1.50)  # [A]


def rail_section(rng, t):
    """Split (riven) rail cross-section: a wedge, never a round dowel, never a sawn rectangle.
    [A] Rails were riven from logs (chestnut, oak) into halves, quarters or eighths."""
    w = t * (1.10 + 0.25 * rng.random())
    h = t * (0.85 + 0.25 * rng.random())
    apex = w * 0.25 * (rng.random() - 0.5)
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (apex, h / 2)]   # CCW


def post_section(rng, w):
    """Hewn or split post: an irregular five-sided slab, never a lathe-turned or milled square."""
    j = lambda: (rng.random() - 0.5) * 0.15 * w
    d = w * 0.75
    return [(-w / 2 + j(), -d / 2 + j()), (w / 2 + j(), -d / 2 + j()), (w / 2 + j(), d / 2 + j()),
            (0.0 + j(), d / 2 + 0.12 * w), (-w / 2 + j(), d / 2 + j())]


def crossing_readout(p, height_m):
    """The simulation readout. Mapping is [A] (the smith's); the 1-3 minute band is the digest's.
    Score: more height, set posts, riders and good repair make a fence slower to cross."""
    t = p["fence_type"]
    if t == "worm":
        score = 1 + (1 if p["stake_and_rider"] else 0) + (1 if p["sturdiness"] >= 0.75 else 0)
        throw_down = True      # [A] worm panels can be pulled apart by hand: no posts are set
        cover = "none"
    elif t == "post_rail":
        score = 2 + (1 if p["sturdiness"] >= 0.6 else 0)
        throw_down = False     # [A] posts are set in the ground; men climb, they do not push it over
        cover = "none"
    else:
        score = 1 + (1 if height_m >= 1.0 else 0) + (1 if p["wall_rail_topped"] else 0)
        throw_down = False
        cover = "wall"         # digest: Cemetery Ridge's strength was its stone walls
    if p["disrepair"] >= 0.2:
        score -= 1
    minutes = max(CROSS_MIN_MINUTES, min(CROSS_MAX_MINUTES, score))
    return {"class": {1: "A", 2: "B", 3: "C"}[minutes], "minutes_under_fire": minutes,
            "breaks_formation": BREAKS_FORMATION, "throw_down": throw_down, "cover": cover,
            "height_m": round(height_m, 2)}
# <<< INVARIANT


# Materials: the contract with the texture pass. Names are fixed; colours are viewport only.
MATERIALS = {
    "rail":  ("M_rail_split_oak_chestnut", (0.42, 0.36, 0.28, 1.0)),
    "post":  ("M_post_hewn_oak", (0.38, 0.32, 0.25, 1.0)),
    "stone": ("M_stone_fieldstone_dry", (0.55, 0.53, 0.48, 1.0)),
}

# ==============================================================================================
# Shared geometry kernel (identical in all four Foundry builders; pure Python so the geometry
# hash does not depend on Blender's operators). Safe to read, not a place for variants.
# ==============================================================================================
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def M_t(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]


def M_rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]


def M_rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0]]


def M_ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0]]


def M_s(sx, sy, sz):
    return [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]


def mat_mul(A, B):
    R = [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    t = [sum(A[i][k] * B[k][3] for k in range(3)) + A[i][3] for i in range(3)]
    return [R[i] + [t[i]] for i in range(3)]


def apply(M, p):
    return tuple(M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3))


def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    l = math.sqrt(v_dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def frame(w):
    """Right-handed basis (u, v, w) with w along the given direction."""
    w = v_norm(w)
    up = (0.0, 0.0, 1.0) if abs(w[2]) < 0.95 else (1.0, 0.0, 0.0)
    u = v_norm(v_cross(up, w))
    return u, v_cross(w, u), w


class Geo:
    """Vertex/face/material lists. All faces wound counter-clockwise seen from outside."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []
        self._xf = [IDENT]

    @contextmanager
    def at(self, M):
        self._xf.append(mat_mul(self._xf[-1], M))
        try:
            yield
        finally:
            self._xf.pop()

    def vert(self, p):
        self.v.append(apply(self._xf[-1], p))
        return len(self.v) - 1

    def face(self, idx, mat):
        self.f.append(tuple(idx))
        self.m.append(mat)

    def ring(self, c, u, v, pts):
        return [self.vert((c[0] + u[0] * x + v[0] * y, c[1] + u[1] * x + v[1] * y, c[2] + u[2] * x + v[2] * y))
                for x, y in pts]

    def prism(self, p0, p1, sec, mat, sec1=None, caps=True, spin=0.0):
        """Extrude a CCW 2D section from p0 to p1 (optionally morphing to sec1)."""
        u, v, w = frame(v_sub(p1, p0))
        if spin:
            c, s = math.cos(spin), math.sin(spin)
            u, v = v_add(v_mul(u, c), v_mul(v, s)), v_sub(v_mul(v, c), v_mul(u, s))
        a = self.ring(p0, u, v, sec)
        b = self.ring(p1, u, v, sec1 or sec)
        n = len(sec)
        for i in range(n):
            j = (i + 1) % n
            self.face([a[i], a[j], b[j], b[i]], mat)
        if caps:
            self.face(list(reversed(a)), mat)
            self.face(b, mat)

    def box(self, c, size, mat, bottom=True):
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        idx = [self.vert((c[0] + (sx if i & 1 else -sx), c[1] + (sy if i & 2 else -sy), c[2] + (sz if i & 4 else -sz)))
               for i in range(8)]
        quads = [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        if bottom:
            quads.append((0, 2, 3, 1))
        for q in quads:
            self.face([idx[k] for k in q], mat)

    def lathe(self, profile, origin, axis, segs, mat, phase=0.0):
        """Surface of revolution. profile = [(s, r)] along axis; r == 0 makes a pole.
        mat may be one key or a list with one key per profile segment."""
        u, v, w = frame(axis)
        rings = []
        for s, r in profile:
            c = v_add(origin, v_mul(w, s))
            if r <= 1e-9:
                rings.append([self.vert(c)])
            else:
                pts = [(r * math.cos(phase + 2 * math.pi * k / segs), r * math.sin(phase + 2 * math.pi * k / segs))
                       for k in range(segs)]
                rings.append(self.ring(c, u, v, pts))
        for k in range(len(rings) - 1):
            a, b = rings[k], rings[k + 1]
            mk = mat[k] if isinstance(mat, list) else mat
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1:
                    self.face([a[0], b[j], b[i]], mk)
                elif len(b) == 1:
                    self.face([a[i], a[j], b[0]], mk)
                else:
                    self.face([a[i], a[j], b[j], b[i]], mk)

    def tube(self, pts, radii, sides, mat, cap_end=True):
        """Branch or limb along a polyline, parallel-transported rings, pointed tip."""
        n = len(pts)
        tans = []
        for i in range(n):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            tans.append(v_norm(v_sub(b, a)))
        u, v, w = frame(tans[0])
        rings = []
        for i in range(n):
            t = tans[i]
            u = v_norm(v_sub(u, v_mul(t, v_dot(u, t))))
            v = v_cross(t, u)
            r = radii[i]
            sec = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            rings.append(self.ring(pts[i], u, v, sec))
        for k in range(n - 1):
            a, b = rings[k], rings[k + 1]
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], mat)
        if cap_end:
            tip = self.vert(v_add(pts[-1], v_mul(tans[-1], radii[-1] * 1.5)))
            b = rings[-1]
            for i in range(sides):
                self.face([b[i], b[(i + 1) % sides], tip], mat)

    def ellipsoid(self, c, r, rings, segs, mat, rng=None, jitter=0.0):
        rx, ry, rz = r
        jit = (lambda: 1.0 + (rng.random() - 0.5) * 2 * jitter) if rng else (lambda: 1.0)
        top = self.vert((c[0], c[1], c[2] + rz * jit()))
        bot = self.vert((c[0], c[1], c[2] - rz * jit()))
        lat = []
        for k in range(1, rings):
            ph = math.pi * k / rings
            z, rr = math.cos(ph), math.sin(ph)
            row = []
            for i in range(segs):
                th = 2 * math.pi * i / segs
                j = jit()
                row.append(self.vert((c[0] + rx * rr * math.cos(th) * j, c[1] + ry * rr * math.sin(th) * j, c[2] + rz * z * j)))
            lat.append(row)
        for i in range(segs):
            j = (i + 1) % segs
            self.face([top, lat[0][i], lat[0][j]], mat)
            self.face([bot, lat[-1][j], lat[-1][i]], mat)
        for k in range(len(lat) - 1):
            A, B = lat[k], lat[k + 1]
            for i in range(segs):
                j = (i + 1) % segs
                self.face([A[i], B[i], B[j], A[j]], mat)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def digest(self):
        h = hashlib.sha256()
        for p in self.v:
            h.update(("%.4f,%.4f,%.4f;" % p).encode())
        for f, m in zip(self.f, self.m):
            h.update((",".join(map(str, f)) + ":" + m + ";").encode())
        return h.hexdigest()[:16]


def _stream(seed, name):
    """Independent deterministic random stream per named part."""
    d = hashlib.sha256(("%s|%d|%s" % (ASSET, seed, name)).encode()).digest()
    return random.Random(int.from_bytes(d[:8], "big"))


def _as_bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "on")
    return bool(v)


def resolve(overrides):
    """Apply overrides to PARAMS. Unknown names raise. Out-of-range values are clamped AND recorded."""
    unknown = sorted(set(overrides) - set(PARAMS))
    if unknown:
        raise KeyError("unknown parameter(s) for %s: %s" % (ASSET, ", ".join(unknown)))
    p, clamps = {}, []
    for k, (d, rng, surface, src) in PARAMS.items():
        v = overrides.get(k, d)
        if isinstance(rng, list):
            v = str(v)
            if v not in rng:
                clamps.append("%s:%s->%s" % (k, v, d))
                v = d
        elif isinstance(d, bool):
            v = _as_bool(v)
        else:
            v = int(round(float(v))) if isinstance(d, int) else float(v)
            c = min(max(v, rng[0]), rng[1])
            if c != v:
                clamps.append("%s:%s->%s" % (k, v, c))
            v = c
        p[k] = v
    return p, clamps


def _uv_for_face(verts):
    """World-scale box projection: 1 UV unit = 1 metre, so texture scale is a fact."""
    nx = ny = nz = 0.0
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    ax, ay, az = abs(nx), abs(ny), abs(nz)
    if az >= ax and az >= ay:
        return [(p[0], p[1]) for p in verts]
    if ax >= ay:
        return [(p[1], p[2]) for p in verts]
    return [(p[0], p[2]) for p in verts]


def _material(key):
    name, rgba = MATERIALS[key]
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
    return m


def to_blender(geo, name, coll):
    """Pure-Python geometry -> one Blender mesh object. Returns (object, triangle count)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geo.v, [], geo.f)
    keys = []
    for k in geo.m:
        if k not in keys:
            keys.append(k)
    for k in keys:
        mesh.materials.append(_material(k))
    mesh.polygons.foreach_set("material_index", [keys.index(k) for k in geo.m])
    uvl = mesh.uv_layers.new(name="UVMap")
    flat = []
    for f in geo.f:
        for uv in _uv_for_face([geo.v[i] for i in f]):
            flat.extend(uv)
    uvl.data.foreach_set("uv", flat)
    mesh.update()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj, len(mesh.loop_triangles)


def _mint_collection(seed):
    name = "MINT_%s_%d" % (ASSET, seed)
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    else:
        for ch in list(c.children):
            for o in list(ch.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(ch)
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return c


def _file_sha():
    try:
        return hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16]
    except Exception:
        return "unknown"


def invariant_hash():
    """Hash of the text between the INVARIANT markers. The adoption gate compares it."""
    try:
        src = open(__file__, encoding="utf-8").read()
    except Exception:
        return "unknown"
    out, on = [], False
    for line in src.splitlines():
        if line.startswith("# >>> INVARIANT"):
            on = True
        if on:
            out.append(line.rstrip())
        if line.startswith("# <<< INVARIANT"):
            on = False
    return hashlib.sha256("\n".join(out).encode()).hexdigest()[:16]

# ==============================================================================================
# Placement along a path (shared by all three types)
# ==============================================================================================


class Path:
    def __init__(self, pts):
        self.pts = [(float(x), float(y)) for x, y in pts]
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.length = self.cum[-1]

    def at(self, s):
        """(x, y, heading) at arc length s."""
        s = min(max(s, 0.0), self.length)
        for i in range(len(self.pts) - 1):
            if s <= self.cum[i + 1] or i == len(self.pts) - 2:
                a, b = self.pts[i], self.pts[i + 1]
                seg = (self.cum[i + 1] - self.cum[i]) or 1.0
                t = (s - self.cum[i]) / seg
                return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0])
        return self.pts[-1][0], self.pts[-1][1], 0.0


def _span(p0, p1):
    """Instance transform for a prototype built along local +X of length 1 unit-scaled."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    return math.hypot(dx, dy), math.atan2(dy, dx)

# ==============================================================================================
# Prototypes
# ==============================================================================================


def _worm_geometry(p):
    """Derived worm numbers. Height is the genre variable; rail count adapts if it cannot interleave."""
    t = p["rail_thickness_m"]
    n = p["worm_rails"]
    rider = 0.22 if p["stake_and_rider"] else 0.0
    usable = p["worm_height_m"] - rider - GROUND_GAP_M - t
    while n > 3 and usable / (n - 0.5) < WORM_MIN_PITCH_FACTOR * t:
        n -= 1                       # recorded in the readout as rails_used
    pitch = usable / (n - 0.5)
    chord = p["rail_length_m"] - 2 * RAIL_OVERHANG_M
    th = math.radians(p["worm_angle_deg"])
    return n, pitch, chord, chord * math.cos(th), chord * math.sin(th)


def proto_worm(seed, p, variant, parity):
    rng = _stream(seed, "worm/v%d/p%d" % (variant, parity))
    g = Geo()
    n, pitch, chord, adv, swing = _worm_geometry(p)
    t, j = p["rail_thickness_m"], p["rail_jitter_m"]
    for i in range(n):
        if i > 0 and rng.random() < p["disrepair"]:
            continue                                   # a missing rail; the bottom rail stays
        z = GROUND_GAP_M + t / 2 + pitch * (i + 0.5 * parity)
        a = (-RAIL_OVERHANG_M + (rng.random() - .5) * j, (rng.random() - .5) * 2 * j, z + (rng.random() - .5) * j)
        b = (chord + RAIL_OVERHANG_M + (rng.random() - .5) * j, (rng.random() - .5) * 2 * j, z + (rng.random() - .5) * j)
        g.prism(a, b, rail_section(rng, t), "rail", spin=rng.random() * 2 * math.pi)
    if p["stake_and_rider"]:
        top = GROUND_GAP_M + pitch * (n - 0.5) + t
        for side in (-1, 1):
            g.prism((0.0, side * 0.45, -0.05), (0.0, -side * 0.12, top + 0.32), rail_section(rng, t * 0.8), "rail")
        g.prism((-RAIL_OVERHANG_M, 0.0, top + 0.16), (chord + RAIL_OVERHANG_M, 0.0, top + 0.16),
                rail_section(rng, t), "rail", spin=rng.random() * 6.283)
    return g


def proto_post_bay(seed, p, variant, with_rails=True, z0=0.0, post_h=None, rails=None, post_w=0.17):
    rng = _stream(seed, "bay/v%d/%d/%.2f" % (variant, int(with_rails), z0))
    g = Geo()
    sp = p["post_spacing_m"]
    post_h = post_h if post_h is not None else p["post_height_m"]
    rails = rails if rails is not None else p["post_rails"]
    g.prism((0.0, 0.0, z0 - 0.05), (0.0, 0.0, z0 + post_h), post_section(rng, post_w), "post")
    if with_rails:
        lo, hi = 0.30, post_h - 0.14
        for i in range(rails):
            if i > 0 and rng.random() < p["disrepair"]:
                continue
            z = z0 + (lo + (hi - lo) * i / max(1, rails - 1) if rails > 1 else hi)
            jj = p["rail_jitter_m"]
            g.prism((-0.05, (rng.random() - .5) * jj, z), (sp + 0.05, (rng.random() - .5) * jj, z + (rng.random() - .5) * jj),
                    rail_section(rng, p["rail_thickness_m"] * 0.85), "rail", spin=rng.random() * 6.283)
    return g


def _wall_profile(p, rng=None):
    b = p["wall_base_width_m"]
    h = p["wall_height_m"]
    top = b * p["wall_batter"]
    j = (lambda s: (rng.random() - 0.5) * 2 * s) if rng else (lambda s: 0.0)
    # Right side up, over the top, down the left: CCW in the (Y, Z) section plane. Bottom is open (below grade).
    return [(b / 2 + j(.03), -0.10), (b / 2 * 0.97 + j(.04), h * 0.33 + j(.03)), (top / 2 * 1.08 + j(.04), h * 0.72 + j(.04)),
            (top / 2 + j(.03), h + j(.05)), (0.0 + j(.05), h + 0.05 + j(.06)), (-top / 2 + j(.03), h + j(.05)),
            (-top / 2 * 1.08 + j(.04), h * 0.72 + j(.04)), (-b / 2 * 0.97 + j(.04), h * 0.33 + j(.03)), (-b / 2 + j(.03), -0.10)]


def proto_wall(seed, p, variant):
    rng = _stream(seed, "wall/v%d" % variant)
    g = Geo()
    L = WALL_SEGMENT_M
    xs = [-0.03, L / 3, 2 * L / 3, L + 0.03]       # 3% overlap hides seams on bends
    profs = [_wall_profile(p), _wall_profile(p, rng), _wall_profile(p, rng), _wall_profile(p)]   # canonical ends tile
    rings = []
    for x, prof in zip(xs, profs):
        rings.append([g.vert((x, y, z)) for y, z in prof])
    m = len(profs[0])
    for k in range(3):
        a, b = rings[k], rings[k + 1]
        for i in range(m - 1):
            # profile runs CCW in the (Y,Z) section plane and the extrusion is +X: same winding as Geo.prism
            g.face([a[i], a[i + 1], b[i + 1], b[i]], "stone")
    g.face(list(reversed(rings[0])), "stone")
    g.face(list(rings[-1]), "stone")
    return g

# ==============================================================================================
# Entry point
# ==============================================================================================


def build(seed=DEFAULT_SEED, path=None, quiet=False, **overrides):
    """Deterministic in (seed, params, path). Returns the receipt dict; prints it unless quiet."""
    p, clamps = resolve(overrides)
    if path is None:
        path = [(0.0, 0.0), (p["length_m"], 0.0)]
    P = Path(path)
    coll = _mint_collection(seed)
    proto_coll = bpy.data.collections.new("PROTO_%s_%d" % (ASSET, seed))
    coll.children.link(proto_coll)
    proto_coll.hide_render = True

    protos, instances = {}, []
    pick = _stream(seed, "placement")
    k_var = p["prototypes"]
    budget_ok = True
    ftype = p["fence_type"]
    readout_extra = {}

    def mint(key, geo):
        obj, tris = to_blender(geo, "%s_%s_%d_%s" % (ASSET, ftype, seed, key), proto_coll)
        protos[key] = {"obj": obj, "tris": tris, "hash": geo.digest()}
        return tris

    def place(key, x, y, z, rot, sx=1.0):
        o = bpy.data.objects.new("%s_i%05d" % (protos[key]["obj"].name, len(instances)), protos[key]["obj"].data)
        o.location = (x, y, z)
        o.rotation_euler = (0.0, 0.0, rot)
        o.scale = (sx, 1.0, 1.0)
        coll.objects.link(o)
        instances.append({"proto": key, "loc": [round(x, 4), round(y, 4), round(z, 4)], "rot_z": round(rot, 6), "scale_x": round(sx, 5)})

    if ftype == "worm":
        n_used, pitch, chord, adv, swing = _worm_geometry(p)
        for v in range(k_var):
            for par in (0, 1):
                if mint("v%d_p%d" % (v, par), proto_worm(seed, p, v, par)) > PANEL_TRI_BUDGET:
                    budget_ok = False
        N = max(1, int(round(P.length / adv)))
        corners = []
        for k in range(N + 1):
            x, y, h = P.at(P.length * k / N)
            side = 1 if k % 2 == 0 else -1
            corners.append((x - math.sin(h) * side * swing / 2, y + math.cos(h) * side * swing / 2))
        for k in range(N):
            L, rot = _span(corners[k], corners[k + 1])
            place("v%d_p%d" % (pick.randrange(k_var), k % 2), corners[k][0], corners[k][1], 0.0, rot, L / chord)
        height = GROUND_GAP_M + pitch * (n_used - 0.5) + p["rail_thickness_m"] + (0.22 if p["stake_and_rider"] else 0.0)
        readout_extra = {"rails_used": n_used, "advance_m": round(adv, 3), "zigzag_width_m": round(swing, 3)}
    elif ftype == "post_rail":
        for v in range(k_var):
            if mint("bay%d" % v, proto_post_bay(seed, p, v)) > PANEL_TRI_BUDGET:
                budget_ok = False
        mint("endpost", proto_post_bay(seed, p, 99, with_rails=False))
        N = max(1, int(round(P.length / p["post_spacing_m"])))
        pts = [P.at(P.length * k / N) for k in range(N + 1)]
        for k in range(N):
            L, rot = _span(pts[k], pts[k + 1])
            place("bay%d" % pick.randrange(k_var), pts[k][0], pts[k][1], 0.0, rot, L / p["post_spacing_m"])
        place("endpost", pts[-1][0], pts[-1][1], 0.0, pts[-1][2])
        height = p["post_height_m"]
    else:
        for v in range(k_var):
            tri = mint("seg%d" % v, proto_wall(seed, p, v))
            if tri > WALL_TRI_BUDGET_PER_M * WALL_SEGMENT_M:
                budget_ok = False
        N = max(1, int(round(P.length / WALL_SEGMENT_M)))
        pts = [P.at(P.length * k / N) for k in range(N + 1)]
        for k in range(N):
            L, rot = _span(pts[k], pts[k + 1])
            place("seg%d" % pick.randrange(k_var), pts[k][0], pts[k][1], 0.0, rot, L / WALL_SEGMENT_M)
        height = p["wall_height_m"]
        if p["wall_rail_topped"]:
            for v in range(2):
                mint("top%d" % v, proto_post_bay(seed, p, 50 + v, z0=p["wall_height_m"] - 0.25, post_h=0.85, rails=1, post_w=0.13))
            M = max(1, int(round(P.length / p["post_spacing_m"])))
            tp = [P.at(P.length * k / M) for k in range(M + 1)]
            for k in range(M):
                L, rot = _span(tp[k], tp[k + 1])
                place("top%d" % pick.randrange(2), tp[k][0], tp[k][1], 0.0, rot, L / p["post_spacing_m"])
            height = p["wall_height_m"] + 0.60

    # Realised triangle count = what the instances draw at LOD0. Geometry hash covers prototypes + transforms.
    tris = sum(protos[i["proto"]]["tris"] for i in instances)
    h = hashlib.sha256()
    for key in sorted(protos):
        h.update((key + protos[key]["hash"]).encode())
    h.update(json.dumps(instances, sort_keys=True).encode())
    geo_hash = h.hexdigest()[:16]

    sim = crossing_readout(p, height)
    sim.update(readout_extra)
    band = WORM_HEIGHT_BAND if ftype == "worm" else (WALL_HEIGHT_BAND if ftype == "stone" else (1.15, 1.65))
    checks = {
        "budget": budget_ok,
        "height_band": band[0] <= (p["wall_height_m"] if ftype == "stone" else height) <= band[1],
        "minutes_in_digest_band": CROSS_MIN_MINUTES <= sim["minutes_under_fire"] <= CROSS_MAX_MINUTES,
        "breaks_formation": sim["breaks_formation"] is True,
    }
    receipt = {
        "asset": ASSET, "seed": seed, "params": p, "clamped": clamps,
        "tris": tris, "proto_tris": sum(v["tris"] for v in protos.values()), "instances": len(instances),
        "path_length_m": round(P.length, 3), "tris_per_m": round(tris / max(P.length, 1e-6), 1),
        "hash": geo_hash, "crossing": sim, "checks": checks, "genre_ok": all(checks.values()) and not clamps,
    }
    receipt["_sidecar"] = {"asset": ASSET, "seed": seed, "path": [list(map(float, q)) for q in P.pts],
                           "sim": sim, "prototypes": {k: protos[k]["obj"].name for k in protos}, "instances": instances}
    if not quiet:
        print_receipt(receipt)
    return receipt


def print_receipt(r):
    show = {k: v for k, v in r.items() if not k.startswith("_")}
    print("RECEIPT " + json.dumps(show, sort_keys=True, separators=(",", ":")))


def selftest():
    ok_all = True
    for s in (DEFAULT_SEED, 1, 2, 3):
        for ft in ("worm", "post_rail", "stone"):
            a = build(s, quiet=True, fence_type=ft)
            b = build(s, quiet=True, fence_type=ft)
            ok = a["hash"] == b["hash"] and a["tris"] == b["tris"] and a["genre_ok"]
            ok_all &= ok
            print("SELFTEST %s seed=%d type=%s tris=%d hash=%s class=%s genre_ok=%s deterministic=%s" % (
                ASSET, s, ft, a["tris"], a["hash"], a["crossing"]["class"], a["genre_ok"], a["hash"] == b["hash"]))
    probe = build(1, quiet=True, worm_rails=40)
    clamp_ok = bool(probe["clamped"]) and not probe["genre_ok"]
    try:
        build(1, quiet=True, barbed_wire=True)
        unknown_ok = False
    except KeyError:
        unknown_ok = True
    print("SELFTEST %s clamp_probe=%s unknown_param_rejected=%s invariant_hash=%s" % (ASSET, clamp_ok, unknown_ok, invariant_hash()))
    ok_all &= clamp_ok and unknown_ok
    print("SELFTEST %s %s" % (ASSET, "PASS" if ok_all else "FAIL"))
    return ok_all


def _write_outputs(receipt, opts):
    if "sidecar" in opts:
        with open(opts["sidecar"], "w") as fh:
            json.dump(receipt["_sidecar"], fh, indent=1)
    if "registry" in opts:
        line = {"asset": ASSET, "builder_version": BUILDER_VERSION, "builder_sha": _file_sha(),
                "invariant_hash": invariant_hash(), "blender": bpy.app.version_string,
                "seed": receipt["seed"], "params": receipt["params"], "tris": receipt["tris"], "hash": receipt["hash"],
                "readout": receipt.get("crossing"), "genre_ok": receipt["genre_ok"],
                "source": {"source": opts.get("source", "unsourced"), "date": opts.get("source-date", ""),
                           "independence": opts.get("independence", "unclassified")}}
        with open(opts["registry"], "a") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")
    if "export" in opts:
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.collections["MINT_%s_%d" % (ASSET, receipt["seed"])].all_objects:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=opts["export"], use_selection=True, export_yup=True)


def _cli(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    seed, ov, opts, i = DEFAULT_SEED, {}, {}, 0
    while i < len(argv):
        a = argv[i]
        if a == "--seed":
            seed = int(argv[i + 1]); i += 2
        elif a == "--selftest":
            opts["selftest"] = True; i += 1
        elif a in ("--registry", "--sidecar", "--export", "--source", "--source-date", "--independence"):
            opts[a[2:]] = argv[i + 1]; i += 2
        elif "=" in a:
            k, v = a.split("=", 1)
            try:
                ov[k] = json.loads(v)
            except ValueError:
                ov[k] = v
            i += 1
        else:
            raise SystemExit("unknown argument: " + a)
    if opts.get("selftest"):
        sys.exit(0 if selftest() else 1)
    path = ov.pop("path", None)
    r = build(seed, path=path, **ov)
    _write_outputs(r, opts)


if __name__ == "__main__":
    _cli(sys.argv)
```

## B2. farmstead.py: Pennsylvania farmhouse and bank barn, one placed unit

File: `gettysburg/builders/farmstead.py` (737 lines). Default receipt, as printed on bpy 4.2.0:

```
RECEIPT {"asset":"farmstead","checks":{"barn_longer_than_deep":true,"budget":true,"facade_wider_than_deep":true,"gable_roofs_only":true,"separation_band":true},"clamped":[],"genre_ok":true,"hash":"2bc87846131d91a0","params":{"barn_depth_m":13.0,"barn_eave_h_m":5.5,"barn_gable_ends":"stone","barn_heading_deg":0.0,"barn_length_m":24.0,"barn_lower_h_m":2.6,"barn_offset_x_m":-28.0,"barn_offset_y_m":-36.0,"barn_roof_pitch_deg":40.0,"barnyard_wall":"stone","bays":5,"chimneys":2,"forebay_m":2.0,"house_depth_m":8.0,"house_material":"stone","house_width_m":11.5,"kitchen_ell":true,"porch":false,"ramp_drop_m":0.8,"ramp_length_m":6.0,"roof_pitch_deg":40.0,"shutters":true,"storey_height_m":2.85,"storeys":2,"yard_depth_m":12.0},"readout":{"barn_downhill_wall_m":14.39,"barn_ridge_above_floor_m":11.79,"house_ridge_m":9.41,"openings_front":5,"separation_m":37.2},"seed":1863,"tris":2314,"tris_barn":314,"tris_house":2000}
```

Selftest result: `SELFTEST farmstead PASS`

```python
"""
farmstead.py -- FOUNDRY BUILDER: Pennsylvania farmhouse + bank barn, one placed unit, with yard logic
Gettysburg simulation, Round 4 (genre smith). Blender 4.0.2 (bpy). Units: metres.

WHAT IT MAKES: a two-storey stone or brick farmhouse (digest: every farmstead is a stone or brick
house + a barn + an orchard + fences) and a Pennsylvania bank barn in the Trostle / Codori manner:
masonry lower (stable) storey, frame upper storey with a cantilevered FOREBAY on the downhill side,
and an earth ramp (the "bank") to the threshing-floor doors on the uphill side. Plus the barnyard
enclosure on the forebay side and the yard record (footprints, lane, barnyard wall) in the sidecar.
The orchard and the field fences of a farm are minted by orchard.py and fence_wall.py.

ORIGIN / AXES: origin = midpoint of the house's front wall at grade. +Y = out of the front door,
toward the road. +Z up. Blender +Y becomes Godot -Z (forward) through the glTF exporter.
Two objects: <name>_house (origin as above) and <name>_barn (its own origin: centre of the
threshing-floor doorway sill on the UPHILL side, at uphill grade; barn +Y = forebay = downhill).
The barn's anchor (x, y, heading) relative to the house is in the sidecar, so the engine drapes
each building onto the lidar ground at its own anchor while keeping the yard layout. A bank barn
cannot be placed on flat ground without its bank: the engine must seat the forebay side downhill.

DETAIL RULE (Stage 2 falsity 13 / Stage 5 item 26): hero tier by count and by distance (a few
dozen farmsteads, seen close in the Peach Orchard and Emmitsburg Road scenes), never by fame.
Budget 30,000 triangles for house + barn + yard. Masonry coursing, shingles, board seams,
whitewash and weathering are the TEXTURE pass.

HOW TO RUN:
  blender -b --factory-startup -P farmstead.py -- --seed 11 house_material=brick bays=5
  python farmstead.py --selftest
Prints ONE line: RECEIPT {...} with seed, params, triangle count, geometry hash and yard readout.

FOR THE LOCAL MODEL THAT WILL EDIT THIS FILE LATER (for example a Virginia farmhouse):
  * VARIANT parameters may be set inside their ranges; PLACEMENT ones come from the 1863 layer.
  * The INVARIANT block is the Adams County genre. A Virginia house is a NEW FILE with its own
    invariant block, reviewed by the smith; do not loosen these clamps to reach it.
  * Randomness only through _stream(seed, "<part>").
"""

import bpy
import math
import random
import json
import hashlib
import sys
import os
from contextlib import contextmanager

ASSET = "farmstead"
BUILDER_VERSION = "1.0.0"
DEFAULT_SEED = 1863

PARAMS = {
    "house_material":     ("stone", ["stone", "brick"], "PLACEMENT", "digest: stone or brick house; which one is a fact per farm"),
    "house_width_m":      (11.5, (9.0, 14.0), "VARIANT", "[A] eave-side facade 30-46 ft; PLACEMENT where a survey gives it"),
    "house_depth_m":      (8.0, (6.5, 10.0), "VARIANT", "[A] 21-33 ft deep"),
    "storeys":            (2, (1, 2), "VARIANT", "[A] two full storeys usual; 1 = storey-and-a-half with knee wall"),
    "storey_height_m":    (2.85, (2.6, 3.1), "VARIANT", "[A]"),
    "bays":               (5, (3, 5), "VARIANT", "[A] facade window bays; 4 bays gives the two-door Pennsylvania front"),
    "roof_pitch_deg":     (40.0, (35.0, 45.0), "VARIANT", "[A] gable roofs about 9-12 in 12"),
    "chimneys":           (2, (1, 2), "VARIANT", "[A] interior gable-end chimneys"),
    "shutters":           (True, (False, True), "VARIANT", "[A] board shutters on the ground floor and above"),
    "porch":              (False, (False, True), "VARIANT", "[A] plain shed-roof porch on square posts, never turned or sawn trim"),
    "kitchen_ell":        (True, (False, True), "VARIANT", "[A] rear kitchen wing"),
    "barn_length_m":      (24.0, (18.0, 30.0), "VARIANT", "[A] bank barns 60-100 ft long"),
    "barn_depth_m":       (13.0, (11.0, 15.0), "VARIANT", "[A] 35-50 ft deep, forebay excluded"),
    "barn_lower_h_m":     (2.6, (2.4, 2.9), "VARIANT", "[A] stable storey height"),
    "barn_eave_h_m":      (5.5, (4.5, 6.5), "VARIANT", "[A] threshing floor to eave"),
    "barn_roof_pitch_deg": (40.0, (35.0, 45.0), "VARIANT", "[A]"),
    "forebay_m":          (2.0, (1.5, 2.5), "VARIANT", "[A] cantilevered overhang, 5-8 ft"),
    "barn_gable_ends":    ("stone", ["stone", "frame"], "PLACEMENT", "[A] stone-end or frame-gable bank barn; a fact per farm"),
    "barnyard_wall":      ("stone", ["stone", "board"], "PLACEMENT", "[A] barnyard enclosure"),
    "barn_offset_x_m":    (-28.0, (-70.0, 70.0), "PLACEMENT", "barn anchor relative to the house, from the 1863 layer"),
    "barn_offset_y_m":    (-36.0, (-90.0, -12.0), "PLACEMENT", "barn stands behind the house, away from the road"),
    "barn_heading_deg":   (0.0, (-180.0, 180.0), "PLACEMENT", "barn +Y (forebay) points downhill: from the ground model"),
    "ramp_length_m":      (6.0, (3.0, 12.0), "PLACEMENT", "length of the earth bank: from the ground model"),
    "ramp_drop_m":        (0.8, (0.0, 2.0), "PLACEMENT", "fall of the bank away from the barn: from the ground model"),
    "yard_depth_m":       (12.0, (8.0, 18.0), "VARIANT", "[A] barnyard depth in front of the forebay"),
}

# >>> INVARIANT: Adams County 1863 farmstead law (hashed by the adoption gate; do not edit)
ROOF_FORM = "gable"            # [A] gable roofs only. No gambrel, no mansard, no hip on these buildings.
WINDOW_W, WINDOW_H = 0.95, 1.60    # [A] six-over-six sash opening; upper storey 0.95 x 1.45
WINDOW_H_UPPER = 1.45
SILL_H = 0.80                  # [A] above the floor
FLOOR_RAISE_M = 0.35           # [A] ground floor raised on the foundation; a stone step at each door
FACADE_SYMMETRIC = True        # [A] openings symmetric about the facade centre (Georgian discipline)
BARN_LOWER_MASONRY = True      # [A] bank barn stable storey is masonry; the forebay is on the downhill side
BARN_HAS_BANK = True           # [A] threshing floor reached by an earth ramp on the uphill side
SEPARATION_BAND_M = (20.0, 95.0)   # [A] house-to-barn centre distance
TRI_BUDGET = 30000             # [A] hero tier, house + barn + yard
# <<< INVARIANT

MATERIALS = {
    "stone":   ("M_wall_fieldstone_coursed", (0.58, 0.55, 0.50, 1.0)),
    "brick":   ("M_wall_brick_common_bond", (0.55, 0.28, 0.20, 1.0)),
    "roof":    ("M_roof_wood_shingle", (0.35, 0.31, 0.27, 1.0)),
    "trim":    ("M_trim_wood_painted", (0.82, 0.80, 0.74, 1.0)),
    "glass":   ("M_glass_period_sash", (0.10, 0.12, 0.13, 1.0)),
    "shutter": ("M_shutter_board", (0.30, 0.25, 0.20, 1.0)),
    "door":    ("M_door_board", (0.32, 0.24, 0.17, 1.0)),
    "boards":  ("M_barn_siding_vertical_board", (0.42, 0.34, 0.27, 1.0)),
    "barndoor": ("M_barn_door_board", (0.38, 0.30, 0.23, 1.0)),
    "void":    ("M_void_dark", (0.03, 0.03, 0.03, 1.0)),
    "earth":   ("M_earth_bank", (0.40, 0.33, 0.24, 1.0)),
    "post":    ("M_post_hewn_oak", (0.38, 0.32, 0.25, 1.0)),
    "lstone":  ("M_stone_fieldstone_dry", (0.55, 0.53, 0.48, 1.0)),
}

# ==============================================================================================
# Shared geometry kernel (identical in all four Foundry builders; pure Python so the geometry
# hash does not depend on Blender's operators). Safe to read, not a place for variants.
# ==============================================================================================
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def M_t(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]


def M_rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]


def M_rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0]]


def M_ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0]]


def M_s(sx, sy, sz):
    return [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]


def mat_mul(A, B):
    R = [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    t = [sum(A[i][k] * B[k][3] for k in range(3)) + A[i][3] for i in range(3)]
    return [R[i] + [t[i]] for i in range(3)]


def apply(M, p):
    return tuple(M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3))


def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    l = math.sqrt(v_dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def frame(w):
    """Right-handed basis (u, v, w) with w along the given direction."""
    w = v_norm(w)
    up = (0.0, 0.0, 1.0) if abs(w[2]) < 0.95 else (1.0, 0.0, 0.0)
    u = v_norm(v_cross(up, w))
    return u, v_cross(w, u), w


class Geo:
    """Vertex/face/material lists. All faces wound counter-clockwise seen from outside."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []
        self._xf = [IDENT]

    @contextmanager
    def at(self, M):
        self._xf.append(mat_mul(self._xf[-1], M))
        try:
            yield
        finally:
            self._xf.pop()

    def vert(self, p):
        self.v.append(apply(self._xf[-1], p))
        return len(self.v) - 1

    def face(self, idx, mat):
        self.f.append(tuple(idx))
        self.m.append(mat)

    def ring(self, c, u, v, pts):
        return [self.vert((c[0] + u[0] * x + v[0] * y, c[1] + u[1] * x + v[1] * y, c[2] + u[2] * x + v[2] * y))
                for x, y in pts]

    def prism(self, p0, p1, sec, mat, sec1=None, caps=True, spin=0.0):
        """Extrude a CCW 2D section from p0 to p1 (optionally morphing to sec1)."""
        u, v, w = frame(v_sub(p1, p0))
        if spin:
            c, s = math.cos(spin), math.sin(spin)
            u, v = v_add(v_mul(u, c), v_mul(v, s)), v_sub(v_mul(v, c), v_mul(u, s))
        a = self.ring(p0, u, v, sec)
        b = self.ring(p1, u, v, sec1 or sec)
        n = len(sec)
        for i in range(n):
            j = (i + 1) % n
            self.face([a[i], a[j], b[j], b[i]], mat)
        if caps:
            self.face(list(reversed(a)), mat)
            self.face(b, mat)

    def box(self, c, size, mat, bottom=True):
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        idx = [self.vert((c[0] + (sx if i & 1 else -sx), c[1] + (sy if i & 2 else -sy), c[2] + (sz if i & 4 else -sz)))
               for i in range(8)]
        quads = [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        if bottom:
            quads.append((0, 2, 3, 1))
        for q in quads:
            self.face([idx[k] for k in q], mat)

    def lathe(self, profile, origin, axis, segs, mat, phase=0.0):
        """Surface of revolution. profile = [(s, r)] along axis; r == 0 makes a pole.
        mat may be one key or a list with one key per profile segment."""
        u, v, w = frame(axis)
        rings = []
        for s, r in profile:
            c = v_add(origin, v_mul(w, s))
            if r <= 1e-9:
                rings.append([self.vert(c)])
            else:
                pts = [(r * math.cos(phase + 2 * math.pi * k / segs), r * math.sin(phase + 2 * math.pi * k / segs))
                       for k in range(segs)]
                rings.append(self.ring(c, u, v, pts))
        for k in range(len(rings) - 1):
            a, b = rings[k], rings[k + 1]
            mk = mat[k] if isinstance(mat, list) else mat
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1:
                    self.face([a[0], b[j], b[i]], mk)
                elif len(b) == 1:
                    self.face([a[i], a[j], b[0]], mk)
                else:
                    self.face([a[i], a[j], b[j], b[i]], mk)

    def tube(self, pts, radii, sides, mat, cap_end=True):
        """Branch or limb along a polyline, parallel-transported rings, pointed tip."""
        n = len(pts)
        tans = []
        for i in range(n):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            tans.append(v_norm(v_sub(b, a)))
        u, v, w = frame(tans[0])
        rings = []
        for i in range(n):
            t = tans[i]
            u = v_norm(v_sub(u, v_mul(t, v_dot(u, t))))
            v = v_cross(t, u)
            r = radii[i]
            sec = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            rings.append(self.ring(pts[i], u, v, sec))
        for k in range(n - 1):
            a, b = rings[k], rings[k + 1]
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], mat)
        if cap_end:
            tip = self.vert(v_add(pts[-1], v_mul(tans[-1], radii[-1] * 1.5)))
            b = rings[-1]
            for i in range(sides):
                self.face([b[i], b[(i + 1) % sides], tip], mat)

    def ellipsoid(self, c, r, rings, segs, mat, rng=None, jitter=0.0):
        rx, ry, rz = r
        jit = (lambda: 1.0 + (rng.random() - 0.5) * 2 * jitter) if rng else (lambda: 1.0)
        top = self.vert((c[0], c[1], c[2] + rz * jit()))
        bot = self.vert((c[0], c[1], c[2] - rz * jit()))
        lat = []
        for k in range(1, rings):
            ph = math.pi * k / rings
            z, rr = math.cos(ph), math.sin(ph)
            row = []
            for i in range(segs):
                th = 2 * math.pi * i / segs
                j = jit()
                row.append(self.vert((c[0] + rx * rr * math.cos(th) * j, c[1] + ry * rr * math.sin(th) * j, c[2] + rz * z * j)))
            lat.append(row)
        for i in range(segs):
            j = (i + 1) % segs
            self.face([top, lat[0][i], lat[0][j]], mat)
            self.face([bot, lat[-1][j], lat[-1][i]], mat)
        for k in range(len(lat) - 1):
            A, B = lat[k], lat[k + 1]
            for i in range(segs):
                j = (i + 1) % segs
                self.face([A[i], B[i], B[j], A[j]], mat)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def digest(self):
        h = hashlib.sha256()
        for p in self.v:
            h.update(("%.4f,%.4f,%.4f;" % p).encode())
        for f, m in zip(self.f, self.m):
            h.update((",".join(map(str, f)) + ":" + m + ";").encode())
        return h.hexdigest()[:16]


def _stream(seed, name):
    """Independent deterministic random stream per named part."""
    d = hashlib.sha256(("%s|%d|%s" % (ASSET, seed, name)).encode()).digest()
    return random.Random(int.from_bytes(d[:8], "big"))


def _as_bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "on")
    return bool(v)


def resolve(overrides):
    """Apply overrides to PARAMS. Unknown names raise. Out-of-range values are clamped AND recorded."""
    unknown = sorted(set(overrides) - set(PARAMS))
    if unknown:
        raise KeyError("unknown parameter(s) for %s: %s" % (ASSET, ", ".join(unknown)))
    p, clamps = {}, []
    for k, (d, rng, surface, src) in PARAMS.items():
        v = overrides.get(k, d)
        if isinstance(rng, list):
            v = str(v)
            if v not in rng:
                clamps.append("%s:%s->%s" % (k, v, d))
                v = d
        elif isinstance(d, bool):
            v = _as_bool(v)
        else:
            v = int(round(float(v))) if isinstance(d, int) else float(v)
            c = min(max(v, rng[0]), rng[1])
            if c != v:
                clamps.append("%s:%s->%s" % (k, v, c))
            v = c
        p[k] = v
    return p, clamps


def _uv_for_face(verts):
    """World-scale box projection: 1 UV unit = 1 metre, so texture scale is a fact."""
    nx = ny = nz = 0.0
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    ax, ay, az = abs(nx), abs(ny), abs(nz)
    if az >= ax and az >= ay:
        return [(p[0], p[1]) for p in verts]
    if ax >= ay:
        return [(p[1], p[2]) for p in verts]
    return [(p[0], p[2]) for p in verts]


def _material(key):
    name, rgba = MATERIALS[key]
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
    return m


def to_blender(geo, name, coll):
    """Pure-Python geometry -> one Blender mesh object. Returns (object, triangle count)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geo.v, [], geo.f)
    keys = []
    for k in geo.m:
        if k not in keys:
            keys.append(k)
    for k in keys:
        mesh.materials.append(_material(k))
    mesh.polygons.foreach_set("material_index", [keys.index(k) for k in geo.m])
    uvl = mesh.uv_layers.new(name="UVMap")
    flat = []
    for f in geo.f:
        for uv in _uv_for_face([geo.v[i] for i in f]):
            flat.extend(uv)
    uvl.data.foreach_set("uv", flat)
    mesh.update()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj, len(mesh.loop_triangles)


def _mint_collection(seed):
    name = "MINT_%s_%d" % (ASSET, seed)
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    else:
        for ch in list(c.children):
            for o in list(ch.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(ch)
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return c


def _file_sha():
    try:
        return hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16]
    except Exception:
        return "unknown"


def invariant_hash():
    """Hash of the text between the INVARIANT markers. The adoption gate compares it."""
    try:
        src = open(__file__, encoding="utf-8").read()
    except Exception:
        return "unknown"
    out, on = [], False
    for line in src.splitlines():
        if line.startswith("# >>> INVARIANT"):
            on = True
        if on:
            out.append(line.rstrip())
        if line.startswith("# <<< INVARIANT"):
            on = False
    return hashlib.sha256("\n".join(out).encode()).hexdigest()[:16]



# ==============================================================================================
# Building blocks
# ==============================================================================================


def rect(w, h, cx=0.0, cy=0.0):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def gabled_block(g, p0, p1, half_w, base_z, eave_z, pitch, wall_mat, roof_mat, cap_mat=None, ov_eave=0.35, ov_gable=0.20, roof_t=0.12):
    """Walls with gable ends + two roof slabs, ridge along p0->p1 (horizontal). Section in (u, v)
    = (across, up). cap_mat lets gable ends differ (stone gables on a frame barn)."""
    ridge_z = eave_z + half_w * math.tan(pitch)
    sec = [(half_w, base_z), (half_w, eave_z), (0.0, ridge_z), (-half_w, eave_z), (-half_w, base_z)]
    u, v, w = frame(v_sub(p1, p0))
    a = g.ring(p0, u, v, sec)
    b = g.ring(p1, u, v, sec)
    for i in range(5):
        j = (i + 1) % 5
        g.face([a[i], a[j], b[j], b[i]], wall_mat)
    g.face(list(reversed(a)), cap_mat or wall_mat)
    g.face(b, cap_mat or wall_mat)
    sp, cp = math.sin(pitch), math.cos(pitch)
    E = (half_w + ov_eave * cp, eave_z - ov_eave * sp)
    R = (0.0, ridge_z + 0.02)
    n = (sp * roof_t, cp * roof_t)
    front = [E, (E[0] + n[0], E[1] + n[1]), (R[0] + n[0], R[1] + n[1]), R]
    back = [(-x, y) for x, y in reversed(front)]
    q0 = v_sub(p0, v_mul(w, ov_gable))
    q1 = v_add(p1, v_mul(w, ov_gable))
    g.prism(q0, q1, front, roof_mat)
    g.prism(q0, q1, back, roof_mat)
    return ridge_z


def window(g, rng, x, y, z, h, shutters, mat_wall):
    """A window unit on a wall whose outward normal is +Y (local). z = sill height."""
    w = WINDOW_W
    g.box((x, y + 0.03, z + h / 2), (w + 0.14, 0.06, h + 0.14), "trim")             # frame
    g.box((x, y + 0.065, z + h / 2), (w - 0.04, 0.02, h - 0.06), "glass")           # sash (muntins are texture)
    g.box((x, y + 0.05, z + h + 0.16), (w + 0.36, 0.10, 0.20), mat_wall)            # lintel / flat arch
    g.box((x, y + 0.06, z - 0.05), (w + 0.26, 0.12, 0.08), "lstone")                # sill
    if shutters:
        if rng.random() < 0.2:                                                      # a closed pair
            g.box((x, y + 0.09, z + h / 2), (w - 0.02, 0.04, h - 0.04), "shutter")
        else:
            for s in (-1, 1):
                g.box((x + s * (w / 2 + 0.07 + w / 4), y + 0.025, z + h / 2), (w / 2, 0.04, h), "shutter")


def door(g, x, y, z0, w=1.0, h=2.1, transom=True):
    g.box((x, y + 0.03, z0 + h / 2), (w + 0.16, 0.06, h + 0.08), "trim")
    g.box((x, y + 0.07, z0 + h / 2), (w, 0.04, h), "door")
    if transom:
        g.box((x, y + 0.03, z0 + h + 0.28), (w + 0.16, 0.06, 0.40), "trim")
        g.box((x, y + 0.065, z0 + h + 0.28), (w - 0.04, 0.02, 0.30), "glass")
    g.box((x, y + 0.40, z0 / 2), (w + 0.6, 0.80, z0), "lstone")                     # stone step


def build_house(seed, p):
    g = Geo()
    rng = _stream(seed, "house")
    W, D = p["house_width_m"], p["house_depth_m"]
    sh = p["storey_height_m"]
    n_st = p["storeys"]
    eave = FLOOR_RAISE_M + n_st * sh + (0.9 if n_st == 1 else 0.0)
    pitch = math.radians(p["roof_pitch_deg"])
    wall = p["house_material"]
    ridge = gabled_block(g, (-W / 2, -D / 2, 0.0), (W / 2, -D / 2, 0.0), D / 2, -0.30, eave, pitch, wall, "roof")
    for k in range(p["chimneys"]):
        x = (W / 2 - 0.55) * (1 if k == 0 else -1)
        top = ridge + 0.65 + rng.random() * 0.25
        g.box((x, -D / 2, (eave - 0.5 + top) / 2), (0.75, 0.55, top - eave + 0.5), wall)
        g.box((x, -D / 2, top + 0.05), (0.85, 0.65, 0.10), wall)                    # corbel course
    bays = p["bays"]
    xs = [-W / 2 + W / bays * (i + 0.5) for i in range(bays)]
    doors = {3: [1], 4: [1, 2], 5: [2]}[bays]
    for st in range(n_st):
        zf = FLOOR_RAISE_M + st * sh
        h = WINDOW_H if st == 0 else WINDOW_H_UPPER
        for i, x in enumerate(xs):
            if st == 0 and i in doors:
                door(g, x, 0.0, FLOOR_RAISE_M)
                continue
            window(g, rng, x, 0.0, zf + SILL_H, h, p["shutters"], wall)
        with g.at(mat_mul(M_t(0.0, -D, 0.0), M_rz(math.pi))):                       # rear wall faces -Y
            for i, x in enumerate(xs):
                if st == 0 and i == bays // 2:
                    door(g, x, 0.0, FLOOR_RAISE_M, transom=False)
                    continue
                window(g, rng, x, 0.0, zf + SILL_H, h, p["shutters"], wall)
    for side in (-1, 1):                                                            # gable-end windows
        with g.at(mat_mul(M_t(side * W / 2, -D / 2, 0.0), M_rz(-side * math.pi / 2))):
            for st in range(n_st):
                zf = FLOOR_RAISE_M + st * sh
                for y in (-D / 4 - 0.2, D / 4 + 0.2):
                    window(g, rng, y, 0.0, zf + SILL_H, WINDOW_H_UPPER, False, wall)
            g.box((0.0, 0.03, eave + 0.9), (0.6, 0.06, 0.75), "trim")              # attic light
            g.box((0.0, 0.065, eave + 0.9), (0.5, 0.02, 0.62), "glass")
    if p["kitchen_ell"]:
        ew, el = min(5.5, W * 0.45), 5.0
        xc = (W / 2 - ew / 2) * (1 if rng.random() < 0.5 else -1)
        e_eave = FLOOR_RAISE_M + sh + 0.6
        gabled_block(g, (xc, -D + 0.2, 0.0), (xc, -D - el, 0.0), ew / 2, -0.30, e_eave, pitch, wall, "roof", ov_gable=0.15)
        c_bot, c_top = e_eave - 0.5, e_eave + ew / 2 * math.tan(pitch) + 0.8                 # kitchen chimney at the far gable
        g.box((xc, -D - el + 0.6, (c_bot + c_top) / 2), (0.6, 0.6, c_top - c_bot), wall)
        with g.at(mat_mul(M_t(xc + ew / 2, -D - el / 2, 0.0), M_rz(-math.pi / 2))):
            window(g, rng, 0.0, 0.0, FLOOR_RAISE_M + SILL_H, WINDOW_H, p["shutters"], wall)
    if p["porch"]:
        pw, pd = W * 0.6, 2.2
        g.box((0.0, pd / 2, FLOOR_RAISE_M / 2), (pw, pd, FLOOR_RAISE_M), "lstone")
        z_hi, z_lo = FLOOR_RAISE_M + 2.95, FLOOR_RAISE_M + 2.55
        g.prism((-pw / 2 - 0.2, pd / 2, 0.0), (pw / 2 + 0.2, pd / 2, 0.0),
                [(-pd / 2 - 0.05, z_hi), (pd / 2 + 0.3, z_lo), (pd / 2 + 0.3, z_lo + 0.08), (-pd / 2 - 0.05, z_hi + 0.08)], "roof")
        for i in range(4):
            x = -pw / 2 + 0.15 + (pw - 0.3) * i / 3
            g.box((x, pd - 0.15, (FLOOR_RAISE_M + z_lo) / 2), (0.13, 0.13, z_lo - FLOOR_RAISE_M), "trim")
    return g, ridge


def build_barn(seed, p):
    """Barn local frame: origin at the uphill threshing-door sill, ridge along X, forebay toward +Y."""
    g = Geo()
    rng = _stream(seed, "barn")
    L, Dd = p["barn_length_m"], p["barn_depth_m"]
    lh, eh, fb = p["barn_lower_h_m"], p["barn_eave_h_m"], p["forebay_m"]
    pitch = math.radians(p["barn_roof_pitch_deg"])
    yc = Dd / 2                                     # barn body centre line (uphill wall at y = 0)
    g.box((0.0, yc, -lh / 2 - 0.15), (L, Dd, lh + 0.3), "stone", bottom=False)    # masonry stable storey
    cap = "stone" if p["barn_gable_ends"] == "stone" else None
    half = (Dd + fb) / 2
    ridge = gabled_block(g, (-L / 2, yc + fb / 2, 0.0), (L / 2, yc + fb / 2, 0.0), half, 0.0, eh, pitch, "boards", "roof", cap_mat=cap, ov_eave=0.45, ov_gable=0.30)
    # forebay: stable doors and small windows under the overhang, on the downhill wall (y = Dd)
    n_doors = max(3, int(L // 5.5))
    for i in range(n_doors):
        x = -L / 2 + L / n_doors * (i + 0.5)
        g.box((x, Dd + 0.03, -lh + 1.0), (1.1, 0.06, 1.95), "barndoor")
        if i < n_doors - 1:
            g.box((x + L / n_doors / 2, Dd + 0.03, -lh + 1.7), (0.55, 0.05, 0.5), "void")
    # threshing-floor (wagon) doors on the uphill wall, one or two floors by length
    floors = [0.0] if L < 25 else [-L / 4, L / 4]
    for x in floors:
        g.box((x, -0.04, 1.9), (3.8, 0.08, 3.8), "barndoor")
        g.box((x, -0.06, 4.0), (4.2, 0.05, 0.20), "boards")                          # door track board
        g.prism((x, 0.0, 0.0), (x, -p["ramp_length_m"], 0.0), rect(4.6, 1.2, 0.0, -0.6),
                "earth", sec1=rect(4.6 + 1.2, 0.6, 0.0, -p["ramp_drop_m"] - 0.3))     # the bank (earth ramp)
    if cap:                                                                             # ventilation slits in stone gables
        for side in (-1, 1):
            for k in range(4):
                yy = yc + fb / 2 + (k - 1.5) * 1.6
                g.box((side * (L / 2 + 0.03), yy, eh * 0.55 + (0.6 if k in (1, 2) else 0.0)), (0.06, 0.12, 0.9), "void")
    # barnyard enclosure on the forebay (downhill) side, at stable-floor level
    yd = p["yard_depth_m"]
    y0, y1 = Dd + fb, Dd + fb + yd
    gate = 3.0
    runs = [((-L / 2, y0), (-L / 2, y1)), ((L / 2, y1), (L / 2, y0)), ((-L / 2, y1), (-gate / 2, y1)), ((gate / 2, y1), (L / 2, y1))]
    for (ax, ay), (bx, by) in runs:
        seg_len = math.hypot(bx - ax, by - ay)
        if p["barnyard_wall"] == "stone":
            g.prism((ax, ay, -lh + 0.45), (bx, by, -lh + 0.45), rect(0.55, 1.05), "lstone")
        else:
            n = max(1, int(round(seg_len / 2.5)))
            for k in range(n + 1):
                t = k / n
                g.box((ax + (bx - ax) * t, ay + (by - ay) * t, -lh + 0.65), (0.13, 0.13, 1.3), "post")
            for zz in (0.45, 0.85, 1.2):
                g.prism((ax, ay, -lh + zz), (bx, by, -lh + zz), rect(0.03, 0.15), "boards")
    return g, ridge, [r for r in runs]


def build(seed=DEFAULT_SEED, quiet=False, **overrides):
    p, clamps = resolve(overrides)
    coll = _mint_collection(seed)
    house, ridge_h = build_house(seed, p)
    barn, ridge_b, runs = build_barn(seed, p)
    o1, t1 = to_blender(house, "%s_%d_house" % (ASSET, seed), coll)
    o2, t2 = to_blender(barn, "%s_%d_barn" % (ASSET, seed), coll)
    hd = math.radians(p["barn_heading_deg"])
    o2.location = (p["barn_offset_x_m"], p["barn_offset_y_m"], 0.0)
    o2.rotation_euler = (0.0, 0.0, hd)
    tris = t1 + t2
    h = hashlib.sha256((house.digest() + barn.digest() + json.dumps([p["barn_offset_x_m"], p["barn_offset_y_m"], p["barn_heading_deg"]])).encode()).hexdigest()[:16]
    W, D = p["house_width_m"], p["house_depth_m"]
    L, Dd, fb = p["barn_length_m"], p["barn_depth_m"], p["forebay_m"]
    Mb = mat_mul(M_t(p["barn_offset_x_m"], p["barn_offset_y_m"], 0.0), M_rz(hd))
    barn_centre = apply(Mb, (0.0, (Dd + fb) / 2, 0.0))
    sep = math.hypot(barn_centre[0], barn_centre[1] + D / 2)

    def poly(pts):
        return [[round(q[0], 3), round(q[1], 3)] for q in pts]
    barn_fp = poly([apply(Mb, (x, y, 0.0)) for x, y in ((-L / 2, 0), (L / 2, 0), (L / 2, Dd + fb), (-L / 2, Dd + fb))])
    yard_runs = [poly([apply(Mb, (a[0], a[1], 0.0)), apply(Mb, (b[0], b[1], 0.0))]) for a, b in runs]
    ramp_door = apply(Mb, (0.0, -p["ramp_length_m"], 0.0))
    lane = poly([(W / 2 + 2.0, -D / 2, 0.0), ((W / 2 + 2.0 + ramp_door[0]) / 2, (ramp_door[1] - D / 2) / 2, 0.0), ramp_door])
    readout = {"house_ridge_m": round(ridge_h, 2), "barn_ridge_above_floor_m": round(ridge_b, 2),
               "barn_downhill_wall_m": round(ridge_b + p["barn_lower_h_m"], 2),
               "separation_m": round(sep, 1), "openings_front": p["bays"]}
    checks = {
        "budget": tris <= TRI_BUDGET,
        "facade_wider_than_deep": W > D,
        "barn_longer_than_deep": L > Dd,
        "separation_band": SEPARATION_BAND_M[0] <= sep <= SEPARATION_BAND_M[1],
        "gable_roofs_only": ROOF_FORM == "gable",
    }
    receipt = {"asset": ASSET, "seed": seed, "params": p, "clamped": clamps, "tris": tris, "tris_house": t1, "tris_barn": t2,
               "hash": h, "readout": readout, "checks": checks, "genre_ok": all(checks.values()) and not clamps}
    receipt["_sidecar"] = {
        "asset": ASSET, "seed": seed, "objects": [o1.name, o2.name], "readout": readout,
        "barn_anchor": {"x": p["barn_offset_x_m"], "y": p["barn_offset_y_m"], "heading_deg": p["barn_heading_deg"],
                        "datum": "threshing-door sill at uphill grade; forebay (+Y) downhill"},
        "sim_obstacles": [
            {"kind": "building", "name": "house", "footprint": poly([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, -D, 0), (-W / 2, -D, 0)])},
            {"kind": "building", "name": "barn", "footprint": barn_fp},
            {"kind": "fence", "name": "barnyard", "fence_type": "stone" if p["barnyard_wall"] == "stone" else "post_rail",
             "runs": yard_runs, "note": "cross cost from fence_wall.crossing_readout for this type"},
        ],
        "lane": lane,
    }
    if not quiet:
        print_receipt(receipt)
    return receipt


def print_receipt(r):
    show = {k: v for k, v in r.items() if not k.startswith("_")}
    print("RECEIPT " + json.dumps(show, sort_keys=True, separators=(",", ":")))


def selftest():
    ok_all = True
    for s in (DEFAULT_SEED, 1, 2, 3):
        for mat, bays in (("stone", 5), ("brick", 4)):
            a = build(s, quiet=True, house_material=mat, bays=bays)
            b = build(s, quiet=True, house_material=mat, bays=bays)
            ok = a["hash"] == b["hash"] and a["tris"] == b["tris"] and a["genre_ok"]
            ok_all &= ok
            print("SELFTEST %s seed=%d house=%s bays=%d tris=%d hash=%s genre_ok=%s deterministic=%s" % (
                ASSET, s, mat, bays, a["tris"], a["hash"], a["genre_ok"], a["hash"] == b["hash"]))
    probe = build(1, quiet=True, roof_pitch_deg=60)
    clamp_ok = bool(probe["clamped"]) and not probe["genre_ok"]
    try:
        build(1, quiet=True, roof_form="gambrel")
        unknown_ok = False
    except KeyError:
        unknown_ok = True
    print("SELFTEST %s clamp_probe=%s unknown_param_rejected=%s invariant_hash=%s" % (ASSET, clamp_ok, unknown_ok, invariant_hash()))
    ok_all &= clamp_ok and unknown_ok
    print("SELFTEST %s %s" % (ASSET, "PASS" if ok_all else "FAIL"))
    return ok_all

def _write_outputs(receipt, opts):
    if "sidecar" in opts:
        with open(opts["sidecar"], "w") as fh:
            json.dump(receipt["_sidecar"], fh, indent=1)
    if "registry" in opts:
        line = {"asset": ASSET, "builder_version": BUILDER_VERSION, "builder_sha": _file_sha(),
                "invariant_hash": invariant_hash(), "blender": bpy.app.version_string,
                "seed": receipt["seed"], "params": receipt["params"], "tris": receipt["tris"], "hash": receipt["hash"],
                "readout": receipt.get("readout"), "genre_ok": receipt["genre_ok"],
                "source": {"source": opts.get("source", "unsourced"), "date": opts.get("source-date", ""),
                           "independence": opts.get("independence", "unclassified")}}
        with open(opts["registry"], "a") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")
    if "export" in opts:
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.collections["MINT_%s_%d" % (ASSET, receipt["seed"])].all_objects:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=opts["export"], use_selection=True, export_yup=True)


def _cli(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    seed, ov, opts, i = DEFAULT_SEED, {}, {}, 0
    while i < len(argv):
        a = argv[i]
        if a == "--seed":
            seed = int(argv[i + 1]); i += 2
        elif a == "--selftest":
            opts["selftest"] = True; i += 1
        elif a in ("--registry", "--sidecar", "--export", "--source", "--source-date", "--independence"):
            opts[a[2:]] = argv[i + 1]; i += 2
        elif "=" in a:
            k, v = a.split("=", 1)
            try:
                ov[k] = json.loads(v)
            except ValueError:
                ov[k] = v
            i += 1
        else:
            raise SystemExit("unknown argument: " + a)
    if opts.get("selftest"):
        sys.exit(0 if selftest() else 1)
    r = build(seed, **ov)
    _write_outputs(r, opts)


if __name__ == "__main__":
    _cli(sys.argv)

```

## B3. napoleon.py: the 12-pdr Napoleon and limber, one placed unit

File: `gettysburg/builders/napoleon.py` (726 lines). Default receipt, as printed on bpy 4.2.0:

```
RECEIPT {"asset":"napoleon","checks":{"budget":true,"spokes_per_wheel":true,"tube_mass_within_tolerance":true,"wheels_on_ground":true},"clamped":[],"genre_ok":true,"hash":"0101ca0ecc17178e","params":{"army":"union","chest_lid":"closed","elevation_deg":2.42,"implements":true,"limber_heading":"toward_gun","limber_offset_m":0.298,"mode":"in_battery","muzzle_swell":"auto","trail_yaw_deg":1.619,"tube_segments":32},"readout":{"bore_in":4.62,"digest_mass_kg":556.6,"mass_error_pct":1.6,"muzzle_swell":true,"slot_frontage_m":[12.19,15.24],"slot_frontage_yd":[13.33,16.67],"team_zone_y_m":[-16.29,-8.29],"tube_mass_kg":565.7,"unit_depth_m":21.21},"seed":1863,"tris":4784,"tris_gun":3152,"tris_limber":1632}
```

Selftest result: `SELFTEST napoleon PASS`

```python
"""
napoleon.py -- FOUNDRY BUILDER: M1857 12-pdr "Napoleon" gun + limber, one placed unit
Gettysburg simulation, Round 4 (genre smith). Blender 4.0.2 (bpy). Units: metres.

WHAT IT MAKES: the bronze tube, its stock-trail field carriage with two 57-inch wheels, and the
limber with its ammunition chest, placed together as ONE unit (digest: a battery in the sim is
gun + limber as one placed unit). True scale, because crews and horses stand next to it.

ORIGIN / AXES: origin = the ground point under the centre of the gun's axle. +Y = direction of
fire (in battery) or direction of travel (limbered). +Z up. Through the glTF exporter (+Y up)
Blender +Y becomes Godot -Z, which is Godot's forward. Two meshes are produced in unit space:
  <name>_gun and <name>_limber (same origin), so the engine places one transform.

MODES (mode):
  in_battery -- gun faces +Y, trail on the ground, limber behind it at the drill interval.
  limbered   -- gun reversed, its trail lunette on the limber's pintle, team side toward +Y.

DETAIL RULE (Stage 2 falsity 13 / Stage 5 item 26): this is a hero-tier mesh because few are
placed and crews stand at arm's length, not because the gun is famous. Budget: 30,000 triangles
for gun + limber (default build is far under). Godot's importer generates distance LODs.

HOW TO RUN:
  blender -b --factory-startup -P napoleon.py -- --seed 3 army=confederate mode=limbered
  python napoleon.py --selftest
Prints ONE line: RECEIPT {...} with seed, params, triangle count, geometry hash and the unit
readout (computed tube mass vs the digest's 1,227 lb, frontage slot per gun, unit depth).

FOR THE LOCAL MODEL THAT WILL EDIT THIS FILE LATER (for example a 3-inch Ordnance rifle):
  * VARIANT parameters: you may set them inside their ranges.
  * PLACEMENT parameters come from the order of battle and the scene; do not invent them.
  * SMITH parameters and the INVARIANT blocks are historical law. The gate hashes the blocks.
  * A different gun is a NEW FILE with a NEW invariant block (its own tube profile, bore and
    weight from a cited source) that the smith reviews. Never edit this file's tube profile to
    make another gun: the mass check below exists to catch exactly that.
  * Randomness only through _stream(seed, "<part>").
"""

import bpy
import math
import random
import json
import hashlib
import sys
import os
from contextlib import contextmanager

ASSET = "napoleon"
BUILDER_VERSION = "1.0.0"
DEFAULT_SEED = 1863

PARAMS = {
    "mode":           ("in_battery", ["in_battery", "limbered"], "PLACEMENT", "scene state"),
    "army":           ("union", ["union", "confederate"], "PLACEMENT", "order of battle; sets the frontage slot readout (digest)"),
    "muzzle_swell":   ("auto", ["auto", "swell", "plain"], "VARIANT", "[A] Federal tubes mostly swelled muzzle, Confederate mostly plain; auto picks by army"),
    "elevation_deg":  (1.0, (-3.0, 5.0), "VARIANT", "[A] posed elevation of the tube; drawn from the seed (0-3 deg) unless set"),
    "trail_yaw_deg":  (0.0, (-4.0, 4.0), "VARIANT", "[A] the trail is shifted by handspike to lay the gun; drawn from the seed unless set"),
    "chest_lid":      ("closed", ["closed", "open"], "VARIANT", "limber chest lid; open in action"),
    "implements":     (True, (False, True), "VARIANT", "handspike in the trail and sponge-rammer on the carriage"),
    "limber_offset_m": (0.0, (-0.4, 0.4), "VARIANT", "[A] the limber is never parked to the inch; drawn from the seed unless set"),
    "tube_segments":  (32, (16, 48), "VARIANT", "lathe segments of tube and hubs: detail only"),
    "limber_heading": ("toward_gun", ["toward_gun", "away_from_gun"], "SMITH",
                       "[A, LOW CONFIDENCE] which way the limber and team face in battery; settle from the 1860 Instruction for Field Artillery"),
}

# >>> INVARIANT: the gun (hashed by the adoption gate; do not edit)
INCH = 0.0254
BORE_DIAMETER_IN = 4.62                 # digest
BORE_R = BORE_DIAMETER_IN * INCH / 2    # = 0.05867 m
TUBE_WEIGHT_LB = 1227.0                 # digest
TUBE_MASS_KG = TUBE_WEIGHT_LB * 0.45359237   # = 556.6 kg
BRONZE_DENSITY = 8700.0                 # [A] gun bronze ("gunmetal"), kg/m3
MASS_TOLERANCE = 0.08                   # [A] the modelled tube must weigh within 8% of the digest's figure
TUBE_LENGTH_M = 1.60                    # [A] base ring to muzzle face (about 63 in); cascabel adds 0.20 m behind
BORE_DEPTH_M = 1.53                     # [A]
TRUNNION_FROM_BASE_M = 0.66             # [A] trunnion axis measured from the base ring
TRUNNION_R = 0.058                      # [A] trunnions about 4.6 in across
TRUNNION_Z = 1.06                       # [A] trunnion axis height on the field carriage
TRUNNION_Y = 0.10                       # [A] trunnions slightly ahead of the axle
WHEEL_D = 57 * INCH                     # [A] the 57-inch wheel, common to gun, limber and caisson
WHEEL_R = WHEEL_D / 2
SPOKES = 14                             # [A] 14 spokes, 7 felloes
TRACK = 60 * INCH                       # [A] wheel track, centre to centre
TRAIL_END_Y = -2.80                     # [A] axle to lunette along the ground: single STOCK trail
PINTLE_Z = 0.80                         # [A] limber pintle height
LIMBER_INTERVAL_M = 6 * 0.9144          # [A] drill: limber 6 yd in rear of the trail (= 5.49 m)
TEAM_DEPTH_M = 8.0                      # [A] six horses in three pairs plus drivers; a reserved zone, not modelled
TRI_BUDGET = 30000                      # [A] hero tier: gun + limber
# Battery frontage per gun, from the digest, arithmetic in place:
#   Union: 6 guns on 80-100 yd  -> 80/6 = 13.3 to 100/6 = 16.7 yd per gun
#   Confederate: 4 guns on 55-70 yd -> 55/4 = 13.75 to 70/4 = 17.5 yd per gun
SLOT_YD = {"union": (80 / 6, 100 / 6), "confederate": (55 / 4, 70 / 4)}


def tube_profile(swell):
    """(s, r) along the tube from the cascabel tip; s = 0 at the base ring. Outer surface forward,
    then the bore back down to its bottom: a closed solid of revolution. NO dolphins (handles),
    NO reinforce bands, NO rifling: a Napoleon is a plain smoothbore bronze tube."""
    rb, rm = 0.145, 0.098                  # [A] breech and muzzle radii (about 11.9 in and 7.7 in across)
    P = [(-0.200, 0.0), (-0.195, 0.035), (-0.175, 0.062), (-0.145, 0.070), (-0.115, 0.062), (-0.095, 0.040),
         (-0.075, 0.038), (-0.055, 0.055), (-0.025, 0.115), (0.0, rb + 0.006), (0.045, rb + 0.006), (0.050, rb)]
    if swell:
        P += [(1.40, rb - (rb - rm) * 1.40 / 1.45), (1.47, rm + 0.006), (1.53, rm + 0.020), (1.575, rm + 0.022),
              (TUBE_LENGTH_M, rm + 0.016)]
    else:
        P += [(1.585, rm), (1.590, rm + 0.006), (TUBE_LENGTH_M, rm + 0.006)]
    P += [(TUBE_LENGTH_M, BORE_R), (TUBE_LENGTH_M - BORE_DEPTH_M, BORE_R), (TUBE_LENGTH_M - BORE_DEPTH_M, 0.0)]
    return P


def profile_volume(P):
    """Volume of the closed profile revolved (frustum sum; the bore subtracts itself)."""
    return sum(math.pi / 3 * (r0 * r0 + r0 * r1 + r1 * r1) * (s1 - s0) for (s0, r0), (s1, r1) in zip(P, P[1:]))


def tube_mass(swell):
    trunnions = 2 * math.pi * TRUNNION_R ** 2 * 0.10 + 2 * math.pi * 0.085 ** 2 * 0.012
    return (profile_volume(tube_profile(swell)) + trunnions) * BRONZE_DENSITY
# <<< INVARIANT

MATERIALS = {
    "bronze": ("M_bronze_gunmetal", (0.62, 0.45, 0.22, 1.0)),
    "wood":   ("M_wood_oak_painted_olive", (0.30, 0.33, 0.20, 1.0)),   # [A] carriages painted olive
    "iron":   ("M_iron_wrought_black", (0.08, 0.08, 0.08, 1.0)),
    "chest":  ("M_wood_chest_painted_olive", (0.28, 0.31, 0.19, 1.0)),
}

# ==============================================================================================
# Shared geometry kernel (identical in all four Foundry builders; pure Python so the geometry
# hash does not depend on Blender's operators). Safe to read, not a place for variants.
# ==============================================================================================
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def M_t(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]


def M_rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]


def M_rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0]]


def M_ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0]]


def M_s(sx, sy, sz):
    return [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]


def mat_mul(A, B):
    R = [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    t = [sum(A[i][k] * B[k][3] for k in range(3)) + A[i][3] for i in range(3)]
    return [R[i] + [t[i]] for i in range(3)]


def apply(M, p):
    return tuple(M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3))


def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    l = math.sqrt(v_dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def frame(w):
    """Right-handed basis (u, v, w) with w along the given direction."""
    w = v_norm(w)
    up = (0.0, 0.0, 1.0) if abs(w[2]) < 0.95 else (1.0, 0.0, 0.0)
    u = v_norm(v_cross(up, w))
    return u, v_cross(w, u), w


class Geo:
    """Vertex/face/material lists. All faces wound counter-clockwise seen from outside."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []
        self._xf = [IDENT]

    @contextmanager
    def at(self, M):
        self._xf.append(mat_mul(self._xf[-1], M))
        try:
            yield
        finally:
            self._xf.pop()

    def vert(self, p):
        self.v.append(apply(self._xf[-1], p))
        return len(self.v) - 1

    def face(self, idx, mat):
        self.f.append(tuple(idx))
        self.m.append(mat)

    def ring(self, c, u, v, pts):
        return [self.vert((c[0] + u[0] * x + v[0] * y, c[1] + u[1] * x + v[1] * y, c[2] + u[2] * x + v[2] * y))
                for x, y in pts]

    def prism(self, p0, p1, sec, mat, sec1=None, caps=True, spin=0.0):
        """Extrude a CCW 2D section from p0 to p1 (optionally morphing to sec1)."""
        u, v, w = frame(v_sub(p1, p0))
        if spin:
            c, s = math.cos(spin), math.sin(spin)
            u, v = v_add(v_mul(u, c), v_mul(v, s)), v_sub(v_mul(v, c), v_mul(u, s))
        a = self.ring(p0, u, v, sec)
        b = self.ring(p1, u, v, sec1 or sec)
        n = len(sec)
        for i in range(n):
            j = (i + 1) % n
            self.face([a[i], a[j], b[j], b[i]], mat)
        if caps:
            self.face(list(reversed(a)), mat)
            self.face(b, mat)

    def box(self, c, size, mat, bottom=True):
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        idx = [self.vert((c[0] + (sx if i & 1 else -sx), c[1] + (sy if i & 2 else -sy), c[2] + (sz if i & 4 else -sz)))
               for i in range(8)]
        quads = [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        if bottom:
            quads.append((0, 2, 3, 1))
        for q in quads:
            self.face([idx[k] for k in q], mat)

    def lathe(self, profile, origin, axis, segs, mat, phase=0.0):
        """Surface of revolution. profile = [(s, r)] along axis; r == 0 makes a pole.
        mat may be one key or a list with one key per profile segment."""
        u, v, w = frame(axis)
        rings = []
        for s, r in profile:
            c = v_add(origin, v_mul(w, s))
            if r <= 1e-9:
                rings.append([self.vert(c)])
            else:
                pts = [(r * math.cos(phase + 2 * math.pi * k / segs), r * math.sin(phase + 2 * math.pi * k / segs))
                       for k in range(segs)]
                rings.append(self.ring(c, u, v, pts))
        for k in range(len(rings) - 1):
            a, b = rings[k], rings[k + 1]
            mk = mat[k] if isinstance(mat, list) else mat
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1:
                    self.face([a[0], b[j], b[i]], mk)
                elif len(b) == 1:
                    self.face([a[i], a[j], b[0]], mk)
                else:
                    self.face([a[i], a[j], b[j], b[i]], mk)

    def tube(self, pts, radii, sides, mat, cap_end=True):
        """Branch or limb along a polyline, parallel-transported rings, pointed tip."""
        n = len(pts)
        tans = []
        for i in range(n):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            tans.append(v_norm(v_sub(b, a)))
        u, v, w = frame(tans[0])
        rings = []
        for i in range(n):
            t = tans[i]
            u = v_norm(v_sub(u, v_mul(t, v_dot(u, t))))
            v = v_cross(t, u)
            r = radii[i]
            sec = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            rings.append(self.ring(pts[i], u, v, sec))
        for k in range(n - 1):
            a, b = rings[k], rings[k + 1]
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], mat)
        if cap_end:
            tip = self.vert(v_add(pts[-1], v_mul(tans[-1], radii[-1] * 1.5)))
            b = rings[-1]
            for i in range(sides):
                self.face([b[i], b[(i + 1) % sides], tip], mat)

    def ellipsoid(self, c, r, rings, segs, mat, rng=None, jitter=0.0):
        rx, ry, rz = r
        jit = (lambda: 1.0 + (rng.random() - 0.5) * 2 * jitter) if rng else (lambda: 1.0)
        top = self.vert((c[0], c[1], c[2] + rz * jit()))
        bot = self.vert((c[0], c[1], c[2] - rz * jit()))
        lat = []
        for k in range(1, rings):
            ph = math.pi * k / rings
            z, rr = math.cos(ph), math.sin(ph)
            row = []
            for i in range(segs):
                th = 2 * math.pi * i / segs
                j = jit()
                row.append(self.vert((c[0] + rx * rr * math.cos(th) * j, c[1] + ry * rr * math.sin(th) * j, c[2] + rz * z * j)))
            lat.append(row)
        for i in range(segs):
            j = (i + 1) % segs
            self.face([top, lat[0][i], lat[0][j]], mat)
            self.face([bot, lat[-1][j], lat[-1][i]], mat)
        for k in range(len(lat) - 1):
            A, B = lat[k], lat[k + 1]
            for i in range(segs):
                j = (i + 1) % segs
                self.face([A[i], B[i], B[j], A[j]], mat)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def digest(self):
        h = hashlib.sha256()
        for p in self.v:
            h.update(("%.4f,%.4f,%.4f;" % p).encode())
        for f, m in zip(self.f, self.m):
            h.update((",".join(map(str, f)) + ":" + m + ";").encode())
        return h.hexdigest()[:16]


def _stream(seed, name):
    """Independent deterministic random stream per named part."""
    d = hashlib.sha256(("%s|%d|%s" % (ASSET, seed, name)).encode()).digest()
    return random.Random(int.from_bytes(d[:8], "big"))


def _as_bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "on")
    return bool(v)


def resolve(overrides):
    """Apply overrides to PARAMS. Unknown names raise. Out-of-range values are clamped AND recorded."""
    unknown = sorted(set(overrides) - set(PARAMS))
    if unknown:
        raise KeyError("unknown parameter(s) for %s: %s" % (ASSET, ", ".join(unknown)))
    p, clamps = {}, []
    for k, (d, rng, surface, src) in PARAMS.items():
        v = overrides.get(k, d)
        if isinstance(rng, list):
            v = str(v)
            if v not in rng:
                clamps.append("%s:%s->%s" % (k, v, d))
                v = d
        elif isinstance(d, bool):
            v = _as_bool(v)
        else:
            v = int(round(float(v))) if isinstance(d, int) else float(v)
            c = min(max(v, rng[0]), rng[1])
            if c != v:
                clamps.append("%s:%s->%s" % (k, v, c))
            v = c
        p[k] = v
    return p, clamps


def _uv_for_face(verts):
    """World-scale box projection: 1 UV unit = 1 metre, so texture scale is a fact."""
    nx = ny = nz = 0.0
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    ax, ay, az = abs(nx), abs(ny), abs(nz)
    if az >= ax and az >= ay:
        return [(p[0], p[1]) for p in verts]
    if ax >= ay:
        return [(p[1], p[2]) for p in verts]
    return [(p[0], p[2]) for p in verts]


def _material(key):
    name, rgba = MATERIALS[key]
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
    return m


def to_blender(geo, name, coll):
    """Pure-Python geometry -> one Blender mesh object. Returns (object, triangle count)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geo.v, [], geo.f)
    keys = []
    for k in geo.m:
        if k not in keys:
            keys.append(k)
    for k in keys:
        mesh.materials.append(_material(k))
    mesh.polygons.foreach_set("material_index", [keys.index(k) for k in geo.m])
    uvl = mesh.uv_layers.new(name="UVMap")
    flat = []
    for f in geo.f:
        for uv in _uv_for_face([geo.v[i] for i in f]):
            flat.extend(uv)
    uvl.data.foreach_set("uv", flat)
    mesh.update()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj, len(mesh.loop_triangles)


def _mint_collection(seed):
    name = "MINT_%s_%d" % (ASSET, seed)
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    else:
        for ch in list(c.children):
            for o in list(ch.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(ch)
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return c


def _file_sha():
    try:
        return hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16]
    except Exception:
        return "unknown"


def invariant_hash():
    """Hash of the text between the INVARIANT markers. The adoption gate compares it."""
    try:
        src = open(__file__, encoding="utf-8").read()
    except Exception:
        return "unknown"
    out, on = [], False
    for line in src.splitlines():
        if line.startswith("# >>> INVARIANT"):
            on = True
        if on:
            out.append(line.rstrip())
        if line.startswith("# <<< INVARIANT"):
            on = False
    return hashlib.sha256("\n".join(out).encode()).hexdigest()[:16]



# ==============================================================================================
# Parts
# ==============================================================================================


def band_ring(g, r_in, r_out, w, segs, x_off, mat_in, mat_out, mat_side):
    """A wheel rim (felloe + tyre) around the local X axis: rectangular section ring."""
    def p(r, a, x):
        return (x, r * math.cos(a), r * math.sin(a))
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([g.vert(p(r_in, a, x_off - w / 2)), g.vert(p(r_out, a, x_off - w / 2)),
                      g.vert(p(r_out, a, x_off + w / 2)), g.vert(p(r_in, a, x_off + w / 2))])
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        g.face([A[1], B[1], B[2], A[2]], mat_out)     # tyre (outer)
        g.face([A[3], B[3], B[0], A[0]], mat_in)      # inner face
        g.face([A[0], B[0], B[1], A[1]], mat_side)    # inboard side
        g.face([A[2], B[2], B[3], A[3]], mat_side)    # outboard side


def wheel(g, rng, side, segs):
    """57-in wheel, 14 dished spokes, centred at (side*TRACK/2, 0, WHEEL_R), axis along X."""
    phase = rng.random() * 2 * math.pi / SPOKES       # instance variation: where the spokes stop
    dish = 0.03 * side                                # [A] wheels were dished outward
    with g.at(M_t(side * TRACK / 2, 0.0, WHEEL_R)):
        hub = [(-0.15, 0.0), (-0.15, 0.07), (-0.10, 0.105), (0.0, 0.118), (0.07, 0.11), (0.15, 0.075), (0.16, 0.05), (0.16, 0.0)]
        if side < 0:
            hub = [(-s, r) for s, r in reversed(hub)]
        g.lathe(hub, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), max(12, segs // 2), "wood", phase=phase)
        x0, x1 = (0.15, 0.17) if side > 0 else (-0.17, -0.15)
        g.lathe([(x0, 0.0), (x0, 0.05), (x1, 0.05), (x1, 0.0)], (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), 10, "iron")   # axle cap
        r_rim = WHEEL_R - 0.085
        for k in range(SPOKES):
            a = phase + 2 * math.pi * k / SPOKES
            p0 = (0.0, 0.095 * math.cos(a), 0.095 * math.sin(a))
            p1 = (dish, (r_rim + 0.01) * math.cos(a), (r_rim + 0.01) * math.sin(a))
            g.prism(p0, p1, [(-0.028, -0.02), (0.028, -0.02), (0.03, 0.0), (0.028, 0.02), (-0.028, 0.02), (-0.03, 0.0)], "wood",
                    sec1=[(-0.022, -0.016), (0.022, -0.016), (0.024, 0.0), (0.022, 0.016), (-0.022, 0.016), (-0.024, 0.0)], caps=False)
        band_ring(g, r_rim, WHEEL_R, 0.075, SPOKES * 3, dish, "wood", "iron", "wood")


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def build_gun(seed, p, swell):
    g = Geo()
    rng = _stream(seed, "gun")
    segs = p["tube_segments"]
    for side in (-1, 1):
        wheel(g, _stream(seed, "gunwheel%d" % side), side, segs)
    g.box((0.0, 0.0, WHEEL_R), (TRACK + 0.10, 0.11, 0.11), "wood")                         # axletree
    g.prism((0.0, 0.20, WHEEL_R + 0.02), (0.0, TRAIL_END_Y + 0.06, 0.13), rect(0.26, 0.24), "wood",
            sec1=rect(0.16, 0.16))                                                         # the single stock trail
    g.lathe([(-0.016, 0.045), (-0.016, 0.075), (0.016, 0.075), (0.016, 0.045), (-0.016, 0.045)],
            (0.0, TRAIL_END_Y, 0.075), (0.0, 0.0, 1.0), 12, "iron")                         # lunette ring
    for side in (-1, 1):
        x = side * 0.175
        g.prism((x, 0.42, TRUNNION_Z - 0.12), (x, -1.35, 0.66), rect(0.085, 0.30), "wood", sec1=rect(0.085, 0.22))  # cheeks
        g.box((x, TRUNNION_Y, TRUNNION_Z + 0.055), (0.095, 0.17, 0.035), "iron")           # cap-squares
    e = math.radians(p["elevation_deg"])
    with g.at(mat_mul(M_t(0.0, TRUNNION_Y, TRUNNION_Z), M_rx(e))):
        g.lathe(tube_profile(swell), (0.0, -TRUNNION_FROM_BASE_M - 0.0, 0.0), (0.0, 1.0, 0.0), segs, "bronze")
        for side in (-1, 1):
            prof = [(side * 0.105, 0.0), (side * 0.105, 0.085), (side * 0.125, 0.085), (side * 0.125, TRUNNION_R),
                    (side * 0.215, TRUNNION_R), (side * 0.215, 0.0)]
            if side < 0:
                prof = [(s, r) for s, r in reversed(prof)]
            g.lathe(prof, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), 16, "bronze")                  # rimbase + trunnion
    breech_y = TRUNNION_Y - TRUNNION_FROM_BASE_M * math.cos(e)
    breech_bottom = TRUNNION_Z - TRUNNION_FROM_BASE_M * math.sin(e) - 0.151
    g.lathe([(0.0, 0.0), (0.0, 0.026), (breech_bottom - 0.70, 0.026), (breech_bottom - 0.70, 0.0)],
            (0.0, breech_y, 0.70), (0.0, 0.0, 1.0), 10, "iron")                              # elevating screw
    if p["implements"]:
        g.prism((0.0, TRAIL_END_Y + 0.35, 0.30), (0.0, TRAIL_END_Y - 1.05, 0.72), [(-0.025, -0.02), (0.025, -0.02), (0.02, 0.025), (-0.02, 0.025)], "wood")   # handspike
        g.prism((-0.24, 0.25, 0.86), (-0.24, -2.05, 0.34), [(-0.018, -0.018), (0.018, -0.018), (0.018, 0.018), (-0.018, 0.018)], "wood")                 # sponge-rammer staff
        g.lathe([(0.0, 0.0), (0.0, 0.055), (0.24, 0.055), (0.24, 0.0)], (-0.24, 0.25, 0.86), v_norm((0.0, 2.30, 0.52)), 10, "wood")  # sponge head
    return g


def build_limber(seed, p):
    """Limber in its own frame: axle at origin height WHEEL_R, pole toward +Y, pintle at the rear."""
    g = Geo()
    for side in (-1, 1):
        wheel(g, _stream(seed, "limberwheel%d" % side), side, p["tube_segments"])
    g.box((0.0, 0.0, WHEEL_R), (TRACK + 0.10, 0.11, 0.11), "wood")                          # axletree
    for side in (-1, 1):
        g.box((side * 0.30, 0.05, WHEEL_R + 0.10), (0.08, 1.30, 0.09), "wood")              # side rails / hounds
    g.box((0.0, -0.45, WHEEL_R + 0.08), (0.70, 0.10, 0.08), "wood")                         # rear rail
    g.lathe([(0.0, 0.0), (0.0, 0.03), (0.10, 0.03), (0.10, 0.0)], (0.0, -0.58, PINTLE_Z - 0.06), (0.0, 0.0, 1.0), 10, "iron")  # pintle
    g.box((0.0, -0.58, PINTLE_Z + 0.05), (0.04, 0.12, 0.03), "iron")
    cz = WHEEL_R + 0.15 + 0.29
    g.box((0.0, 0.0, cz), (1.10, 0.52, 0.58), "chest")                                     # ammunition chest [A]
    if p["chest_lid"] == "open":
        with g.at(mat_mul(M_t(0.0, -0.26, cz + 0.29), M_rx(-math.radians(100)))):
            g.box((0.0, 0.28, 0.03), (1.14, 0.56, 0.06), "chest")
    else:
        g.box((0.0, 0.0, cz + 0.32), (1.14, 0.56, 0.06), "chest")
    g.box((0.0, 0.48, WHEEL_R + 0.02), (1.20, 0.30, 0.035), "wood")                         # footboard
    g.prism((0.0, 0.55, WHEEL_R + 0.05), (0.0, 3.45, WHEEL_R + 0.10), rect(0.10, 0.11), "wood", sec1=rect(0.07, 0.08))   # pole
    g.box((0.0, 0.85, WHEEL_R + 0.06), (1.30, 0.09, 0.08), "wood")                          # splinter bar
    return g


def unit_layout(p):
    """Gun transform and limber transform in unit space, plus the reserved team zone (y0, y1)."""
    off = p["limber_offset_m"]
    if p["mode"] == "in_battery":
        yaw = math.radians(p["trail_yaw_deg"])
        gun_M = M_rz(yaw)
        te = TRAIL_END_Y
        if p["limber_heading"] == "toward_gun":
            team = (te - LIMBER_INTERVAL_M - TEAM_DEPTH_M, te - LIMBER_INTERVAL_M)      # heads toward the gun
            pole_tip = team[0]
            lim_M = M_t(0.0, pole_tip - 3.45 + off, 0.0)
        else:
            rear = te - LIMBER_INTERVAL_M + off
            lim_M = mat_mul(M_t(0.0, rear - 0.58, 0.0), M_rz(math.pi))                   # pintle toward the gun
            team = (rear - 0.58 - 3.45 - TEAM_DEPTH_M, rear - 0.58 - 3.45)
        return gun_M, lim_M, team
    # limbered: reverse the gun, pitch it about the axle until the lunette sits on the pintle
    dy, dz = -TRAIL_END_Y, 0.075 - WHEEL_R
    R0 = math.hypot(dy, dz)
    phi = math.asin((PINTLE_Z - WHEEL_R) / R0) - math.atan2(dz, dy)
    gun_M = mat_mul(M_t(0.0, 0.0, WHEEL_R), mat_mul(M_rx(phi), mat_mul(M_rz(math.pi), M_t(0.0, 0.0, -WHEEL_R))))
    lunette = apply(gun_M, (0.0, TRAIL_END_Y, 0.075))
    lim_M = M_t(0.0, lunette[1] + 0.58, 0.0)
    team = (lunette[1] + 0.58 + 3.45, lunette[1] + 0.58 + 3.45 + TEAM_DEPTH_M)
    return gun_M, lim_M, team


def _bake(src, M, dst):
    base = len(dst.v)
    for q in src.v:
        dst.v.append(apply(M, q))
    for f, m in zip(src.f, src.m):
        dst.f.append(tuple(i + base for i in f))
        dst.m.append(m)


# Pose variation drawn from the seed when not given, so six guns of one battery never stand as clones.
SEEDED = {"elevation_deg": (0.0, 3.0), "trail_yaw_deg": (-2.5, 2.5), "limber_offset_m": (-0.3, 0.3)}


def build(seed=DEFAULT_SEED, quiet=False, **overrides):
    pose = _stream(seed, "pose")
    for k, (lo, hi) in SEEDED.items():
        v = lo + (hi - lo) * pose.random()          # always drawn, so the stream does not shift
        overrides.setdefault(k, round(v, 3))
    p, clamps = resolve(overrides)
    swell = {"auto": p["army"] == "union", "swell": True, "plain": False}[p["muzzle_swell"]]
    if p["mode"] == "limbered":
        p = dict(p, elevation_deg=0.0, trail_yaw_deg=0.0)       # travelling: tube level, no laying
    coll = _mint_collection(seed)
    gun_M, lim_M, team = unit_layout(p)
    gun, lim = Geo(), Geo()
    _bake(build_gun(seed, p, swell), gun_M, gun)
    _bake(build_limber(seed, p), lim_M, lim)
    o1, t1 = to_blender(gun, "%s_%d_gun" % (ASSET, seed), coll)
    o2, t2 = to_blender(lim, "%s_%d_limber" % (ASSET, seed), coll)
    tris = t1 + t2
    h = hashlib.sha256((gun.digest() + lim.digest()).encode()).hexdigest()[:16]
    mass = tube_mass(swell)
    ys = [q[1] for q in gun.v + lim.v]
    zmin = min(q[2] for q in gun.v + lim.v)
    lo, hi = SLOT_YD[p["army"]]
    readout = {
        "tube_mass_kg": round(mass, 1), "digest_mass_kg": round(TUBE_MASS_KG, 1),
        "mass_error_pct": round(100 * (mass - TUBE_MASS_KG) / TUBE_MASS_KG, 1),
        "bore_in": BORE_DIAMETER_IN, "muzzle_swell": swell,
        "slot_frontage_yd": [round(lo, 2), round(hi, 2)], "slot_frontage_m": [round(lo * 0.9144, 2), round(hi * 0.9144, 2)],
        "unit_depth_m": round(max(ys + [team[1]]) - min(ys + [team[0]]), 2),
        "team_zone_y_m": [round(team[0], 2), round(team[1], 2)],
    }
    checks = {
        "budget": tris <= TRI_BUDGET,
        "tube_mass_within_tolerance": abs(mass - TUBE_MASS_KG) <= MASS_TOLERANCE * TUBE_MASS_KG,
        "wheels_on_ground": abs(zmin) < 0.02,
        "spokes_per_wheel": SPOKES == 14,
    }
    receipt = {"asset": ASSET, "seed": seed, "params": p, "clamped": clamps, "tris": tris, "tris_gun": t1, "tris_limber": t2,
               "hash": h, "readout": readout, "checks": checks, "genre_ok": all(checks.values()) and not clamps}
    receipt["_sidecar"] = {"asset": ASSET, "seed": seed, "readout": readout, "objects": [o1.name, o2.name],
                           "footprint_y_m": [round(min(ys + [team[0]]), 2), round(max(ys + [team[1]]), 2)],
                           "footprint_x_m": [-0.90, 0.90], "reserved": {"team_zone_y_m": readout["team_zone_y_m"]}}
    if not quiet:
        print_receipt(receipt)
    return receipt


def print_receipt(r):
    show = {k: v for k, v in r.items() if not k.startswith("_")}
    print("RECEIPT " + json.dumps(show, sort_keys=True, separators=(",", ":")))


def selftest():
    ok_all = True
    for s in (DEFAULT_SEED, 1, 2, 3):
        for mode, army in (("in_battery", "union"), ("limbered", "confederate")):
            a = build(s, quiet=True, mode=mode, army=army)
            b = build(s, quiet=True, mode=mode, army=army)
            ok = a["hash"] == b["hash"] and a["tris"] == b["tris"] and a["genre_ok"]
            ok_all &= ok
            print("SELFTEST %s seed=%d mode=%s army=%s tris=%d hash=%s mass_kg=%s genre_ok=%s deterministic=%s" % (
                ASSET, s, mode, army, a["tris"], a["hash"], a["readout"]["tube_mass_kg"], a["genre_ok"], a["hash"] == b["hash"]))
    probe = build(1, quiet=True, elevation_deg=25)
    clamp_ok = bool(probe["clamped"]) and not probe["genre_ok"]
    try:
        build(1, quiet=True, dolphins=True)
        unknown_ok = False
    except KeyError:
        unknown_ok = True
    print("SELFTEST %s clamp_probe=%s unknown_param_rejected=%s invariant_hash=%s" % (ASSET, clamp_ok, unknown_ok, invariant_hash()))
    ok_all &= clamp_ok and unknown_ok
    print("SELFTEST %s %s" % (ASSET, "PASS" if ok_all else "FAIL"))
    return ok_all

def _write_outputs(receipt, opts):
    if "sidecar" in opts:
        with open(opts["sidecar"], "w") as fh:
            json.dump(receipt["_sidecar"], fh, indent=1)
    if "registry" in opts:
        line = {"asset": ASSET, "builder_version": BUILDER_VERSION, "builder_sha": _file_sha(),
                "invariant_hash": invariant_hash(), "blender": bpy.app.version_string,
                "seed": receipt["seed"], "params": receipt["params"], "tris": receipt["tris"], "hash": receipt["hash"],
                "readout": receipt.get("readout"), "genre_ok": receipt["genre_ok"],
                "source": {"source": opts.get("source", "unsourced"), "date": opts.get("source-date", ""),
                           "independence": opts.get("independence", "unclassified")}}
        with open(opts["registry"], "a") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")
    if "export" in opts:
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.collections["MINT_%s_%d" % (ASSET, receipt["seed"])].all_objects:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=opts["export"], use_selection=True, export_yup=True)


def _cli(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    seed, ov, opts, i = DEFAULT_SEED, {}, {}, 0
    while i < len(argv):
        a = argv[i]
        if a == "--seed":
            seed = int(argv[i + 1]); i += 2
        elif a == "--selftest":
            opts["selftest"] = True; i += 1
        elif a in ("--registry", "--sidecar", "--export", "--source", "--source-date", "--independence"):
            opts[a[2:]] = argv[i + 1]; i += 2
        elif "=" in a:
            k, v = a.split("=", 1)
            try:
                ov[k] = json.loads(v)
            except ValueError:
                ov[k] = v
            i += 1
        else:
            raise SystemExit("unknown argument: " + a)
    if opts.get("selftest"):
        sys.exit(0 if selftest() else 1)
    r = build(seed, **ov)
    _write_outputs(r, opts)


if __name__ == "__main__":
    _cli(sys.argv)

```

## B4. orchard.py: orchard blocks and witness trees from one grammar

File: `gettysburg/builders/orchard.py` (728 lines). Default receipt, as printed on bpy 4.2.0:

```
RECEIPT {"asset":"orchard","checks":{"budget_per_tree":true,"height_band":true,"in_leaf":true,"spacing_band":true,"square_grid":true},"clamped":[],"genre_ok":true,"hash":"e352590bf17c16f5","params":{"branch_sides":5,"cols":10,"crown_density":0.8,"gap_rate":0.05,"lean_deg":2.0,"mode":"orchard_block","prototypes":4,"prune_quality":0.7,"row_azimuth_deg":0.0,"rows":8,"spacing_m":5.5,"species":"peach","tree_age":0.75,"witness_first_limb_m":4.0,"witness_height_m":21.0,"witness_species":"white_oak","witness_spread_ratio":1.0},"readout":{"block_m":[49.5,38.5],"canopy_base_m":0.82,"canopy_top_m":4.21,"crown_spread_m":5.7,"form":"open_center","kind":"orchard_block","spacing_m":5.5,"species":"peach","trees":74},"seed":1863,"tris":54810}
```

Selftest result: `SELFTEST orchard PASS`

```python
"""
orchard.py -- FOUNDRY BUILDER: orchard trees in rows, and singular witness hardwoods,
from ONE trunk/branch grammar. Gettysburg simulation, Round 4 (genre smith). Blender 4.0.2. Metres.

WHAT IT MAKES (mode):
  orchard_block -- a planted block of worked fruit trees on a square grid (the Peach Orchard and
                   the farm orchards; digest: every farmstead has an orchard; the Peach Orchard is
                   trees in rows, worked trees, not forest). A few prototype trees are minted and
                   instanced across the grid.
  orchard_tree  -- one prototype orchard tree (for inspection or hand placement).
  witness       -- one large open-grown hardwood already mature in 1863 (digest: witness trees;
                   the Copse of Trees was a small clump and an aiming point, not a woodlot).
Woodlots (Rose, Trostle, Pitzer's Woods) are a different system and are NOT built here (digest).

ONE GRAMMAR: every tree is a trunk, then limbs that carry child limbs, then foliage clumps at
the tips. What differs is the FORM law per kind (INVARIANT table): an open-centre peach (no
central leader, low scaffolds, pruned), a modified-leader apple, an open-grown field hardwood
(short bole, wide low limbs). Leaves are ON: July 1-3 (digest dates). Fruit, bark, lichen and
leaf colour are the TEXTURE pass.

ORIGIN / AXES: tree: trunk base centre at grade, +Z up, +Y has no meaning (trees are rotated
freely). Block: centroid of the planting grid at grade; rows run along local +X, rotated by
row_azimuth_deg about Z. Blender +Y becomes Godot -Z through the glTF exporter.

GEOMETRY DISCIPLINE: orchard trees are instanced by the thousand (a 10-acre peach block at
5.5 m spacing is 40,469 m2 / 30.25 m2 = ~1,340 trees [10 acres is A]). So: each orchard tree is
budgeted at 1,200 triangles, a block mints 3-6 prototypes and places INSTANCES (sidecar
transforms feed a Godot MultiMeshInstance3D). A witness tree is a hero-by-count asset (a few
dozen on the field): 20,000 triangles.

SIMULATION READOUT: canopy base and top heights and crown spread. Stage 5 item 4 freezes tree
height per class for the sightline tables; these numbers are that input for orchards and
witness trees. They come from the built geometry, not from a table.

FOR THE LOCAL MODEL THAT WILL EDIT THIS FILE LATER:
  * VARIANT parameters may be set inside their ranges; PLACEMENT ones come from the 1863 layer.
  * The FORMS table is historical law (INVARIANT block). A new kind of tree (for example a
    Virginia cedar) is a new row reviewed by the smith, not an edit of an existing row.
  * Spacing is clamped to the species band and the clamp is recorded: stay inside it.
  * Randomness only through _stream(seed, "<part>").
"""

import bpy
import math
import random
import json
import hashlib
import sys
import os
from contextlib import contextmanager

ASSET = "orchard"
BUILDER_VERSION = "1.0.0"
DEFAULT_SEED = 1863

PARAMS = {
    "mode":                 ("orchard_block", ["orchard_block", "orchard_tree", "witness"], "PLACEMENT", "what the 1863 layer feature is"),
    "species":              ("peach", ["peach", "apple"], "PLACEMENT", "orchard species; the Peach Orchard is peach (digest name)"),
    "witness_species":      ("white_oak", ["white_oak", "red_oak", "hickory", "walnut", "chestnut"], "PLACEMENT", "[A] native field hardwoods"),
    "rows":                 (8, (2, 40), "PLACEMENT", "rows in the block, from the 1863 layer"),
    "cols":                 (10, (2, 40), "PLACEMENT", "trees per row"),
    "spacing_m":            (5.5, (4.0, 12.5), "PLACEMENT", "[A] grid spacing; clamped again to the species band"),
    "row_azimuth_deg":      (0.0, (0.0, 180.0), "PLACEMENT", "row direction, from the 1863 layer"),
    "gap_rate":             (0.05, (0.0, 0.15), "VARIANT", "[A] dead or missing trees in a worked orchard"),
    "tree_age":             (0.75, (0.4, 1.0), "VARIANT", "fraction of mature size"),
    "prune_quality":        (0.7, (0.0, 1.0), "VARIANT", "[A] how strictly worked: low values add water sprouts and crowding"),
    "crown_density":        (0.8, (0.5, 1.0), "VARIANT", "foliage clump size; leaves are always on (July)"),
    "prototypes":           (4, (3, 6), "VARIANT", "prototype trees minted per block"),
    "witness_height_m":     (21.0, (15.0, 28.0), "VARIANT", "[A] mature open-grown hardwood height"),
    "witness_spread_ratio": (1.0, (0.7, 1.3), "VARIANT", "[A] crown spread / height for a field-grown tree"),
    "witness_first_limb_m": (4.0, (2.5, 7.0), "VARIANT", "[A] open-grown trees limb low"),
    "lean_deg":             (2.0, (0.0, 8.0), "VARIANT", "trunk lean"),
    "branch_sides":         (5, (4, 7), "VARIANT", "ring sides on limbs: detail only"),
}

# >>> INVARIANT: tree form law (hashed by the adoption gate; do not edit)
# [A] all rows: period practice for seedling-rootstock orchard trees and open-grown hardwoods.
FORMS = {
    "peach": {"form": "open_center", "trunk_h": (0.5, 0.9), "height": (3.0, 5.0), "spacing": (4.5, 6.5),
              "scaffolds": (3, 4), "scaffold_angle_deg": (45.0, 60.0), "clump_r": (0.55, 0.85), "budget": 1200},
    "apple": {"form": "modified_leader", "trunk_h": (1.0, 1.8), "height": (5.5, 9.0), "spacing": (8.5, 12.5),
              "scaffolds": (4, 5), "scaffold_angle_deg": (55.0, 70.0), "clump_r": (0.8, 1.2), "budget": 1800},
    "witness": {"form": "open_grown", "limb_angle_deg": (55.0, 80.0), "clump_r": (1.8, 2.8), "budget": 20000},
}
# Budgets per tree follow area, not species fame: peach 1,200 / (5.5 m)^2 = 40 tris per m2 of orchard;
# apple 1,800 / (10 m)^2 = 18 tris per m2. [A]
WITNESS_DBH_PER_M = 1.0 / 22.0     # [A] about 1 m diameter at breast height for a 22 m open-grown oak
IN_LEAF = True                     # digest dates (July 1-3): deciduous trees in full leaf
GRID = "square"                    # [A] square planting in straight rows; never a random scatter
POSITION_JITTER_M = 0.25           # [A] hand planting error
# <<< INVARIANT

MATERIALS = {
    "bark":    ("M_bark_fruitwood", (0.33, 0.27, 0.22, 1.0)),
    "leaf":    ("M_foliage_orchard_july", (0.25, 0.40, 0.18, 1.0)),
}
# Witness species differ in bark and leaf, which is the texture pass's job: one material pair per species.
for _sp in ("white_oak", "red_oak", "hickory", "walnut", "chestnut"):
    MATERIALS["bark_" + _sp] = ("M_bark_" + _sp, (0.36, 0.33, 0.29, 1.0))
    MATERIALS["leaf_" + _sp] = ("M_foliage_%s_july" % _sp, (0.20, 0.34, 0.15, 1.0))

# ==============================================================================================
# Shared geometry kernel (identical in all four Foundry builders; pure Python so the geometry
# hash does not depend on Blender's operators). Safe to read, not a place for variants.
# ==============================================================================================
IDENT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def M_t(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z]]


def M_rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]


def M_rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0]]


def M_ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0]]


def M_s(sx, sy, sz):
    return [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]


def mat_mul(A, B):
    R = [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    t = [sum(A[i][k] * B[k][3] for k in range(3)) + A[i][3] for i in range(3)]
    return [R[i] + [t[i]] for i in range(3)]


def apply(M, p):
    return tuple(M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3))


def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    l = math.sqrt(v_dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def frame(w):
    """Right-handed basis (u, v, w) with w along the given direction."""
    w = v_norm(w)
    up = (0.0, 0.0, 1.0) if abs(w[2]) < 0.95 else (1.0, 0.0, 0.0)
    u = v_norm(v_cross(up, w))
    return u, v_cross(w, u), w


class Geo:
    """Vertex/face/material lists. All faces wound counter-clockwise seen from outside."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []
        self._xf = [IDENT]

    @contextmanager
    def at(self, M):
        self._xf.append(mat_mul(self._xf[-1], M))
        try:
            yield
        finally:
            self._xf.pop()

    def vert(self, p):
        self.v.append(apply(self._xf[-1], p))
        return len(self.v) - 1

    def face(self, idx, mat):
        self.f.append(tuple(idx))
        self.m.append(mat)

    def ring(self, c, u, v, pts):
        return [self.vert((c[0] + u[0] * x + v[0] * y, c[1] + u[1] * x + v[1] * y, c[2] + u[2] * x + v[2] * y))
                for x, y in pts]

    def prism(self, p0, p1, sec, mat, sec1=None, caps=True, spin=0.0):
        """Extrude a CCW 2D section from p0 to p1 (optionally morphing to sec1)."""
        u, v, w = frame(v_sub(p1, p0))
        if spin:
            c, s = math.cos(spin), math.sin(spin)
            u, v = v_add(v_mul(u, c), v_mul(v, s)), v_sub(v_mul(v, c), v_mul(u, s))
        a = self.ring(p0, u, v, sec)
        b = self.ring(p1, u, v, sec1 or sec)
        n = len(sec)
        for i in range(n):
            j = (i + 1) % n
            self.face([a[i], a[j], b[j], b[i]], mat)
        if caps:
            self.face(list(reversed(a)), mat)
            self.face(b, mat)

    def box(self, c, size, mat, bottom=True):
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        idx = [self.vert((c[0] + (sx if i & 1 else -sx), c[1] + (sy if i & 2 else -sy), c[2] + (sz if i & 4 else -sz)))
               for i in range(8)]
        quads = [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        if bottom:
            quads.append((0, 2, 3, 1))
        for q in quads:
            self.face([idx[k] for k in q], mat)

    def lathe(self, profile, origin, axis, segs, mat, phase=0.0):
        """Surface of revolution. profile = [(s, r)] along axis; r == 0 makes a pole.
        mat may be one key or a list with one key per profile segment."""
        u, v, w = frame(axis)
        rings = []
        for s, r in profile:
            c = v_add(origin, v_mul(w, s))
            if r <= 1e-9:
                rings.append([self.vert(c)])
            else:
                pts = [(r * math.cos(phase + 2 * math.pi * k / segs), r * math.sin(phase + 2 * math.pi * k / segs))
                       for k in range(segs)]
                rings.append(self.ring(c, u, v, pts))
        for k in range(len(rings) - 1):
            a, b = rings[k], rings[k + 1]
            mk = mat[k] if isinstance(mat, list) else mat
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1:
                    self.face([a[0], b[j], b[i]], mk)
                elif len(b) == 1:
                    self.face([a[i], a[j], b[0]], mk)
                else:
                    self.face([a[i], a[j], b[j], b[i]], mk)

    def tube(self, pts, radii, sides, mat, cap_end=True):
        """Branch or limb along a polyline, parallel-transported rings, pointed tip."""
        n = len(pts)
        tans = []
        for i in range(n):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            tans.append(v_norm(v_sub(b, a)))
        u, v, w = frame(tans[0])
        rings = []
        for i in range(n):
            t = tans[i]
            u = v_norm(v_sub(u, v_mul(t, v_dot(u, t))))
            v = v_cross(t, u)
            r = radii[i]
            sec = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            rings.append(self.ring(pts[i], u, v, sec))
        for k in range(n - 1):
            a, b = rings[k], rings[k + 1]
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], mat)
        if cap_end:
            tip = self.vert(v_add(pts[-1], v_mul(tans[-1], radii[-1] * 1.5)))
            b = rings[-1]
            for i in range(sides):
                self.face([b[i], b[(i + 1) % sides], tip], mat)

    def ellipsoid(self, c, r, rings, segs, mat, rng=None, jitter=0.0):
        rx, ry, rz = r
        jit = (lambda: 1.0 + (rng.random() - 0.5) * 2 * jitter) if rng else (lambda: 1.0)
        top = self.vert((c[0], c[1], c[2] + rz * jit()))
        bot = self.vert((c[0], c[1], c[2] - rz * jit()))
        lat = []
        for k in range(1, rings):
            ph = math.pi * k / rings
            z, rr = math.cos(ph), math.sin(ph)
            row = []
            for i in range(segs):
                th = 2 * math.pi * i / segs
                j = jit()
                row.append(self.vert((c[0] + rx * rr * math.cos(th) * j, c[1] + ry * rr * math.sin(th) * j, c[2] + rz * z * j)))
            lat.append(row)
        for i in range(segs):
            j = (i + 1) % segs
            self.face([top, lat[0][i], lat[0][j]], mat)
            self.face([bot, lat[-1][j], lat[-1][i]], mat)
        for k in range(len(lat) - 1):
            A, B = lat[k], lat[k + 1]
            for i in range(segs):
                j = (i + 1) % segs
                self.face([A[i], B[i], B[j], A[j]], mat)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def digest(self):
        h = hashlib.sha256()
        for p in self.v:
            h.update(("%.4f,%.4f,%.4f;" % p).encode())
        for f, m in zip(self.f, self.m):
            h.update((",".join(map(str, f)) + ":" + m + ";").encode())
        return h.hexdigest()[:16]


def _stream(seed, name):
    """Independent deterministic random stream per named part."""
    d = hashlib.sha256(("%s|%d|%s" % (ASSET, seed, name)).encode()).digest()
    return random.Random(int.from_bytes(d[:8], "big"))


def _as_bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "on")
    return bool(v)


def resolve(overrides):
    """Apply overrides to PARAMS. Unknown names raise. Out-of-range values are clamped AND recorded."""
    unknown = sorted(set(overrides) - set(PARAMS))
    if unknown:
        raise KeyError("unknown parameter(s) for %s: %s" % (ASSET, ", ".join(unknown)))
    p, clamps = {}, []
    for k, (d, rng, surface, src) in PARAMS.items():
        v = overrides.get(k, d)
        if isinstance(rng, list):
            v = str(v)
            if v not in rng:
                clamps.append("%s:%s->%s" % (k, v, d))
                v = d
        elif isinstance(d, bool):
            v = _as_bool(v)
        else:
            v = int(round(float(v))) if isinstance(d, int) else float(v)
            c = min(max(v, rng[0]), rng[1])
            if c != v:
                clamps.append("%s:%s->%s" % (k, v, c))
            v = c
        p[k] = v
    return p, clamps


def _uv_for_face(verts):
    """World-scale box projection: 1 UV unit = 1 metre, so texture scale is a fact."""
    nx = ny = nz = 0.0
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    ax, ay, az = abs(nx), abs(ny), abs(nz)
    if az >= ax and az >= ay:
        return [(p[0], p[1]) for p in verts]
    if ax >= ay:
        return [(p[1], p[2]) for p in verts]
    return [(p[0], p[2]) for p in verts]


def _material(key):
    name, rgba = MATERIALS[key]
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
    return m


def to_blender(geo, name, coll):
    """Pure-Python geometry -> one Blender mesh object. Returns (object, triangle count)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geo.v, [], geo.f)
    keys = []
    for k in geo.m:
        if k not in keys:
            keys.append(k)
    for k in keys:
        mesh.materials.append(_material(k))
    mesh.polygons.foreach_set("material_index", [keys.index(k) for k in geo.m])
    uvl = mesh.uv_layers.new(name="UVMap")
    flat = []
    for f in geo.f:
        for uv in _uv_for_face([geo.v[i] for i in f]):
            flat.extend(uv)
    uvl.data.foreach_set("uv", flat)
    mesh.update()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj, len(mesh.loop_triangles)


def _mint_collection(seed):
    name = "MINT_%s_%d" % (ASSET, seed)
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    else:
        for ch in list(c.children):
            for o in list(ch.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(ch)
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return c


def _file_sha():
    try:
        return hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16]
    except Exception:
        return "unknown"


def invariant_hash():
    """Hash of the text between the INVARIANT markers. The adoption gate compares it."""
    try:
        src = open(__file__, encoding="utf-8").read()
    except Exception:
        return "unknown"
    out, on = [], False
    for line in src.splitlines():
        if line.startswith("# >>> INVARIANT"):
            on = True
        if on:
            out.append(line.rstrip())
        if line.startswith("# <<< INVARIANT"):
            on = False
    return hashlib.sha256("\n".join(out).encode()).hexdigest()[:16]



# ==============================================================================================
# The grammar
# ==============================================================================================


def rotate(v, axis, ang):
    """Rodrigues rotation of v about a unit axis."""
    axis = v_norm(axis)
    c, s = math.cos(ang), math.sin(ang)
    return v_add(v_add(v_mul(v, c), v_mul(v_cross(axis, v), s)), v_mul(axis, v_dot(axis, v) * (1 - c)))


def tilt(direction, rng, angle, azimuth=None):
    """A direction `angle` away from `direction`, at a given or random azimuth around it."""
    u, v, w = frame(direction)
    az = rng.random() * 2 * math.pi if azimuth is None else azimuth
    side = v_add(v_mul(u, math.cos(az)), v_mul(v, math.sin(az)))
    return v_norm(v_add(v_mul(w, math.cos(angle)), v_mul(side, math.sin(angle))))


class Grower:
    def __init__(self, g, rng, sides, bark, gnarl):
        self.g, self.rng, self.sides, self.bark, self.gnarl = g, rng, sides, bark, gnarl
        self.tips = []

    def limb(self, base, d, length, r0, r1, depth, kids, angle, ratio, up_bias, steps=None):
        """One limb as a polyline tube, then its children. kids/angle/ratio are per-depth lists."""
        steps = steps or (3 if depth == 0 else 2)          # fewer rings on small limbs: the budget
        pts, rad = [base], [r0]
        cur = d
        for i in range(1, steps + 1):
            cur = v_norm(v_add(rotate(cur, tilt(cur, self.rng, math.pi / 2), (self.rng.random() - 0.5) * self.gnarl),
                               (0.0, 0.0, up_bias / steps)))
            pts.append(v_add(pts[-1], v_mul(cur, length / steps)))
            rad.append(r0 + (r1 - r0) * i / steps)
        last = depth >= len(kids)
        self.g.tube(pts, rad, max(3, self.sides - depth), self.bark, cap_end=True)
        if last:
            self.tips.append(pts[-1])
            return
        n = kids[depth]
        for k in range(n):
            t = 0.45 + 0.55 * (k + 1) / n
            i = min(steps - 1, int(t * steps))
            at = v_add(pts[i], v_mul(v_sub(pts[i + 1], pts[i]), t * steps - i))
            cd = tilt(cur, self.rng, math.radians(angle[depth] * (0.8 + 0.4 * self.rng.random())))
            cl = length * ratio[depth] * (0.8 + 0.4 * self.rng.random())
            self.limb(at, cd, cl, r1 * 0.75, max(0.008, r1 * 0.35), depth + 1, kids, angle, ratio, up_bias * 0.8)


def grow_orchard_tree(seed, p, key):
    F = FORMS[p["species"]]
    rng = _stream(seed, "tree/" + key)
    g = Geo()
    age = p["tree_age"]
    H = (F["height"][0] + (F["height"][1] - F["height"][0]) * rng.random()) * age
    th = (F["trunk_h"][0] + (F["trunk_h"][1] - F["trunk_h"][0]) * rng.random()) * (0.6 + 0.4 * age)
    tr = 0.035 + 0.06 * age * H / F["height"][1]
    lean = tilt((0.0, 0.0, 1.0), rng, math.radians(p["lean_deg"] * rng.random()))
    top = v_mul(lean, th)
    gr = Grower(g, rng, p["branch_sides"], "bark", gnarl=0.5 + 0.6 * (1 - p["prune_quality"]))
    g.tube([(0.0, 0.0, -0.10), v_mul(lean, th * 0.5), top], [tr * 1.15, tr, tr * 0.9], p["branch_sides"], "bark", cap_end=False)
    n_sc = rng.randint(*F["scaffolds"])
    reach = (H - th) * 0.62
    a0 = rng.random() * 2 * math.pi
    tiers = [top]
    if F["form"] == "modified_leader":                       # apple: leader to ~0.75 H, scaffolds in two tiers
        lead_top = v_add(top, v_mul(lean, (H * 0.75 - th)))
        gr.limb(top, lean, H * 0.75 - th, tr * 0.8, tr * 0.3, 1, [2, 2], [35.0, 40.0], [0.4, 0.5], 0.2)
        tiers = [top, v_add(top, v_mul(lean, min(1.2, (H * 0.75 - th) * 0.35)))]
    for k in range(n_sc):
        base = tiers[k % len(tiers)]
        ang = math.radians(rng.uniform(*F["scaffold_angle_deg"]))
        d = tilt(lean, rng, ang, azimuth=a0 + 2 * math.pi * k / n_sc + (rng.random() - 0.5) * 0.5)
        gr.limb(base, d, reach * (0.85 + 0.3 * rng.random()), tr * 0.7, tr * 0.28, 0, [2, 2], [30.0, 35.0], [0.55, 0.5], 0.35)
    for k in range(int(round((1 - p["prune_quality"]) * 4))):  # water sprouts on a poorly worked tree
        b = v_add(top, (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.1, 0.5)))
        gr.limb(b, tilt((0.0, 0.0, 1.0), rng, 0.15), H * 0.35, 0.012, 0.005, 9, [], [], [], 0.0, steps=2)
    cr = (F["clump_r"][0] + (F["clump_r"][1] - F["clump_r"][0]) * p["crown_density"]) * (0.7 + 0.3 * age)
    for t in gr.tips:
        r = cr * (0.8 + 0.4 * rng.random())
        g.ellipsoid(v_add(t, (0.0, 0.0, r * 0.25)), (r, r, r * 0.72), 3, 5, "leaf", rng, 0.12)
    return g, gr.tips, cr


def grow_witness(seed, p):
    F = FORMS["witness"]
    rng = _stream(seed, "witness")
    g = Geo()
    H = p["witness_height_m"]
    dbh = H * WITNESS_DBH_PER_M * (0.85 + 0.3 * rng.random())
    r = dbh / 2
    fl = p["witness_first_limb_m"]
    lean = tilt((0.0, 0.0, 1.0), rng, math.radians(p["lean_deg"] * rng.random()))
    sides = p["branch_sides"] + 3
    bark, leaf = "bark_" + p["witness_species"], "leaf_" + p["witness_species"]
    gr = Grower(g, rng, sides, bark, gnarl=0.55)
    bole_top = H * 0.62
    bole = [(0.0, 0.0, -0.2), (0.0, 0.0, 0.3)] + [v_mul(lean, z) for z in (1.37, fl, (fl + bole_top) / 2, bole_top)]
    radii = [r * 1.45, r * 1.15, r, r * 0.9, r * 0.7, r * 0.45]
    g.tube(bole, radii, sides, bark, cap_end=False)
    spread = H * p["witness_spread_ratio"]
    z, k = fl, 0
    golden = math.radians(137.5)
    while z < bole_top - 0.5:
        frac = (z - fl) / max(1.0, bole_top - fl)
        base = v_mul(lean, z)
        ang = math.radians(F["limb_angle_deg"][1] - (F["limb_angle_deg"][1] - F["limb_angle_deg"][0]) * frac)
        d = tilt(lean, rng, ang, azimuth=k * golden + rng.random() * 0.4)
        L = spread * 0.40 * (1.0 - 0.45 * frac) * (0.85 + 0.3 * rng.random())
        gr.limb(base, d, L, r * (0.55 - 0.25 * frac), r * 0.12, 0, [3, 3], [38.0, 40.0], [0.5, 0.5], 0.25 + 0.4 * frac)
        z += 0.9 + 0.9 * rng.random()
        k += 1
    for j in range(3):                                         # the crown: the leader divides
        d = tilt(lean, rng, math.radians(28.0), azimuth=j * 2.094 + rng.random() * 0.5)
        gr.limb(bole[-1], d, (H - bole_top) * 0.9, r * 0.35, r * 0.1, 0, [3, 3], [35.0, 35.0], [0.5, 0.5], 0.3)
    cr = F["clump_r"][0] + (F["clump_r"][1] - F["clump_r"][0]) * p["crown_density"]
    for t in gr.tips:
        rr = cr * (0.8 + 0.4 * rng.random())
        g.ellipsoid(v_add(t, (0.0, 0.0, rr * 0.2)), (rr, rr, rr * 0.75), 4, 8, leaf, rng, 0.12)
    # Fit the grown tree to the asked height by a vertical scale (footprint kept), within +-40%.
    top = max(q[2] for q in g.v)
    f = min(1.4, max(0.6, H / top))
    g.v = [(q[0], q[1], q[2] * f) for q in g.v]
    return g, gr.tips, cr, dbh


def canopy(g, mat):
    zs = [g.v[i][2] for f, m in zip(g.f, g.m) if m == mat for i in f]
    xs = [g.v[i][0] for f, m in zip(g.f, g.m) if m == mat for i in f]
    ys = [g.v[i][1] for f, m in zip(g.f, g.m) if m == mat for i in f]
    return min(zs), max(zs), max(max(xs) - min(xs), max(ys) - min(ys))


def build(seed=DEFAULT_SEED, quiet=False, **overrides):
    p, clamps = resolve(overrides)
    if p["mode"] != "witness":
        lo, hi = FORMS[p["species"]]["spacing"]
        c = min(max(p["spacing_m"], lo), hi)
        if c != p["spacing_m"]:
            clamps.append("spacing_m:%s->%s (species band)" % (p["spacing_m"], c))
            p["spacing_m"] = c
    coll = _mint_collection(seed)
    checks, readout, sidecar = {}, {}, {"asset": ASSET, "seed": seed}
    if p["mode"] == "witness":
        g, tips, cr, dbh = grow_witness(seed, p)
        obj, tris = to_blender(g, "%s_%d_witness_%s" % (ASSET, seed, p["witness_species"]), coll)
        cb, ct, sp = canopy(g, "leaf_" + p["witness_species"])
        readout = {"kind": "witness", "species": p["witness_species"], "height_m": round(ct, 2), "dbh_m": round(dbh, 2),
                   "canopy_base_m": round(cb, 2), "crown_spread_m": round(sp, 2), "tips": len(tips)}
        geo_hash = g.digest()
        checks = {"budget": tris <= FORMS["witness"]["budget"], "in_leaf": IN_LEAF,
                  "height_near_target": abs(ct - p["witness_height_m"]) <= 0.25 * p["witness_height_m"],
                  "open_grown_spread": 0.5 * ct <= sp <= 1.5 * ct,
                  "canopy_clear_of_ground": cb >= 1.5}
        sidecar["objects"] = [obj.name]
    else:
        F = FORMS[p["species"]]
        protos = []
        n_proto = 1 if p["mode"] == "orchard_tree" else p["prototypes"]
        proto_coll = bpy.data.collections.new("PROTO_%s_%d" % (ASSET, seed))
        coll.children.link(proto_coll)
        if p["mode"] == "orchard_block":
            proto_coll.hide_render = True
        tops, bases, spreads = [], [], []
        for k in range(n_proto):
            g, tips, cr = grow_orchard_tree(seed, p, "proto%d" % k)
            obj, t = to_blender(g, "%s_%d_%s_proto%d" % (ASSET, seed, p["species"], k), proto_coll)
            cb, ct, sp = canopy(g, "leaf")
            protos.append({"obj": obj, "tris": t, "hash": g.digest()})
            tops.append(ct); bases.append(cb); spreads.append(sp)
        instances = []
        if p["mode"] == "orchard_block":
            pick = _stream(seed, "placement")
            az = math.radians(p["row_azimuth_deg"])
            sp_m = p["spacing_m"]
            for i in range(p["rows"]):
                for j in range(p["cols"]):
                    jx, jy = (pick.random() - .5) * 2 * POSITION_JITTER_M, (pick.random() - .5) * 2 * POSITION_JITTER_M
                    gap = pick.random() < p["gap_rate"]
                    k = pick.randrange(n_proto)
                    rot = pick.random() * 2 * math.pi
                    sc = 0.9 + 0.2 * pick.random()
                    if gap:
                        continue
                    lx = (j - (p["cols"] - 1) / 2) * sp_m + jx
                    ly = (i - (p["rows"] - 1) / 2) * sp_m + jy
                    x, y = lx * math.cos(az) - ly * math.sin(az), lx * math.sin(az) + ly * math.cos(az)
                    o = bpy.data.objects.new("%s_i%05d" % (protos[k]["obj"].name, len(instances)), protos[k]["obj"].data)
                    o.location, o.rotation_euler, o.scale = (x, y, 0.0), (0.0, 0.0, rot), (sc, sc, sc)
                    coll.objects.link(o)
                    instances.append({"proto": k, "loc": [round(x, 4), round(y, 4), 0.0], "rot_z": round(rot, 6), "scale": round(sc, 5)})
            tris = sum(protos[i["proto"]]["tris"] for i in instances)
        else:
            tris = protos[0]["tris"]
        h = hashlib.sha256()
        for pr in protos:
            h.update(pr["hash"].encode())
        h.update(json.dumps(instances, sort_keys=True).encode())
        geo_hash = h.hexdigest()[:16]
        readout = {"kind": p["mode"], "species": p["species"], "form": F["form"],
                   "canopy_base_m": round(min(bases), 2), "canopy_top_m": round(max(tops) * (1.1 if instances else 1.0), 2),
                   "crown_spread_m": round(max(spreads), 2), "trees": len(instances) if instances else 1,
                   "spacing_m": p["spacing_m"],
                   "block_m": [round((p["cols"] - 1) * p["spacing_m"], 1), round((p["rows"] - 1) * p["spacing_m"], 1)]}
        max_h = F["height"][1] * 1.15
        checks = {"budget_per_tree": max(pr["tris"] for pr in protos) <= F["budget"], "in_leaf": IN_LEAF,
                  "height_band": max(tops) <= max_h, "spacing_band": F["spacing"][0] <= p["spacing_m"] <= F["spacing"][1],
                  "square_grid": GRID == "square"}
        sidecar.update({"prototypes": [pr["obj"].name for pr in protos], "instances": instances})
    sidecar["readout"] = readout
    receipt = {"asset": ASSET, "seed": seed, "params": p, "clamped": clamps, "tris": tris, "hash": geo_hash,
               "readout": readout, "checks": checks, "genre_ok": all(checks.values()) and not clamps, "_sidecar": sidecar}
    if not quiet:
        print_receipt(receipt)
    return receipt


def print_receipt(r):
    show = {k: v for k, v in r.items() if not k.startswith("_")}
    print("RECEIPT " + json.dumps(show, sort_keys=True, separators=(",", ":")))


def selftest():
    ok_all = True
    for s in (DEFAULT_SEED, 1, 2, 3):
        for ov in ({"mode": "orchard_block"}, {"mode": "orchard_block", "species": "apple", "spacing_m": 10.0}, {"mode": "witness"}):
            a = build(s, quiet=True, **ov)
            b = build(s, quiet=True, **ov)
            ok = a["hash"] == b["hash"] and a["tris"] == b["tris"] and a["genre_ok"]
            ok_all &= ok
            print("SELFTEST %s seed=%d %s tris=%d hash=%s top=%s genre_ok=%s deterministic=%s" % (
                ASSET, s, json.dumps(ov, sort_keys=True), a["tris"], a["hash"],
                a["readout"].get("canopy_top_m", a["readout"].get("height_m")), a["genre_ok"], a["hash"] == b["hash"]))
    probe = build(1, quiet=True, spacing_m=12.0)          # a peach block at apple spacing: must clamp
    clamp_ok = bool(probe["clamped"]) and not probe["genre_ok"]
    try:
        build(1, quiet=True, leaves=False)
        unknown_ok = False
    except KeyError:
        unknown_ok = True
    print("SELFTEST %s clamp_probe=%s unknown_param_rejected=%s invariant_hash=%s" % (ASSET, clamp_ok, unknown_ok, invariant_hash()))
    ok_all &= clamp_ok and unknown_ok
    print("SELFTEST %s %s" % (ASSET, "PASS" if ok_all else "FAIL"))
    return ok_all

def _write_outputs(receipt, opts):
    if "sidecar" in opts:
        with open(opts["sidecar"], "w") as fh:
            json.dump(receipt["_sidecar"], fh, indent=1)
    if "registry" in opts:
        line = {"asset": ASSET, "builder_version": BUILDER_VERSION, "builder_sha": _file_sha(),
                "invariant_hash": invariant_hash(), "blender": bpy.app.version_string,
                "seed": receipt["seed"], "params": receipt["params"], "tris": receipt["tris"], "hash": receipt["hash"],
                "readout": receipt.get("readout"), "genre_ok": receipt["genre_ok"],
                "source": {"source": opts.get("source", "unsourced"), "date": opts.get("source-date", ""),
                           "independence": opts.get("independence", "unclassified")}}
        with open(opts["registry"], "a") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")
    if "export" in opts:
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.collections["MINT_%s_%d" % (ASSET, receipt["seed"])].all_objects:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=opts["export"], use_selection=True, export_yup=True)


def _cli(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    seed, ov, opts, i = DEFAULT_SEED, {}, {}, 0
    while i < len(argv):
        a = argv[i]
        if a == "--seed":
            seed = int(argv[i + 1]); i += 2
        elif a == "--selftest":
            opts["selftest"] = True; i += 1
        elif a in ("--registry", "--sidecar", "--export", "--source", "--source-date", "--independence"):
            opts[a[2:]] = argv[i + 1]; i += 2
        elif "=" in a:
            k, v = a.split("=", 1)
            try:
                ov[k] = json.loads(v)
            except ValueError:
                ov[k] = v
            i += 1
        else:
            raise SystemExit("unknown argument: " + a)
    if opts.get("selftest"):
        sys.exit(0 if selftest() else 1)
    r = build(seed, **ov)
    _write_outputs(r, opts)


if __name__ == "__main__":
    _cli(sys.argv)

```

---

# Part C: the refinement protocol

Three roles, all already in the fleet: **Muse** (the orchestrator) routes and records; **the Thor's seats** run Blender, ComfyUI and the local models; **Duet** (the genre smith, this seat) reviews what needs judgement. No new institution is added. Every step below has a name, a runner and an output.

## C1. Mint, refine, engine

**M1. Feature record (from Stage 5 item 3).** One record per digitised feature: `feature_id`, family, geometry (polyline, point or polygon in the layer's metre grid), type, every attribute the period map gives, and the provenance triple (source, date, independence class; "unclassified" until item 6). Runner: the item 3 digitising work. Muse keeps a table that maps record attributes to PLACEMENT parameters, for example:

| Record says | Builder | Parameters |
|---|---|---|
| Field fence, no type given | fence_wall | `fence_type=worm` (the digest's default field fence) |
| Fence along the Emmitsburg Road | fence_wall | `fence_type=post_rail sturdiness=0.85` (crossing class C) |
| Stone wall | fence_wall | `fence_type=stone`, height if the record gives one |
| Farm (house + barn symbols) | farmstead | material, gable ends, barnyard wall from the record; barn anchor, heading, ramp from M2 |
| Orchard polygon | orchard | `mode=orchard_block`, species, rows, cols, spacing, azimuth fitted to the polygon |
| Single tree symbol | orchard | `mode=witness`, species if named |
| Battery position (Bachelder time slice) | napoleon | `army`, `mode`; one instance per gun |

Where the record is silent, the builder default stands and the registry line says "default", so a guess never passes for a source.

**M2. Placement from the ground.** For farmsteads only, the barn's heading is the downhill direction of the lidar ground across the barn footprint, and the ramp length and drop are read off the same ground. If the ground falls less than about 1 m across the barn's depth [A], the record is flagged for item 6 instead of being forced: either it is not a bank barn, or the ground was regraded after the war (Stage 5 item 2's uncertain ground). Runner: a Thor script over the DEM.

**M3. Seed.** `seed = int(sha256(feature_id)[:8], 16) % 2**31`. The seed comes from the feature alone, so the layer regenerates from records without a lookup table. Guns use `feature_id + "/gun" + n`.

**M4. Mint.** Run on the Thor:

```
blender -b --factory-startup -P fence_wall.py -- --seed <seed> fence_type=worm path='[[x0,y0],[x1,y1],...]' \
        --registry registry.jsonl --sidecar <feature_id>.json --export <feature_id>.glb \
        --source "Warren 1868-69" --source-date 1868 --independence unclassified
```

A mint is accepted only if its receipt shows `genre_ok: true` and `clamped: []`.

**M5. Registry line.** Written by the builder: asset, builder version, builder file hash, invariant hash, Blender version, seed, every resolved parameter, triangle count, geometry hash, readout, `genre_ok`, and the provenance triple. With the builder file and the line, the instance regenerates exactly.

**M6. Cull and regenerate.** Geometry may be deleted at any time. Regeneration reruns M4 from the registry line with the builder file whose hash matches. If the regenerated hash differs, the regeneration is refused and Muse flags the line. A changed hash means the builder or Blender changed under the asset, and that is never silent.

**R1. Texture pass (level 1, SDXL in ComfyUI).** Runner: a Thor seat. Unit of work: **one material name per mint batch**, not one object, because UVs are in metres and every instance of `M_rail_split_oak_chestnut` shares one tileable set. Inputs: a locked prompt per material name (Muse keeps the table; the smith writes the first version from Part A's language), a negative prompt built from that family's Forbidden list, and a seed derived as `sha256(material_name + batch_id)`. Outputs: a tileable albedo at a fixed texel density [A: 512 px per metre for hero tier, 256 for instanced tier], plus a roughness map if the workflow makes one. The registry records the checkpoint hash, workflow hash, prompt id and seed.

The texture pass **may** change:

- colour, tone, dirt, moss and lichen;
- rot and split grain on rails;
- mortar and stone colour, whitewash on stable walls, brick colour within a red-brown band;
- bronze patina and iron rust;
- bark character per species;
- leaf colour within a July green band;
- variety between batches.

The texture pass **may not** change:

- geometry, silhouette, UVs or material assignments;
- add windows, doors, boards or stones that are not geometry;
- add text, numbers, signs, painted designs or hex signs;
- change material class (stone to brick, bronze to iron);
- paint modern finishes (white trim, barn red with white doors, glossy paint);
- show blossom, autumn colour or snow;
- **bake light, shadow, smoke or ambient occlusion**, because Stage 5 item 20 computes them.

**R2. Texture check.** Automatic first: the tile seam test (the tile's edges must match within a set colour difference), and the material's mean albedo inside its band [A: bands set by the smith per material name in the prompt table]. Then a contact sheet of three instances, rendered from the builder plus texture, goes to Duet for the **first** batch of each material name. Later batches pass on the automatic checks alone unless one fails. A failed batch is regenerated with a new seed. It is never hand-painted over.

**E1. Export.** The glTF from M4 plus the sidecar JSON. Instanced families (fences, walls, orchard blocks) export only their prototypes; the sidecar carries the instance transforms.

**E2. Engine import (Godot 4.4.1).** Hero meshes import as scenes. Instanced families become one `MultiMeshInstance3D` per prototype, fed from the sidecar's transforms. Every object is draped onto the lidar ground at its own anchor: the fence path vertex by vertex, the barn at its uphill sill. Godot's importer makes the distance LODs [A: Godot 4 generates mesh LODs on import].

**The detail rule (published here, before any hero mesh, as Stage 5 item 26 requires).** Detail follows distance from the live observer's eye and count on the field, never fame [A for every number; Stage 5 item 19's benchmark may move them]:

| Tier | Assets | Full mesh to | Engine LOD to | Drawn to |
|---|---|---|---|---|
| Hero | Farmstead, gun + limber, witness tree | 150 m | 1,200 m | 2,500 m |
| Instanced | Fence panels, wall segments, orchard trees | 80 m | 600 m | 1,500 m |

Beyond "drawn to", a fence or orchard is still in the simulation: its readout lives on the record.

**E3. Simulation hooks.** These come from the registry and sidecar, not the mesh:

- crossing class and minutes onto the fence polyline in the terrain-effects layer (Stage 5 item 17);
- building footprints and ridge heights as obstacles and sightline blockers;
- canopy base, top and spread into the sightline tables (Stage 5 item 4);
- the gun's frontage slot and reserved team zone into battery placement;
- farm names and buildings into the landmark gazetteer that reports snap to (Stage 5 item 21).

## C2. The adoption gate for local-model variants

A local model (Qwen3-Coder-30B class: a competent coder, a careless historian) proposes one of two things:

- **V1, a parameter variant:** a JSON of overrides for an adopted builder, for example "post-and-rail with 5 rails for the Codori lane".
- **V2, a new builder for a similar asset:** a new file derived from an adopted one, for example `ordnance_rifle_3in.py` from `napoleon.py`, or `farmstead_virginia.py` from `farmstead.py`.

Every proposal carries a manifest: kind, base builder (file hash), what changed, and **every new historical fact with a tag**:

- `[digest]`: in a scout digest;
- `[A-smith]`: already in this document;
- `[Q]`: the proposing model's own claim.

A `[Q]` fact can never become an invariant until the smith has sourced it.

The gate runs in this order, cheapest first, and stops at the first failure:

| Step | Check | Runner | V1 | V2 |
|---|---|---|---|---|
| G0 Intake | Manifest present and complete; every new number tagged | Muse (script) | yes | yes |
| G1 Scope | V1: every key exists in PARAMS and is marked VARIANT (PLACEMENT and SMITH keys refused). V2: the base file's INVARIANT blocks hash unchanged if it is the same asset; for a new asset, the diff of the INVARIANT block is extracted for G3. Both: imports limited to `bpy, math, random, json, hashlib, sys, os, contextlib`; no network, subprocess, `eval`, `exec`, or file writes beyond registry, sidecar and export | Muse (script, before any code runs) | yes | yes |
| G2 Run | Headless Blender 4.0.2 on the Thor: `--selftest` must PASS; then defaults plus seeds 1-5, each minted twice in separate processes; same hash and triangle count; `clamped: []`; `genre_ok: true`; budget met | Thor seat | yes | yes |
| G3 Genre review | The new INVARIANT block line by line against Part A's pattern: each invariant has a reason and a source; each `[Q]` is sourced or removed; a Forbidden list exists for the new asset; a Cycles contact sheet of three seeds is looked at | Duet (the smith), routed by Muse | only if the readout class changes | yes |
| G4 Texture smoke | One mint through R1 and R2 | Thor seat, then Duet for a new material name | no | yes |
| G5 Register | Builder file hash and invariant hash added to the adopted-builders list; only listed hashes may mint into the layer | Muse | yes | yes |

**On a fail:**

- The proposal goes back to the local model with the failing step and the exact check line from the receipt or the gate script.
- The model gets two retries.
- After the third failure the diff goes to Duet with the failure history.
- Nothing that failed is minted into the layer. Muse appends it to `rejected.jsonl` with the step and reason, so a pattern of failures shows which part of the genre the local model keeps misreading.

**What V1 never needs:** a historian. The ranges are the review: a VARIANT value inside its range was judged when the range was set. This is why the variant surface is narrow and the clamps are recorded rather than silent.

**What the gate cannot catch, said plainly:** a plausible new invariant that is wrong and that the smith misses in G3. The defence is the tag rule (a `[Q]` cannot become law) and the same archive discipline as Stage 5 item 6: when a new asset becomes load-bearing for the simulation, its invariants join the corroboration short list.

---

# Closing

## 1. The halving: fences and walls, and farmsteads

If the genre had to be cut to two families, keep **fence_wall** and **farmstead**.

- **Fences carry the sector's movement.** They are what the digest calls the most under-modelled terrain effect, they break formations, and the Emmitsburg Road fences are a named crossing obstacle on July 2. Without them, Stage 5 item 17's formation model runs on a billiard table.
- **Farmsteads carry the sector's obstacles and its names.** Sherfy, Wentz, Trostle, Codori, Rose, Rogers, Slyder and Weikert are where the fighting is described, so they are the landmarks the report system snaps to (Stage 5 item 21). Their buildings block sight and fire. The salient's anchor is a farm.
- **What the cut loses is survivable.** The orchard's simulation role (canopy heights for sightlines) can ride as a polygon with a height band and no trees drawn. The gun's simulation is computed by item 18, so a blocked-out piece stands in until the model returns. Both come back later without changing anything above them.

## 2. The least-sure decision, and the cheapest test that settles it

**The crossing-cost mapping inside the 1-3 minute band.** The digest gives the band; which fence costs 1, 2 or 3 minutes is mine [A]: worm fences fastest because they can be thrown down, post-and-rail slower because the posts are set, stone walls fast unless tall or rail-topped. It is the one number in this commission that changes battle outcomes, and it rests on reasoning, not a source.

**Cheapest test: a stopwatch afternoon, not an archive search.** One company of about 20 living-history volunteers in line crosses reconstructed fences of each type [A: the park maintains rebuilt worm and post-and-rail fences]. Time each crossing from the first man touching the fence to the line re-dressed beyond it, three runs per type. It cannot reproduce fire, but it settles what the mapping claims: the **order** of the three types and whether the spread is closer to 1:2:3 or 1:1:2. If a worm fence that may be thrown down is not faster than a post-and-rail fence that must be climbed, the mapping is wrong at its root. It goes in Stage 5's PEOPLE class beside item 27.

**Runner-up:** the limber's facing in battery, marked SMITH and low-confidence. It only moves the unit's footprint, and one reading of "posts of the limbers" in the 1860 *Instruction for Field Artillery* settles it [A].

## 3. Pushback on scope and ordering

- **Four families in one commission is the right size for the grammar and the wrong size for validation.** The shared kernel, receipt and gate made four builders cheap to write together. They cannot be validated together: fences need item 3's digitised fence records to place, and farmsteads need item 2's ground to seat a bank barn. I would have commissioned fences first, alone, run against one real stretch of the Emmitsburg Road from the Warren survey. Then farmsteads, then orchards, then the gun, which is the least coupled to the layer and the cheapest to defer.
- **Most of this genre's numbers are mine.** The digest gives the grammar and the gun's bore and weight, but no rail heights, wall heights, house or barn dimensions, wheel sizes or tree spacings. Every one of those is [A]. One archive day would convert the load-bearing ones into sourced numbers: Historic American Buildings Survey drawings of the sector's farms, and the photographs taken on the field in July 1863, which show the fences as they stood [A: HABS recorded Gettysburg farm buildings; Gardner's and O'Sullivan's July 1863 views show rail fences]. I would put that day before the first mint of the layer, not after.
- **Foliage is the weakest look.** The trees' leaves are low-poly clumps. SDXL can texture them but cannot make them read as leaves at close range. That needs an alpha-card atlas pass, which is a level-2 refine, not this commission. The sightline readouts are unaffected.
- **The caisson is out of scope but not out of the battery.** The digest puts caissons behind the limbers. The unit reserves the team zone but not the caisson, so battery depth is short until a caisson builder exists. It is a near-copy of the limber (same wheels, two more chests [A]) and a good first V2 proposal for a local model.
- **Test on the target version first.** Before anything is minted into the layer, run the four selftests under Blender 4.0.2 on the Thor and compare hashes with the table at the top of this document.
