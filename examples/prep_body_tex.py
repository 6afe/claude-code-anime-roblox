#!/usr/bin/env python3
"""prep_body_tex.py — composite skin + pants + shirt templates into one
585x559 body texture per preset (what Roblox shows on an R6 body), for
render_hair_blender.py. Usage: python prep_body_tex.py <outdir/_tex> [tags]"""
import sys
from pathlib import Path
from PIL import Image
from hair_presets import PRESETS, hex_rgb

OUT = Path(__file__).resolve().parent / "output"


def main():
    tex = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "blender" / "_tex"
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(PRESETS)
    tex.mkdir(parents=True, exist_ok=True)
    for tag in only:
        p = PRESETS[tag]
        img = Image.new("RGBA", (585, 559), hex_rgb(p["skin"]) + (255,))
        for part in ("pants", "shirt"):
            f = OUT / f"{p['outfit']}_{part}.png"
            img.alpha_composite(Image.open(f).convert("RGBA"))
        img.save(tex / f"body_{tag}.png")
        print("tex", tag)


if __name__ == "__main__":
    main()
