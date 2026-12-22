#!/usr/bin/env python3
"""td_unit_forge.py — Anime-TD style unit forge (Anime Adventures class).

Mohammed's verdict on the old proof: normal R6 proportions, plain solid
outfit, small hair = not an anime TD unit. Research notes (public
descriptions of Anime Adventures / Anime Vanguards summon screens):
chibi unit, head+hair is the silhouette, oversized weapon, saturated
palette, layered outfit (coat tails / belts / shoulder pads / skirt),
glowing aura + ground ring scaling with rarity (Rare plain -> Secret
halo + double ring + flame pillar), dynamic idle pose, rarity banner.

This module is the SINGLE source of geometry. It defines every part
(native Roblox shapes only: Block / WedgePart / CornerWedgePart /
Ball / Cylinder) in studs, then:
  1. renders proof cards with a software painter (exact same parts,
     cel shading) -> output/td_units_proof.png + td_unit_hero.png
  2. emits examples/td_unit_forge.luau with the identical part tables
     + a builder that welds them onto an R6 HumanoidRootPart.
Renderer != Studio (no engine lighting/perspective), but the geometry
is literally the table Studio builds. Original characters only; no
franchise costumes, emblems or weapons.

Run: python3 examples/td_unit_forge.py
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"

# ---------------------------------------------------------------- parts
# part: shape, size(x,y,z studs), pos, rot(deg xyz), color hex,
#       neon(bool), alpha(0..1 opacity), name
def P(parts, shape, size, pos, rot=(0, 0, 0), color="#FFFFFF",
      neon=False, alpha=1.0, name="part"):
    parts.append(dict(shape=shape, size=list(size), pos=list(pos),
                      rot=list(rot), color=color, neon=neon,
                      alpha=alpha, name=name))

def box(parts, size, pos, **kw):    P(parts, "box", size, pos, **kw)
def wedge(parts, size, pos, **kw):  P(parts, "wedge", size, pos, **kw)
def corner(parts, size, pos, **kw): P(parts, "corner", size, pos, **kw)
def ball(parts, size, pos, **kw):   P(parts, "ball", size, pos, **kw)
def cyl(parts, size, pos, **kw):    P(parts, "cyl", size, pos, **kw)

def limb(parts, a, b, thick, color, name="limb", depth=None, neon=False):
    """Box from a to b (in xy plane, constant-ish z)."""
    mx, my, mz = [(a[i] + b[i]) / 2 for i in range(3)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) - 90
    box(parts, (thick, length, depth or thick), (mx, my, mz),
        rot=(0, 0, ang), color=color, name=name, neon=neon)

def shade(hexcolor, f):
    c = [int(hexcolor[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{max(0,min(255,int(v*f))):02X}" for v in c)

# ---------------------------------------------------------------- hair
def spiky_hair(parts, cx, cy, cz, base, accent, scale=1.0, seed=7,
               fringe=7, back_len=0.0):
    """Big layered spiky mass: cap + crown spikes + fringe locks +
    side locks. Hair width target >= 2.1 studs (wider than shoulders)."""
    rng = random.Random(seed)
    dark, lite = shade(base, 0.62), shade(base, 1.35)
    s = scale
    # cap masses (3 value planes)
    ball(parts, (1.88*s, 1.25*s, 1.78*s), (cx, cy+0.42*s, cz-0.08), color=base, name="hair_cap")
    ball(parts, (1.6*s, 0.95*s, 1.5*s), (cx-0.12*s, cy+0.72*s, cz-0.14), color=lite, name="hair_cap_top")
    box(parts, (1.6*s, 0.7*s, 0.5*s), (cx, cy+0.25*s, cz-0.62*s), color=dark, name="hair_back_mass")
    if back_len:
        wedge(parts, (1.55*s, back_len, 0.42*s), (cx, cy-back_len/2+0.2, cz-0.68*s),
              rot=(180, 0, 0), color=dark, name="hair_back_sheet")
        for i in range(-2, 3):
            corner(parts, (0.34*s, back_len*0.8, 0.3*s),
                   (cx+i*0.3*s, cy-back_len*0.42, cz-0.8*s),
                   rot=(0, 0, 180+i*6), color=base if i % 2 else dark, name="hair_back_strand")
    # crown spikes: two rows, apex up-out
    for row, (n, y, z, ln) in enumerate([(7, 1.02, -0.05, 0.95), (5, 1.18, -0.42, 1.1)]):
        for i in range(n):
            t = i/(n-1) - 0.5
            corner(parts, (0.42*s, ln*s*(1-abs(t)*0.35), 0.5*s),
                   (cx + t*1.85*s, cy + y*s, cz + z*s),
                   rot=(rng.uniform(-8, 8), 0, -t*95),
                   color=lite if (i+row) % 3 == 0 else base, name="hair_spike")
    # fringe locks pointing down over forehead, staggered, eyes clear
    for i in range(fringe):
        t = i/(fringe-1) - 0.5
        ln = (0.62 - abs(t)*0.18 + (0.14 if i % 2 else 0)) * s
        corner(parts, (0.34*s, ln, 0.34*s),
               (cx + t*1.55*s, cy + 0.52*s - ln/2 + 0.28*s, cz + 0.72*s),
               rot=(0, 0, 180 - t*38),
               color=accent if i in (1, fringe-2) else base, name="hair_fringe")
    # side locks framing cheeks
    for side in (-1, 1):
        for j in range(3):
            corner(parts, (0.36*s, (0.95-j*0.16)*s, 0.4*s),
                   (cx + side*(0.88-j*0.07)*s, cy + (0.18-j*0.3)*s, cz + (0.42-j*0.3)*s),
                   rot=(0, 0, 180 + side*(14-j*5)),
                   color=dark if j == 2 else base, name="hair_side_lock")

def long_hair(parts, cx, cy, cz, base, accent, length=2.6, seed=3):
    """Long straight TD hair: cap, fringe, cheek locks, huge back sheet
    with strand tips reaching past the waist."""
    dark, lite = shade(base, 0.66), shade(base, 1.16)
    ball(parts, (1.9, 1.28, 1.8), (cx, cy+0.42, cz-0.08), color=base, name="hair_cap")
    ball(parts, (1.62, 0.95, 1.52), (cx-0.12, cy+0.74, cz-0.14), color=lite, name="hair_cap_top")
    wedge(parts, (1.7, length, 0.46), (cx, cy-length/2+0.35, cz-0.66),
          rot=(180, 0, 0), color=dark, name="hair_back_sheet")
    for i in range(-3, 4):
        ln = length*(0.82 + 0.06*((i*7) % 3))
        corner(parts, (0.3, ln, 0.3), (cx+i*0.24, cy-ln/2+0.3, cz-0.82),
               rot=(0, 0, 180+i*4), color=accent if i == 0 else (base if i % 2 else dark),
               name="hair_back_strand")
    for i in range(7):
        t = i/6 - 0.5
        ln = 0.58 - abs(t)*0.15 + (0.12 if i % 2 else 0)
        corner(parts, (0.33, ln, 0.33), (cx+t*1.5, cy+0.78-ln/2, cz+0.73),
               rot=(0, 0, 180-t*34), color=base, name="hair_fringe")
    for side in (-1, 1):
        corner(parts, (0.38, 1.7, 0.42), (cx+side*0.9, cy-0.45, cz+0.4),
               rot=(0, 0, 180+side*7), color=base, name="hair_cheek_lock")
        corner(parts, (0.3, 1.15, 0.34), (cx+side*0.97, cy-0.75, cz+0.18),
               rot=(0, 0, 180+side*12), color=dark, name="hair_cheek_lock2")

def twin_tails(parts, cx, cy, cz, base, accent):
    spiky_hair(parts, cx, cy, cz, base, accent, scale=0.94, seed=11, fringe=7)
    dark = shade(base, 0.66)
    for side in (-1, 1):
        ball(parts, (0.42, 0.42, 0.42), (cx+side*0.98, cy+0.62, cz-0.1),
             color=accent, name="hair_tie")
        for j in range(5):
            t = j/4
            x = cx + side*(1.28 + math.sin(t*2.2)*0.24)
            y = cy + 0.45 - t*1.85
            w = 0.52 - t*0.2
            corner(parts, (w, 0.62, w*0.9), (x, y, cz+0.02-t*0.2),
                   rot=(0, 0, 180+side*(16-t*22)),
                   color=base if j % 2 == 0 else dark, name="hair_tail")

# ---------------------------------------------------------------- face
def face(parts, cx, cy, cz, iris, mood="determined"):
    """Big TD eyes on the head front plane (cz = front surface)."""
    z = cz + 0.03
    for side in (-1, 1):
        ex = cx + side*0.38
        box(parts, (0.4, 0.54, 0.05), (ex, cy, z), color="#FFFFFF", name="eye_white")
        box(parts, (0.24, 0.38, 0.06), (ex, cy-0.02, z+0.01), color=iris, name="eye_iris")
        box(parts, (0.11, 0.22, 0.07), (ex, cy-0.03, z+0.02), color="#14101E", name="eye_pupil")
        box(parts, (0.09, 0.09, 0.08), (ex-0.05, cy+0.1, z+0.03), color="#FFFFFF", neon=True, name="eye_glint")
        # thick upper lash, angled by mood
        tilt = {"determined": side*16, "menacing": side*24,
                "happy": -side*8, "calm": side*6}[mood]
        box(parts, (0.42, 0.1, 0.07), (ex, cy+0.26, z+0.02), rot=(0, 0, tilt),
            color="#1A1426", name="eye_lash")
        box(parts, (0.34, 0.07, 0.06), (ex, cy+0.48, z+0.01),
            rot=(0, 0, tilt*0.7), color="#2A1E33", name="brow")
        box(parts, (0.26, 0.12, 0.04), (cx+side*0.58, cy-0.3, z),
            color="#FF9EBB", alpha=0.55, name="blush")
    if mood == "happy":
        box(parts, (0.22, 0.12, 0.06), (cx, cy-0.42, z+0.01), color="#8C3B4E", name="mouth")
    elif mood == "menacing":
        box(parts, (0.3, 0.07, 0.06), (cx+0.04, cy-0.44, z+0.01), rot=(0, 0, -12),
            color="#5E2436", name="mouth")
        corner(parts, (0.09, 0.16, 0.05), (cx-0.08, cy-0.52, z+0.02), rot=(0, 0, 180),
               color="#FFFFFF", name="fang")
    else:
        box(parts, (0.18, 0.06, 0.06), (cx, cy-0.44, z+0.01), color="#8C3B4E", name="mouth")

# ---------------------------------------------------------------- body
def chibi_body(parts, skin, top, bottom, trim, pose="idle"):
    """Chibi shell over R6 joints. Ground y=0. Head centre y=3.55
    (1.5 cube), torso y 1.55..2.75, short legs, stance pose.
    Returns anchors dict."""
    # legs: stance apart, boots
    for side, (hx, fx) in enumerate([(-0.34, -0.52), (0.34, 0.58)]):
        limb(parts, (hx, 1.62, 0), (fx, 0.42, 0.06 if side else -0.05),
             0.46, bottom, name="leg", depth=0.5)
        box(parts, (0.52, 0.34, 0.78), (fx, 0.17, 0.14), color=shade(bottom,0.65), name="boot")
        box(parts, (0.54, 0.12, 0.8), (fx, 0.38, 0.14), color=trim, name="boot_cuff")
    # torso
    box(parts, (1.5, 1.25, 0.92), (0, 2.18, 0), color=top, name="torso")
    box(parts, (1.54, 0.3, 0.96), (0, 1.62, 0), color=shade(top, 0.7), name="torso_hem")
    # arms by pose: (shoulder, hand) per side
    poses = {
        "idle":   [((-0.92, 2.62, 0), (-1.28, 1.78, 0.18)),
                   ((0.92, 2.62, 0), (1.34, 1.95, 0.3))],
        "raise":  [((-0.92, 2.62, 0), (-1.3, 1.8, 0.15)),
                   ((0.92, 2.62, 0), (1.55, 3.35, 0.3))],
        "twohand": [((-0.92, 2.62, 0), (-0.28, 1.95, 0.62)),
                    ((0.92, 2.62, 0), (0.42, 2.25, 0.62))],
        "point":  [((-0.92, 2.62, 0), (-1.35, 2.3, 0.2)),
                   ((0.92, 2.62, 0), (1.7, 2.75, 0.45))],
    }
    hands = []
    for (sh, ha) in poses[pose]:
        mid = tuple(sh[i] + (ha[i]-sh[i])*0.55 for i in range(3))
        limb(parts, sh, mid, 0.5, top, name="arm_sleeve", depth=0.54)
        ball(parts, (0.52, 0.52, 0.52), mid, color=shade(top,1.45), name="arm_cuff")
        limb(parts, mid, ha, 0.38, skin, name="arm_forearm", depth=0.42)
        ball(parts, (0.4, 0.4, 0.4), ha, color=skin, name="hand")
        hands.append(ha)
    # head shell + neck
    box(parts, (0.5, 0.3, 0.5), (0, 2.9, 0), color=skin, name="neck")
    box(parts, (1.5, 1.42, 1.42), (0, 3.62, 0), color=skin, name="head")
    return dict(head=(0, 3.62, 0), head_front_z=0.71, hands=hands,
                shoulder_y=2.62)

def outfit_layers(parts, main, accent, trim, style):
    """Layered outfit geometry: the anti-plain-solid pass."""
    wedge(parts, (0.62, 0.85, 0.1), (0, 2.42, 0.5), rot=(180, 0, 0),
          color=accent, name="chest_v")
    box(parts, (0.3, 0.3, 0.12), (0, 2.52, 0.54), rot=(0, 0, 45),
        color=trim, neon=True, name="chest_emblem")
    box(parts, (1.7, 0.22, 0.1), (0, 2.05, 0.5), rot=(0, 0, -24),
        color=accent, name="chest_sash")
    if style in ("coat", "ronin", "reaper"):
        for side in (-1, 1):  # open coat front panels
            box(parts, (0.62, 1.35, 0.14), (side*0.52, 2.12, 0.5),
                rot=(0, side*-14, side*7), color=main, name="coat_panel")
            box(parts, (0.12, 1.3, 0.16), (side*0.24, 2.12, 0.56),
                rot=(0, side*-14, side*7), color=trim, name="coat_trim", neon=(style == "reaper"))
            wedge(parts, (0.66, 1.7, 0.16), (side*0.48, 1.05, -0.52),
                  rot=(180, 0, side*9), color=shade(main, 0.78), name="coat_tail")
        box(parts, (1.56, 0.26, 0.98), (0, 1.78, 0), color=accent, name="belt")
        box(parts, (0.34, 0.3, 0.12), (0, 1.78, 0.52), color=trim, name="belt_buckle")
    if style == "sailor":
        box(parts, (1.56, 0.34, 0.98), (0, 2.72, 0), color=accent, name="sailor_collar")
        wedge(parts, (0.5, 0.62, 0.14), (0, 2.32, 0.52), rot=(180, 0, 0),
              color=trim, name="ribbon")
        for i in range(7):  # pleated skirt
            t = i/6 - 0.5
            wedge(parts, (0.34, 0.72, 0.5), (t*1.5, 1.28, 0.18-abs(t)*0.35),
                  rot=(180, t*40, t*16), color=main if i % 2 else shade(main, 0.8),
                  name="skirt_pleat")
        box(parts, (1.52, 0.2, 0.94), (0, 1.66, 0), color=accent, name="skirt_band")
    if style in ("robe", "dress", "queen"):
        for i in range(9):
            t = i/8 - 0.5
            wedge(parts, (0.36, 1.5, 0.55), (t*1.85, 1.02, 0.1-abs(t)*0.5),
                  rot=(180, t*46, t*20), color=main if i % 2 else shade(main, 0.82),
                  name="robe_skirt")
        box(parts, (1.54, 0.24, 0.96), (0, 1.92, 0), color=accent, name="sash")
        box(parts, (0.2, 0.9, 0.14), (0.42, 1.45, 0.5), rot=(0, 0, 8),
            color=trim, name="sash_tail")
        for side in (-1, 1):  # wide sleeves
            wedge(parts, (0.62, 0.95, 0.62), (side*1.12, 2.15, 0.05),
                  rot=(180, 0, side*18), color=main, name="wide_sleeve")
            box(parts, (0.64, 0.16, 0.64), (side*1.24, 1.74, 0.05),
                rot=(0, 0, side*18), color=trim, name="sleeve_trim")
    if style == "armor":
        box(parts, (1.58, 0.72, 1.0), (0, 2.45, 0), color=main, name="chestplate")
        box(parts, (0.5, 0.5, 0.16), (0, 2.48, 0.54), rot=(0, 0, 45),
            color=trim, neon=True, name="chest_gem")
        for side in (-1, 1):
            ball(parts, (0.78, 0.62, 0.78), (side*0.98, 2.78, 0),
                 color=main, name="pauldron")
            box(parts, (0.8, 0.18, 0.8), (side*0.98, 2.52, 0), color=trim, name="pauldron_trim")
            wedge(parts, (0.55, 1.15, 0.14), (side*0.55, 1.15, -0.55),
                  rot=(180, 0, side*8), color=accent, name="cape_panel")
        wedge(parts, (1.5, 2.3, 0.14), (0, 1.55, -0.72), rot=(180, 0, 0),
              color=shade(accent, 0.85), name="cape")
        box(parts, (1.56, 0.28, 0.98), (0, 1.82, 0), color=trim, name="belt")

def aura(parts, color, tier, seed=5):
    """Rarity aura: 1 ring only ... 5 halo+double ring+flame pillar."""
    rng = random.Random(seed)
    if tier >= 1:
        for i in range(20):
            a = i/20*2*math.pi
            box(parts, (0.34, 0.07, 0.16),
                (math.cos(a)*1.55, 0.05, math.sin(a)*1.55),
                rot=(0, -math.degrees(a), 0), color=color, neon=True,
                alpha=0.85, name="aura_ring")
    if tier >= 3:
        for i in range(14):
            a = i/14*2*math.pi + 0.2
            box(parts, (0.26, 0.07, 0.13),
                (math.cos(a)*1.95, 0.05, math.sin(a)*1.95),
                rot=(0, -math.degrees(a), 0), color=shade(color, 1.4),
                neon=True, alpha=0.6, name="aura_ring2")
    if tier >= 2:  # rising flame tongues behind/around
        n = 6 + tier*3
        for i in range(n):
            a = rng.uniform(0, 2*math.pi)
            r = rng.uniform(1.15, 1.6)
            h = rng.uniform(1.2, 1.6 + tier*0.55)
            corner(parts, (0.42, h, 0.42),
                   (math.cos(a)*r, h/2, math.sin(a)*r - 0.25),
                   rot=(rng.uniform(-10, 10), 0, rng.uniform(-16, 16)),
                   color=shade(color,1.35), neon=True, alpha=0.68, name="aura_flame")
    if tier >= 4:  # floating shards / motes
        for i in range(10):
            a = rng.uniform(0, 2*math.pi); r = rng.uniform(1.3, 2.0)
            corner(parts, (0.2, 0.42, 0.2),
                   (math.cos(a)*r, rng.uniform(1.6, 4.6), math.sin(a)*r),
                   rot=(0, rng.uniform(0, 180), rng.uniform(-30, 30)),
                   color=shade(color, 1.5), neon=True, alpha=0.8, name="aura_shard")
    if tier >= 5:  # halo
        for i in range(16):
            a = i/16*2*math.pi
            box(parts, (0.3, 0.09, 0.12),
                (math.cos(a)*0.92, 5.62, math.sin(a)*0.92),
                rot=(0, -math.degrees(a), 0), color=color, neon=True,
                name="halo")

# ---------------------------------------------------------------- weapons
def weapon_spear(parts, hand, main, glow):
    limb(parts, (hand[0]-0.5, 0.35, hand[2]), (hand[0]+0.75, 4.7, hand[2]),
         0.13, main, name="spear_shaft")
    corner(parts, (0.34, 1.05, 0.12), (hand[0]+0.88, 5.05, hand[2]),
           rot=(0, 0, -16), color="#DCE9F2", name="spear_tip")
    ball(parts, (0.3, 0.3, 0.3), (hand[0]+0.62, 4.35, hand[2]),
         color=glow, neon=True, name="spear_orb")

def weapon_katana(parts, hand):
    limb(parts, (hand[0]-0.15, hand[1]-0.35, hand[2]), (hand[0]+0.28, hand[1]+0.42, hand[2]),
         0.14, "#241E33", name="katana_handle")
    ball(parts, (0.34, 0.12, 0.34), (hand[0]+0.32, hand[1]+0.5, hand[2]),
         color="#D9A441", name="katana_guard")
    limb(parts, (hand[0]+0.36, hand[1]+0.58, hand[2]), (hand[0]+1.95, hand[1]+3.05, hand[2]-0.1),
         0.27, "#E8EEF4", name="katana_blade", depth=0.07)
    limb(parts, (hand[0]+0.42, hand[1]+0.62, hand[2]+0.05), (hand[0]+2.0, hand[1]+3.07, hand[2]-0.05),
         0.07, "#FF7A2F", name="katana_edge", depth=0.05, neon=True)

def weapon_scythe(parts, hand, glow):
    limb(parts, (hand[0]-0.85, 0.3, hand[2]-0.2), (hand[0]+0.65, 5.15, hand[2]-0.2),
         0.14, "#1B1626", name="scythe_shaft")
    # crescent blade: arc of wedges sweeping right-down
    cx, cy = hand[0]+0.65, 5.15
    for i in range(11):
        t = i/10
        a = math.radians(95 - t*150)
        r = 1.35
        x, y = cx + math.cos(a)*r*0.95, cy + math.sin(a)*r - 0.55
        wedge(parts, (1.0, 0.62-t*0.2, 0.1), (x, y, hand[2]-0.2),
              rot=(0, 0, math.degrees(a)-90), color="#241E33", name="scythe_blade")
        wedge(parts, (0.95, 0.2, 0.12), (x+0.1, y-0.3, hand[2]-0.18),
              rot=(0, 0, math.degrees(a)-90), color=glow, neon=True, name="scythe_edge")
    ball(parts, (0.36, 0.36, 0.36), (cx, cy, hand[2]-0.15), color=glow,
         neon=True, name="scythe_core")

def weapon_staff(parts, hand, main, glow, disc=True):
    limb(parts, (hand[0]-0.25, 0.3, hand[2]), (hand[0]+0.3, 4.55, hand[2]),
         0.13, main, name="staff_shaft")
    if disc:
        cyl(parts, (0.14, 1.5, 1.5), (hand[0]+0.36, 5.05, hand[2]),
            rot=(0, 90, 0), color=glow, neon=True, name="staff_disc")
        cyl(parts, (0.18, 0.95, 0.95), (hand[0]+0.36, 5.05, hand[2]),
            rot=(0, 90, 0), color="#FFF3D6", neon=True, name="staff_disc_core")
        for i in range(8):
            a = i/8*2*math.pi
            corner(parts, (0.2, 0.55, 0.12),
                   (hand[0]+0.36+math.cos(a)*0.95, 5.05+math.sin(a)*0.95, hand[2]),
                   rot=(0, 0, math.degrees(a)-90), color=glow, neon=True, name="staff_ray")
    else:  # ice crystal cluster
        for dx, dy, h, tilt in [(0, 0.55, 1.25, 0), (-0.34, 0.25, 0.85, 24),
                                (0.34, 0.25, 0.85, -24), (0, 0.05, 0.6, 0)]:
            corner(parts, (0.36, h, 0.36), (hand[0]+0.3+dx, 4.6+dy, hand[2]),
                   rot=(0, 0, tilt), color=glow, neon=True, alpha=0.92, name="ice_crystal")

def weapon_greatsword(parts, hand, glow):
    limb(parts, (hand[0]-0.1, hand[1]-0.5, hand[2]), (hand[0]+0.22, hand[1]+0.35, hand[2]),
         0.16, "#3A2A18", name="sword_handle")
    box(parts, (0.95, 0.18, 0.24), (hand[0]+0.28, hand[1]+0.48, hand[2]),
        rot=(0, 0, -20), color="#D9A441", name="sword_guard")
    limb(parts, (hand[0]+0.34, hand[1]+0.62, hand[2]), (hand[0]+1.35, hand[1]+3.1, hand[2]-0.1),
         0.52, "#E8EEF4", name="sword_blade", depth=0.14)
    limb(parts, (hand[0]+0.4, hand[1]+0.7, hand[2]+0.09), (hand[0]+1.4, hand[1]+3.12, hand[2]-0.02),
         0.14, glow, name="sword_rune", depth=0.06, neon=True)
    corner(parts, (0.52, 0.8, 0.14), (hand[0]+1.48, hand[1]+3.35, hand[2]-0.1),
           rot=(0, 0, -22), color="#E8EEF4", name="sword_tip")

# ---------------------------------------------------------------- units
def build_units():
    units = []

    # RARE — twin-tail tide spear (no flame aura, ring only)
    p = []
    aura(p, "#2EC4B6", 1, seed=21)
    a = chibi_body(p, "#F7D7B5", "#F2F6FA", "#274156", "#B23A48", pose="idle")
    outfit_layers(p, "#274156", "#2EC4B6", "#FF5D73", "sailor")
    weapon_spear(p, a["hands"][1], "#7A4A2B", "#2EC4B6")
    twin_tails(p, 0, 3.95, 0, "#1E7A8C", "#FF5D73")
    face(p, 0, 3.55, a["head_front_z"], "#12879B", "happy")
    units.append(dict(id="rin_tide_spear", name="Rin", title="Tide Spear",
                      rarity="Rare", stars=2, aura_tier=1,
                      banner="#2E9BE6", bg=("#0E2A44", "#123E5E"), parts=p))

    # EPIC — ember ronin katana
    p = []
    aura(p, "#FF7A2F", 2, seed=22)
    a = chibi_body(p, "#D9A066", "#2B2118", "#26263A", "#8C3B2E", pose="twohand")
    outfit_layers(p, "#33261C", "#8C3B2E", "#E8873A", "ronin")
    weapon_katana(p, a["hands"][1])
    spiky_hair(p, 0, 3.95, 0, "#1F1B24", "#FF7A2F", seed=8)
    face(p, 0, 3.55, a["head_front_z"], "#E8873A", "determined")
    units.append(dict(id="kaito_ember_ronin", name="Kaito", title="Ember Ronin",
                      rarity="Epic", stars=3, aura_tier=2,
                      banner="#9B4DFF", bg=("#2A1430", "#44204A"), parts=p))

    # LEGENDARY — solar guardian staff
    p = []
    aura(p, "#FFC93C", 3, seed=23)
    a = chibi_body(p, "#F7D7B5", "#FFF6E3", "#C8553D", "#D9A441", pose="raise")
    outfit_layers(p, "#FFF6E3", "#C8553D", "#D9A441", "robe")
    weapon_staff(p, a["hands"][1], "#8C6A3B", "#FFC93C", disc=True)
    long_hair(p, 0, 3.95, 0, "#F2C14E", "#FFF3D6", length=2.7)
    face(p, 0, 3.55, a["head_front_z"], "#D97706", "calm")
    units.append(dict(id="seraphine_solar", name="Seraphine", title="Solar Guardian",
                      rarity="Legendary", stars=4, aura_tier=3,
                      banner="#FFB800", bg=("#3A2A08", "#5E440E"), parts=p))

    # MYTHIC — void reaper scythe (the AA Chuuni-class silhouette)
    p = []
    aura(p, "#B44DFF", 4, seed=24)
    a = chibi_body(p, "#F2D5C4", "#F2F0FA", "#1B1626", "#241E33", pose="idle")
    outfit_layers(p, "#241E33", "#3A2A5E", "#FF4DD8", "reaper")
    weapon_scythe(p, a["hands"][1], "#FF4DD8")
    long_hair(p, 0, 3.95, 0, "#7B4DFF", "#FF4DD8", length=3.0)
    face(p, 0, 3.55, a["head_front_z"], "#B44DFF", "menacing")
    units.append(dict(id="vesper_void_reaper", name="Vesper", title="Void Reaper",
                      rarity="Mythic", stars=5, aura_tier=4,
                      banner="#FF2E88", bg=("#1E0B33", "#341254"), parts=p))

    # MYTHIC — frost queen
    p = []
    aura(p, "#6FD3FF", 4, seed=25)
    a = chibi_body(p, "#F7E3D3", "#DFF2FF", "#7FB8D9", "#2E6E9E", pose="point")
    outfit_layers(p, "#EAF7FF", "#2E6E9E", "#6FD3FF", "queen")
    weapon_staff(p, a["hands"][1], "#2E4A66", "#9FE3FF", disc=False)
    long_hair(p, 0, 3.95, 0, "#BFE6FF", "#FFFFFF", length=2.9)
    for i in range(5):  # crown ice spikes
        t = i/4 - 0.5
        corner(p, (0.22, 0.62-abs(t)*0.3, 0.22), (t*1.1, 5.05, 0.25),
               rot=(0, 0, -t*36), color="#9FE3FF", neon=True, name="ice_crown")
    face(p, 0, 3.55, a["head_front_z"], "#2E9BE6", "calm")
    units.append(dict(id="yuki_frost_queen", name="Yuki", title="Frost Queen",
                      rarity="Mythic", stars=5, aura_tier=4,
                      banner="#FF2E88", bg=("#0B2438", "#143A56"), parts=p))

    # SECRET — golden king, halo + double ring + flame pillar
    p = []
    aura(p, "#FFD23C", 5, seed=26)
    a = chibi_body(p, "#E8B48C", "#3A2A18", "#26263A", "#8C6A1F", pose="raise")
    outfit_layers(p, "#D9A441", "#8C1F2E", "#FFD23C", "armor")
    weapon_greatsword(p, a["hands"][1], "#FFD23C")
    spiky_hair(p, 0, 4.0, 0, "#FFB800", "#FFF3D6", scale=1.18, seed=9)
    face(p, 0, 3.55, a["head_front_z"], "#D97706", "menacing")
    units.append(dict(id="aurelion_golden_king", name="Aurelion", title="Golden King",
                      rarity="Secret", stars=6, aura_tier=5,
                      banner="#FF3B30", bg=("#330E0E", "#521414"), parts=p))
    return units

# ---------------------------------------------------------------- render
def rot3(v, rx, ry, rz):
    x, y, z = v
    ax, ay, az = map(math.radians, (rx, ry, rz))
    y, z = y*math.cos(ax)-z*math.sin(ax), y*math.sin(ax)+z*math.cos(ax)
    x, z = x*math.cos(ay)+z*math.sin(ay), -x*math.sin(ay)+z*math.cos(ay)
    x, y = x*math.cos(az)-y*math.sin(az), x*math.sin(az)+y*math.cos(az)
    return (x, y, z)

def part_faces(part):
    sx, sy, sz = [s/2 for s in part["size"]]
    if part["shape"] == "box":
        v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        idx = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        faces = [[v[i] for i in f] for f in idx]
    elif part["shape"] == "wedge":
        b = [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,-sy,sz),(-sx,-sy,sz)]
        t = [(-sx,sy,-sz),(sx,sy,-sz)]
        faces = [[b[0],b[1],b[2],b[3]],[b[3],b[2],t[1],t[0]],
                 [b[0],t[0],t[1],b[1]],[b[0],b[3],t[0]],[b[1],t[1],b[2]]]
    elif part["shape"] == "corner":
        b = [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,-sy,sz),(-sx,-sy,sz)]
        a = (sx, sy, -sz)
        faces = [[b[0],b[1],b[2],b[3]],[b[1],b[2],a],[b[0],b[1],a],
                 [b[0],a,b[3]],[b[3],a,b[2]]]
    elif part["shape"] == "cyl":
        n = 14; faces = []
        ring = [(math.cos(i/n*2*math.pi)*sy, math.sin(i/n*2*math.pi)*sz)
                for i in range(n)]
        for i in range(n):
            y1, z1 = ring[i]; y2, z2 = ring[(i+1) % n]
            faces.append([(-sx,y1,z1),(sx,y1,z1),(sx,y2,z2),(-sx,y2,z2)])
        faces.append([(-sx,y,z) for y, z in ring])
        faces.append([(sx,y,z) for y, z in reversed(ring)])
    else:
        return []
    out = []
    for f in faces:
        pts = []
        for v in f:
            r = rot3(v, *part["rot"])
            pts.append(tuple(r[i] + part["pos"][i] for i in range(3)))
        out.append(pts)
    return out

def hex_rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

LIGHT = (-0.45, 0.75, 0.65)
def face_shade(pts, base, neon):
    if neon:
        return hex_rgb(shade(base, 1.12))
    (x1,y1,z1),(x2,y2,z2),(x3,y3,z3) = pts[0], pts[1], pts[2]
    ux, uy, uz = x2-x1, y2-y1, z2-z1
    vx, vy, vz = x3-x1, y3-y1, z3-z1
    nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
    ln = math.sqrt(nx*nx+ny*ny+nz*nz) or 1
    d = abs((nx*LIGHT[0]+ny*LIGHT[1]+nz*LIGHT[2])/ln)
    f = 0.62 + 0.55*d
    if f > 1.02: f = 1.12          # cel steps
    elif f > 0.86: f = 0.98
    elif f > 0.72: f = 0.8
    else: f = 0.64
    return hex_rgb(shade(base, f))

def render_unit(draw_img, unit, box_xy, scale=86, yaw=-8):
    x0, y0, x1, y1 = box_xy
    w, h = x1-x0, y1-y0
    # card background gradient + rarity frame
    top, bot = hex_rgb(unit["bg"][0]), hex_rgb(unit["bg"][1])
    bg = Image.new("RGB", (w, h))
    bd = ImageDraw.Draw(bg)
    for yy in range(h):
        t = yy/h
        bd.line([(0, yy), (w, yy)],
                fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3)))
    # radial glow behind unit
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    bc = hex_rgb(unit["banner"])
    for r in range(190, 0, -14):
        gd.ellipse([w/2-r, h*0.52-r, w/2+r, h*0.52+r],
                   fill=bc + (int(46*(1-r/200)),))
    bg = Image.alpha_composite(bg.convert("RGBA"), glow)
    draw_img.paste(bg, (x0, y0))

    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, ground = w/2 - 24, h - 84
    def proj(p):
        x, y, z = rot3(p, 4, yaw, 0)
        return (cx + x*scale, ground - y*scale, z)
    # ground shadow
    d.ellipse([cx-1.7*scale, ground-14, cx+1.7*scale, ground+16],
              fill=(0, 0, 0, 110))
    drawables = []
    for part in unit["parts"]:
        if part["shape"] == "ball":
            c = proj(part["pos"])
            drawables.append((c[2]-0.3, "ball", part, c))
        else:
            for f in part_faces(part):
                pts = [proj(v) for v in f]
                depth = sum(q[2] for q in pts)/len(pts)
                drawables.append((depth, "poly", (part, f), pts))
    # aura (transparent) first, then opaque, painter by depth
    for want_alpha in (True, False):
        for depth, kind, data, pts in sorted(drawables, key=lambda t: t[0]):
            part = data if kind == "ball" else data[0]
            if (part["alpha"] < 1.0) != want_alpha:
                continue
            col = hex_rgb(part["color"])
            alpha = int(255*part["alpha"])
            if kind == "ball":
                rx = part["size"][0]/2*scale; ry = part["size"][1]/2*scale
                c = pts
                d.ellipse([c[0]-rx, c[1]-ry, c[0]+rx, c[1]+ry],
                          fill=col+(alpha,), outline=(20,14,30,alpha), width=2)
                if not part["name"].startswith("hair_cap"):
                    d.ellipse([c[0]-rx*0.55, c[1]-ry*0.75, c[0]-rx*0.05, c[1]-ry*0.3],
                              fill=tuple(min(255, int(v*1.35)+30) for v in col)+(alpha,))
            else:
                f = data[1]
                fill = face_shade(f, part["color"], part["neon"]) + (alpha,)
                d.polygon([(q[0], q[1]) for q in pts], fill=fill,
                          outline=(18, 12, 28, 190) if alpha > 240 else None)
    draw_img.alpha_composite(layer, (x0, y0))
    d = ImageDraw.Draw(draw_img)
    d.rounded_rectangle([x0+3, y0+3, x1-4, y1-4], radius=18,
                        outline=hex_rgb(unit["banner"]), width=5)
    try:
        f_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
    except OSError:
        f_big = f_small = ImageFont.load_default()
    label = f"{unit['rarity'].upper()}  " + "★"*unit["stars"]
    tw = d.textlength(label, font=f_small)
    d.rounded_rectangle([x0+16, y0+14, x0+36+tw, y0+52], radius=10,
                        fill=hex_rgb(unit["banner"]))
    d.text((x0+26, y0+20), label, font=f_small, fill=(255, 255, 255))
    name = f"{unit['name']}  [{unit['title']}]"
    tw = d.textlength(name, font=f_big)
    d.text(((x0+x1-tw)/2, y1-58), name, font=f_big, fill=(255, 255, 255),
           stroke_width=2, stroke_fill=(10, 6, 20))

def metrics(units):
    out = {}
    for u in units:
        xs = [p["pos"][0] for p in u["parts"]]
        ys = [p["pos"][1] + p["size"][1]/2 for p in u["parts"]
              if not p["name"].startswith("aura") and p["name"] != "halo"]
        hair = [p for p in u["parts"] if p["name"].startswith("hair")]
        hair_w = (max(p["pos"][0]+p["size"][0]/2 for p in hair)
                  - min(p["pos"][0]-p["size"][0]/2 for p in hair))
        out[u["id"]] = dict(rarity=u["rarity"], parts=len(u["parts"]),
                            height_studs=round(max(ys), 2),
                            hair_width_studs=round(hair_w, 2),
                            head_share=round(1.42/max(ys), 3),
                            aura_tier=u["aura_tier"],
                            neon_parts=sum(1 for p in u["parts"] if p["neon"]))
    return out

# ---------------------------------------------------------------- luau
def emit_luau(units, path):
    lines = [
        "--!strict",
        "-- td_unit_forge.luau — GENERATED by examples/td_unit_forge.py.",
        "-- Identical part tables to the proof renderer: what you see in",
        "-- output/td_units_proof.png is the geometry built here.",
        "-- Chibi TD shell (head 1.5, hair >=2.1 wide) welded to an R6",
        "-- HumanoidRootPart; scale the whole model for placement size.",
        "-- Original characters only. Not Studio-tested by the generator.",
        "",
        "export type ForgePart = { shape: string, size: {number},",
        "\tpos: {number}, rot: {number}, color: string, neon: boolean,",
        "\talpha: number, name: string }",
        "",
        "local Units: {[string]: {rarity: string, parts: {ForgePart}}} = {",
    ]
    for u in units:
        lines.append(f'\t{u["id"]} = {{ rarity = "{u["rarity"]}", parts = {{')
        for p in u["parts"]:
            fmt = lambda v: ", ".join(f"{x:.3f}" for x in v)
            lines.append(
                f'\t\t{{ shape = "{p["shape"]}", size = {{{fmt(p["size"])}}}, '
                f'pos = {{{fmt(p["pos"])}}}, rot = {{{fmt(p["rot"])}}}, '
                f'color = "{p["color"]}", neon = {str(p["neon"]).lower()}, '
                f'alpha = {p["alpha"]:.2f}, name = "{p["name"]}" }},')
        lines.append("\t} },")
    lines += [
        "}",
        "",
        "local SHAPE = { ball = Enum.PartType.Ball, cyl = Enum.PartType.Cylinder }",
        "",
        "local function build(unitId: string, root: BasePart): Model",
        "\tlocal unit = assert(Units[unitId], \"unknown unit \" .. unitId)",
        "\tlocal model = Instance.new(\"Model\")",
        "\tmodel.Name = unitId",
        "\tfor _, spec in unit.parts do",
        "\t\tlocal part: BasePart",
        "\t\tif spec.shape == \"wedge\" then",
        "\t\t\tpart = Instance.new(\"WedgePart\")",
        "\t\telseif spec.shape == \"corner\" then",
        "\t\t\tpart = Instance.new(\"CornerWedgePart\")",
        "\t\telse",
        "\t\t\tlocal p = Instance.new(\"Part\")",
        "\t\t\tp.Shape = SHAPE[spec.shape] or Enum.PartType.Block",
        "\t\t\tpart = p",
        "\t\tend",
        "\t\tpart.Name = spec.name",
        "\t\tpart.Size = Vector3.new(spec.size[1], spec.size[2], spec.size[3])",
        "\t\tpart.Color = Color3.fromHex(spec.color)",
        "\t\tpart.Material = if spec.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic",
        "\t\tpart.Transparency = 1 - spec.alpha",
        "\t\tpart.Anchored = false",
        "\t\tpart.CanCollide = false",
        "\t\tpart.CanQuery = false",
        "\t\tpart.Massless = true",
        "\t\tpart.CastShadow = spec.alpha > 0.9",
        "\t\t-- ground origin: root centre sits 3 studs above unit feet",
        "\t\tpart.CFrame = root.CFrame * CFrame.new(spec.pos[1], spec.pos[2] - 3, -spec.pos[3])",
        "\t\t\t* CFrame.Angles(math.rad(-spec.rot[1]), math.rad(-spec.rot[2]), math.rad(spec.rot[3]))",
        "\t\tpart.Parent = model",
        "\t\tlocal weld = Instance.new(\"WeldConstraint\")",
        "\t\tweld.Part0 = root",
        "\t\tweld.Part1 = part",
        "\t\tweld.Parent = part",
        "\tend",
        "\tmodel.PrimaryPart = root",
        "\treturn model",
        "end",
        "",
        "return { Units = Units, build = build }",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")

def main():
    OUT.mkdir(exist_ok=True)
    units = build_units()
    sheet = Image.new("RGBA", (1740, 1380), (12, 10, 22, 255))
    for i, u in enumerate(units):
        col, row = i % 3, i // 3
        render_unit(sheet, u, (col*580+10, row*690+10, col*580+570, row*690+680))
    sheet.convert("RGB").save(OUT / "td_units_proof.png")
    hero = Image.new("RGBA", (760, 940), (12, 10, 22, 255))
    render_unit(hero, units[3], (10, 10, 750, 930), scale=118)
    hero.convert("RGB").save(OUT / "td_unit_hero.png")
    m = metrics(units)
    (OUT / "td_units_metrics.json").write_text(json.dumps(m, indent=2))
    emit_luau(units, HERE / "td_unit_forge.luau")
    for k, v in m.items():
        print(k, v)
    print("wrote td_units_proof.png, td_unit_hero.png, td_units_metrics.json, td_unit_forge.luau")

if __name__ == "__main__":
    main()
