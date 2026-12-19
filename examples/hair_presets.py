"""Showcase presets shared by prep_body_tex.py and render_hair_blender.py."""

PRESETS = {
    # tag: style, hair base, accent, skin, outfit file stem or None, face
    "hero_spiky": dict(style="spiky", base="#3B63B8", accent="#9FD8F0",
                       skin="#E8B48C", outfit="ember_ronin", face="determined"),
    "enemy_mane": dict(style="wild_mane", base="#5A4A66", accent="#B03A48",
                       skin="#9A8B7A", outfit="hollow_grunt", face="menacing"),
    "long_straight": dict(style="long_straight", base="#A9C6E4", accent="#7FC8BC",
                          skin="#F2D5C4", outfit="frost_academy", face="sleepy"),
    "twin_tails": dict(style="twin_tails", base="#D2486A", accent="#2E8E86",
                       skin="#F7D7B5", outfit="tidepool_gardener", face="happy"),
    "ponytail": dict(style="ponytail", base="#6A4FB0", accent="#F2C14E",
                     skin="#E8B48C", outfit="solar_guardian", face="determined"),
    "bob": dict(style="bob", base="#2E8E86", accent="#D9A441",
                skin="#C68863", outfit="tidepool_gardener", face="neutral"),
    "messy": dict(style="messy", base="#8A5A3A", accent="#C8553D",
                  skin="#F5C99B", outfit="ember_ronin", face="smirk"),
}


import colorsys


def hex_rgb(v):
    v = v.lstrip("#")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def cel_palette(base_hex, accent_hex):
    """Mirror of Hair.celPalette in hair_recipes.luau (same as
    render_r6_proof.cel_palette) — keep in sync."""
    r, g, b = (c / 255 for c in hex_rgb(base_hex))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def hsv(hh, ss, vv):
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1, max(0, min(1, ss)), max(0, min(1, vv)))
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
