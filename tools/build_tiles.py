#!/usr/bin/env python3
"""Build + check the tile-tree address registry (data/tiles.json).

Implements docs/APPLICATION.md S10.3 for the July-2 sector:
  - Spatial tiles: a quadtree over the DEM extent. Address gb/q<digits>,
    one digit per level (0=NW, 1=NE, 2=SW, 3=SE), anchored at the NW
    corner of the extent, side = max(size_x, size_z). Depth 5 leaf is
    ~451 m. Coordinates are CHECKABLE: this tool recomputes every tile
    from lat/lon and --check fails if a blocking annotation disagrees.
  - Named rooms: gb/room/<slug> -- a bounded locality with a sovereign
    interior (S10.3), carrying its centre, its tile, its neighbours and
    its references (the address IS the references, first cut).
  - Unit rooms: gb/unit/<side>/<chain>/<slug> -- the tree's other arm
    (army -> corps -> division -> brigade -> regiment, S10.3).

Sources: data/meta.json (USGS 3DEP DEM extent + named features).
Room centres for places not in meta.json are placed from the research
report (gettysburg-simulation-research) geography -- first cut, and
labelled as such in each record. Nothing here is a claim the period
maps have been digitised; that is the landscape layer's job.

Usage: build_tiles.py [--check]
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DEPTH = 5

# slug, name, lat, lon, kind, neighbours, references, note
ROOMS = [
    ("cemetery-hill", "Cemetery Hill", 39.8220, -77.2297, "feature", ["cemetery-ridge"], ["data/meta.json features"], "meta.json feature"),
    ("cemetery-ridge", "Cemetery Ridge", 39.8060, -77.2328, "feature", ["cemetery-hill", "trostle-farm", "wheatfield-road"], ["data/meta.json features"], "meta.json feature"),
    ("little-round-top", "Little Round Top", 39.7920, -77.2364, "feature", ["big-round-top", "valley-of-death", "devils-den"], ["blocking/vincent_lrt.blocking", "blocking/maine20.blocking"], "meta.json feature"),
    ("big-round-top", "Big Round Top", 39.7862, -77.2394, "feature", ["little-round-top"], ["data/meta.json features"], "meta.json feature"),
    ("seminary-ridge", "Seminary Ridge", 39.8160, -77.2465, "feature", ["pitzers-woods", "warfield-ridge"], ["data/meta.json features"], "meta.json feature"),
    ("devils-den", "Devil's Den", 39.7913, -77.2424, "feature", ["houcks-ridge", "plum-run", "wheatfield"], ["blocking/ward.blocking", "blocking/robertson.blocking", "blocking/law.blocking", "blocking/benning.blocking"], "meta.json feature"),
    ("peach-orchard", "The Peach Orchard", 39.7993, -77.2497, "feature", ["emmitsburg-road", "wheatfield", "trostle-farm"], ["blocking/barksdale.blocking", "blocking/graham.blocking"], "meta.json feature (Sherfy farm)"),
    ("plum-run", "Plum Run", 39.7948, -77.2398, "feature", ["devils-den", "valley-of-death", "wheatfield"], ["data/meta.json features"], "meta.json feature"),
    ("wheatfield", "The Wheatfield", 39.7955, -77.2410, "field", ["rose-woods", "devils-den", "stony-hill", "peach-orchard"], ["blocking/kershaw.blocking", "blocking/semmes.blocking", "blocking/caldwell.blocking", "blocking/wofford.blocking"], "Research report S1: ~20-acre wheat field (Rose farm) between Peach Orchard ridge and Houck's Ridge/Stony Hill; Wheatfield Road crosses Plum Run at 39.7969,-77.2390. Centre placed from report geography -- first cut."),
    ("rose-woods", "Rose Woods", 39.7945, -77.2445, "woodlot", ["wheatfield", "stony-hill"], ["blocking/kershaw.blocking", "blocking/semmes.blocking"], "Research report S1 named woodlot, Wheatfield sector. Centre placed from report geography -- first cut."),
    ("stony-hill", "Stony Hill", 39.7975, -77.2440, "feature", ["rose-woods", "wheatfield"], ["blocking/kershaw.blocking"], "Research report S1 named feature, Wheatfield sector. First cut."),
    ("houcks-ridge", "Houck's Ridge", 39.7925, -77.2405, "feature", ["devils-den", "plum-run"], ["blocking/ward.blocking", "blocking/law.blocking", "blocking/benning.blocking"], "Research report S1: Devil's Den / Houck's Ridge, elev 561 ft. First cut."),
    ("valley-of-death", "Valley of Death", 39.7935, -77.2385, "feature", ["plum-run", "little-round-top"], [], "Research report S1: Plum Run valley below Little Round Top. First cut."),
    ("trostle-farm", "Trostle Farm", 39.8002, -77.2378, "farm", ["peach-orchard", "cemetery-ridge", "wheatfield-road"], ["blocking/barksdale.blocking", "blocking/willard.blocking"], "Sickles wounded near Trostle barn ~19:00-19:30 (research report S3). Centre placed from report geography -- first cut."),
    ("pitzers-woods", "Pitzer's Woods", 39.8055, -77.2525, "woodlot", ["seminary-ridge"], ["blocking/barksdale.blocking", "blocking/kershaw.blocking"], "Research report S1/S3: Barksdale's jump-off. First cut."),
    ("warfield-ridge", "Warfield Ridge", 39.7985, -77.2510, "feature", ["seminary-ridge", "peach-orchard"], ["blocking/law.blocking", "blocking/robertson.blocking"], "Research report S1: southern extension of Seminary Ridge; Hood/McLaws jump-off line. First cut."),
    ("emmitsburg-road", "Emmitsburg Road", 39.8020, -77.2430, "road", ["peach-orchard", "pitzers-woods"], ["blocking/barksdale.blocking", "blocking/kershaw.blocking"], "Research report S1: runs between the armies along the Peach Orchard ridge; post-and-rail fences its obstacle. Centre is a point on the line -- first cut."),
    ("taneytown-road", "Taneytown Road", 39.8008, -77.2298, "road", ["cemetery-ridge", "wheatfield-road"], ["blocking/vincent_lrt.blocking"], "Vincent ENTER point stands on it (blocking file). Centre is a point on the line -- first cut."),
    ("wheatfield-road", "Wheatfield Road", 39.7969, -77.2390, "road", ["wheatfield", "taneytown-road", "trostle-farm"], ["blocking/caldwell.blocking"], "Research report S1: crosses Plum Run at 39.7969,-77.2390; Peach Orchard to Plum Run crossing = 1,100 yd. Centre is the sourced crossing point."),
]

# address, name, side, blocking file
UNITS = [
    ("gb/unit/usa/v-corps/barnes/vincent", "Vincent's Brigade (lead regiment blocked)", "USA", "blocking/vincent_lrt.blocking"),
    ("gb/unit/usa/v-corps/barnes/vincent/20th-maine", "20th Maine Infantry", "USA", "blocking/maine20.blocking"),
    ("gb/unit/usa/iii-corps/birney/ward", "Ward's Brigade", "USA", "blocking/ward.blocking"),
    ("gb/unit/usa/ii-corps/caldwell", "Caldwell's Division (brigades blocked as one actor)", "USA", "blocking/caldwell.blocking"),
    ("gb/unit/csa/longstreet/hood/law", "Law's Brigade (AL)", "CSA", "blocking/law.blocking"),
    ("gb/unit/csa/longstreet/hood/robertson", "Robertson's Brigade (TX/AR)", "CSA", "blocking/robertson.blocking"),
    ("gb/unit/csa/longstreet/mclaws/kershaw", "Kershaw's Brigade (SC)", "CSA", "blocking/kershaw.blocking"),
    ("gb/unit/csa/longstreet/mclaws/semmes", "Semmes' Brigade (GA)", "CSA", "blocking/semmes.blocking"),
    ("gb/unit/usa/iii-corps/birney/graham", "Graham's Brigade (PA)", "USA", "blocking/graham.blocking"),
    ("gb/unit/usa/iii-corps/humphreys", "Humphreys' Division (brigades blocked as one actor)", "USA", "blocking/humphreys.blocking"),
    ("gb/unit/usa/ii-corps/hays/willard", "Willard's Brigade (NY)", "USA", "blocking/willard.blocking"),
    ("gb/unit/usa/artillery-reserve/mcgilvery", "McGilvery's Artillery Line (Plum Run gun line)", "USA", "blocking/mcgilvery.blocking"),
    ("gb/unit/usa/ii-corps/gibbon/harrow/1st-minnesota", "1st Minnesota Infantry", "USA", "blocking/minnesota1.blocking"),
    ("gb/unit/csa/longstreet/hood/benning", "Benning's Brigade (GA)", "CSA", "blocking/benning.blocking"),
    ("gb/unit/csa/longstreet/hood/gt-anderson", "G. T. Anderson's Brigade (GA)", "CSA", "blocking/gt_anderson.blocking"),
    ("gb/unit/csa/longstreet/mclaws/wofford", "Wofford's Brigade (GA)", "CSA", "blocking/wofford.blocking"),
    ("gb/unit/csa/longstreet/mclaws/barksdale", "Barksdale's Brigade (MS)", "CSA", "blocking/barksdale.blocking"),
]

def load_meta():
    with open(os.path.join(ROOT, "data", "meta.json")) as f:
        return json.load(f)

def tile_path(meta, lat, lon, depth=DEPTH):
    x = (lon - meta["lon_min"]) * meta["m_per_deg_lon"]
    z = (meta["lat_max"] - lat) * meta["m_per_deg_lat"]
    side = max(meta["size_x_m"], meta["size_z_m"])
    digits = []
    x0, z0, s = 0.0, 0.0, side
    for _ in range(depth):
        s /= 2.0
        east = x >= x0 + s
        south = z >= z0 + s
        digits.append(str((2 if south else 0) + (1 if east else 0)))
        if east: x0 += s
        if south: z0 += s
    return "gb/q" + "".join(digits)

def build(meta):
    rooms = []
    for slug, name, lat, lon, kind, nbrs, refs, note in ROOMS:
        rooms.append({
            "address": "gb/room/" + slug,
            "name": name, "kind": kind,
            "lat": lat, "lon": lon,
            "tile": tile_path(meta, lat, lon),
            "neighbours": ["gb/room/" + n for n in nbrs],
            "references": refs,
            "note": note,
        })
    units = [{"address": a, "name": n, "side": s, "blocking": b} for a, n, s, b in UNITS]
    return {
        "root": "gb",
        "doctrine": "docs/APPLICATION.md S10.3 -- the battlefield is a tree of tiles; a tile's address is its references.",
        "extent": {"lat_min": meta["lat_min"], "lat_max": meta["lat_max"], "lon_min": meta["lon_min"], "lon_max": meta["lon_max"],
                   "size_x_m": meta["size_x_m"], "size_z_m": meta["size_z_m"], "source": meta["source"]},
        "tile_scheme": {"form": "gb/q<digits>", "digits": "one per quadtree level: 0=NW 1=NE 2=SW 3=SE",
                        "anchor": "NW corner of DEM extent", "side_m": max(meta["size_x_m"], meta["size_z_m"]),
                        "depth": DEPTH, "leaf_size_m": max(meta["size_x_m"], meta["size_z_m"]) / (2 ** DEPTH)},
        "rooms": rooms,
        "units": units,
        "generated_by": "tools/build_tiles.py -- regenerate, do not hand-edit; --check verifies blocking annotations",
    }

BEAT = re.compile(r"^(\d\d):(\d\d)\s+(ENTER|MOVE|FACE|HALT)\s+(.*)$")
ANNOT = re.compile(r"@(gb/q[0-3]+)")

def check(meta):
    bad = 0
    bdir = os.path.join(ROOT, "blocking")
    for fn in sorted(os.listdir(bdir)):
        if not fn.endswith(".blocking"):
            continue
        pos = None
        for line in open(os.path.join(bdir, fn)):
            text = line.split("#")[0].strip()
            m = BEAT.match(text)
            if not m:
                continue
            rest = m.group(4).split()
            if m.group(3) in ("ENTER", "MOVE", "HALT"):
                pos = (float(rest[0]), float(rest[1]))
            if pos is None:
                continue
            want = tile_path(meta, pos[0], pos[1])
            got = ANNOT.search(line)
            if got and got.group(1) != want:
                print("MISMATCH %s: %s annotated %s, computed %s" % (fn, text[:44], got.group(1), want))
                bad += 1
            elif not got:
                print("UNANNOTATED %s: %s (tile %s)" % (fn, text[:44], want))
    print("check done: %d mismatch(es)" % bad)
    return 1 if bad else 0

if __name__ == "__main__":
    meta = load_meta()
    if "--check" in sys.argv:
        sys.exit(check(meta))
    out = build(meta)
    with open(os.path.join(ROOT, "data", "tiles.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("tiles.json written: %d rooms, %d units, leaf %.0f m" % (len(out["rooms"]), len(out["units"]), out["tile_scheme"]["leaf_size_m"]))
