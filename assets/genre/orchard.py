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

