#!/usr/bin/env python3
"""Mint the figures increment's assets in Blender (headless).

Builds, at true metre scale, origin at the ground centre:
  soldier_usa.glb / soldier_confederate.glb -- one low-poly soldier,
    same geometry, side palettes (the Foundry doctrine: seed + params
    are the asset; here the params are the palette and the hat).
    Built facing Blender -Y, which the glTF exporter maps to Godot +Z --
    the direction _update_unit's basis assumes for a figure's front.
  cannon.glb -- one field gun (12-pdr Napoleon class): bronze tube,
    olive carriage, two 57-inch wheels, split trail. Muzzle toward -Y.

Run: blender --background --python tools/mint_assets.py -- <outdir>
Provenance: minted in-repo by this script (Blender 4.0.2 on the Thor);
no downloaded models. Triangle counts are printed for the record.
"""
import bpy, math, os, sys

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "."

_mats = {}
def mat(name, rgb):
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
        if m.use_nodes:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
                bsdf.inputs["Roughness"].default_value = 0.9
        _mats[name] = m
    return _mats[name]

def box(name, loc, dims, material, rot_z=0.0, rot_x=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    o.rotation_euler = (rot_x, 0.0, rot_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    return o

def cyl(name, loc, radius, depth, material, vertices=12, rot_x=0.0, rot_y=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = (rot_x, rot_y, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    return o

def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    _mats.clear()

def finish(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    print("MINTED %s: %d tris, %d bytes" % (path, tris, os.path.getsize(path)))

SKIN = (0.76, 0.57, 0.44)
WOOD = (0.30, 0.20, 0.12)

def soldier(side):
    clear()
    if side == "usa":
        legs = mat("trousers", (0.36, 0.46, 0.62))
        coat = mat("sack coat", (0.10, 0.13, 0.28))
        hatm = mat("kepi", (0.08, 0.10, 0.24))
    else:
        legs = mat("trousers", (0.45, 0.38, 0.28))
        coat = mat("shell jacket", (0.44, 0.41, 0.35))
        hatm = mat("slouch hat", (0.32, 0.27, 0.20))
    skin = mat("skin", SKIN)
    wood = mat("musket wood", WOOD)
    dark = mat("leather", (0.16, 0.12, 0.08))
    box("leg L", (-0.09, 0, 0.40), (0.16, 0.18, 0.80), legs)
    box("leg R", (0.09, 0, 0.40), (0.16, 0.18, 0.80), legs)
    box("torso", (0, 0, 1.11), (0.42, 0.24, 0.62), coat)
    box("arm L", (-0.28, 0, 1.08), (0.11, 0.13, 0.58), coat, rot_z=0.10)
    box("arm R", (0.28, 0, 1.08), (0.11, 0.13, 0.58), coat, rot_z=-0.10)
    box("head", (0, 0, 1.56), (0.19, 0.21, 0.24), skin)
    box("cartridge box", (0, 0.17, 1.22), (0.30, 0.10, 0.20), dark)
    # Musket at the right shoulder, near-vertical (shoulder arms).
    box("musket", (0.30, -0.02, 1.02), (0.05, 0.06, 1.30), wood, rot_x=0.06)
    if side == "usa":
        # Kepi: short cylinder + small brim toward the front (-Y).
        cyl("kepi top", (0, 0, 1.73), 0.125, 0.11, hatm)
        box("kepi brim", (0, -0.13, 1.68), (0.20, 0.10, 0.02), dark)
    else:
        # Slouch hat: wide flat brim + crown.
        cyl("hat brim", (0, 0, 1.665), 0.21, 0.025, hatm, vertices=14)
        cyl("hat crown", (0, 0, 1.74), 0.115, 0.13, hatm)
    finish("soldier_" + side)

def cannon():
    clear()
    bronze = mat("bronze tube", (0.42, 0.36, 0.18))
    olive = mat("carriage olive", (0.29, 0.33, 0.21))
    iron = mat("iron", (0.13, 0.13, 0.13))
    # Tube: along Y (muzzle toward -Y), slight elevation, breech at +Y.
    cyl("tube", (0, -0.15, 1.06), 0.088, 1.85, bronze, vertices=14, rot_x=math.radians(86.0))
    cyl("muzzle swell", (0, -1.02, 1.13), 0.115, 0.18, bronze, vertices=14, rot_x=math.radians(86.0))
    cyl("cascabel", (0, 0.82, 0.99), 0.05, 0.14, bronze, vertices=10, rot_x=math.radians(86.0))
    # Wheels: 57-inch (1.45 m) diameter, axle along X at z=0.72.
    for sx in (-1, 1):
        cyl("wheel", (sx * 0.66, 0, 0.72), 0.72, 0.09, olive, vertices=18, rot_y=math.radians(90.0))
        cyl("hub", (sx * 0.66, 0, 0.72), 0.13, 0.13, iron, vertices=10, rot_y=math.radians(90.0))
    box("axle", (0, 0, 0.78), (1.35, 0.16, 0.16), olive)
    # Split trail: two cheeks from the axle back (+Y) and down to the ground.
    for sx in (-1, 1):
        box("trail cheek", (sx * 0.17, 1.15, 0.42), (0.11, 2.30, 0.13), olive, rot_x=math.radians(-19.0))
    box("trail transom", (0, 1.95, 0.14), (0.45, 0.14, 0.12), olive)
    finish("cannon")

soldier("usa")
soldier("confederate")
cannon()
print("MINT DONE ->", OUT)
