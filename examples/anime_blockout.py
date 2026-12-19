"""
Anime R6 character blockout — run inside Blender (Scripting workspace)
or: blender -b -P anime_blockout.py

Builds a TRUE classic Roblox R6 body at exact stud dimensions
(1 Blender unit = 1 stud, facing -Y, feet at Z=0):

    Head      1.2 x 1.2 x 1.2   (center z = 4.5)
    Torso     2.0 x 2.0 x 1.0   (center z = 3.0)
    Arms      1.0 x 2.0 x 1.0   (centers x = +/-1.5, z = 3.0)
    Legs      1.0 x 2.0 x 1.0   (centers x = +/-0.5, z = 1.0)
    Total height ~5.1 studs to head top (neck overlap included).

Anime identity goes ON the blocks: spiky hair mesh over the Head, coat
flare cone at the hip line, shoulder pads over the arm tops, belt/chest
trim on the Torso slab, boot boxes over the leg bottoms, katana on the
back. Original design — genre-inspired, not a copy of any character.

This is a BLOCKOUT: silhouette and proportions first. The 6 body boxes
keep exact R6 dimensions/pivots so Studio assembly (Motor6D joints:
Neck, Shoulders, Hips, RootJoint) and animations line up. Refine hair /
accessories with sculpting/retopo, UV unwrap, hand-painted textures,
then import to Roblox Studio as MeshParts/accessories. In Studio the
outfit itself is classic shirt/pants textures wrapping Torso/Arms/Legs;
the colored boxes here just stand in for those texture zones.
Self-check prints at the end.
"""

import math
import random

try:
    import bpy
    from mathutils import Vector
except ImportError:  # allows py_compile outside Blender
    bpy = None
    Vector = None

# --- Parameters (edit me) ---------------------------------------------------
STYLE = "normal"          # "normal" or "chibi" (bigger hair/face styling;
                          # the R6 body itself NEVER changes proportions)
HAIR_COLOR = (0.85, 0.25, 0.15, 1.0)    # ember red
COAT_COLOR = (0.08, 0.08, 0.12, 1.0)    # near-black indigo
TRIM_COLOR = (1.0, 0.55, 0.1, 1.0)      # orange trim
SKIN_COLOR = (0.98, 0.80, 0.68, 1.0)
PANTS_COLOR = (0.15, 0.15, 0.22, 1.0)
HAIR_SPIKES = 14
SEED = 7

# Exact R6 dimensions (studs). Do not "improve" these.
HEAD = 1.2
TORSO = (2.0, 1.0, 2.0)        # X width, Y depth, Z height
ARM = (1.0, 1.0, 2.0)
LEG = (1.0, 1.0, 2.0)
LEG_Z = 1.0                    # leg center height (feet at Z=0)
TORSO_Z = 3.0                  # torso center (hips at z=2, shoulders z=4)
HEAD_Z = 4.5                   # head center (top of head z=5.1, neck overlap)
ARM_X = 1.5                    # arm centers (flush against torso sides)
LEG_X = 0.5


def make_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 0.65
    return mat


def add_box(name, location, dimensions, material, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("SoftEdges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if material:
        obj.data.materials.append(material)
    return obj


def add_cone(name, location, radius1, radius2, depth, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(
        radius1=radius1, radius2=radius2, depth=depth,
        location=location, rotation=rotation, vertices=10,
    )
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    skin = make_material("Skin", SKIN_COLOR)
    hair_mat = make_material("Hair", HAIR_COLOR)
    coat = make_material("Coat", COAT_COLOR)
    trim = make_material("Trim", TRIM_COLOR)
    pants = make_material("Pants", PANTS_COLOR)

    chibi = STYLE == "chibi"
    hair_scale = 1.25 if chibi else 1.0  # chibi = bigger hair mass only

    # --- The R6 body: exactly 6 boxes, exact dimensions ---------------------
    # Names match Roblox R6 part names so export/import maps 1:1.
    add_box("Head", (0, 0, HEAD_Z), (HEAD, HEAD, HEAD), skin, bevel=0.10)
    add_box("Torso", (0, 0, TORSO_Z), TORSO, coat)
    add_box("Left Arm", (-ARM_X, 0, TORSO_Z), ARM, coat)
    add_box("Right Arm", (ARM_X, 0, TORSO_Z), ARM, coat)
    add_box("Left Leg", (-LEG_X, 0, LEG_Z), LEG, pants)
    add_box("Right Leg", (LEG_X, 0, LEG_Z), LEG, pants)

    # Hand zones: skin boxes at arm bottoms (shirt template hand area).
    # Slightly proud of the slab so they read in blockout; in Studio this
    # is painted into the shirt texture, not geometry.
    for side, sign in (("L", -1), ("R", 1)):
        add_box(f"HandZone{side}", (sign * ARM_X, 0, TORSO_Z - 0.82),
                (1.02, 1.02, 0.36), skin, bevel=0.02)
        # Boot boxes over leg bottoms (silhouette hook; accessory in Studio)
        add_box(f"Boot{side}", (sign * LEG_X, -0.12, 0.28),
                (1.15, 1.35, 0.56), coat, bevel=0.05)
        # Shoulder pads over arm tops (pivot line z=4)
        add_box(f"ShoulderPad{side}", (sign * ARM_X, 0, TORSO_Z + 1.02),
                (1.25, 1.3, 0.42), trim, bevel=0.08)

    # Belt at torso bottom edge + chest trim (painted in shirt texture later)
    add_box("Belt", (0, 0, TORSO_Z - 0.82), (2.06, 1.06, 0.34), trim, bevel=0.02)
    add_box("ChestTrim", (0, -0.54, TORSO_Z + 0.35), (0.95, 0.08, 0.75), trim, bevel=0.02)

    # Long coat flare: open cone shell from hip line (z=2) down over legs.
    # Welded mesh in Studio (R6 has no layered clothing).
    coat_skirt = add_cone(
        "CoatFlare", (0, 0.10, 1.75), radius1=1.45, radius2=1.02,
        depth=1.6, material=coat,
    )
    coat_skirt.scale = (1.0, 0.72, 1.0)
    solid = coat_skirt.modifiers.new("Thickness", "SOLIDIFY")
    solid.thickness = 0.05

    # --- Anime hair mesh over the Head (accessory/welded in Studio) ---------
    rng = random.Random(SEED)
    scalp_z = HEAD_Z + HEAD * 0.32
    for i in range(HAIR_SPIKES):
        angle = (i / HAIR_SPIKES) * math.tau
        tilt = rng.uniform(0.5, 1.15)
        length = rng.uniform(0.8, 1.35) * hair_scale
        x = math.cos(angle) * HEAD * 0.36
        y = math.sin(angle) * HEAD * 0.32 + 0.14  # swept back (+Y)
        spike = add_cone(
            f"HairSpike{i:02d}", (x, y, scalp_z),
            radius1=0.32 * hair_scale, radius2=0.02, depth=length,
            material=hair_mat,
            rotation=(math.sin(angle) * tilt + 0.35, -math.cos(angle) * tilt, 0),
        )
        spike.scale = (1.0, 0.62, 1.0)  # blade-like flattened spikes
    # Fringe over forehead — face is -Y, keep eyes (z ~4.35) uncovered
    for i, xoff in enumerate((-0.4, 0.0, 0.4)):
        add_cone(
            f"Fringe{i}", (xoff, -HEAD * 0.48, HEAD_Z + 0.38),
            radius1=0.27 * hair_scale, radius2=0.02, depth=0.8 * hair_scale,
            material=hair_mat, rotation=(2.55, 0, xoff * 0.5),
        )
    # Ahoge cowlick
    add_cone("Ahoge", (0.14, 0.05, HEAD_Z + HEAD * 0.78), radius1=0.09,
             radius2=0.01, depth=0.7, material=hair_mat, rotation=(0.7, -0.5, 0))

    # Katana on the back, diagonal carry (welded to Torso in Studio)
    blade = add_box("KatanaBlade", (0.3, 0.68, TORSO_Z + 0.6),
                    (0.09, 0.17, 2.7), trim, bevel=0.01)
    blade.rotation_euler = (0, math.radians(38), 0)
    handle = add_box("KatanaHandle", (-0.68, 0.68, TORSO_Z - 0.75),
                     (0.14, 0.21, 0.9), coat, bevel=0.02)
    handle.rotation_euler = (0, math.radians(38), 0)

    # Ground ring at origin (unit pivot = ground center, footprint 2 studs)
    bpy.ops.mesh.primitive_circle_add(radius=1.6, location=(0, 0, 0.01))
    bpy.context.active_object.name = "GroundRing_DELETE_ME"

    # --- Self-check ---------------------------------------------------------
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    total_tris = 0
    for obj in meshes:
        obj.data.calc_loop_triangles()
        total_tris += len(obj.data.loop_triangles)
    body = {o.name: o for o in meshes}
    expected = {"Head": (1.2, 1.2, 1.2), "Torso": (2.0, 1.0, 2.0),
                "Left Arm": (1.0, 1.0, 2.0), "Right Arm": (1.0, 1.0, 2.0),
                "Left Leg": (1.0, 1.0, 2.0), "Right Leg": (1.0, 1.0, 2.0)}
    print("=== R6 anime_blockout self-check ===")
    for name, dims in expected.items():
        got = tuple(round(d, 2) for d in body[name].dimensions)
        status = "OK" if got == dims else f"MISMATCH got {got}"
        print(f"{name}: {got} expected {dims} {status}")
    top = max((o.matrix_world @ Vector(corner)).z
              for o in meshes for corner in o.bound_box)
    print(f"style={STYLE} objects={len(meshes)} approx_tris={total_tris}")
    print(f"height to hair tip={top:.2f} studs (R6 head top = 5.10)")
    print("next: sculpt hair/accessories -> UV -> hand-paint -> FBX -> Studio")
    print("Studio: shirt/pants textures on Torso/Arms/Legs, face decal on")
    print("Head front, hair as Accessory/weld, Motor6D joints per R6 table.")


if __name__ == "__main__" and bpy is not None:
    build()
