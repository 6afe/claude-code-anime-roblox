#!/usr/bin/env python3
"""render_r6_proof.py — proof renders + measured metrics for R6 hair.

Parses examples/hair_recipes.luau (the SAME table the Luau builder
welds in Studio) and renders every style front/side/back on an R6 body
with a face decal, using true primitive geometry: Block = 6 quads,
WedgePart = bottom rect + back rect + slope quad + 2 side triangles
(top edge at back +z, exactly as Roblox defines it), Ball = ellipse
with cel shade/highlight. Orthographic projection, painter-sorted by
depth, face shading from a fixed front-top-left light multiplied over
the cel role colors (formulas mirrored from Hair.celPalette).

This exists because "hair looks bad" shipped once behind prose claims.
Now: change a recipe -> re-run -> LOOK at output/hair_proof.png ->
check_r6_recipes.py gates output/hair_metrics.json (counts per quality
tier, width/height in studs, fringe strand count + bottom stagger,
role coverage, AABB overlap connectivity = no floating strands,
highlight pixel share). Orthographic PIL render is NOT Studio: no
perspective, no engine lighting, no neck-motor motion. It proves
silhouette/strands/cel separation; Studio proves the rest.

Run: python3 examples/render_r6_proof.py
Outputs: output/hair_proof.png, output/hair_metrics.json
"""

import colorsys
import json
import math
import re
import statistics
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"

# Showcase assignment per style: hair base/accent, skin, outfit, face.
SHOWCASE = {
    "spiky":         dict(base="#2B2118", accent="#E8873A", skin="#D9A066",
                          torso="#26263A", legs="#2E2E42", face="determined"),
    "long_straight": dict(base="#A9C6E4", accent="#7FC8BC", skin="#F2D5C4",
                          torso="#274156", legs="#1B2A4A", face="sleepy"),
    "twin_tails":    dict(base="#B23A48", accent="#2E6E6A", skin="#F7D7B5",
                          torso="#F2E8CF", legs="#B23A48", face="happy"),
    "messy":         dict(base="#5B3A29", accent="#C8553D", skin="#F5C99B",
                          torso="#3E5C76", legs="#D9C7A7", face="smirk"),
    "ponytail":      dict(base="#3B2E5A", accent="#F2C14E", skin="#E8B48C",
                          torso="#3B2E5A", legs="#2E2447", face="determined"),
    "bob":           dict(base="#2E6E6A", accent="#D9A441", skin="#C68863",
                          torso="#6B4F2E", legs="#4A3520", face="neutral"),
    "drill_curls":   dict(base="#E8B34B", accent="#C22E4A", skin="#F7D7B5",
                          torso="#8C2E1F", legs="#F5EFE0", face="happy"),
    "side_braid":    dict(base="#1B2A4A", accent="#E8C84B", skin="#F5C99B",
                          torso="#1F4E79", legs="#243B4A", face="neutral"),
    "wild_mane":     dict(base="#4A4A52", accent="#8C3B2E", skin="#9A8B7A",
                          torso="#3A3A44", legs="#2A2A32", face="menacing"),
    "hooded":        dict(base="#241E33", accent="#B8A9E8", skin="#D9C7B5",
                          torso="#1A1626", legs="#241E33", face="menacing"),
    "wolf_cut":      dict(base="#3A3F4A", accent="#C8553D", skin="#E8B48C",
                          torso="#23232E", legs="#2E2E42", face="smirk"),
}


def hex_rgb(v):
    v = v.lstrip("#")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def cel_palette(base_hex, accent_hex):
    """Mirror of Hair.celPalette in hair_recipes.luau — keep in sync."""
    r, g, b = (c / 255 for c in hex_rgb(base_hex))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def hsv(hh, ss, vv):
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1, max(0, min(1, ss)),
                                         max(0, min(1, vv)))
        return (int(rr * 255), int(gg * 255), int(bb * 255))

    base, acc = hex_rgb(base_hex), hex_rgb(accent_hex)
    return {
        "Base": base,
        "Shade": hsv(h + 0.03, s * 1.10, v * 0.72),
        "Deep": hsv(h + 0.05, s * 1.15, v * 0.48),
        "Highlight": hsv(h - 0.015, s * 0.62, min(1, v * 1.28 + 0.10)),
        "Tip": tuple(int(base[i] + (acc[i] - base[i]) * 0.38) for i in range(3)),
        "Accent": acc,
    }


# ------------------------------------------------------------------ parsing
def parse_recipes():
    text = (HERE / "hair_recipes.luau").read_text(encoding="utf-8")
    styles = {}
    for m in re.finditer(r"\n\t(\w+) = \{\n(.*?)\n\t\},", text, re.S):
        name, body = m.groups()
        parts = []
        for pm in re.finditer(
                r'p\("(\w+)", "(\w+)", ([\d.]+), ([\d.]+), ([\d.]+),\s*'
                r'(-?[\d.]+), (-?[\d.]+), (-?[\d.]+),\s*'
                r'(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)'
                r'(?:, "(\w+)")?(?:, (true|false))?(?:, (\d+))?\)', body):
            (pname, shape, sx, sy, sz, x, y, z, rx, ry, rz,
             role, mirror, layer) = pm.groups()
            parts.append(dict(
                name=pname, shape=shape,
                size=(float(sx), float(sy), float(sz)),
                off=(float(x), float(y), float(z)),
                rot=(float(rx), float(ry), float(rz)),
                role=role or "Base", mirror=mirror == "true",
                layer=int(layer) if layer else 2))
        if parts:
            styles[name] = parts
    return styles


def _matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def expand(parts, max_layer=2):
    """Expand Mirror + v3 Lock/Spike/Cap into concrete CornerWedge
    pieces, mirroring hair_recipes.luau piecesOf exactly (apex local
    +X/+Y/-Z; Lock flips apex down-inward, Spike up-outward, Cap two
    halves apexes meeting top-centre with Base/Shade cel split)."""
    out = []
    for p in parts:
        if p["layer"] > max_layer:
            continue
        for mirrored in ((False, True) if p["mirror"] else (False,)):
            sign = -1 if mirrored else 1
            sx, sy, sz = p["size"]
            ox, oy, oz = p["off"][0] * sign, p["off"][1], p["off"][2]
            lean = rot_matrix(p["rot"][0], p["rot"][1] * sign,
                              p["rot"][2] * sign)
            pieces = []  # (width, dx, flip_euler, role)
            if p["shape"] == "Cap":
                other = "Shade" if p["role"] == "Base" else "Deep"
                pieces = [(sx / 2, -sx / 4, (0, 0, 0), p["role"]),
                          (sx / 2, sx / 4, (0, 180, 0), other)]
            elif p["shape"] == "Lock":
                if abs(ox) < 0.05 and not p["mirror"] and p["name"].startswith("Fringe"):
                    pieces = [(sx / 2, -sx / 4, (180, 0, 0), p["role"]),
                              (sx / 2, sx / 4, (0, 0, 180), p["role"])]
                elif ox > 0:
                    pieces = [(sx, 0, (0, 0, 180), p["role"])]
                else:
                    pieces = [(sx, 0, (180, 0, 0), p["role"])]
            elif p["shape"] == "Spike":
                flip = (0, 180, 0) if ox < 0 else (0, 0, 0)
                pieces = [(sx, 0, flip, p["role"])]
            else:
                pieces = [(sx, 0, (0, 0, 0), p["role"])]
            for w, dx, flip, role in pieces:
                q = dict(p)
                q["size"] = (w, sy, sz)
                q["off"] = (ox + dx, oy, oz)
                q["role"] = role
                q["mirrored"] = mirrored
                if p["shape"] in ("Lock", "Spike", "Cap"):
                    q["shape"] = "Corner"
                    q["R"] = _matmul(lean, rot_matrix(*flip))
                out.append(q)
    return out


# ------------------------------------------------------------------ geometry
def rot_matrix(rx, ry, rz):
    ax, ay, az = (math.radians(a) for a in (rx, ry, rz))
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    cz, sz = math.cos(az), math.sin(az)
    # R = Ry * Rx * Rz (close enough to CFrame.Angles for proof renders)
    return [
        [cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx],
        [cx * sz, cx * cz, -sx],
        [-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx],
    ]


def xform(p, local):
    R = p.get("R") or rot_matrix(*p["rot"])
    x, y, z = local
    return tuple(p["off"][i] + R[i][0] * x + R[i][1] * y + R[i][2] * z
                 for i in range(3))


def part_faces(p):
    """Yield (verts3d, ) faces in head space. Ball handled separately."""
    w, h, d = (s / 2 for s in p["size"])
    if p["shape"] == "Block":
        v = [(x, y, z) for x in (-w, w) for y in (-h, h) for z in (-d, d)]
        idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
               (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return [[xform(p, v[i]) for i in f] for f in idx]
    if p["shape"] == "Corner":
        # Roblox CornerWedgePart: bottom rect + apex above (+x,-z).
        bfl, bfr = (-w, -h, -d), (w, -h, -d)
        bbl, bbr = (-w, -h, d), (w, -h, d)
        a = (w, h, -d)
        faces = [(bfl, bfr, bbr, bbl), (bfr, bbr, a), (bfl, bfr, a),
                 (bfl, a, bbl), (bbl, a, bbr)]
        return [[xform(p, v) for v in f] for f in faces]
    if p["shape"] == "Wedge":
        # Roblox WedgePart: bottom rect, vertical back (+z), slope from
        # front-bottom edge up to the back-top edge.
        bfl, bfr = (-w, -h, -d), (w, -h, -d)
        bbl, bbr = (-w, -h, d), (w, -h, d)
        tbl, tbr = (-w, h, d), (w, h, d)
        faces = [(bfl, bfr, bbr, bbl), (bbl, bbr, tbr, tbl),
                 (bfl, tbl, tbr, bfr), (bfl, bbl, tbl), (bfr, tbr, bbr)]
        return [[xform(p, v) for v in f] for f in faces]
    return []


def part_aabb(p):
    if p["shape"] == "Ball":
        pts = [xform(p, (sx * p["size"][0] / 2, sy * p["size"][1] / 2,
                         sz * p["size"][2] / 2))
               for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    else:
        pts = [v for f in part_faces(p) for v in f]
    return tuple((min(v[i] for v in pts), max(v[i] for v in pts))
                 for i in range(3))


LIGHT = (-0.35, 0.75, -0.55)
_ln = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _ln for c in LIGHT)


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def draw_part(draw, p, palette, project, scale):
    color = palette[p["role"]]
    if p["shape"] == "Ball":
        cx, cy, depth = project(p["off"])
        # Projected radii: use size axes facing the camera (approx).
        rx = p["size"][0] / 2 * scale
        ry = p["size"][1] / 2 * scale
        if project.view == "side":
            rx = p["size"][2] / 2 * scale
        box = [cx - rx, cy - ry, cx + rx, cy + ry]
        draw.ellipse(box, fill=shade(color, 0.92),
                     outline=shade(palette["Deep"], 0.9), width=2)
        draw.ellipse([cx - rx * 0.55, cy - ry * 0.75,
                      cx + rx * 0.25, cy - ry * 0.05],
                     fill=shade(color, 1.12))
        return depth
    faces = []
    for verts in part_faces(p):
        # Face normal via first three verts.
        a, b, c = verts[0], verts[1], verts[2]
        u = [b[i] - a[i] for i in range(3)]
        w = [c[i] - a[i] for i in range(3)]
        n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2],
             u[0] * w[1] - u[1] * w[0]]
        nl = math.sqrt(sum(t * t for t in n)) or 1
        n = [t / nl for t in n]
        # Camera-facing test per view; keep faces facing camera or up.
        cam = {"front": (0, 0, -1), "back": (0, 0, 1),
               "side": (1, 0, 0)}[project.view]
        facing = sum(n[i] * cam[i] for i in range(3))
        if facing < -0.05:
            continue
        lit = abs(sum(n[i] * LIGHT[i] for i in range(3)))
        factor = 0.80 + 0.28 * lit
        pts = [project(v)[:2] for v in verts]
        depth = sum(project(v)[2] for v in verts) / len(verts)
        faces.append((depth, pts, shade(color, factor)))
    # Far faces first within the part.
    for _, pts, fill in sorted(faces, key=lambda f: -f[0]
                               if project.view != "back" else f[0]):
        draw.polygon(pts, fill=fill, outline=shade(palette["Deep"], 0.85))
    return p["off"][2]


def make_project(view, ox, oy, scale):
    """Head center at (ox, oy); y up in studs -> screen down."""
    def project(v):
        x, y, z = v
        if view == "front":
            return (ox + x * scale, oy - y * scale, z)
        if view == "back":
            return (ox - x * scale, oy - y * scale, -z)
        return (ox + z * scale, oy - y * scale, -x)  # side: front faces left
    project.view = view
    return project


def draw_body(img, view, ox, oy, scale, spec, face_img):
    """R6 body under the head center (ox, oy). Head 1.2, torso 2x2,
    arms/legs 1x2. Returns nothing; hair drawn after (front) — caller
    draws back hair first for back view via depth order instead."""
    d = ImageDraw.Draw(img)
    skin, torso, legs = (hex_rgb(spec[k]) for k in ("skin", "torso", "legs"))

    def rect(x0, y0, x1, y1, color):
        d.rectangle([ox + x0 * scale, oy - y1 * scale,
                     ox + x1 * scale, oy - y0 * scale], fill=color,
                    outline=shade(color, 0.62), width=2)

    if view == "side":
        rect(-0.5, -2.6, 0.5, -0.6, torso)          # torso depth 1
        rect(-0.5, -4.6, 0.5, -2.6, legs)
        rect(-0.55, -2.55, 0.35, -0.65, shade(torso, 0.85))  # near arm
        rect(-0.6, -0.6, 0.6, 0.6, skin)            # head
        return
    rect(-1.0, -2.6, 1.0, -0.6, torso)
    rect(-2.0, -2.6, -1.0, -0.6, shade(torso, 0.9))   # arms
    rect(1.0, -2.6, 2.0, -0.6, shade(torso, 0.82))
    rect(-2.0, -2.6, -1.0, -2.25, skin)               # hands
    rect(1.0, -2.6, 2.0, -2.25, skin)
    rect(-1.0, -4.6, 0.0, -2.6, legs)
    rect(0.0, -4.6, 1.0, -2.6, shade(legs, 0.88))
    # Cel shadow column + collar/hem bands: clothing read at distance.
    d.rectangle([ox + 0.62 * scale, oy + 0.6 * scale,
                 ox + 1.0 * scale, oy + 2.6 * scale], fill=shade(torso, 0.74))
    d.rectangle([ox - 1.0 * scale, oy + 0.6 * scale,
                 ox + 1.0 * scale, oy + 0.78 * scale],
                fill=hex_rgb(spec["accent"]))
    d.rectangle([ox - 1.0 * scale, oy + 2.38 * scale,
                 ox + 1.0 * scale, oy + 2.6 * scale], fill=shade(torso, 0.6))
    rect(-0.6, -0.6, 0.6, 0.6, skin)                  # head
    if view == "front" and face_img is not None:
        size = int(1.2 * scale)
        f = face_img.resize((size, size), Image.LANCZOS)
        img.paste(f, (int(ox - 0.6 * scale), int(oy - 0.6 * scale)), f)


def render_style(img, style, parts, spec, ox, oy, scale, view, face_img):
    palette = cel_palette(spec["base"], spec["accent"])
    project = make_project(view, ox, oy, scale)
    expanded = expand(parts, 2)  # td quality = what placed units wear
    # Painter: far parts first. Front view far = +z; back far = -z;
    # side (camera +x) far = -x. project() returns that as depth with
    # larger = farther for front, so sort descending except back.
    def depth_key(p):
        return project(p["off"])[2]
    ordered = sorted(expanded, key=depth_key,
                     reverse=(view != "back"))
    if view == "back":
        draw_body(img, view, ox, oy, scale, spec, None)
        d = ImageDraw.Draw(img)
        for p in ordered:
            draw_part(d, p, palette, project, scale)
        return
    # Front/side: back hair behind body, front hair over face.
    d = ImageDraw.Draw(img)
    behind = [p for p in ordered if p["off"][2] > 0.25]
    front = [p for p in ordered if p["off"][2] <= 0.25]
    for p in behind:
        draw_part(d, p, palette, project, scale)
    draw_body(img, view, ox, oy, scale, spec, face_img)
    d = ImageDraw.Draw(img)
    for p in front:
        draw_part(d, p, palette, project, scale)


def metrics(style, parts):
    td = expand(parts, 2)
    aabbs = [part_aabb(p) for p in td]
    width = max(a[0][1] for a in aabbs) - min(a[0][0] for a in aabbs)
    top = max(a[1][1] for a in aabbs)
    bottom = min(a[1][0] for a in aabbs)
    fringe = [p for p in td if p["name"].startswith("Fringe")
              and "Shadow" not in p["name"] and "Groove" not in p["name"]]
    # Strand tip centreline bottom (AABB bottom is a roll corner, not
    # the visual point): stagger = how zigzag the fringe edge is.
    fringe_bottoms = [min(v[1] for f in part_faces(p) for v in f)
                      for p in fringe]
    roles = sorted({p["role"] for p in td})
    # Fringe taper: front-silhouette x-span of fringe vertices in the
    # bottom 15% band / full fringe width. CornerWedge lock point ~0;
    # a Wedge/Block slab bottom = ~1.0. This is the anti-slab gate.
    taper = None
    if fringe:
        ratios = []
        for p in fringe:
            verts = [v for f in part_faces(p) for v in f]
            lo = min(v[1] for v in verts)
            band = [v[0] for v in verts if v[1] <= lo + 0.12]
            full = max(v[0] for v in verts) - min(v[0] for v in verts)
            ratios.append((max(band) - min(band)) / full if full else 1.0)
        taper = round(sum(ratios) / len(ratios), 3)
    # Overlap connectivity: AABBs expanded 0.15 must form one component
    # with the head box — a strand touching nothing is floating.
    boxes = aabbs + [((-0.6, 0.6), (-0.6, 0.6), (-0.6, 0.6))]
    parent = list(range(len(boxes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if all(boxes[i][k][0] - 0.15 <= boxes[j][k][1] and
                   boxes[j][k][0] - 0.15 <= boxes[i][k][1] for k in range(3)):
                parent[find(i)] = find(j)
    components = len({find(i) for i in range(len(boxes))})
    return {
        "parts_low": len(expand(parts, 1)),
        "parts_td": len(td),
        "parts_hero": len(expand(parts, 3)),
        "width_studs": round(width, 2),
        "top_studs": round(top, 2),
        "bottom_studs": round(bottom, 2),
        "fringe_strands": len(fringe),
        "fringe_bottom_min": round(min(fringe_bottoms), 2) if fringe else None,
        "fringe_stagger_std": round(statistics.pstdev(fringe_bottoms), 3)
        if len(fringe_bottoms) > 1 else 0.0,
        "roles_td": roles,
        "fringe_taper": taper,
        "corner_pieces_td": sum(1 for p in td if p["shape"] == "Corner"),
        "overlap_components": components,
    }


def main():
    OUT.mkdir(exist_ok=True)
    styles = parse_recipes()
    assert set(styles) == set(SHOWCASE), \
        f"styles {sorted(styles)} != showcase {sorted(SHOWCASE)}"
    faces = {}
    for spec in SHOWCASE.values():
        name = spec["face"]
        if name not in faces:
            path = OUT / f"face_{name}.png"
            faces[name] = Image.open(path).convert("RGBA") \
                if path.exists() else None

    order = list(SHOWCASE)
    scale, cell_w, cell_h, label_h = 46, 800, 330, 36
    cols = 2
    rows = (len(order) + cols - 1) // cols  # was hard-coded 5: style 11 clipped
    sheet = Image.new("RGB", (cols * cell_w + 20, rows * (cell_h + label_h) + 20),
                      (24, 24, 34))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=25)
        small = ImageFont.load_default(size=20)
    except TypeError:
        font = small = ImageFont.load_default()
    all_metrics = {}
    for i, style in enumerate(order):
        spec = SHOWCASE[style]
        all_metrics[style] = metrics(style, styles[style])
        col, row = i % cols, i // cols
        x0, y0 = 10 + col * cell_w, 10 + row * (cell_h + label_h)
        m = all_metrics[style]
        d.text((x0 + 8, y0),
               f"{style}  low={m['parts_low']} td={m['parts_td']} "
               f"hero={m['parts_hero']} width={m['width_studs']} "
               f"fringe={m['fringe_strands']}",
               fill=(235, 235, 245), font=font)
        for k, view in enumerate(("front", "side", "back")):
            ox = x0 + 118 + k * 215
            oy = y0 + label_h + 104
            render_style(sheet, style, styles[style], spec, ox, oy,
                         scale, view, faces[spec["face"]])
            d.text((ox - 24, y0 + label_h + cell_h - 30), view,
                   fill=(160, 160, 180), font=small)
        # TD-distance thumb in-cell: ~44px tall on map green.
        thumb = Image.new("RGB", (120, 160), (86, 140, 84))
        render_style(thumb, style, styles[style], spec, 60, 42, 13,
                     "front", faces[spec["face"]])
        thumb = thumb.resize((72, 96), Image.LANCZOS)
        sheet.paste(thumb, (x0 + 700, y0 + label_h + 40))
        d.text((x0 + 694, y0 + label_h + 142), "TD dist",
               fill=(160, 160, 180), font=small)
        print(f"{style:14s} low={m['parts_low']:2d} td={m['parts_td']:2d} "
              f"hero={m['parts_hero']:2d} width={m['width_studs']:.2f} "
              f"top={m['top_studs']:.2f} bottom={m['bottom_studs']:.2f} "
              f"fringe={m['fringe_strands']} "
              f"stagger={m['fringe_stagger_std']:.3f} "
              f"fringe_min={m['fringe_bottom_min']} "
              f"components={m['overlap_components']}")
    sheet.save(OUT / "hair_proof.png")
    (OUT / "hair_metrics.json").write_text(
        json.dumps(all_metrics, indent=2) + "\n", encoding="utf-8")
    print(f"  {OUT / 'hair_proof.png'}  LOOK at it — silhouette, fringe, cel")
    print(f"  {OUT / 'hair_metrics.json'}")


if __name__ == "__main__":
    main()
