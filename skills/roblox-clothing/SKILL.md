---
name: roblox-clothing
description: Design and apply Roblox classic clothing (585x559 shirt/pants templates) and t-shirt decals for original anime-inspired R6 characters and tower-defense units, including template layout, seams, transparency, hand-painted anime shading, outfit sets by archetype/rarity, and Luau application via HumanoidDescription. Use when creating shirts, pants, t-shirts, NPC/unit outfits (layered clothing is R15-only, not for R6 units), or UGC clothing for Roblox, or when debugging seams, stretching, transparency, or moderation/IP issues.
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.12.0 contract governs when older examples conflict. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# Roblox Clothing — Classic Templates for R6

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Templates | 585x559 classic shirt/pants |
| IP | no logos/emblems/franchise outfits, checked first |
| Seams | bands at identical y across faces, critical detail off seams |
| Shading | 2-tone cel shapes painted in, no photo textures |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Run IP/legal check
2. [ ] Choose clothing types
3. [ ] Lay out classic template regions
4. [ ] Follow image-editor workflow
5. [ ] Apply seam/alignment tricks + verify joins
6. [ ] Apply transparency rules deliberately
7. [ ] Paint anime shading
8. [ ] Handle 3D pieces as welded accessories on R6
9. [ ] Complete checklist + upload/owner/IDs

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: 3D-piece row only for classic-only budget, reason stated. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Seam mismatch, copied emblem/logo, wrong template size, or wrong publish owner = FAIL; unrecorded asset IDs = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Expert workflow for original anime-inspired clothing on the classic R6
rig and tower-defense unit NPCs. Classic 2D clothing is THE R6 outfit
system: cheap, performant, perfect for dozens of units. Layered clothing
is R15-only and does not apply to R6 units (see §6 note).

---

## ⚠️ LEGAL / IP — READ FIRST, NO EXCEPTIONS

> **Original designs only. Never copy copyrighted anime characters,
> costumes, emblems, logos, school crests, clan symbols, uniforms, or
> distinctive color/pattern combinations that identify a specific
> copyrighted character or franchise.**

- **Not allowed:** tracing/redrawing a known character's outfit, copying
  a village/organization emblem, a hero costume, a school uniform from a
  named series, character names/faces on a shirt, ripped textures, fan-art
  uploads presented as original UGC.
- **Allowed direction:** genre-inspired *archetypes* — e.g. "original
  flame swordsman in a red-black haori-style coat with invented flame
  trim", "original academy mage", "original mecha pilot suit". Invent
  your own emblems, trim patterns, palettes, and silhouettes. If a player
  can name the source series from the outfit alone, redesign it.
- **Roblox IP policy:** Roblox's Terms, Community Standards, and IP Policy
  prohibit infringing uploads. Rights holders submit takedowns; Roblox
  removes the asset and can warn, suspend, or terminate the account.
  Repeated infringement is a ban risk, and UGC program standing / payout
  eligibility can be lost. Marketplace (formerly Catalog) items are also
  moderated before/after sale.
- **Commercial use multiplies risk:** selling an infringing shirt for
  Robux, or using it in a monetized game, is worse than a private test.
  "It's free / it's fan art / everyone does it" is not a defence.
- **Check before upload:** reverse-image-search your design mentally —
  palette + emblem + hairstyle + accessory together. Change at least the
  emblem, pattern, and palette from any inspiration. Keep source files
  (`.psd`/`.xcf`/layers) as proof of original creation.
- **Fonts/art assets:** use only fonts/brushes/textures you are licensed
  to use commercially. Do not paste stock/anime screenshots into a template.
- This section is guidance, not legal advice. When in doubt, do not upload.

---

## 1. Clothing Types at a Glance

| Type | Asset | Canvas / form | Covers | Transparency | Cost/perf |
|---|---|---|---|---|---|
| Classic Shirt | Shirt template image | 585×559 PNG | Torso + both arms | Yes, shows body color/skin beneath | Cheapest; 1 texture |
| Classic Pants | Pants template image | 585×559 PNG | Torso bottom edge + both legs | Yes | Cheapest; 1 texture |
| T-Shirt | Decal image | Square-ish decal, front torso only | Front of torso only | Decal alpha | Cheap; logo/emblem only |
| Layered Clothing | 3D mesh + inner/outer cage | Mesh (`.fbx`/`.obj`) + texture | Any body region, wraps R15 | Material-dependent | Heavier; skinned mesh |
| Accessory (rigid) | Mesh + Attachment | Mesh + texture | Hat, back, shoulder, waist… | Material-dependent | Medium; 1 mesh |
| Body / skin tone | BodyColors / parts | — | Under transparent clothing | — | Free |

Rules of thumb:

- Units seen from a TD camera: **classic shirt + pants** reads best.
  Spend detail budget on silhouette (hair, coat accessory, weapon).
- Player avatars / hero units close to camera: add **1–2 layered pieces**
  (jacket, skirt, boots) over a classic base.
- T-shirt decal alone never makes an outfit — pair it with shirt/pants
  or use it only for an invented chest emblem.

## 2. Classic Template: 585×559 Layout

Both shirt and pants templates are **585×559 px**. Roblox maps fixed
rectangles of the image onto each body-part face. Coordinates below are
approximate (x, y from top-left, w×h) for the standard template — always
paint over an official blank template overlay on its own locked layer,
never from memory alone.

### 2.1 Shirt template regions

| Region | Approx. origin | Size | Notes |
|---|---|---|---|
| Torso FRONT | (231, 74) | 128×128 | Main design area; chest emblem here |
| Torso BACK | (427, 74) | 128×128 | Back emblem / coat tails print |
| Torso RIGHT side | (165, 74) | 64×128 | Narrow; keep pattern simple |
| Torso LEFT side | (361, 74) | 64×128 | Mirror of right unless asymmetric |
| Torso TOP | (231, 8) | 128×64 | Shoulders/neckline edge |
| Torso BOTTOM | (231, 204) | 128×64 | Waist hem; meets pants |
| Right arm faces L/back/R/front | x 19/85/151/217, y 355 | 64×128 each | Sleeve wraps around arm; bottom ~30px = hand zone |
| Right arm up / down caps | (217, 289) / (217, 485) | 64×64 each | Shoulder cap / palm underside |
| Left arm faces front/L/back/R | x 308/374/440/506, y 355 | 64×128 each | Mirror right arm, then vary |
| Left arm up / down caps | (308, 289) / (308, 485) | 64×64 each | Shoulder cap / palm underside |

Practical reading: torso cross at top (**y 8–268**), both limbs in the
lower half (**y 289–549**), same layout for shirt (arms) and pants
(legs). Paint *inside* the regions above; horizontal bands (collar,
belt, cuff, boot top) must share identical y across faces or seams
break at the wrap. `examples/generate_clothing.py` draws both templates
programmatically from a design spec using these exact regions.

### 2.2 Pants template regions

| Region | Approx. origin | Size | Notes |
|---|---|---|---|
| Torso regions (waistband/hips) | same as shirt | — | Belt/waistband; mostly hidden by shirt hem |
| Right leg faces L/back/R/front | x 19/85/151/217, y 355 | 64×128 each | Front = shin/thigh design; bottom ~34px = boot zone |
| Right leg up / down caps | (217, 289) / (217, 485) | 64×64 | Hip cap / shoe sole |
| Left leg faces front/L/back/R | x 308/374/440/506, y 355 | 64×128 each | Mirror, then add asymmetry |
| Left leg up / down caps | (308, 289) / (308, 485) | 64×64 | Hip cap / shoe sole |

- Legs occupy the **lower half (y 289–549)**; torso waistband the upper.
- Shoe/boot design goes on the **bottom 24–40 px of every leg face**
  plus the bottom cap (sole). Paint all four faces or the boot breaks
  at the side seam.

### 2.3 Orientation traps

- Front/back faces are **not mirrored** — text reads correctly on front,
  and must be drawn correctly (not flipped) on back.
- Side faces wrap: the right edge of FRONT meets the left edge of the
  RIGHT side, etc. Patterns crossing a seam must line up in *height*
  (same y) even if x jumps across the template.
- Arms: front face of arm aligns with torso front at the shoulder.
  A stripe around the sleeve = horizontal band at identical y on all
  four arm faces.
- R6 limbs are single slabs: the texture maps the whole arm/leg with
  no elbow/knee split. Hand zone = bottom ~30px of arm faces; boot
  zone = bottom ~34px of leg faces.

## 3. Image-Editor Workflow

1. Download/keep the **official blank template**; lock it as guide layer
   at 40% opacity on top, or use it as a clipping reference below.
2. Canvas exactly **585×559**, RGB, export PNG. Work at 2× (1170×1118)
   for cleaner lines if you wish, then downscale — but check 1× result,
   thin lines vanish.
3. Layer stack: `guide / shading / folds / pattern / base color /
   lineart / emblem`. One outfit = one file; duplicate for variants.
4. Block base colors per region → add pattern → lineart (2–3 px at 1×)
   → cel shading → highlights → emblem last.
5. **Seam test:** copy front's right 8 px column next to side's left
   edge mentally; better, upload to a private test place / use Studio
   with a dummy rig and rotate. Iterate in Studio, not by guessing.
6. Export PNG with alpha. No JPG (no transparency, compression artifacts).
7. Name files systematically: `unit_flame-swordsman_shirt_v3.png`,
   `..._pants_v3.png`. Keep layered sources — IP proof + easy recolors.

Tools: Photopea/Krita/GIMP/Photoshop/Affinity all fine. Use symmetry/
mirror tools for left-right arms and legs, then break symmetry manually.

## 4. Seams & Alignment Tricks

- **Bleed:** extend every color 2–4 px beyond region borders; Roblox
  sampling at edges otherwise shows transparent/skin hairlines.
- **Horizontal anchors:** belt line, hem, cuff stripe, boot top must sit
  at the *same y* on front/back/both sides. Use guides/rulers at those y.
- **Vertical continuity:** a coat opening down the front center = center
  line of FRONT; ensure back center seam pattern matches at top/bottom.
- **Shoulder join:** sleeve top cap color must match torso top edge
  color, or a hard shoulder line appears — use it deliberately as a
  pauldron/trim line.
- **Waist join:** shirt BOTTOM/hem vs pants waistband: overlap visually
  by making the shirt hem a belt/sash band, hiding the join entirely.
- **Avoid:** faces/text crossing seams, diagonal patterns wrapping the
  torso (they misalign), tiny text (<10 px tall unreadable in game).
- **Preview at game distance:** zoom the dummy to TD camera distance.
  If the archetype doesn't read in 1 second (palette + silhouette),
  simplify — contrast beats detail.

## 5. Transparency Rules

- Transparent pixels show the body part's color (skin/BodyColors) or
  the layer beneath. Use for: short sleeves, open coat over chest,
  ripped/torn effects, sheer scarves (semi-transparent ≈ 40–70% alpha).
- **Semi-transparency** renders, but sorting artifacts can occur over
  other transparent parts; test on the rig. Prefer opaque + darker
  color to fake sheer fabric on units.
- Fully transparent shirt + pants = naked-looking avatar → moderation
  risk even with skin-tone body. Always keep opaque coverage over
  torso/hips. Swimwear/underwear-style designs are high moderation risk.
- Alpha edges: paint with hard brushes; soft eraser halos show as pale
  fringes against dark backgrounds. Clean stray semi-transparent pixels
  (threshold alpha) before export.
- T-shirt decal: transparent background, emblem centered; decal sits
  *over* the shirt front — design it to complement, not duplicate.

## 6. Texture Creation: Anime Shading

Hand-painted cel style reads "anime" at Roblox scale:

| Element | Technique |
|---|---|
| Base | Flat saturated color; palette of 3–4 colors per outfit |
| Cel shadow | One darker, hue-shifted shade (toward blue/purple), hard edge, under arms, under belt, lower torso, inner legs |
| Second shadow | Only on hero/legendary; small, darkest tone at deepest folds |
| Highlight | Lighter tint band on shoulders, chest top, thigh front; hard edge |
| Folds | 2–4 tapered dark lines radiating from waist/armpit/knee; don't overdo |
| Gradients | Vertical gradient on coat tails/scarf = rarity flair; keep banded (3 steps) for cel look, not smooth airbrush |
| Lineart | Dark desaturated version of local color, not pure black; 2 px |
| Trim/emblem | Metallic gold/silver = flat light color + white spec dot; invented emblem only |
| Fabric cues | Seams = dashed darker line; buttons = 4 px dots in a column; zipper = center line + teeth ticks |

- Light direction: consistent top-front. Front lighter than back/sides
  by ~10% value so the unit pops from the path.
- Rarity by palette: common = muted 2 colors; rare = saturated + trim;
  epic = gradient + emblem; legendary/mythic = animated-look accents
  (painted glow runes) + layered pieces. See §8.
- Recolor variants: hue-shift base layers only, keep shading layers —
  instant shiny/event variants (see tower-defense skill).

## 7. Layered Clothing (3D)

- **What it is:** skinned mesh that wraps and deforms with R15 body
  parts, using an **inner cage** (hugs body) and **outer cage**
  (defines how other layered items/accessories fit over it).
- **AccessoryType** values for layered items include e.g. `Jacket`,
  `Shirt`, `Pants`, `Shorts`, `Skirt`, `Dress`, `Sweater`, `TShirt`,
  `LeftShoe`/`RightShoe`, `Hair` — set correctly or layering order and
  cage fitting break (jacket must sit over shirt).
- **Workflow:** model in Blender around an R15 dummy → sculpt/fit →
  create inner/outer cages (Roblox cage templates / auto-cage tools in
  Studio) → UV + texture → import via Studio Accessory Fitting Tool →
  test on multiple body scales/proportions (classic, slender, etc.).
- **Fitting rules:** no clipping at joints through idle/run/attack
  animations; leave clearance at armpits/hips; test with body scale
  0.9–1.1 and different torso/leg proportions if players will wear it.
- **Units:** layered pieces on every placed unit = many skinned meshes.
  Reserve for hero/legendary units or cap counts; classic clothing for
  mass units. Measure frame time with 30+ units placed.
- **Publishing:** layered UGC needs UGC program access, validation
  (mesh/cage checks, triangle limits), and moderation. Classic clothing
  upload is available more broadly but still moderated and may require
  Premium/verification/fees per current Roblox policy — check current
  Creator Hub docs before promising a release plan.

## 8. Outfit Sets by Archetype & Rarity

Design a *set* = shirt + pants + (t-shirt emblem) + hair/accessory +
weapon palette, coherent at a glance:

| Archetype (original) | Palette | Shirt cues | Pants cues |
|---|---|---|---|
| Flame swordsman | Red/black/gold | Open coat front, flame-trim hem (invented) | Black hakama-style wide legs, red sash belt |
| Frost mage | Ice blue/white/silver | High collar, snowflake-invented rune trim | White leggings, blue boots |
| Academy brawler | Navy/white/red tie | Blazer + tie painted on, crest = invented star | Plaid/striped trousers or skirt-print |
| Mecha pilot | White/orange/grey | Panel lines, chest core circle, number patch | Panelled legs, heavy boots |
| Shadow assassin | Purple/black/teal | Wrapped torso bands, hood shadow at neck | Wrapped legs, soft shoes |
| Holy healer | White/gold/mint | Robe front, gold trim, invented sun emblem | Long robe-print legs (hides leg split) |

Rarity ladder (visual only; stats in tower-defense skill):

| Rarity | Clothing treatment |
|---|---|
| Common | 2 flat colors, no emblem, classic only |
| Rare | + trim color, simple emblem, cel shading |
| Epic | + gradient, detailed emblem, 1 accessory |
| Legendary | + layered jacket/coat or skirt, glow-look runes |
| Mythic / Secret | Full layered set + unique silhouette + shiny variant palette |

Evolution visual jump: same archetype, palette deepens, trim becomes
gold, coat gains tails/cape accessory, emblem enlarges. Players must
recognize "same unit, stronger" instantly.

## 9. Applying Clothing in Luau

### 9.1 Shirt / Pants instances on an NPC rig

```lua
-- ServerScriptService / unit spawner (server-authoritative)
local function applyClassicClothing(rig: Model, shirtId: number, pantsId: number)
	local shirt = rig:FindFirstChildOfClass("Shirt") or Instance.new("Shirt")
	shirt.ShirtTemplate = "rbxassetid://" .. shirtId
	shirt.Parent = rig

	local pants = rig:FindFirstChildOfClass("Pants") or Instance.new("Pants")
	pants.PantsTemplate = "rbxassetid://" .. pantsId
	pants.Parent = rig
end
```

- Use asset IDs of clothing *you own / have rights to*. A template ID
  copied from another creator's item can break, be moderated, or infringe.
- Preload with `ContentProvider:PreloadAsync` before spawning waves of
  units to avoid grey/blank pop-in.

### 9.2 HumanoidDescription (full appearance)

```lua
local function applyDescription(rig: Model, desc: HumanoidDescription)
	local humanoid = rig:WaitForChild("Humanoid") :: Humanoid
	humanoid:ApplyDescription(desc) -- server: replicates to all clients
end

local desc = Instance.new("HumanoidDescription")
desc.Shirt = 0        -- classic shirt asset id (0 = none)
desc.Pants = 0        -- classic pants asset id
desc.GraphicTShirt = 0 -- t-shirt decal asset id
desc.HatAccessory = "" -- comma-separated accessory asset ids
desc.HairAccessory = ""
desc.BackAccessory = ""
desc.BodyTypeScale = 0
desc.ProportionScale = 0
-- desc.HeadColor / TorsoColor / LeftArmColor ... for skin under transparency
```

Notes:

- `ApplyDescription` on the server replicates; on a client it affects
  only local view — unit appearance must be server-applied.
- For player avatars use `Players:GetHumanoidDescriptionFromUserId`
  and modify a clone; never trust a client-sent description for units.
- Layered clothing via description: accessory IDs in the matching
  `*Accessory` fields with correct `AccessoryType` on the asset.
- Cache one `HumanoidDescription` per unit type/upgrade tier; clone it
  per spawn instead of rebuilding strings every placement.

### 9.3 Unit config carries clothing

```lua
export type UnitVisual = {
	shirtId: number, pantsId: number, graphicTShirtId: number?,
	hairAccessory: string?, backAccessory: string?,
	skinTone: Color3?,
}
-- visual = UnitConfig[unitId].visuals[upgradeTier] -- evolve = new visual
```

## 10. UGC Publishing & Moderation

- Upload via Creator Dashboard / Studio; each classic item is moderated
  (image review). Rejection reasons: IP infringement, inappropriate
  coverage, text violations, misleading thumbnails.
- Marketplace sale requires meeting current UGC eligibility, fees, and
  pricing rules; revenue share and upload fees change — verify in
  Creator Hub at publish time, don't hard-code old numbers in docs/code.
- Thumbnail/name/description are moderated too: no franchise names,
  character names, or keyword-stuffing ("anime ninja [series] outfit").
  Name it by your archetype: "Original Flame Swordsman Coat".
- Keep items in your own group/account that owns the game, so the game
  can use the assets reliably and takedown handling is centralized.
- If an item is taken down: remove it from the game/config immediately,
  replace asset IDs, do not re-upload a slightly tweaked infringing copy.

## 11. Pitfalls

- Painting without the guide overlay → misaligned faces, wasted upload.
- Soft brushes everywhere → muddy at 585×559, fringes on transparency.
- Detail at elbow/knee split or seam → torn design in animation.
- Pure-black lineart + pure-white highlights → harsh, cheap look.
- Copying a "reference" outfit 1:1 → IP takedown / ban (see top section).
- Using someone else's asset IDs in production → broken/infringing units.
- Layered clothing on 50 units → frame drops; profile before shipping.
- Forgetting back view: TD players see backs constantly. Design the back.
- Text on clothing: tiny, mirrored, or profane → unreadable/moderated.
- Not testing body scales: layered items clip on slender/bulky bodies.

## 12. Design-Quality Bar (Generator v1.2)

`examples/generate_clothing.py` now ships two worked outfits
(`ember_ronin` wrap coat, `frost_academy` blazer + pleated skirt) and a
front/back preview sheet. These are the rules it encodes — apply them
to hand-painted templates too, and judge every outfit on the preview
sheet first, Studio screenshot second, flat template never.

- **Gradient + cel step, both.** Each face gets a vertical value
  gradient (light top → base → dark hem) AND one hard cel-shadow step
  on a side/bottom edge, hue-shifted toward blue. Gradient alone =
  airbrushed mud; flat + cel alone = cheap. The combination is the
  anime read at TD distance.
- **Fold lines from tension points.** 2–4 tapered strokes radiating
  from belt, armpit, knee — with a 2px highlight offset beside each.
  Random vertical scratches read as damage. Side faces get one seam +
  stitch dashes instead of folds.
- **Trim is structural.** Collar band, cuff/wrap bands, hem stripe,
  belt + buckle: all at the **same y on every face** (shared anchors
  in code: collar 12px, belt bottom 24px). A band that jumps 4px at
  the side seam is the #1 amateur tell. Stitch dashes (7px dash) on
  belt/seams sell fabric at distance; buttons ≥ 6px, emblem ≥ 36px,
  or delete the detail.
- **Palette harmony is checked, not hoped.** Trim hue must be
  analogous (≤40°), triadic (~120°), split-complementary (~150°), or
  complementary (~180°) to the base; base↔trim value gap ≥ 0.22;
  base↔skin value gap ≥ 0.18. The generator prints the classification
  and warns — a warning means redesign the palette, not ignore it.
  60-30-10: base dominates, secondary supports, trim is the 10% pop.
- **Skirt/robe hems live on the shirt.** The pants template's torso
  region hides under the shirt, so a pleated skirt painted there is
  invisible. Paint pleats (alternating light/dark wedges + hem stripe)
  on the shirt's bottom 40px; pants then carry skin legs, socks,
  loafers. Same logic for coat tails painted on the shirt back.
- **Sleeve treatment matches archetype:** forearm wrap banding
  (ronin/ninja), white shirt cuff + trim stripe (academy/formal),
  plain cuff band (default). Hand zone is always skin with a wrist
  shadow line — a sleeve that runs to the fingertip reads as a mitten.
- **Preview before upload.** The generator assembles front/back views
  from template faces with a true-proportion head placeholder (1.2
  studs vs 2-stud torso). If the collar/belt/emblem don't read on the
  sheet, they won't read in game. Iterate the spec, re-run, re-look —
  uploading is the last step, after moderation-risk details are final.

## 13. Roster-Scale Clothing Quality (TD Units)

One outfit is craft; a roster is a system. Rules that keep 9+ units
readable side by side at TD camera distance (worked roster:
`examples/unit-roster-design.md`):

- **Distance test, numbered.** Screenshot the unit at 40, 70, and 100
  studs. At 70 the base/secondary/trim roles must still separate
  (value gaps from §12); at 100 the silhouette + one trim accent must
  still identify the unit. If identity needs the emblem, it fails —
  emblems are for cards and close-ups, silhouette is for gameplay.
- **Rarity trim budget.** Common: no gold, saturation capped, one
  trim band. Rare: buckle/clip gold only. Epic: trim on collar +
  cuffs + hem. Legendary: gold trim free, layered bands. Mythic:
  trim becomes a motif (route lines, bell pattern) + aura. Secret:
  restraint — black + dull gold + scale beats brightness. Players
  must read rarity from clothing before the card loads.
- **Tier escalation is clothing.** Tier 1 base outfit; tier 3 adds a
  structural band/layer (sash, shoulder stripe, skirt layer); tier 5
  adds the signature piece (banner, plates, wide sleeves). Paint
  tier variants as separate shirt/pants pairs from one spec with
  shared anchors — never three unrelated outfits.
- **Evolution = new layer, same identity.** Keep base palette family
  and one recognisable band; add the silhouette layer (coat flare,
  back banner, sleeve wedges). A player must see "same person, grown"
  at 70 studs.
- **Role colour discipline.** Element accent lives in the 10% trim,
  never the 60% base, or the roster turns into element soup and
  rarity reading dies. Support/economy units get warm/cream bases so
  the eye finds them; control/secret units go dark.
- **Shared anchors across the roster.** Collar, belt, hem at the same
  template y for every unit (§12) — roster-mates standing in a row
  look like one game's cast, not nine asset packs.
- **Back view is the gameplay view.** TD cameras see backs. Coat
  tails, back emblem, banner, hair mass over the back panel: design
  the back first for TD units, front for the card portrait.


## 15. Robe + Apron Styles (Round 5)

Generator styles: wrap / blazer / robe / apron. Robe = repainted
front, vertical centre trim, long hem band wrapping every face at
one y (unbroken column; no belt break). Apron = pale front panel
with straight vertical edges, shoulder straps, pocket, crossed back
straps (rectangle reads at TD distance). Worked outfits:
`solar_guardian` (robe) and `tidepool_gardener` (apron) join
ember_ronin/frost_academy; `check_r6_recipes.py` asserts style
coverage, 585×559 PNGs, and palette value gap ≥0.22 so a generator
WARN cannot slip through. Cream-on-skin value proximity (solar
guardian) is mitigated by the dark trim column/hem — check hands
against sleeves in Studio.

## 14. Checklist

- [ ] Design is original: invented emblem, palette, trim; no franchise cues
- [ ] Canvas 585×559, guide overlay used, bleed 2–4 px past region edges
- [ ] Front/back/sides/arms (shirt) and waistband/legs/boots (pants) painted
- [ ] Horizontal anchors (hem, belt, cuffs, boot tops) at matching y
- [ ] Transparency intentional; opaque torso/hip coverage; clean alpha edges
- [ ] Cel shading consistent light; reads at TD camera distance
- [ ] Back view designed; seam test on dummy rig in Studio, rotated 360°
- [ ] Checked with R6 idle/run/attack animations (slab limbs, no splits)
- [ ] Layered pieces (if any): correct AccessoryType, cages fitted, scales tested
- [ ] Luau application server-side; asset IDs owned; preloaded
- [ ] Roster test: identifiable at 70 studs by silhouette + trim;
      rarity readable from trim budget; back view designed first
- [ ] Tier 3/5 and evolution clothing layers planned from one spec
- [ ] Name/description/thumbnail original, no franchise keywords
- [ ] Layered source file saved; export PNG named with unit + version

## 14. v1.9: Enemy Outfits + Measured Skin-Blend Gate

- Two enemy styles in `generate_clothing.py`: `torn` (hollow_grunt:
  tear holes with skin slivers, stitched patch, hood collar, frayed
  hem) and `armor` (ironbound_brute: riveted chest plate front+back,
  centre ridge, plate skirt, rust emblem, no gold). Enemies read
  poorer/rougher than the roster before stats are read.
- Diagonal cel shadow triangle on torso faces (light top-left) in
  addition to the side cel column — one hard shape, not airbrush.
- **Skin-blend is measured on pixels, not vibes:** fraction of
  torso-front pixels within 0.08 value of skin must be <0.50
  (`check_r6_recipes.py`). The cream solar robe measured ~0.8 before
  vermilion side panels broke the silhouette edge; now 0.29. Any
  pale outfit needs dark panels/trim at the edges where hands meet it.
- Preview sheet judges front/back with strand fringe + face on the
  head and a TD-distance strip (64px figures on map green). If the
  outfit's identity doesn't survive the strip, simplify the design.
