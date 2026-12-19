"""
generate_faces.py — draw a 6-expression anime face set for an R6 Head
decal, programmatically with PIL. v1.2.

Why a SET, drawn by one script: TD units swap faces by state (idle ->
determined on attack, hurt on damage, happy on victory). If each
expression is drawn separately, eye position drifts and the face
"jumps" on swap. Here every expression shares one geometry block
(eye centers, eye size, mouth center) and only brows/lids/mouth/blush
change — swapping is seamless.

Canvas: 512x512 transparent PNG per expression. The image maps onto
the Head's front face (1.2x1.2 studs); features sit in the central
region so the decal reads correctly on the rounded default head mesh
and never wraps onto the sides. 512 downscales cleanly in-engine;
draw at 2x supersample here for smooth lash lines.

v2 quality pass (user playtest: character quality): eyes enlarged
(98x134, they were vanishing at TD distance), tapered curved brows
(straight stick brows read as tape), iris rim + lower reflection arc,
double lash flick, tiny nose, hatched blush, and three expressions
added for roster/enemy identity: smirk (confident DPS), sleepy
(support idle), menacing (enemies/bosses: shadowed brow, small
bright iris, flat mouth). Preview now draws a zigzag strand fringe
over the forehead — judge brows/eyes UNDER hair, not on a bare head.

Geometry rules (see skills/r6-hair-and-faces):
  * Eye centers at ~55% of canvas height from the top = ~45% from the
    chin. Higher reads as a forehead face on the blocky head.
  * Eyes are tall ovals (anime), iris fills most of the eye, gradient
    dark-top -> bright-bottom, one big highlight + one small.
  * Thick upper lash line, thin lower line. Brows carry the emotion
    more than the mouth does at TD distance.
  * One personality marker max per face (blush here); fangs/scars are
    spec options, not defaults.

Expressions: neutral, happy, angry, determined, hurt, surprised.
Upload each PNG as a Decal image (moderation applies — upload early,
original designs only), then swap Decal.Texture at runtime; see the
Luau snippet in skills/r6-hair-and-faces §Face swapping.

Requires: Pillow. Run: python3 generate_faces.py
Outputs: output/face_<expression>.png (512x512) + output/faces_preview.png
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Character spec: change iris/brow/blush to re-skin the whole set --------
SPEC = {
    "name": "ember",
    "iris_top": "#7A2E0E",      # gradient top (shadowed by lash)
    "iris_bottom": "#F59A2E",   # gradient bottom (light catch)
    "pupil": "#1A0E08",
    "lash": "#241016",
    "brow": "#3A2418",
    "mouth": "#8A3B2E",
    "blush": "#F2A18A",
    "skin_preview": "#F5C99B",  # preview sheet only; decals are transparent
}

SIZE = 512
SS = 2  # supersample factor, downscaled at save for smooth lines

# Shared geometry — THE contract that makes swaps seamless. Do not move
# these per expression; emotion comes from lids/brows/mouth only.
EYE_Y = 288                 # eye center height (56% from top)
EYE_DX = 92                 # eye center offset from canvas center
EYE_W, EYE_H = 98, 134      # tall anime oval (v2: bigger = reads at TD distance)
MOUTH_Y = 398
BROW_Y = 202


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


class Canvas:
    """Supersampled drawing surface; coordinates are in final 512 space."""

    def __init__(self):
        self.img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def s(self, v):
        return v * SS

    def box(self, cx, cy, w, h):
        return [self.s(cx - w / 2), self.s(cy - h / 2),
                self.s(cx + w / 2), self.s(cy + h / 2)]

    def finish(self):
        return self.img.resize((SIZE, SIZE), Image.LANCZOS)


def draw_eye(c, cx, spec, lid=0.0, iris_scale=1.0, closed=None):
    """One anime eye. lid: 0=open, 1=fully lidded. closed: 'arc_up' (happy)
    or 'arc_down' (hurt squeeze) draws a curved line instead of an eye."""
    d = c.d
    lash = hex_rgb(spec["lash"])
    if closed:
        # Thick curved line: happy ^ ^ or hurt > < squeeze.
        flip = -1 if closed == "arc_up" else 1
        pts = []
        for i in range(21):
            t = i / 20
            x = cx - EYE_W / 2 + t * EYE_W
            y = EYE_Y + flip * math.sin(t * math.pi) * 34
            pts.append((c.s(x), c.s(y)))
        d.line(pts, fill=lash, width=c.s(13), joint="curve")
        return
    # Sclera: barely visible in anime eyes — a white oval behind the iris.
    d.ellipse(c.box(cx, EYE_Y, EYE_W, EYE_H), fill=(255, 252, 248, 255))
    # Iris gradient: dark top -> bright bottom, clipped to the iris oval.
    iw, ih = EYE_W * 0.82 * iris_scale, EYE_H * 0.94 * iris_scale
    iris = Image.new("RGBA", (int(c.s(iw)) + 2, int(c.s(ih)) + 2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(iris)
    top, bottom = hex_rgb(spec["iris_top"]), hex_rgb(spec["iris_bottom"])
    for row in range(iris.height):
        t = row / max(1, iris.height - 1)
        idraw.line([0, row, iris.width, row], fill=lerp(top, bottom, t))
    mask = Image.new("L", iris.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, iris.width - 1, iris.height - 1], fill=255)
    c.img.paste(iris, (int(c.s(cx - iw / 2)), int(c.s(EYE_Y - ih / 2))), mask)
    d = ImageDraw.Draw(c.img)
    c.d = d
    # Pupil + highlights (big upper-left, small lower-right).
    d.ellipse(c.box(cx, EYE_Y + 4, iw * 0.42, ih * 0.52), fill=hex_rgb(spec["pupil"]))
    d.ellipse(c.box(cx - iw * 0.2, EYE_Y - ih * 0.24, 22, 30), fill=(255, 255, 255, 255))
    d.ellipse(c.box(cx + iw * 0.22, EYE_Y + ih * 0.26, 11, 14), fill=(255, 255, 255, 230))
    # Iris rim (dark outline ring) + lower reflection arc: without the
    # rim the gradient iris melts into skin at thumbnail size.
    d.ellipse(c.box(cx, EYE_Y, iw, ih), outline=hex_rgb(spec["pupil"]), width=c.s(4))
    d.arc(c.box(cx, EYE_Y + ih * 0.08, iw * 0.72, ih * 0.72), start=35, end=145,
          fill=(255, 255, 255, 150), width=c.s(6))
    # v1.11 volume pass: upper-lid cast shadow on sclera + iris, corner
    # shading, all clipped inside the eye ellipse (translucent warm brown so
    # it works over any skin), then a double-eyelid crease above the lash.
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    ex0, ey0 = c.s(cx - EYE_W / 2), c.s(EYE_Y - EYE_H / 2)
    ex1, ey1 = c.s(cx + EYE_W / 2), c.s(EYE_Y + EYE_H / 2)
    od.rectangle([ex0, ey0, ex1, ey0 + c.s(EYE_H * 0.20)], fill=(70, 30, 20, 120))
    od.rectangle([ex0, ey0 + c.s(EYE_H * 0.20), ex1, ey0 + c.s(EYE_H * 0.27)],
                 fill=(70, 30, 20, 55))
    od.rectangle([ex0, ey0, ex0 + c.s(EYE_W * 0.12), ey1], fill=(90, 60, 70, 45))
    od.rectangle([ex1 - c.s(EYE_W * 0.12), ey0, ex1, ey1], fill=(90, 60, 70, 45))
    em = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(em).ellipse(c.box(cx, EYE_Y, EYE_W, EYE_H), fill=255)
    a_ov = Image.composite(ov.split()[3], Image.new("L", c.img.size, 0), em)
    ov.putalpha(a_ov)
    c.img.alpha_composite(ov)
    d = ImageDraw.Draw(c.img)
    c.d = d
    # Lash lines: thick arc on top, thin arc below, flick at outer corner.
    outer = 1 if cx > SIZE / 2 else -1
    d.arc(c.box(cx, EYE_Y, EYE_W + 6, EYE_H + 6), start=180, end=360,
          fill=lash, width=c.s(15))
    d.arc(c.box(cx, EYE_Y, EYE_W, EYE_H), start=25, end=155,
          fill=lash, width=c.s(5))
    d.line([c.s(cx + outer * EYE_W / 2), c.s(EYE_Y - 8),
            c.s(cx + outer * (EYE_W / 2 + 18)), c.s(EYE_Y - 26)],
           fill=lash, width=c.s(12))
    d.line([c.s(cx + outer * (EYE_W / 2 - 4)), c.s(EYE_Y + 14),
            c.s(cx + outer * (EYE_W / 2 + 12)), c.s(EYE_Y + 2)],
           fill=lash, width=c.s(8))  # second flick = lower-lash wing
    d.arc(c.box(cx, EYE_Y - 6, EYE_W + 22, EYE_H + 20), start=200, end=340,
          fill=(110, 60, 44, 190), width=c.s(5))   # double-eyelid crease
    if lid > 0:
        # Eyelid: shadow tone clipped INSIDE the eye ellipse (a rectangle
        # wider than the eye reads as blinds taped on the face). On a
        # transparent decal the lid must be a translucent warm brown that
        # works over any skin color, never a baked skin tone.
        lid_h = EYE_H * lid
        overlay = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.rectangle([c.s(cx - EYE_W / 2), c.s(EYE_Y - EYE_H / 2),
                      c.s(cx + EYE_W / 2), c.s(EYE_Y - EYE_H / 2 + lid_h)],
                     fill=(120, 70, 50, 110))
        eye_mask = Image.new("L", c.img.size, 0)
        ImageDraw.Draw(eye_mask).ellipse(c.box(cx, EYE_Y, EYE_W, EYE_H), fill=255)
        c.img.paste(overlay, (0, 0),
                    Image.composite(overlay.split()[3],
                                    Image.new("L", c.img.size, 0), eye_mask))
        d = ImageDraw.Draw(c.img)
        c.d = d
        # Re-ink the lash line along the lid chord (ends meet the ellipse).
        ly = EYE_Y - EYE_H / 2 + lid_h
        chord = (EYE_W / 2) * math.sqrt(max(0.0, 1 - ((ly - EYE_Y) / (EYE_H / 2)) ** 2))
        d.line([c.s(cx - chord), c.s(ly), c.s(cx + chord), c.s(ly)],
               fill=lash, width=c.s(12))


def draw_brow(c, cx, spec, angle_deg=0.0, raise_px=0, thick=19):
    """Tapered curved brow polygon; angle>0 = inner end down (angry).
    v1 drew a straight stick with a dot end — read as tape at distance.
    The brow is thickest at 1/3 from the inner end, points at both tips,
    and arcs slightly; emotion = angle + raise + thickness."""
    d = c.d
    inner = -1 if cx > SIZE / 2 else 1
    half = 58
    dy = math.tan(math.radians(angle_deg)) * half
    pts_top, pts_bot = [], []
    for i in range(13):
        t = i / 12  # 0 = outer tip, 1 = inner tip
        x = cx - inner * half + inner * 2 * half * t
        y = BROW_Y - raise_px - dy + 2 * dy * t - math.sin(t * math.pi) * 7
        w = thick * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.7
        pts_top.append((c.s(x), c.s(y - w / 2)))
        pts_bot.append((c.s(x), c.s(y + w / 2)))
    d.polygon(pts_top + pts_bot[::-1], fill=hex_rgb(spec["brow"]))


def draw_mouth(c, spec, kind):
    d = c.d
    cx = SIZE / 2
    color = hex_rgb(spec["mouth"])
    dark = (90, 32, 32, 255)
    if kind == "flat":
        d.line([c.s(cx - 26), c.s(MOUTH_Y), c.s(cx + 26), c.s(MOUTH_Y)],
               fill=color, width=c.s(14))
    elif kind == "smile":
        d.arc(c.box(cx, MOUTH_Y - 18, 84, 62), start=15, end=165,
              fill=color, width=c.s(15))
    elif kind == "open_smile":
        d.pieslice(c.box(cx, MOUTH_Y - 22, 92, 84), start=0, end=180, fill=dark)
        d.pieslice(c.box(cx, MOUTH_Y + 2, 62, 44), start=0, end=180,
                   fill=(214, 110, 110, 255))  # tongue
        d.arc(c.box(cx, MOUTH_Y - 22, 92, 84), start=0, end=180,
              fill=color, width=c.s(8))
    elif kind == "grit":
        # Clenched teeth: white rounded rect, vertical tooth lines.
        d.rounded_rectangle(c.box(cx, MOUTH_Y, 96, 40), radius=c.s(12),
                            fill=(255, 252, 246, 255), outline=color, width=c.s(7))
        for tx in (-32, -11, 11, 32):
            d.line([c.s(cx + tx), c.s(MOUTH_Y - 16), c.s(cx + tx), c.s(MOUTH_Y + 16)],
                   fill=(190, 170, 160, 255), width=c.s(5))
        d.line([c.s(cx - 44), c.s(MOUTH_Y), c.s(cx + 44), c.s(MOUTH_Y)],
               fill=(190, 170, 160, 255), width=c.s(5))
    elif kind == "firm":
        # Determined: short flat line, slight downward slant at ends.
        d.line([c.s(cx - 30), c.s(MOUTH_Y + 4), c.s(cx), c.s(MOUTH_Y - 2),
                c.s(cx + 30), c.s(MOUTH_Y + 4)], fill=color, width=c.s(15),
               joint="curve")
    elif kind == "wail":
        d.ellipse(c.box(cx, MOUTH_Y + 8, 74, 88), fill=dark)
        d.pieslice(c.box(cx, MOUTH_Y + 26, 52, 48), start=0, end=180,
                   fill=(214, 110, 110, 255))
        d.ellipse(c.box(cx, MOUTH_Y + 8, 74, 88), outline=color, width=c.s(7))
    elif kind == "smirk":
        # Asymmetric grin: one corner up, fang notch. Confidence marker.
        d.arc(c.box(cx + 6, MOUTH_Y - 20, 88, 58), start=8, end=150,
              fill=color, width=c.s(15))
        d.polygon([(c.s(cx + 34), c.s(MOUTH_Y + 2)), (c.s(cx + 44), c.s(MOUTH_Y + 2)),
                   (c.s(cx + 39), c.s(MOUTH_Y + 16))], fill=(255, 252, 246, 255))
    elif kind == "o":
        d.ellipse(c.box(cx, MOUTH_Y + 4, 40, 52), fill=dark, outline=color,
                  width=c.s(7))


def draw_blush(c, spec, strength=1.0):
    """Hatched blush: 3 short diagonal strokes per cheek (anime cue)
    over a soft wash — a flat ellipse alone reads as a sticker."""
    for side in (-1, 1):
        cx = SIZE / 2 + side * 152
        alpha = int(90 * strength)
        c.d.ellipse(c.box(cx, 352, 78, 36),
                    fill=hex_rgb(spec["blush"])[:3] + (alpha,))
        for i in range(3):
            x = cx - 24 + i * 22
            c.d.line([c.s(x), c.s(342), c.s(x + 12), c.s(362)],
                     fill=hex_rgb(spec["blush"])[:3] + (int(170 * strength),),
                     width=c.s(6))


def draw_nose(c, spec):
    """Tiny nose tick — anchors the face centre; absence reads doll-like
    once eyes got bigger. Two pixels of shadow, nothing more."""
    c.d.line([c.s(SIZE / 2 + 3), c.s(352), c.s(SIZE / 2 - 3), c.s(364)],
             fill=(140, 85, 62, 215), width=c.s(8))


def draw_tear(c, cx):
    d = c.d
    d.polygon([(c.s(cx), c.s(EYE_Y + 52)), (c.s(cx - 13), c.s(EYE_Y + 88)),
               (c.s(cx + 13), c.s(EYE_Y + 88))], fill=(140, 200, 245, 235))
    d.ellipse(c.box(cx, EYE_Y + 88, 27, 27), fill=(140, 200, 245, 235))


# Expression table: ONLY these parameters change between faces.
EXPRESSIONS = {
    "neutral":    dict(brow_angle=4,  brow_raise=0,  lid=0.0, mouth="smile"),
    "happy":      dict(brow_angle=-6, brow_raise=14, closed="arc_up",
                       mouth="open_smile", blush=1.0),
    "angry":      dict(brow_angle=26, brow_raise=-8, lid=0.34, mouth="grit"),
    "determined": dict(brow_angle=20, brow_raise=-8, lid=0.40, iris_scale=0.84, mouth="firm"),
    "hurt":       dict(brow_angle=-20, brow_raise=10, closed="arc_down",
                       mouth="wail", tear=True),
    "surprised":  dict(brow_angle=-10, brow_raise=30, lid=0.0, iris_scale=0.62,
                       mouth="o", blush=0.5),
    "smirk":      dict(brow_angle=8,  brow_raise=6,  lid=0.22, mouth="smirk"),
    "sleepy":     dict(brow_angle=-4, brow_raise=-4, lid=0.52, mouth="flat",
                       blush=0.6),
    "menacing":   dict(brow_angle=30, brow_raise=-16, lid=0.42, iris_scale=0.7,
                       mouth="firm", brow_thick=24),
}


def make_face(spec, params):
    c = Canvas()
    for side in (-1, 1):
        cx = SIZE / 2 + side * EYE_DX
        draw_eye(c, cx, spec, lid=params.get("lid", 0.0),
                 iris_scale=params.get("iris_scale", 1.0),
                 closed=params.get("closed"))
        draw_brow(c, cx, spec, angle_deg=params.get("brow_angle", 0),
                  raise_px=params.get("brow_raise", 0),
                  thick=params.get("brow_thick", 19))
        if params.get("tear"):
            draw_tear(c, cx + side * 30)
    if params.get("blush"):
        draw_blush(c, spec, params["blush"])
    draw_nose(c, spec)
    draw_mouth(c, spec, params["mouth"])
    return c.finish()


def make_preview(faces, spec, out_path):
    """3x3 sheet on skin-tone head blocks — judge the set as worn."""
    cols, rows, pad, label_h = 3, 3, 20, 34
    cell = 320
    sheet = Image.new("RGB", (cols * cell + (cols + 1) * pad,
                              rows * (cell + label_h) + (rows + 1) * pad),
                      (24, 24, 34))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=26)
    except TypeError:
        font = ImageFont.load_default()
    skin = hex_rgb(spec["skin_preview"])[:3]
    for i, (name, face) in enumerate(faces.items()):
        col, row = i % cols, i // cols
        x = pad + col * (cell + pad)
        y = pad + row * (cell + label_h + pad)
        d.text((x + 4, y), name, fill=(235, 235, 245), font=font)
        d.rounded_rectangle([x, y + label_h, x + cell, y + label_h + cell],
                            radius=36, fill=skin)
        # Zigzag strand fringe (v2 hair grammar) so eye/brow spacing is
        # judged under real fringe points, not a flat bar. Strand bottoms
        # stagger like hair_recipes.luau: centre longest.
        hair = (52, 44, 64)
        d.rectangle([x, y + label_h, x + cell, y + label_h + 58], fill=hair)
        for i, depth in enumerate((88, 102, 112, 102, 88)):
            sx = x + i * cell / 5
            w = cell / 5
            d.polygon([(sx - 6, y + label_h + 36), (sx + w + 6, y + label_h + 36),
                       (sx + w * 0.72, y + label_h + depth - 16),
                       (sx + w * 0.5, y + label_h + depth),
                       (sx + w * 0.28, y + label_h + depth - 16)], fill=hair)
        small = face.resize((cell, cell), Image.LANCZOS)
        sheet.paste(small, (x, y + label_h), small)
    sheet.save(out_path)
    return out_path


def main():
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    faces = {}
    for name, params in EXPRESSIONS.items():
        face = make_face(SPEC, params)
        path = out / f"face_{name}.png"
        face.save(path)
        with Image.open(path) as check:
            assert check.size == (SIZE, SIZE), f"{path} is {check.size}"
        faces[name] = face
        print(f"  {path}  {path.stat().st_size} bytes  512x512 OK")
    preview = make_preview(faces, SPEC, out / "faces_preview.png")
    print(f"  {preview}  expression sheet — LOOK at it before uploading")
    print("Next: upload each as a Decal image (moderation), record IDs in")
    print("the unit config, swap Decal.Texture by state (see skill).")


if __name__ == "__main__":
    main()
