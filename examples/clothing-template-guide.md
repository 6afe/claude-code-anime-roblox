# Roblox classic clothing template guide (585 × 559)

Classic shirts/pants use a fixed **585×559 px** template that wraps
around the blocky torso/arms (shirt) or legs/hips (pants). Download the
official template from Creator Hub (Creations → Development Items →
Shirts/Pants → template link) and paint on a copy — never resize it.

> Coordinates below are approximate regions to plan your design.
> Always verify against the official template overlay before uploading;
> a few pixels of drift = visible seams in game.

## Shirt layout (regions)

| Region | Approx. area | Notes |
|---|---|---|
| Torso front | center block | Main design: chest emblem, jacket opening, buttons |
| Torso back | block right of front | Back print, coat tails hint, wings emblem |
| Torso left/right sides | narrow strips flanking front/back | Seams: keep patterns continuous across the edge |
| Torso top/bottom | thin strips above/below front | Collar/shoulder line, hem |
| Right arm (all 4 sides) | left cluster of rectangles | Sleeve design; outer side most visible |
| Left arm (all 4 sides) | right cluster of rectangles | Mirror the right arm unless asymmetric by design |

## Pants layout (regions)

| Region | Approx. area | Notes |
|---|---|---|
| Hip front/back/sides | top center blocks | Belt, waistband, skirt/shorts hem line |
| Right leg (all 4 sides) | left cluster | Pants leg, boots top, knee details |
| Left leg (all 4 sides) | right cluster | Mirror unless asymmetric |

## Design rules that save you

1. **Paint seams first.** Draw a test grid/numbered template, upload to a
   private test place (or apply to a dummy in Studio), screenshot every
   side, and learn exactly where edges land on *your* rig (R6 vs R15
   stretch slightly differently).
2. **Keep critical detail off edges.** Faces, emblems, text: center of
   torso front. Edge pixels wrap and distort.
3. **Transparency:** classic clothing supports transparency (skin shows
   through) — great for open jackets, torn sleeves, sheer layers.
   Fully transparent shirts/pants get moderated; keep real coverage.
4. **Anime shading on texture:** paint cel shading directly — flat base,
   one shadow tone under collar/arms/hem, thin highlight lines on folds.
   Roblox lighting will not create anime shading for you.
5. **Resolution honesty:** 585×559 is small. Bold shapes and 2–3 tones
   read better than fine detail, especially at tower-defense camera
   distance. Test zoomed out, not just in the editor.
6. **Color check in Studio:** lighting (Future/ShadowMap) shifts colors;
   check under your game's Lighting settings, day and night.
7. **Sets:** design shirt + pants together on one canvas side by side so
   the waistline, belt, and coat hem align across both templates.

## Applying to a unit/NPC (Luau)

```lua
local shirt = Instance.new("Shirt")
shirt.ShirtTemplate = "rbxassetid://YOUR_SHIRT_ID"
shirt.Parent = unitModel

local pants = Instance.new("Pants")
pants.PantsTemplate = "rbxassetid://YOUR_PANTS_ID"
pants.Parent = unitModel
```

For player outfits use `HumanoidDescription` (`Shirt`, `Pants`,
`GraphicTShirt` fields) and `Humanoid:ApplyDescription`.

## IP rule (non-negotiable)

Design **original** outfits inspired by genre archetypes (school
uniform, ronin coat, mage robe). Do not copy a specific copyrighted
anime character's costume, emblem, or logo — Roblox moderation removes
infringing items and repeat offenses risk account action. Original
designs also age better: they can become *your* game's identity.

## Generator styles and worked outfits (round 5)

`generate_clothing.py` now covers four original styles: wrap, blazer,
robe and apron. Worked 585×559 outfits are `ember_ronin`,
`frost_academy`, `solar_guardian` (robe: repainted front, vertical
centre trim, long hem band wrapping every face) and
`tidepool_gardener` (apron: pale rectangular panel, shoulder straps,
pocket/stitching and crossed back straps). `check_r6_recipes.py`
asserts all four styles, generated PNG dimensions and palette value
gap ≥0.22. The solar robe's cream base is close in value to skin; its
dark trim column, collar and hem are deliberate mitigation, but hands
against sleeves still need a Studio check.
