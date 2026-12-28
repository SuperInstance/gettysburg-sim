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

