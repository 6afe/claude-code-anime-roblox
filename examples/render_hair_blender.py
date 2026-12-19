"""render_hair_blender.py — headless Blender proof renders for the v1.11
hair CLUMP meshes on a textured R6 body (shirt + pants templates + face
decal), so hair, clothing and face are judged TOGETHER.

Run (Blender 4.x/5.x, never the live MCP session):
  blender --background --python examples/render_hair_blender.py -- \
          <outdir> [tag1,tag2,...] [lod]

Per preset it writes <outdir>/<tag>_{front,side,back,head34}.png with a
transparent background; make_sheet.py composes them. Geometry comes
straight from hair_clumps.build_style (the same data that write_obj
exports), Visual shell only: Head 1.2^3, Torso 2x2x1, limbs 1x2x1.
Blender mapping: X=x, Y=-z, Z=y (front faces +Y). Not Roblox: no
Roblox lighting/shaders — it proves shape, cel roles, clothing and face
placement; Studio is the final judge.
"""

import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

HERE = Path(bpy.data.filepath).parent if bpy.data.filepath else Path.cwd()
EX = Path(__file__).resolve().parent
sys.path.insert(0, str(EX))
import hair_clumps as hc  # noqa: E402
import hair_presets as rp  # noqa: E402  (cel_palette + hex_rgb)

OUT_PNG = EX / "output"

from hair_presets import PRESETS  # noqa: E402


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgba(rgb, a=1.0):
    return (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), a)


def to_b(p):
    """head-space (Roblox) -> Blender"""
    return Vector((p[0], -p[2], p[1]))


def mat_flat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgba(rgb)
    b.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    return m


def mat_image(name, path, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path))
    t.interpolation = "Closest"
    t.image.colorspace_settings.name = "sRGB"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    b.inputs["Roughness"].default_value = 0.9
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    return m


TEX_W, TEX_H = 585, 559
# (x, y, w, h) per face per part in the classic template
TORSO = dict(front=(231, 74, 128, 128), back=(427, 74, 128, 128),
             right=(165, 74, 64, 128), left=(361, 74, 64, 128),
             up=(231, 8, 128, 64), down=(231, 204, 128, 64))
RLIMB = dict(left=(19, 355, 64, 128), back=(85, 355, 64, 128),
             right=(151, 355, 64, 128), front=(217, 355, 64, 128),
             up=(217, 289, 64, 64), down=(217, 485, 64, 64))
LLIMB = dict(front=(308, 355, 64, 128), left=(374, 355, 64, 128),
             back=(440, 355, 64, 128), right=(506, 355, 64, 128),
             up=(308, 289, 64, 64), down=(308, 485, 64, 64))
# face -> (normal, right-as-seen-from-outside, up) in Blender axes
FACES = {
    "front": ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    "back": ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    "right": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "left": ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    "up": ((0, 0, 1), (-1, 0, 0), (0, -1, 0)),
    "down": ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
}


def textured_box(name, size, center_b, regions, mat):
    """size/center in Blender axes (x, y(depth), z(height))."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UV")
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    for fname, (n, r, u) in FACES.items():
        n, r, u = Vector(n), Vector(r), Vector(u)
        ext_n = abs(n.x) * hx + abs(n.y) * hy + abs(n.z) * hz
        ext_r = abs(r.x) * hx + abs(r.y) * hy + abs(r.z) * hz
        ext_u = abs(u.x) * hx + abs(u.y) * hy + abs(u.z) * hz
        c = n * ext_n
        pts = [c - r * ext_r - u * ext_u, c + r * ext_r - u * ext_u,
               c + r * ext_r + u * ext_u, c - r * ext_r + u * ext_u]
        vs = [bm.verts.new(p) for p in pts]
        f = bm.faces.new(vs)
        x0, y0, w, h = regions[fname]
        uvs = [(x0 / TEX_W, 1 - (y0 + h) / TEX_H), ((x0 + w) / TEX_W, 1 - (y0 + h) / TEX_H),
               ((x0 + w) / TEX_W, 1 - y0 / TEX_H), (x0 / TEX_W, 1 - y0 / TEX_H)]
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center_b
    ob.data.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob


def compose_body_tex(skin, outfit, tag, tmp):
    from PIL import Image  # blender python may lack PIL -> pre-made by make_sheet
    raise RuntimeError("body textures are prepared by make_body_tex.py")


def build_figure(preset, lod, tmp):
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    skin = rp.hex_rgb(preset["skin"])
    tex = tmp / f"body_{preset['_tag']}.png"
    body_mat = mat_image("Body", tex)
    textured_box("Torso", (2, 1, 2), (0, 0, -1.6), TORSO, body_mat)
    textured_box("ArmR", (1, 1, 2), (1.5, 0, -1.6), RLIMB, body_mat)
    textured_box("ArmL", (1, 1, 2), (-1.5, 0, -1.6), LLIMB, body_mat)
    textured_box("LegR", (1, 1, 2), (0.5, 0, -3.6), RLIMB, body_mat)
    textured_box("LegL", (1, 1, 2), (-0.5, 0, -3.6), LLIMB, body_mat)
    skin_mat = mat_flat("Skin", skin)
    # head: skin cube + face decal quad on the front (+Y)
    head_regions = {k: (0, 0, 1, 1) for k in FACES}
    textured_box("Head", (1.2, 1.2, 1.2), (0, 0, 0), head_regions, skin_mat)
    me = bpy.data.meshes.new("Face")
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UV")
    vs = [bm.verts.new(p) for p in ((0.6, 0.602, -0.6), (-0.6, 0.602, -0.6),
                                    (-0.6, 0.602, 0.6), (0.6, 0.602, 0.6))]
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uvl].uv = uv
    bm.to_mesh(me)
    bm.free()
    fo = bpy.data.objects.new("Face", me)
    fo.data.materials.append(mat_image("FaceDecal", EX / "output" / f"face_{preset['face']}.png", alpha=True))
    bpy.context.collection.objects.link(fo)
    # hair per role
    mesh = hc.build_style(preset["style"], lod)
    V, F = mesh.arrays()
    pal = rp.cel_palette(preset["base"], preset["accent"])
    hair_me = bpy.data.meshes.new("Hair")
    hair_me.from_pydata([tuple(to_b(v)) for v in V], [], [tuple(f) for f in F])
    hair_me.update()
    role_idx = {}
    for role in hc.ROLES:
        hair_me.materials.append(mat_flat("Hair_" + role, pal[role], rough=0.8))
        role_idx[role] = len(hair_me.materials) - 1
    for poly, role in zip(hair_me.polygons, mesh.role):
        poly.material_index = role_idx[role]
        poly.use_smooth = True
    ho = bpy.data.objects.new("Hair", hair_me)
    bpy.context.collection.objects.link(ho)
    # normals: faces were wound outward in hair_clumps; keep as is.
    return mesh


def setup_scene(w, h):
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.engine="CYCLES"
    sc.cycles.samples=6
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.62, 0.64, 0.70, 1)
    bg.inputs["Strength"].default_value = 0.85
    sc.world = world
    # key light: front-top-left, matches hair_clumps.LIGHT
    ld = bpy.data.lights.new("Key", "SUN")
    ld.energy = 2.6
    ld.angle = math.radians(25)
    lo = bpy.data.objects.new("Key", ld)
    bpy.context.collection.objects.link(lo)
    d = -to_b(hc.LIGHT)  # travel direction
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # freestyle ink outline
    sc.render.use_freestyle = False
    sc.render.line_thickness = 1.1
    vl = bpy.context.view_layer
    vl.use_freestyle = False
    fs = vl.freestyle_settings
    if not fs.linesets:
        bpy.ops.scene.freestyle_lineset_add()
    ls = fs.linesets[0]
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_contour = True
    ls.linestyle.color = (0.04, 0.03, 0.05)
    ls.linestyle.thickness = 1.1
    return sc


def add_camera(sc, view, ortho, center, w, h):
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    cx, cz = center
    if view == "front":
        cam.location, cam.rotation_euler = (cx, 30, cz), (math.pi / 2, 0, math.pi)
    elif view == "back":
        cam.location, cam.rotation_euler = (cx, -30, cz), (math.pi / 2, 0, 0)
    elif view == "side":
        cam.location, cam.rotation_euler = (30, 0, cz), (math.pi / 2, 0, math.pi / 2)
    elif view == "head34":
        cam.location = (18, 18, cz + 6)
        d = Vector((cx, 0, cz)) - Vector(cam.location)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_end = 200
    sc.camera = cam
    return cam


def main():
    if not bpy.app.background: raise RuntimeError("Dedicated background process only")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    outdir = (Path(argv[0]) if argv else EX / "output" / "blender").resolve()
    only = argv[1].split(",") if len(argv) > 1 and argv[1] else list(PRESETS)
    lod = argv[2] if len(argv) > 2 else "hero"
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = outdir / "_tex"
    for tag in only:
        pr = dict(PRESETS[tag])
        pr["_tag"] = tag
        build_figure(pr, lod, tmp)
        sc = setup_scene(560, 760)
        for view, ortho, center, (w, h) in (
                ("front", 8.2, (0, -1.35), (560, 760)),
                ("side", 8.2, (0, -1.35), (560, 760)),
                ("back", 8.2, (0, -1.35), (560, 760)),
                ("head34", 4.4, (0, 0.35), (600, 600))):
            sc.render.resolution_x, sc.render.resolution_y = w, h
            for ob in [o for o in bpy.data.objects if o.type == "CAMERA"]:
                bpy.data.objects.remove(ob, do_unlink=True)
            add_camera(sc, view, ortho, center, w, h)
            sc.render.filepath = str(outdir / f"{tag}_{view}.png")
            bpy.ops.render.render(write_still=True)
        print("RENDERED", tag)


main()
