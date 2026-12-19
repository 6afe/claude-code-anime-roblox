#!/usr/bin/env python3
"""make_sheet.py — compose Blender renders into a proof sheet
(front/side/back/head34 + TD-distance thumb). Usage:
  python make_sheet.py <renders_dir> <out.png> tag[,tag...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

BG = (38, 44, 56, 255)
GREEN = (106, 160, 90, 255)


def sheet(rdir, tags, out, views=("front", "side", "back", "head34")):
    rdir = Path(rdir)
    rows = []
    for tag in tags:
        ims = [Image.open(rdir / f"{tag}_{v}.png").convert("RGBA") for v in views]
        rows.append((tag, ims))
    cw = [max(r[1][i].width for r in rows) for i in range(len(views))]
    h = max(im.height for r in rows for im in r[1])
    thumb_w = 150
    W = sum(cw) + thumb_w + 20
    H = (h + 28) * len(rows)
    S = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(S)
    for ri, (tag, ims) in enumerate(rows):
        y = ri * (h + 28)
        d.text((8, y + 6), tag, fill=(235, 235, 240, 255))
        x = 0
        for i, im in enumerate(ims):
            S.alpha_composite(im, (x + (cw[i] - im.width) // 2, y + 28))
            x += cw[i]
        # TD distance thumb: whole figure at ~72px tall on map green
        fr = ims[0]
        t = fr.resize((int(fr.width * 150 / fr.height), 150), Image.LANCZOS)
        tb = Image.new("RGBA", (thumb_w - 10, 170), GREEN)
        tb.alpha_composite(t, ((tb.width - t.width) // 2, 10))
        S.alpha_composite(tb, (x + 5, y + 40))
        d.text((x + 8, y + 214), "TD dist", fill=(235, 235, 240, 255))
    S.convert("RGB").save(out)
    return out


if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[3].split(","), sys.argv[2])
    print("wrote", sys.argv[2])
