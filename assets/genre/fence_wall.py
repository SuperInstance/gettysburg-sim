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
