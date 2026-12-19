"""
generate_palette.py — generate an anime R6 unit palette from first
principles: one base hue + a harmony rule + a value plan, with seeded
variation. No asset libraries, no eyeballed hex codes.

Implements the math in skills/character-design-systems (section 3):
hue harmony offsets, 60-30-10 area plan, value-gap readability checks
(hair vs outfit >= 0.25, outfit vs skin >= 0.30), cel-shading derived
colors (cool-shifted shadow, lifted highlight), and rarity discipline
(gold/emissive accent reserved for epic+).

Usage:
    python3 generate_palette.py                 # defaults below
    python3 generate_palette.py --hue 195 --harmony complementary \
        --rarity legendary --seed 42 --name frost_mage

Writes output/<name>_palette.json and prints hex codes ready to paste
into a clothing spec (see generate_clothing.py) or a Luau unit config.
Standard library only.
"""

import argparse
import colorsys
import json
import random
from pathlib import Path

HARMONIES = {
    "analogous": [0, 30, -30],
    "complementary": [0, 180],
    "split-complementary": [0, 150, 210],
    "triadic": [0, 120, 240],
    "monochrome-accent": [0, 180],  # accent used at 10% only
}

RARITY_SATURATION_CAP = {
    "common": 0.55, "rare": 0.70, "epic": 0.85,
    "legendary": 0.95, "mythic": 1.0,
}


def hsv_hex(h_deg: float, s: float, v: float) -> str:
    r, g, b = colorsys.hsv_to_rgb((h_deg % 360) / 360, min(max(s, 0), 1),
                                  min(max(v, 0), 1))
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255),
                                        round(b * 255))


def shade(h: float, s: float, v: float) -> str:
    """Cel shadow: darker, slightly more saturated, hue cooled toward blue."""
    return hsv_hex(h + 12, min(s * 1.15, 1), v * 0.72)


def highlight(h: float, s: float, v: float) -> str:
    return hsv_hex(h, s * 0.8, min(v * 1.15, 1))


def generate(base_hue: float, harmony: str, rarity: str, seed: int) -> dict:
    rng = random.Random(seed)
    offsets = HARMONIES[harmony]
    cap = RARITY_SATURATION_CAP[rarity]
    # Seeded jitter: same element family, distinct character.
    hue = (base_hue + rng.uniform(-10, 10)) % 360
    # Accent takes the harmony's pop offset (first non-zero); the 30%
    # support role stays an analogous neighbor so it never fights the
    # dominant color across a third of the character.
    accent_hue = (hue + offsets[1]) % 360
    support_hue = (hue + 25) % 360

    # Value plan: outfit mid-dark, hair clearly separated, skin light,
    # accent extreme. Gaps enforced numerically below.
    outfit_v = rng.uniform(0.28, 0.42)
    hair_v = outfit_v + rng.choice([-1, 1]) * rng.uniform(0.30, 0.45)
    hair_v = min(max(hair_v, 0.12), 0.95)
    if abs(hair_v - outfit_v) < 0.25:  # clamp may have shrunk the gap
        hair_v = min(outfit_v + 0.30, 0.95)
    skin = (rng.uniform(22, 32), rng.uniform(0.30, 0.45), rng.uniform(0.85, 0.95))

    roles = {
        # role: (hue, saturation, value) — 60-30-10 by area
        "outfit_base": (hue, min(0.55, cap), outfit_v),
        "outfit_support": (support_hue, min(0.45, cap), outfit_v + 0.22),
        "hair": (hue + rng.uniform(-15, 15), min(0.65, cap), hair_v),
        "accent_trim": (accent_hue, min(0.95, cap + 0.1), 0.95),
        "skin": skin,
        "blush": (350, min(skin[1] + 0.25, 0.8), skin[2]),
    }
    if rarity in ("epic", "legendary", "mythic"):
        roles["gold_trim"] = (45, 0.75, 0.95)  # rarity currency: epic+ only

    palette = {}
    for role, (h, s, v) in roles.items():
        palette[role] = {
            "hex": hsv_hex(h, s, v),
            "shade": shade(h, s, v),
            "highlight": highlight(h, s, v),
            "hsv": [round(h % 360, 1), round(s, 3), round(v, 3)],
        }

    gaps = {
        "hair_vs_outfit": round(abs(hair_v - outfit_v), 3),
        "outfit_vs_skin": round(abs(skin[2] - outfit_v), 3),
    }
    assert gaps["hair_vs_outfit"] >= 0.25, gaps
    assert gaps["outfit_vs_skin"] >= 0.30, gaps
    return {"base_hue": round(hue, 1), "harmony": harmony,
            "rarity": rarity, "seed": seed, "value_gaps": gaps,
            "palette": palette}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--hue", type=float, default=258,
                    help="base/element hue in degrees (fire 15, ice 195, shadow 265)")
    ap.add_argument("--harmony", choices=sorted(HARMONIES),
                    default="split-complementary")
    ap.add_argument("--rarity", choices=sorted(RARITY_SATURATION_CAP),
                    default="legendary")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--name", default="sleepy_star_mage")
    args = ap.parse_args()

    result = generate(args.hue, args.harmony, args.rarity, args.seed)
    out = Path(__file__).parent / "output" / f"{args.name}_palette.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"name": args.name, **result}, indent=2) + "\n")

    print(f"{args.name}: hue {result['base_hue']} {args.harmony} "
          f"{args.rarity} seed {args.seed}")
    for role, c in result["palette"].items():
        print(f"  {role:15s} {c['hex']}  shade {c['shade']}  "
              f"highlight {c['highlight']}")
    print(f"  value gaps: {result['value_gaps']} (need >=0.25 / >=0.30) OK")
    print(f"  wrote {out}")


if __name__ == "__main__":
    main()
