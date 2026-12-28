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

