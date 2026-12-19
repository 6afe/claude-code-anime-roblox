"""
generate_clothing.py — draw Roblox classic clothing templates (585x559)
programmatically from a design spec, with PIL. v1.2 quality pass.

Part of the image-to-Roblox pipeline: analyze a reference, extract a spec
(palette, collar style, trim, emblem), add it to OUTFITS below, run this
script, get upload-ready shirt + pants PNGs for an R6 character plus a
front/back preview sheet to judge BEFORE uploading. Upload via Creator
Hub, apply with Shirt/Pants instances (see r6-unit-assembly.luau),
screenshot in Studio, compare, adjust the spec, re-run. Never judge an
outfit from the flat template alone — judge the preview sheet, then the
Studio screenshot at TD camera distance.

Design-quality rules baked in (see skills/roblox-clothing §6/§13):
  * Vertical value gradient per face (light top -> base -> dark hem)
    PLUS one hard cel-shadow step on the side/bottom. Smooth airbrush
    alone reads muddy; flat fill alone reads cheap. Gradient + cel step
    is the anime read at TD distance.
  * Fold lines: 2-4 tapered dark strokes radiating from tension points
    (belt, armpit, knee), never random scratches. Front/back get folds,
    side faces get one vertical seam + stitch dashes.
  * Trim is structural, not decoration: collar band, cuff band, hem
    band, belt + buckle, all at the SAME y on every face so bands wrap
    the slab without a seam jump. That y-alignment is the #1 tell of
    amateur templates.
  * Palette harmony is checked in code: trim hue must be analogous /
    triadic / complementary to the base, and the base<->trim value gap
    must clear a floor, or the script warns. 60-30-10: base dominates,
    secondary supports, trim is the 10% that pops.
  * Details sized for the slab: buttons >= 6px, emblem >= 36px, stitch
    dashes 6px. Anything smaller vanishes at TD distance — delete it.

Template layout (exact regions, x/y top-left, same for shirt & pants):
  Torso:  up (231,8) 128x64 | right (165,74) 64x128 | front (231,74)
          128x128 | left (361,74) 64x128 | back (427,74) 128x128 |
          down (231,204) 128x64
  Right limb (arm on shirt, leg on pants): faces L/back/R/front at
          x 19/85/151/217, y 355, each 64x128; up (217,289) 64x64;
          down (217,485) 64x64
  Left limb: faces front/L/back/R at x 308/374/440/506, y 355;
          up (308,289), down (308,485)
Pixels outside these regions are ignored by Roblox. Transparent pixels
show skin/body color underneath (hands, neckline).

IP: generate ORIGINAL designs. If the reference is a copyrighted anime
character, change distinctive elements (emblem, color scheme, outfit
details) into an inspired-by original before uploading — Roblox
moderation removes infringing clothing and repeat offenses risk the
account. The user's own/original characters can be replicated closely.

Requires: Pillow (pip install Pillow). Run: python3 generate_clothing.py
Outputs per outfit: output/<name>_shirt.png, output/<name>_pants.png
(585x559 each) and one output/clothing_preview.png sheet.
"""

import colorsys
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Design specs: fill these from the reference-image analysis -------------
# Four worked examples, deliberately opposite reads:
#   ember_ronin   — dark wrap coat, complementary orange trim (fire melee)
#   frost_academy — navy blazer + pleated skirt, crimson ribbon (ice caster)
OUTFITS = [
    {
        "name": "ember_ronin",
        "style": "wrap",               # wrap | blazer
        "shirt_base": "#26263A",       # coat body (indigo-charcoal)
        "shirt_secondary": "#E8DCC4",  # inner layer showing in the V
        "shirt_trim": "#F2762E",       # element accent (collar, hem, cuffs)
        "emblem": "diamond",           # diamond | circle | star | none
        "emblem_color": "#FFC53D",
        "belt_color": "#14141F",
        "belt_buckle": "#FFC53D",
        "sleeve_style": "wraps",       # wraps | cuff | plain
        "pants_style": "trousers",     # trousers | skirt_legs
        "pants_base": "#2E2E42",
        "pants_trim": "#F2762E",
        "boot_color": "#17171F",
        "boot_height_px": 36,
        "skin": "#F5C99B",
    },
    {
        "name": "frost_academy",
        "style": "blazer",
        "shirt_base": "#2B3A67",       # academy navy
        "shirt_secondary": "#F2F4F8",  # white shirt in the V
        "shirt_trim": "#C22E4A",       # crimson ribbon / accent
        "emblem": "star",
        "emblem_color": "#D9E6F5",
        "belt_color": "#3A4A7A",       # skirt waistband tone
        "belt_buckle": "#D9E6F5",
        "sleeve_style": "cuff",
        "pants_style": "skirt_legs",   # pleated skirt hem + skin legs + socks
        "pants_base": "#3A4A7A",       # skirt pleat tone
        "pants_trim": "#C22E4A",
        "boot_color": "#4A2E22",       # loafers
        "boot_height_px": 22,
        "skin": "#F7D3B0",
    },
    {
        # Round 5 robe style: shrine robes (Hina palette). Cream base,
        # dark vermilion trim so the value gap clears the gate.
        "name": "solar_guardian",
        "style": "robe",                # wrap | blazer | robe | apron
        "shirt_base": "#F5EFE0",
        "shirt_secondary": "#E8DCC3",
        "shirt_trim": "#8C2E1F",
        "emblem": "circle",
        "emblem_color": "#D9A441",
        "belt_color": "#C8553D",
        "belt_buckle": "#D9A441",
        "sleeve_style": "cuff",
        "pants_style": "trousers",
        "pants_base": "#E8DCC3",
        "pants_trim": "#8C2E1F",
        "boot_color": "#5B3A29",
        "boot_height_px": 24,
        "skin": "#F7D7B5",
    },
    {
        # Enemy grunt: torn hoodie. Desaturated, patched, jagged hem —
        # enemies must read poorer/rougher than the roster at a glance.
        "name": "hollow_grunt", "style": "torn",
        "shirt_base": "#4A4A52", "shirt_secondary": "#6E6250",
        "shirt_trim": "#8C3B2E", "emblem": "none",
        "emblem_color": "#8C8C94", "belt_color": "#33333B",
        "belt_buckle": "#6E6250", "sleeve_style": "plain",
        "pants_style": "trousers", "pants_base": "#3E3A34",
        "pants_trim": "#8C3B2E", "boot_color": "#2A2622",
        "boot_height_px": 28, "skin": "#9A8B7A",
    },
    {
        # Enemy brute: riveted plate over dark cloth, rust trim, no gold.
        "name": "ironbound_brute", "style": "armor",
        "shirt_base": "#3A3A44", "shirt_secondary": "#8C8C94",
        "shirt_trim": "#8C3B2E", "emblem": "diamond",
        "emblem_color": "#8C3B2E", "belt_color": "#26262E",
        "belt_buckle": "#8C8C94", "sleeve_style": "cuff",
        "pants_style": "trousers", "pants_base": "#33333B",
        "pants_trim": "#8C3B2E", "boot_color": "#1E1E24",
        "boot_height_px": 44, "skin": "#A08B74",
    },
    {
        # Round 5 apron style: gardener coat + pale apron panel (Rin).
        "name": "tidepool_gardener",
        "style": "apron",
        "shirt_base": "#1B2A4A",
        "shirt_secondary": "#DCE9E2",
        "shirt_trim": "#E8C84B",
        "emblem": "circle",
        "emblem_color": "#7FC8BC",
        "belt_color": "#243B4A",
        "belt_buckle": "#E8C84B",
        "sleeve_style": "cuff",
        "pants_style": "trousers",
        "pants_base": "#243B4A",
        "pants_trim": "#E8C84B",
        "boot_color": "#E8C84B",
        "boot_height_px": 40,
        "skin": "#F2D5C4",
    },
]

W, H = 585, 559
TORSO = {
    "up": (231, 8, 128, 64), "right": (165, 74, 64, 128),
    "front": (231, 74, 128, 128), "left": (361, 74, 64, 128),
    "back": (427, 74, 128, 128), "down": (231, 204, 128, 64),
}
RIGHT_LIMB = {  # avatar's right arm (shirt) / right leg (pants)
    "left": (19, 355, 64, 128), "back": (85, 355, 64, 128),
    "right": (151, 355, 64, 128), "front": (217, 355, 64, 128),
    "up": (217, 289, 64, 64), "down": (217, 485, 64, 64),
}
LEFT_LIMB = {
    "front": (308, 355, 64, 128), "left": (374, 355, 64, 128),
    "back": (440, 355, 64, 128), "right": (506, 355, 64, 128),
    "up": (308, 289, 64, 64), "down": (308, 485, 64, 64),
}
LIMB_FACES = ("front", "back", "left", "right")
TORSO_FACES = ("front", "back", "left", "right")

# Shared horizontal anchors (px from face top). EVERY face uses these, so
# collar/belt/hem bands wrap the slab at one height with no seam jump.
COLLAR_H = 12
BELT_Y, BELT_H = 128 - 24, 24          # belt occupies torso bottom 24px
SKIRT_Y = 128 - 40                     # pleated skirt hem (blazer style)


# --- Color helpers -----------------------------------------------------------
def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(color, factor, hue_shift=0.0):
    """Scale value; optional hue shift (cel shadows shift toward blue)."""
    r, g, b = (c / 255 for c in color[:3])
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + hue_shift) % 1.0
    v = max(0.0, min(1.0, v * factor))
    s = max(0.0, min(1.0, s * (1.08 if factor < 1 else 0.92)))
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (int(r * 255), int(g * 255), int(b * 255), 255)


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def check_palette(spec):
    """Harmony + value-gap gate. Warns loudly; never silently ships mud."""
    def hsv(hexv):
        r, g, b = (c / 255 for c in hex_rgb(hexv)[:3])
        return colorsys.rgb_to_hsv(r, g, b)

    base_h, _, base_v = hsv(spec["shirt_base"])
    trim_h, _, trim_v = hsv(spec["shirt_trim"])
    _, _, skin_v = hsv(spec["skin"])
    diff = abs(base_h - trim_h) * 360
    diff = min(diff, 360 - diff)
    if diff <= 40:
        relation = "analogous"
    elif 100 <= diff < 135:
        relation = "triadic"
    elif 135 <= diff < 165:
        relation = "split-complementary"
    elif diff >= 165:
        relation = "complementary"
    else:
        relation = f"UNPLANNED ({diff:.0f}deg — pick analogous/triadic/complementary)"
    gap = abs(base_v - trim_v)
    verdict = "OK" if gap >= 0.22 else "WARN value gap < 0.22, trim will not pop"
    print(f"  palette {spec['name']}: base<->trim {relation}, "
          f"value gap {gap:.2f} [{verdict}]; skin value {skin_v:.2f}")
    if abs(base_v - skin_v) < 0.18:
        print("  WARN base value too close to skin — hands/face will blend in")


# --- Drawing primitives ------------------------------------------------------
def rect(draw, region, color):
    x, y, w, h = region
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=color)


def band(draw, region, y_offset, height, color):
    """Horizontal band across a region — wraps seams if y matches everywhere."""
    x, y, w, _ = region
    draw.rectangle([x, y + y_offset, x + w - 1, y + y_offset + height - 1],
                   fill=color)


def v_gradient(img, region, top_color, bottom_color):
    """Vertical value gradient, one rect per row (template is tiny)."""
    x, y, w, h = region
    d = ImageDraw.Draw(img)
    for row in range(h):
        t = row / max(1, h - 1)
        # Ease: hold the light longer at top, fall off near the hem.
        d.rectangle([x, y + row, x + w - 1, y + row],
                    fill=lerp_color(top_color, bottom_color, t * t * 0.6 + t * 0.4))


def cel_step(img, region, base, side="right"):
    """Hard cel-shadow step: one side column + bottom strip, hue-shifted."""
    x, y, w, h = region
    d = ImageDraw.Draw(img)
    shadow = shade(base, 0.72, hue_shift=0.03)
    deep = shade(base, 0.58, hue_shift=0.04)
    if side == "right":
        d.rectangle([x + w - 12, y, x + w - 1, y + h - 1], fill=shadow)
        d.rectangle([x + w - 5, y, x + w - 1, y + h - 1], fill=deep)
    else:
        d.rectangle([x, y, x + 11, y + h - 1], fill=shadow)
        d.rectangle([x, y, x + 4, y + h - 1], fill=deep)
    d.rectangle([x, y + h - 8, x + w - 1, y + h - 1], fill=shadow)
    # Top highlight lip: light catches the shoulder/hip edge.
    d.rectangle([x, y, x + w - 1, y + 4], fill=shade(base, 1.18))


def fold_lines(draw, region, base, anchors):
    """Tapered fold strokes from tension points. anchors: (fx, fy, dx, dy)
    in face-relative fractions; stroke darkens toward the tip."""
    x, y, w, h = region
    dark = shade(base, 0.76, hue_shift=0.03)
    for fx, fy, dx, dy in anchors:
        x0, y0 = x + fx * w, y + fy * h
        x1, y1 = x0 + dx * w, y0 + dy * h
        draw.line([x0, y0, x1, y1], fill=dark, width=3)
        draw.line([x0 + 3, y0, x1 + 3, y1], fill=shade(base, 1.12), width=2)


def stitch_line(draw, x0, y0, x1, y1, color, dash=7, gap=5, width=2):
    """Dashed seam stitching — the fabric cue that survives at distance."""
    length = math.hypot(x1 - x0, y1 - y0)
    if length == 0:
        return
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    pos = 0.0
    while pos < length:
        end = min(pos + dash, length)
        draw.line([x0 + ux * pos, y0 + uy * pos, x0 + ux * end, y0 + uy * end],
                  fill=color, width=width)
        pos += dash + gap


def draw_emblem(draw, region, shape, color, cy_offset=-10, r=24):
    x, y, w, h = region
    cx, cy = x + w // 2, y + h // 2 + cy_offset
    outline = shade(color, 0.55)
    if shape == "diamond":
        pts = [(cx, cy - r), (cx + r * 0.72, cy), (cx, cy + r), (cx - r * 0.72, cy)]
        draw.polygon(pts, fill=color, outline=outline, width=3)
        draw.polygon([(cx, cy - r * 0.45), (cx + r * 0.32, cy),
                      (cx, cy + r * 0.45), (cx - r * 0.32, cy)], fill=outline)
    elif shape == "circle":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color,
                     outline=outline, width=3)
        draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
                     fill=outline)
    elif shape == "star":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        draw.polygon(pts, fill=color, outline=outline, width=3)


def paint_face(img, region, base, side="right"):
    """Gradient + cel step: the standard cloth face treatment."""
    v_gradient(img, region, shade(base, 1.14), shade(base, 0.8, hue_shift=0.02))
    cel_step(img, region, base, side=side)


# --- Shirt -------------------------------------------------------------------
def make_shirt(spec):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = hex_rgb(spec["shirt_base"])
    secondary = hex_rgb(spec["shirt_secondary"])
    trim = hex_rgb(spec["shirt_trim"])
    belt = hex_rgb(spec["belt_color"])
    skin = hex_rgb(spec["skin"])
    blazer = spec["style"] == "blazer"

    # Torso faces: gradient cloth, folds on front/back, seam+stitch on sides.
    for face in TORSO_FACES:
        paint_face(img, TORSO[face], base,
                   side="right" if face in ("front", "right") else "left")
    d = ImageDraw.Draw(img)
    fold_lines(d, TORSO["front"], base,
               [(0.16, 0.40, 0.04, 0.24), (0.84, 0.40, -0.04, 0.24),
                (0.30, 0.80, 0.02, 0.12), (0.70, 0.80, -0.02, 0.12)])
    fold_lines(d, TORSO["back"], base,
               [(0.20, 0.36, 0.03, 0.30), (0.80, 0.36, -0.03, 0.30)])
    for face in ("left", "right"):
        x, y, w, h = TORSO[face]
        stitch_line(d, x + w // 2, y + COLLAR_H + 4, x + w // 2, y + BELT_Y - 4,
                    shade(base, 0.6))
    rect(d, TORSO["up"], shade(base, 1.1))     # shoulder plane catches light
    rect(d, TORSO["down"], shade(base, 0.6))   # underside in shadow

    front = TORSO["front"]
    fx, fy, fw, fh = front
    if blazer:
        # White shirt V + lapels + ribbon bow + gold buttons.
        d.polygon([(fx + 34, fy), (fx + fw - 34, fy), (fx + fw // 2, fy + 70)],
                  fill=secondary)
        v_gradient(img, (fx + 52, fy + 30, 24, 34), secondary, shade(secondary, 0.88))
        d = ImageDraw.Draw(img)
        for sx, ex in ((fx + 34, fx + fw // 2), (fx + fw - 34, fx + fw // 2)):
            d.line([sx, fy, ex, fy + 70], fill=shade(base, 0.6), width=5)
            d.line([sx, fy, ex, fy + 70], fill=shade(base, 1.25), width=2)
        # Ribbon bow at the collar point — the accent focal point.
        cx, cy = fx + fw // 2, fy + 26
        d.polygon([(cx, cy), (cx - 22, cy - 11), (cx - 22, cy + 11)], fill=trim)
        d.polygon([(cx, cy), (cx + 22, cy - 11), (cx + 22, cy + 11)], fill=shade(trim, 0.85))
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=shade(trim, 1.15))
        d.polygon([(cx - 6, cy + 6), (cx - 2, cy + 6), (cx - 8, cy + 24)], fill=trim)
        d.polygon([(cx + 6, cy + 6), (cx + 2, cy + 6), (cx + 8, cy + 24)], fill=shade(trim, 0.85))
        # Double-breasted buttons below the V.
        for row_y in (fy + 78,):
            for bx in (fx + fw // 2 - 18, fx + fw // 2 + 18):
                d.ellipse([bx - 5, row_y - 5, bx + 5, row_y + 5],
                          fill=hex_rgb(spec["belt_buckle"]),
                          outline=shade(base, 0.5), width=2)
        # Chest pocket with trim square (one personal detail, left chest).
        stitch_line(d, fx + 14, fy + 58, fx + 38, fy + 58, shade(base, 0.6))
    else:
        # Wrap coat: diagonal crossover opening, inner layer, trim piping.
        d.polygon([(fx + 30, fy), (fx + fw - 30, fy), (fx + fw // 2 + 10, fy + 84)],
                  fill=secondary)
        fold_lines(d, (fx + 44, fy + 6, 40, 70), secondary,
                   [(0.45, 0.15, 0.08, 0.55)])
        d = ImageDraw.Draw(img)
        d.line([(fx + 30, fy), (fx + fw // 2 + 10, fy + 84)], fill=trim, width=6)
        d.line([(fx + fw - 30, fy), (fx + fw // 2 + 10, fy + 84)],
               fill=shade(base, 0.55), width=6)
        # Diagonal wrap seam continuing to the belt (asymmetry = character).
        d.line([(fx + fw // 2 + 10, fy + 84), (fx + 26, fy + BELT_Y)],
               fill=shade(base, 0.55), width=4)
        stitch_line(d, fx + fw // 2 + 16, fy + 86, fx + 34, fy + BELT_Y - 2,
                    shade(trim, 0.9))

    # Collar band wraps every face at the same y; inner collar line above it.
    for face in TORSO_FACES:
        band(d, TORSO[face], 0, COLLAR_H, trim if not blazer else shade(base, 0.7))
        band(d, TORSO[face], COLLAR_H, 3, shade(base, 0.55))

    # Back emblem: big, centered, unflipped (drawn as seen from behind).
    draw_emblem(d, TORSO["back"], spec["emblem"], hex_rgb(spec["emblem_color"]))

    if blazer:
        # Pleated skirt hem painted on the shirt's bottom band — the pants
        # template's torso region hides under the shirt, so the skirt MUST
        # live here to be visible. Pleats = alternating light/dark wedges.
        skirt = hex_rgb(spec["pants_base"])
        for face in TORSO_FACES:
            x, y, w, _ = TORSO[face]
            band(d, TORSO[face], SKIRT_Y - 6, 6, shade(skirt, 0.7))  # waistband
            pleats = 6 if w == 128 else 3
            pw = w / pleats
            for i in range(pleats):
                tone = shade(skirt, 1.12) if i % 2 == 0 else shade(skirt, 0.78)
                d.polygon([(x + i * pw, y + SKIRT_Y), (x + (i + 1) * pw, y + SKIRT_Y),
                           (x + (i + 1) * pw + 3, y + 128), (x + i * pw - 3, y + 128)],
                          fill=tone)
            band(d, TORSO[face], 128 - 5, 5, trim)  # hem stripe wraps all faces
    else:
        # Belt wraps all faces; buckle + knot tails only on the front.
        for face in TORSO_FACES:
            band(d, TORSO[face], BELT_Y - 4, 4, trim)
            band(d, TORSO[face], BELT_Y, BELT_H, belt)
            band(d, TORSO[face], BELT_Y + BELT_H - 5, 5, shade(belt, 1.5))
            x, y, w, _ = TORSO[face]
            stitch_line(d, x + 4, y + BELT_Y + 6, x + w - 4, y + BELT_Y + 6,
                        shade(trim, 0.85))
        bx, by = fx + fw // 2, fy + BELT_Y + BELT_H // 2
        buckle = hex_rgb(spec["belt_buckle"])
        d.rectangle([bx - 14, by - 9, bx + 14, by + 9], fill=buckle,
                    outline=shade(buckle, 0.55), width=3)
        d.rectangle([bx - 7, by - 4, bx + 7, by + 4], fill=belt)
        # Sash knot tails hanging off-center (silhouette hook, front only).
        d.polygon([(bx + 16, by), (bx + 28, by + 2), (bx + 24, by + 12),
                   (bx + 14, by + 10)], fill=trim)

    # Round-5 style overlays. Robe/apron repaint the front face first:
    # the wrap diagonal underneath fights both silhouettes.
    if spec["style"] in ("robe", "apron", "torn", "armor"):
        paint_face(img, TORSO["front"], base)
        d = ImageDraw.Draw(img)
        band(d, TORSO["front"], 0, COLLAR_H, trim)
        band(d, TORSO["front"], COLLAR_H, 3, shade(base, 0.55))
    if spec["style"] == "robe":
        # Vertical centre trim + long hem band wrapping every face at
        # the same y (robe read: one unbroken column, no belt break).
        for face in ("front",):
            x, y, w, h = TORSO[face]
            d.line([x + w // 2, y + COLLAR_H, x + w // 2, y + h - 18],
                   fill=trim, width=5)
            d.line([x + w // 2 - 10, y + COLLAR_H, x + w // 2 - 10, y + h - 18],
                   fill=shade(base, 0.82), width=3)
        # Vermilion side panels: cream base alone is within 0.02 value
        # of skin (measured) — panels break the blend at the silhouette
        # edge where hands/arms meet the robe.
        x, y, w, h = TORSO["front"]
        d.rectangle([x, y + COLLAR_H, x + 20, y + h - 18], fill=trim)
        d.rectangle([x + w - 20, y + COLLAR_H, x + w, y + h - 18],
                    fill=shade(trim, 0.8))
        d.rectangle([x + 20, y + COLLAR_H, x + 24, y + h - 18],
                    fill=hex_rgb(spec["belt_buckle"]))
        for face in TORSO_FACES:
            band(d, TORSO[face], 128 - 18, 18, trim)
            band(d, TORSO[face], 128 - 22, 4, hex_rgb(spec["belt_buckle"]))
    elif spec["style"] == "apron":
        # Pale apron panel (front only), straps over shoulders, pocket
        # with trim edge, crossed straps on the back. Panel edges are
        # straight verticals: aprons read by rectangle, not by detail.
        x, y, w, h = TORSO["front"]
        d.rectangle([x + 30, y + 34, x + w - 30, y + h - 8], fill=secondary)
        d.rectangle([x + 30, y + 34, x + w - 30, y + h - 8],
                    outline=trim, width=4)
        for sx in (x + 38, x + w - 38):
            d.line([sx, y + COLLAR_H, sx, y + 34], fill=secondary, width=10)
        d.rectangle([x + 48, y + 82, x + w - 48, y + 112],
                    outline=shade(secondary, 0.72), width=3)
        stitch_line(d, x + 48, y + 88, x + w - 48, y + 88, trim)
        bx, by, bw, bh = TORSO["back"]
        d.line([bx + 34, by + COLLAR_H, bx + bw - 34, by + 70],
               fill=secondary, width=9)
        d.line([bx + bw - 34, by + COLLAR_H, bx + 34, by + 70],
               fill=shade(secondary, 0.88), width=9)

    if spec["style"] == "torn":
        # Jagged tear holes (dark triangles + skin sliver), stitched
        # patch, thick hood collar band, frayed hem teeth over belt.
        x, y, w, h = TORSO["front"]
        for tx, ty, ts in ((x + 26, y + 52, 16), (x + 88, y + 78, 20),
                           (x + 52, y + 30, 12)):
            d.polygon([(tx, ty), (tx + ts, ty + 6), (tx + ts // 2, ty + ts)],
                      fill=shade(base, 0.42))
            d.polygon([(tx + 4, ty + 4), (tx + ts - 5, ty + 8),
                       (tx + ts // 2, ty + ts - 5)], fill=shade(skin, 0.9))
        d.rectangle([x + 76, y + 34, x + 108, y + 62], fill=secondary)
        stitch_line(d, x + 76, y + 34, x + 108, y + 34, shade(secondary, 0.55))
        stitch_line(d, x + 76, y + 62, x + 108, y + 62, shade(secondary, 0.55))
        for face in TORSO_FACES:
            band(d, TORSO[face], 0, 18, shade(base, 0.68))   # hood collar
            band(d, TORSO[face], 18, 4, shade(base, 0.45))
        for i in range(8):  # frayed hem teeth, front only
            hx = x + i * 16
            d.polygon([(hx, y + BELT_Y - 14), (hx + 16, y + BELT_Y - 14),
                       (hx + 8, y + BELT_Y + 2)], fill=shade(base, 0.8))
    elif spec["style"] == "armor":
        # Riveted chest plate (front+back), centre ridge, rust emblem,
        # plate skirt bands. Flat metal + hard edges = armor silhouette.
        for face in ("front", "back"):
            x, y, w, h = TORSO[face]
            plate = [(x + 18, y + 16), (x + w - 18, y + 16),
                     (x + w - 10, y + 66), (x + w // 2, y + 92),
                     (x + 10, y + 66)]
            d.polygon(plate, fill=secondary, outline=shade(secondary, 0.5),
                      width=4)
            d.line([x + w // 2, y + 16, x + w // 2, y + 92],
                   fill=shade(secondary, 0.68), width=5)
            d.line([x + 24, y + 22, x + w - 24, y + 22],
                   fill=shade(secondary, 1.25), width=4)
            for rx, ry in ((26, 24), (w - 26, 24), (20, 62), (w - 20, 62)):
                d.ellipse([x + rx - 4, y + ry - 4, x + rx + 4, y + ry + 4],
                          fill=shade(secondary, 0.55))
        draw_emblem(d, TORSO["front"], "diamond", trim, cy_offset=-14, r=17)
        for face in TORSO_FACES:
            band(d, TORSO[face], 96, 10, shade(secondary, 0.8))
            band(d, TORSO[face], 108, 8, shade(secondary, 0.62))

    # Diagonal cel shadow across torso faces (light from top-left):
    # one hard-edged shape, not airbrush.
    for face in ("front", "left", "right"):
        x, y, w, h = TORSO[face]
        d.polygon([(x + w, y + 30), (x + w, y + BELT_Y),
                   (x + w - 26, y + BELT_Y)], fill=shade(base, 0.84))

    # Arms: sleeve cloth, then cuff/wraps, then skin hand zone.
    for limb in (RIGHT_LIMB, LEFT_LIMB):
        for face in LIMB_FACES:
            paint_face(img, limb[face], base)
        d = ImageDraw.Draw(img)
        for face in LIMB_FACES:
            x, y, w, h = limb[face]
            fold_lines(d, limb[face], base, [(0.32, 0.22, 0.05, 0.26)])
            d = ImageDraw.Draw(img)
            if spec["sleeve_style"] == "wraps":
                # Forearm wrap banding: alternating trim/dark diagonal bands.
                for i in range(3):
                    wy = y + 128 - 58 + i * 11
                    d.polygon([(x, wy + 8), (x + w, wy), (x + w, wy + 9),
                               (x, wy + 17)], fill=trim if i % 2 == 0 else shade(base, 0.6))
            elif spec["sleeve_style"] == "cuff":
                band(d, limb[face], 128 - 52, 14, secondary)       # shirt cuff
                band(d, limb[face], 128 - 52, 4, trim)             # cuff stripe
                band(d, limb[face], 128 - 42, 4, shade(secondary, 0.8))
            band(d, limb[face], 128 - 30, 30, shade(skin, 0.97))   # hand zone
            band(d, limb[face], 128 - 30, 4, shade(skin, 0.82))    # wrist shadow
        rect(d, limb["up"], shade(base, 1.12))   # shoulder cap matches torso top
        rect(d, limb["down"], shade(skin, 0.9))  # palm underside
    return img


# --- Pants -------------------------------------------------------------------
def make_pants(spec):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = hex_rgb(spec["pants_base"])
    trim = hex_rgb(spec["pants_trim"])
    belt = hex_rgb(spec["belt_color"])
    boot = hex_rgb(spec["boot_color"])
    skin = hex_rgb(spec["skin"])
    boot_h = spec["boot_height_px"]
    skirt_legs = spec["pants_style"] == "skirt_legs"

    # Waistband on the torso regions (mostly hidden under the shirt hem;
    # keep it consistent so a shorter shirt never reveals a mismatch).
    for face in TORSO_FACES:
        paint_face(img, TORSO[face], base)
    d = ImageDraw.Draw(img)
    for face in TORSO_FACES:
        band(d, TORSO[face], 96, 32, belt)
        band(d, TORSO[face], 92, 4, trim)
    rect(d, TORSO["up"], shade(base, 1.1))
    rect(d, TORSO["down"], shade(base, 0.6))

    for limb, outer in ((RIGHT_LIMB, "right"), (LEFT_LIMB, "left")):
        for face in LIMB_FACES:
            region = limb[face]
            x, y, w, h = region
            if skirt_legs:
                # Skin leg under the skirt: shadow band where skirt ends,
                # knee shading, white sock, loafer. Modest + readable.
                v_gradient(img, region, shade(skin, 1.02), shade(skin, 0.9))
                d = ImageDraw.Draw(img)
                band(d, region, 0, 14, shade(skin, 0.84))          # skirt shadow
                band(d, region, 54, 8, shade(skin, 0.94))         # knee shade
                sock_y = 128 - boot_h - 26
                band(d, region, sock_y, 26, hex_rgb("#F2F4F8"))    # sock
                band(d, region, sock_y, 5, trim)                   # sock stripe
                band(d, region, sock_y + 21, 5, shade(hex_rgb("#F2F4F8"), 0.82))
            else:
                paint_face(img, region, base)
                d = ImageDraw.Draw(img)
                # Front crease line + knee fold: trousers, not pajamas.
                if face == "front":
                    d.line([x + w // 2, y + 8, x + w // 2, y + h - boot_h - 10],
                           fill=shade(base, 1.22), width=3)
                    fold_lines(d, region, base,
                               [(0.22, 0.42, 0.2, 0.05), (0.78, 0.42, -0.2, 0.05)])
                    d = ImageDraw.Draw(img)
                if face == outer:
                    d.rectangle([x + w // 2 - 4, y, x + w // 2 + 3,
                                 y + h - boot_h - 8], fill=trim)
                    stitch_line(d, x + w // 2 + 9, y + 6, x + w // 2 + 9,
                                y + h - boot_h - 12, shade(base, 0.6))
            # Boot/loafer zone wraps every face; highlight stripe = leather.
            band(d, region, 128 - boot_h - 6, 6, trim if not skirt_legs else shade(boot, 1.3))
            v_gradient(img, (x, y + 128 - boot_h, w, boot_h),
                       shade(boot, 1.25), shade(boot, 0.75))
            d = ImageDraw.Draw(img)
            d.rectangle([x + 9, y + 128 - boot_h + 4, x + 14, y + 128 - 8],
                        fill=shade(boot, 1.45))                     # spec highlight
            band(d, region, 128 - 6, 6, shade(boot, 0.5))          # sole line
        rect(d, limb["up"], shade(base if not skirt_legs else skin, 0.85))
        rect(d, limb["down"], shade(boot, 0.55))                   # sole
    return img


# --- v1.11 finish pass ---------------------------------------------------------
# Applied after the base drawing. Adds what the flat v1.10 faces lacked:
# armpit/waist ambient occlusion, elbow + gather + knee folds (dark wedge with
# a lit lower lip), rim light on the lit edge, and a woven (cloth) or brushed
# (armor) micro texture that never touches skin/boot zones. All hard-edged
# cel steps, no airbrush. Disable with --baseline to compare against v1.10.
def _tex_mask(spec, kind):
    """Boolean mask of pixels that are cloth (get texture)."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    if kind == "shirt":
        for reg in TORSO.values():
            d.rectangle([reg[0], reg[1], reg[0] + reg[2] - 1, reg[1] + reg[3] - 1], fill=255)
        for limb in (RIGHT_LIMB, LEFT_LIMB):
            for f in LIMB_FACES:
                x, y, w, h = limb[f]
                d.rectangle([x, y, x + w - 1, y + h - 31], fill=255)
    elif spec["pants_style"] != "skirt_legs":
        for limb in (RIGHT_LIMB, LEFT_LIMB):
            for f in LIMB_FACES:
                x, y, w, h = limb[f]
                d.rectangle([x, y, x + w - 1, y + h - spec["boot_height_px"] - 7], fill=255)
    return m


def _wedge(d, x0, y0, x1, y1, base, width=5):
    """Fold: dark wedge tapering to a point + lit lip along its lower edge."""
    dark = shade(base, 0.76, hue_shift=0.03)
    lit = shade(base, 1.06)
    nx, ny = -(y1 - y0), (x1 - x0)
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n * width / 2, ny / n * width / 2
    d.polygon([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1, y1)], fill=dark)
    d.line([x0 - nx + 2, y0 - ny + 2, x1 + 1, y1 + 2], fill=lit, width=2)


def finish_pass(img, spec, kind):
    import numpy as np
    base = hex_rgb(spec["shirt_base"] if kind == "shirt" else spec["pants_base"])
    skirt_legs = spec["pants_style"] == "skirt_legs"
    d = ImageDraw.Draw(img)
    armor = spec["style"] == "armor"
    if kind == "shirt":
        anchor = {"blazer": SKIRT_Y, "robe": 128 - 24, "armor": 96}.get(spec["style"], BELT_Y)
        for face in ("front", "back"):
            x, y, w, h = TORSO[face]
            # waist gather: wedges converge on the belt/hem line
            for fx in (0.22, 0.78):
                _wedge(d, x + fx * w, y + anchor - 22, x + w / 2 + (fx - 0.5) * w * 0.55,
                       y + anchor - 3, base, 5)
            # armpit AO + rim light on the lit (left) edge
            for i, f in enumerate((0.8, 0.7)):
                d.rectangle([x + i * 3, y + 14, x + i * 3 + 2, y + 54], fill=shade(base, f))
                d.rectangle([x + w - 3 - i * 3, y + 14, x + w - 1 - i * 3, y + 54],
                            fill=shade(base, f))
        # collar underside shadow (only inside torso faces, below collar band)
        for face in TORSO_FACES:
            x, y, w, h = TORSO[face]
            d.rectangle([x, y + COLLAR_H + 3, x + w - 1, y + COLLAR_H + 6], fill=shade(base, 0.7))
        for limb, inner in ((RIGHT_LIMB, "left"), (LEFT_LIMB, "right")):
            for face in LIMB_FACES:
                x, y, w, h = limb[face]
                # shoulder seam + armpit shadow on the face toward the torso
                d.line([x, y + 7, x + w - 1, y + 7], fill=shade(base, 0.62), width=2)
                if face == inner:
                    d.rectangle([x, y + 8, x + w - 1, y + 40], fill=shade(base, 0.7))
                    d.rectangle([x, y + 8, x + w - 1, y + 20], fill=shade(base, 0.58))
                # elbow: two converging wedges (crook of the arm)
                _wedge(d, x + 8, y + 50, x + w // 2, y + 58, base, 6)
                _wedge(d, x + w - 8, y + 48, x + w // 2, y + 58, base, 6)
    elif not skirt_legs:
        for limb, outer in ((RIGHT_LIMB, "right"), (LEFT_LIMB, "left")):
            for face in LIMB_FACES:
                x, y, w, h = limb[face]
                bh = spec["boot_height_px"]
                # hip AO (under waistband) + inner-thigh shadow
                d.rectangle([x, y, x + w - 1, y + 5], fill=shade(base, 0.62))
                d.rectangle([x, y + 6, x + w - 1, y + 14], fill=shade(base, 0.78))
                # thigh gather wedges, knee crease, ankle bunching above boot
                _wedge(d, x + 8, y + 54, x + w - 10, y + 58, base, 8)
                by = y + h - bh - 7
                for i, off in enumerate((20, 13, 6)):
                    d.line([x + 6 + i * 3, by - off, x + w - 8 - i * 2, by - off + 2],
                           fill=shade(base, 0.68), width=2)
    # Micro texture: woven twill for cloth, brushed horizontal lines for armor.
    arr = np.array(img).astype(np.float32)
    mask = np.array(_tex_mask(spec, kind)) > 0
    yy, xx = np.mgrid[0:H, 0:W]
    if armor and kind == "shirt":
        tex = ((yy % 3) == 0).astype(np.float32) * -0.035
    else:
        twill = (((xx + yy) // 2) % 2).astype(np.float32) * 0.03 - 0.015
        hsh = ((xx * 73856093) ^ (yy * 19349663)) & 0xFF
        tex = twill + (hsh.astype(np.float32) / 255.0 - 0.5) * 0.02
    mul = 1.0 + tex
    for c in range(3):
        ch = arr[..., c]
        ch[mask] = np.clip(ch[mask] * mul[mask], 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def detail_metrics(img, regions):
    """Honest, measurable detail: mean local-contrast pixel share + level count."""
    import numpy as np
    a = np.array(img.convert("RGB")).astype(np.float32).mean(axis=2)
    alpha = np.array(img)[..., 3] > 0
    edge = share = 0
    levels = set()
    for (x, y, w, h) in regions:
        p = a[y:y + h, x:x + w]
        gx = np.abs(np.diff(p, axis=1))[:-1, :]
        gy = np.abs(np.diff(p, axis=0))[:, :-1]
        edge += int(((gx > 12) | (gy > 12)).sum())
        share += gx.size
        levels |= set((p // 8).astype(int).ravel().tolist())
    return edge / max(1, share), len(levels)


# --- Preview sheet -------------------------------------------------------------
def _crop(img, region):
    x, y, w, h = region
    return img.crop((x, y, x + w, y + h))


def preview_figure(shirt, pants, view):
    """Assemble front/back view from template faces (viewer's perspective:
    the avatar's right side appears on the viewer's left in front view)."""
    if view == "front":
        arm_l = _crop(shirt, RIGHT_LIMB["front"])   # avatar right -> viewer left
        arm_r = _crop(shirt, LEFT_LIMB["front"])
        torso = _crop(shirt, TORSO["front"])
        leg_l = _crop(pants, RIGHT_LIMB["front"])
        leg_r = _crop(pants, LEFT_LIMB["front"])
    else:
        arm_l = _crop(shirt, LEFT_LIMB["back"])
        arm_r = _crop(shirt, RIGHT_LIMB["back"])
        torso = _crop(shirt, TORSO["back"])
        leg_l = _crop(pants, LEFT_LIMB["back"])
        leg_r = _crop(pants, RIGHT_LIMB["back"])
    # Head placeholder at true R6 proportion (1.2 studs vs 2-stud torso =
    # 77px here) so collar/neckline is judged against the real head size.
    head_h = 77
    fig = Image.new("RGBA", (64 + 128 + 64, head_h + 128 + 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(fig)
    hx = 64 + (128 - head_h) // 2
    d.rectangle([hx, 0, hx + head_h - 1, head_h - 1], fill=(245, 201, 155, 255))
    d.rectangle([hx, 0, hx + head_h - 1, 20], fill=(52, 44, 64, 255))
    for i, depth in enumerate((30, 36, 40, 36, 30)):  # strand fringe
        sx = hx + i * head_h / 5
        d.polygon([(sx - 2, 14), (sx + head_h / 5 + 2, 14),
                   (sx + head_h / 10, depth)], fill=(52, 44, 64, 255))
    if view == "front":  # minimal face at true decal places
        for ex in (hx + 20, hx + head_h - 20):
            d.ellipse([ex - 6, 38, ex + 6, 56], fill=(36, 16, 22, 255))
            d.line([ex - 9, 32, ex + 9, 30], fill=(58, 36, 24, 255), width=3)
        d.arc([hx + head_h // 2 - 9, 56, hx + head_h // 2 + 9, 70],
              start=15, end=165, fill=(138, 59, 46, 255), width=3)
    fig.alpha_composite(arm_l, (0, head_h))
    fig.alpha_composite(torso, (64, head_h))
    fig.alpha_composite(arm_r, (192, head_h))
    fig.alpha_composite(leg_l, (64, head_h + 128))
    fig.alpha_composite(leg_r, (128, head_h + 128))
    return fig


def make_preview(rendered, out_path):
    """rendered: list of (name, shirt, pants). Front+back per outfit."""
    scale, pad, label_h = 1, 16, 30
    fig_w, fig_h = 256 * scale, (77 + 256) * scale
    cols = len(rendered) * 2
    sheet = Image.new("RGB", (cols * fig_w + (cols + 1) * pad,
                              fig_h + label_h + 2 * pad + 96), (24, 24, 34))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=20)
    except TypeError:
        font = ImageFont.load_default()
    col = 0
    for name, shirt, pants in rendered:
        for view in ("front", "back"):
            fig = preview_figure(shirt, pants, view).resize(
                (fig_w, fig_h), Image.NEAREST)
            x = pad + col * (fig_w + pad)
            sheet.paste(fig, (x, pad + label_h), fig)
            d.text((x + 4, pad), f"{name} {view}", fill=(235, 235, 245), font=font)
            col += 1
    # TD-distance strip: front figures at 64px tall on map green.
    ty = pad + label_h + fig_h + 10
    d.text((pad, ty), "TD distance:", fill=(235, 235, 245), font=font)
    for i, (name, shirt, pants) in enumerate(rendered):
        fig = preview_figure(shirt, pants, "front").resize(
            (48, 64), Image.LANCZOS)
        thumb = Image.new("RGB", (64, 72), (86, 140, 84))
        thumb.paste(fig, (8, 4), fig)
        sheet.paste(thumb, (pad + 130 + i * 76, ty - 4))
    sheet.save(out_path)
    return out_path


def main():
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    rendered = []
    for spec in OUTFITS:
        print(f"outfit: {spec['name']} ({spec['style']})")
        check_palette(spec)
        shirt, pants = make_shirt(spec), make_pants(spec)
        base_m = detail_metrics(shirt, [TORSO["front"], TORSO["back"]] + [LEFT_LIMB[f] for f in LIMB_FACES] + [RIGHT_LIMB[f] for f in LIMB_FACES])
        if "--baseline" not in sys.argv:
            shirt, pants = finish_pass(shirt, spec, "shirt"), finish_pass(pants, spec, "pants")
        new_m = detail_metrics(shirt, [TORSO["front"], TORSO["back"]] + [LEFT_LIMB[f] for f in LIMB_FACES] + [RIGHT_LIMB[f] for f in LIMB_FACES])
        print(f"  detail (edge share, levels) base {base_m[0]:.3f}/{base_m[1]} -> final {new_m[0]:.3f}/{new_m[1]}")
        for kind, img in (("shirt", shirt), ("pants", pants)):
            path = out / f"{spec['name']}_{kind}.png"
            img.save(path)
            with Image.open(path) as check:
                assert check.size == (W, H), f"{path} is {check.size}, must be 585x559"
            print(f"  {path}  {path.stat().st_size} bytes  585x559 OK")
        rendered.append((spec["name"], shirt, pants))
    preview = make_preview(rendered, out / "clothing_preview.png")
    print(f"  {preview}  front/back preview sheet — LOOK at it before uploading")
    print("Next: upload via Creator Hub (Shirts/Pants), apply Shirt/Pants")
    print("instances to the R6 unit, screenshot front/back/side in Studio,")
    print("compare with the reference, adjust the spec, re-run.")


if __name__ == "__main__":
    main()
