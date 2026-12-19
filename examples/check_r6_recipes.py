#!/usr/bin/env python3
"""Machine-check the R6 recipe layer (round 6): layered hair metrics,
clothing generator outfits, animation archetypes/timing, VFX bridge
recipes, and engine/combat active-kind agreement.

These are the contracts a medium-effort session must not break:
- Hair: >= 8 styles, expanded part count 9-16, every part overlaps
  the head volume or another part's neighbourhood (no floating
  spikes), fringe bottom above the eye line (y=+0.18), total width
  <= 2.6 studs (placement-pad neighbours), cap present per style.
- Clothing: >= 4 outfits covering wrap/blazer/robe/apron, generated
  PNGs exist at 585x559, palette value gap >= 0.22 (the generator's
  own gate, asserted here so a warn cannot slip through).
- Animation: 5 archetypes present, per-unit timing options wired,
  LOD + reduced-motion markers, roster attack/contact sane.
- VFX bridge: one recipe per roster unit, peak caps by rarity,
  telegraph protection + pool cap markers, kit signatures named.
- Actives: every combat Actives kind is handled in the engine
  requestActive switch (a kind with no handler = dead button).

Exit 0 = all contracts hold. Studio screenshots remain the visual
gate; this catches structural drift before that.
"""

import colorsys
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems: list[str] = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


# ------------------------------------------------------------------ hair
# v2 gates read the proof renderer's MEASURED metrics (it parses the
# same Luau table Studio welds) instead of re-deriving geometry here.
import json
hair = read("hair_recipes.luau")
for marker in ("celPalette", "QUALITY_LAYER", "wild_mane", "hooded",
               "FringeGroove", "FringeShadow", "CastShadow = spec.Layer == 1",
               "CornerWedgePart", "piecesOf", "seedUnit", "SEED_OFFSET"):
    check(marker in hair, f"hair_recipes.luau missing v2 marker {marker}")
metrics_path = HERE / "output" / "hair_metrics.json"
check(metrics_path.exists(),
      "missing output/hair_metrics.json (run render_r6_proof.py)")
styles = json.loads(metrics_path.read_text()) if metrics_path.exists() else {}
check(len(styles) >= 10, f"hair styles {sorted(styles)}, expected >= 10")
for style, m in styles.items():
    check(20 <= m["parts_td"] <= 30,
          f"{style}: td parts {m['parts_td']} outside 20-30 (layered strands)")
    check(m["parts_low"] <= 14,
          f"{style}: low parts {m['parts_low']} > 14 (mass-enemy budget)")
    check(m["parts_hero"] >= m["parts_td"],
          f"{style}: hero parts {m['parts_hero']} < td {m['parts_td']}")
    check(m["width_studs"] <= 2.65,
          f"{style}: width {m['width_studs']} > 2.65 (neighbour collision)")
    check(m["top_studs"] <= 1.75, f"{style}: top {m['top_studs']} > 1.75")
    check(m["bottom_studs"] >= -2.0,
          f"{style}: bottom {m['bottom_studs']} below hip line -2.0")
    check(m["overlap_components"] == 1,
          f"{style}: {m['overlap_components']} overlap components (floating)")
    check(len(m["roles_td"]) >= 4,
          f"{style}: cel roles {m['roles_td']} < 4 (flat hair)")
    check("Highlight" in m["roles_td"] and "Deep" in m["roles_td"],
          f"{style}: missing Highlight/Deep cel role {m['roles_td']}")
    if style != "hooded":
        check(m["fringe_strands"] >= 3,
              f"{style}: fringe strands {m['fringe_strands']} < 3 (slab fringe)")
        check(m["fringe_bottom_min"] >= 0.10,
              f"{style}: fringe bottom {m['fringe_bottom_min']} covers eyes")
    if style not in ("bob", "hooded"):  # bob is blunt on purpose
        check(m["fringe_taper"] is not None and m["fringe_taper"] <= 0.35,
              f"{style}: fringe taper {m['fringe_taper']} (slab bottom ~1.0)")
        check(m["corner_pieces_td"] >= 8,
              f"{style}: corner pieces {m['corner_pieces_td']} < 8")
        check(m["fringe_stagger_std"] >= 0.015,
              f"{style}: fringe stagger {m['fringe_stagger_std']} (flat edge)")
    print(f"hair {style:14s} low={m['parts_low']:2d} td={m['parts_td']:2d} "
          f"hero={m['parts_hero']:2d} width={m['width_studs']:.2f} "
          f"fringe={m['fringe_strands']}")
# v3 anti-slab vocabulary: fringe is Lock (CornerWedge point), caps are
# Cap domes. A Wedge/Block fringe or Block cap is the shipped failure.
check(hair.count(', "Cap",') >= 10, "cap dome missing on some style")
check(hair.count('"Lock"') >= 40, "Lock vocabulary regressed")
check(not re.search(r'p\("Fringe\w*", "Wedge"', hair),
      "fringe authored as Wedge (front rectangle = slab)")
check(not re.search(r'p\("(?:Cap|HoodCap)", "Block"', hair),
      "cap authored as Block (flat helmet)")
check((HERE / "output" / "hair_proof.png").exists(),
      "missing output/hair_proof.png (run render_r6_proof.py)")

# ----------------------------------------------------------------- faces
faces_py = read("generate_faces.py")
for expr in ("neutral", "happy", "angry", "determined", "hurt",
             "surprised", "smirk", "sleepy", "menacing"):
    check(f'"{expr}"' in faces_py, f"generate_faces.py missing {expr}")
    png = HERE / "output" / f"face_{expr}.png"
    check(png.exists(), f"missing {png} (run generate_faces.py)")
    if png.exists():
        data = png.read_bytes()[:24]
        w, h = struct.unpack(">II", data[16:24])
        check((w, h) == (512, 512), f"face_{expr}.png is {w}x{h}")
print("faces: 9 expressions at 512x512")

# ------------------------------------------------------------ enemy heads
waves = read("td_enemy_waves.luau")
enemy_heads = re.findall(
    r'hairStyle = "(\w+)", hairQuality = "(\w+)", face = "(\w+)"', waves)
check(len(enemy_heads) >= 13,
      f"enemy head specs {len(enemy_heads)}, expected >= 13")
for hs, hq, fc in enemy_heads:
    check(hs in styles, f"enemy hairStyle {hs} not a hair recipe")
    check(hq in ("low", "td"), f"enemy hairQuality {hq} invalid")
print(f"enemy heads: {len(enemy_heads)} buildable hair/face specs")

# -------------------------------------------------------------- clothing
clothing = read("generate_clothing.py")
outfits = re.findall(r'"name": "(\w+)", "style": "(\w+)"', clothing)
outfits += re.findall(r'"name": "(\w+)",\s*\n\s*"style": "(\w+)"', clothing)
outfits = list(dict.fromkeys(outfits))
check(len(outfits) >= 6, f"outfits parsed {outfits}, expected >= 6")
check({s for _, s in outfits} >= {"wrap", "blazer", "robe", "apron",
                                  "torn", "armor"},
      f"clothing styles {sorted({s for _, s in outfits})} missing torn/armor")
from PIL import Image
for name, style in outfits:
    spec = re.search(rf'"name": "{name}",(.*?)(?=\n    \}})',
                     clothing, re.S).group(1)
    base = re.search(r'"shirt_base": "(#[0-9A-Fa-f]{6})"', spec).group(1)
    trim = re.search(r'"shirt_trim": "(#[0-9A-Fa-f]{6})"', spec).group(1)
    skin = re.search(r'"skin": "(#[0-9A-Fa-f]{6})"', spec).group(1)

    def value(hexv):
        r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return colorsys.rgb_to_hsv(r, g, b)[2]

    gap = abs(value(base) - value(trim))
    check(gap >= 0.22, f"outfit {name}: palette value gap {gap:.2f} < 0.22")
    for kind in ("shirt", "pants"):
        png = HERE / "output" / f"{name}_{kind}.png"
        check(png.exists(), f"missing {png} (run generate_clothing.py)")
        if png.exists():
            data = png.read_bytes()[:24]
            w, h = struct.unpack(">II", data[16:24])
            check((w, h) == (585, 559), f"{name}_{kind}.png is {w}x{h}")
    # Skin-blend measured on actual torso-front pixels: fraction within
    # 0.08 value of skin must stay under half the torso (the cream
    # solar robe failed this before its vermilion side panels).
    shirt_png = HERE / "output" / f"{name}_shirt.png"
    if shirt_png.exists():
        im = Image.open(shirt_png).convert("RGBA").crop((231, 74, 359, 202))
        sv = value(skin)
        px = [q for q in im.getdata() if q[3] > 200]
        close = sum(1 for q in px
                    if abs(colorsys.rgb_to_hsv(q[0] / 255, q[1] / 255,
                                               q[2] / 255)[2] - sv) < 0.08)
        frac = close / max(1, len(px))
        check(frac < 0.50,
              f"outfit {name}: {frac:.2f} of torso within skin value (blends)")
        print(f"outfit {name:18s} style={style:7s} value-gap={gap:.2f} "
              f"skin-blend={frac:.2f}")
# ------------------------------------------------------------- animation
anim = read("td_animation_controller.luau")
for marker in ("AttackSeconds", "ContactSeconds", "Archetype",
               "setDistance", "ReducedMotion", "buildClips",
               "ARCHETYPE_DELTAS"):
    check(marker in anim, f"td_animation_controller.luau missing {marker}")
for archetype in ("melee", "archer", "caster", "support", "control"):
    check(re.search(rf"\n\t{archetype} = \{{", anim) is not None,
          f"animation archetype {archetype} missing")
roster = read("unit_roster.luau")
unit_ids = re.findall(r'\n\t\tid = "(\w+)",', roster)
for uid in unit_ids:
    block = re.search(rf'\tid = "{uid}",(.*?)(?=\n\t\{{\n\t\tid = "|\Z)', roster, re.S).group(1)
    atk = float(re.search(r"attackSeconds = ([\d.]+)", block).group(1))
    contact = float(re.search(r"contactSeconds = ([\d.]+)", block).group(1))
    check(0.08 <= contact < atk <= 1.6,
          f"{uid}: attack/contact {atk}/{contact} outside controller clamp band")
print(f"animation: 5 archetypes, per-unit timing for {len(unit_ids)} units")

# ------------------------------------------------------------------- vfx
bridge = read("td_vfx_bridge.luau")
rarity = {}
for uid in unit_ids:
    block = re.search(rf'\tid = "{uid}",(.*?)(?=\n\t\{{\n\t\tid = "|\Z)', roster, re.S).group(1)
    rarity[uid] = re.search(r'rarity = "(\w+)"', block).group(1)
PEAK_CAPS = {"Common": 18, "Rare": 26, "Epic": 40,
             "Legendary": 55, "Mythic": 70, "Secret": 40}
recipes = {}
for uid, color, peak in re.findall(
        r'\n\t(\w+) = \{ color = "(#[0-9A-Fa-f]{6})", peak = (\d+),', bridge):
    recipes[uid] = (color, int(peak))
check(set(recipes) == set(unit_ids),
      f"vfx recipes {sorted(recipes)} != roster {sorted(unit_ids)}")
worst = {}
for uid, (color, peak) in recipes.items():
    cap = PEAK_CAPS[rarity[uid]]
    check(peak <= cap, f"{uid} ({rarity[uid]}): vfx peak {peak} > cap {cap}")
    worst[rarity[uid]] = max(worst.get(rarity[uid], 0), peak)
for marker in ("bossTelegraph", "MAX_POOL", "reducedMotion",
               "BudgetGovernor", "hitFlash", "AuraSystem",
               "isTelegraph", "shapeOnly"):
    check(marker in bridge, f"td_vfx_bridge.luau missing {marker}")
print(f"vfx: {len(recipes)} recipes, worst peak by rarity {worst}")

# ----------------------------------------------- v1.11 hair clump meshes
sys.path.insert(0, str(HERE))
import hair_clumps as hc  # noqa: E402

CLUMP_STYLES = ("spiky", "wild_mane", "messy", "long_straight",
                "twin_tails", "ponytail", "bob")
for st in CLUMP_STYLES:
    for lod, cap in (("hero", 3400), ("td", 2600), ("low", 2000)):
        m = hc.metrics(hc.build_style(st, lod))
        check(m["tris"] <= cap, f"clump hair {st}/{lod}: {m['tris']} tris > {cap}")
        check(m["head_penetration_verts"] == 0,
              f"clump hair {st}/{lod}: {m['head_penetration_verts']} verts inside head")
        check(m["eye_zone_verts"] == 0,
              f"clump hair {st}/{lod}: {m['eye_zone_verts']} verts in eye zone")
        check(m["width_studs"] <= 3.3, f"clump hair {st}/{lod}: width {m['width_studs']}")
        check(m["clumps"] >= 10, f"clump hair {st}/{lod}: only {m['clumps']} clumps")
        check(m["role_share"].get("Base", 0) + m["role_share"].get("Highlight", 0) >= 0.25,
              f"clump hair {st}/{lod}: lit/base share too low (muddy)")
print(f"hair meshes: {len(CLUMP_STYLES)} styles x 3 LODs within tri/fit/eye gates")

# --------------------------------------------------------------- actives
combat = read("td_combat_data.luau")
engine = read("td_match_engine.luau")
kinds = set(re.findall(r'kind = "(\w+)"', combat.split("local Actives")[1]
                       .split("local Evolutions")[0]))
for kind in kinds:
    check(f'kind == "{kind}"' in engine,
          f"active kind {kind} has no engine handler (dead button)")
for marker in ("requestActive", "removePlayer", "pendingSpawns",
               "_payWaveBonus", "phase_wraith", "bossSplit"):
    check(marker in engine, f"td_match_engine.luau missing {marker}")
print(f"actives: {len(kinds)} kinds all handled by engine")

print()
if problems:
    print(f"FAIL {len(problems)} problem(s):")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK: hair geometry, clothing outfits/PNGs, animation archetypes, "
      "VFX recipes/caps and active-kind handlers all hold.")
