---
name: anime-character-design
description: Design original stylized anime 3D unit characters for Roblox anime tower-defense games — proportions on the classic R6 blocky rig (Head, Torso, Arms, Legs), silhouette, element and rarity palettes, decal faces, mesh hair, outfit archetypes, rarity/evolution/shiny escalation, and readability at TD camera distance and in cards/thumbnails. Use when creating, reviewing, or escalating a TD unit's look, designing a rarity/evolution/shiny variant, choosing hair/face/outfit/palette for an anime unit, or checking whether a character reads at gameplay distance.
---

# Anime Character Design for Roblox Tower Defense

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 classic blocky, ~5 studs |
| Readability | identifiable at TD camera distance and 40-stud crowd test |
| Palette | hex table, 60-30-10, value separation hair/outfit/skin |
| IP | original only, checked first |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Run IP check
2. [ ] Lock R6 proportions + silhouette hooks
3. [ ] Verify TD-distance readability
4. [ ] Fill element palette with hexes + contrast
5. [ ] Design face (decal, expression set)
6. [ ] Design hair shape + mesh route
7. [ ] Apply outfit archetype grammar
8. [ ] Complete checklist incl. roster differentiation

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: None: silhouette, palette, face, hair, outfit are all mandatory for a character. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Muddy value separation, generic silhouette, or copied signature combo = FAIL at that stage; palette without hexes = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Design units that read as a specific character, element, and rarity in under
half a second — from a TD camera 60–120 studs away, at 40 pixels tall on a
phone, and again as a 128×128 card icon. Everything below serves that test.
If a detail only reads in a close-up render, it is decoration, not design.

## IP Rule — Read First, Always

> **Original characters only, inspired by the genre — never copies.**
> Never reproduce a copyrighted anime/manga/game character, costume,
> hairstyle-plus-outfit combination, weapon, logo, emblem, catchphrase pose,
> or color scheme so specific it identifies a source character. "Inspired by
> shonen action" is a genre; a spiky blond with a whisker-marked face, orange
> jumpsuit, and headband with a spiral plate is a copy with the serial filed
> off. Roblox moderation and DMCA takedowns hit the game, not just the asset.
>
> Practical test before shipping any unit:
>
> 1. Can a fan name the source character from the silhouette alone? Redesign.
> 2. Did you start from a reference image of one character, rather than a
>    mood board of a genre/archetype? Restart from the archetype.
> 3. Does any single element (emblem, weapon shape, hair color + style +
>    outfit) match a known character 1:1? Change at least two of the three.
> 4. Names, ability names, and card art follow the same rule — no near-miss
>    spellings of copyrighted names.
>
> Build from archetypes (Section 7), elements (Section 4), and rarity
> (Section 8). That combinatorial space is effectively infinite and safe.

## 1. The R6 Rig: Proportions on the Classic Blocky Body

**This plugin designs for R6 — the classic Roblox rig — by default, always.**
Anime tower-defense games are built on R6: six blocky parts, snappy
animations, classic clothing textures, and a silhouette every Roblox player
reads instantly. R15 (15 parts, elbows/knees, layered clothing) is mentioned
only as contrast; do not design for it unless the user explicitly asks.

### R6 anatomy (standard dimensions, studs)

| Part | Size X×Y×Z | Design role |
|---|---|---|
| Head | 1.2 × 1.2 × 1.2 | Face decal on the flat front; hair accessory covers top/sides/back |
| Torso | 2.0 × 2.0 × 1.0 | The billboard: shirt texture front/back/sides, element color block |
| Left Arm / Right Arm | 1.0 × 2.0 × 1.0 | Single slab, no elbow; sleeve texture + skin hand zone at the bottom |
| Left Leg / Right Leg | 1.0 × 2.0 × 1.0 | Single slab, no knee; pants texture + shoe zone at the bottom |
| HumanoidRootPart | 2.0 × 2.0 × 1.0 | Invisible root, same center as Torso |

Total height ≈ 5 studs (legs 2 + torso 2 + head 1.2, minus neck overlap).
Joints are Motor6Ds: `RootJoint` (HumanoidRootPart→Torso), `Neck`
(Torso→Head), `Left Shoulder` / `Right Shoulder` (Torso→Arms, pivot at the
top of the arm), `Left Hip` / `Right Hip` (Torso→Legs, pivot at the top of
the leg). Arms hang flush against the torso sides; the whole figure is
4 studs wide fingertip-to-fingertip in T-pose, 2 studs wide at the torso.

### Designing anime on R6

R6 proportions are fixed — roughly 4.2 heads tall with a huge head and slab
limbs. That is not a limitation to fight; it IS the anime TD look. The
character comes from what you put ON the blocks:

- **Hair mass is the head.** The 1.2-stud Head plus a big anime hair mesh
  (accessory/welded MeshPart, Section 6) makes the head read 1.6–2.0 studs
  wide. Hair silhouette + face decal = identity.
- **Torso texture is the outfit.** Classic shirt texture wraps all six
  faces of the Torso slab (front, back, sides, top, bottom). Paint the
  outfit archetype into it: jacket, emblem, belt line at the bottom edge.
  Sleeves continue onto the Arms via the same shirt template; pants texture
  covers Legs + torso bottom.
- **Blocky silhouette hooks** attach to the blocks: shoulder pads over the
  arm tops, skirt/robe flare cone at the hip line, cape on the torso back,
  oversized weapon in the hand zone, boots as boxes over leg bottoms.
  Hooks must respect the slab geometry — flat-bottomed, hard-edged shapes
  sit naturally; organic curves fight the rig.
- **Face decal on the flat Head front.** Eyes center ~40–45% from the chin.
  The front is flat (default head mesh is a rounded cylinder, but the decal
  area reads flat) — design the face as a flat anime face, no wrap worries.
- **No Humanoid scaling tricks.** R6 has no Height/Width/Head scale values
  that reshape proportions like R15 avatar scaling; do not design around
  them. Size variation = `Model:ScaleTo()` on the whole unit (bosses
  1.5–2.5×) or deliberately oversized hair/weapon/accessories. Every placed
  unit in a roster stays the same 5-stud R6 body — rarity escalates through
  palette, accessories, weapon, aura (Section 8), never anatomy.
- **Chibi vs normal on R6** is a styling choice, not a rig change: chibi =
  bigger hair mass, rounder face decal (huge eyes), shorter-looking outfit
  (skirt flare hides leg tops), smaller weapon; normal = sleeker hair,
  sharper face, longer coat tails, bigger weapon. Same body underneath.
- **TD scale:** units ~5 studs on a map where paths are typically 4–8 studs
  wide and placement pads ~4×4 to 6×6 studs. A unit's footprint is its
  2-stud torso; hair/weapon overhang is visual only. Check cluster overlap:
  30 units on a bend must not merge into one hair blob — vary hair height
  and element color across the roster.

```luau
-- R6 audit: run in Studio command bar on a unit model.
local function audit(model: Model)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	assert(not humanoid or humanoid.RigType == Enum.HumanoidRigType.R6,
		model.Name .. " is not R6")
	local cf, size = model:GetBoundingBox()
	print(string.format("%s: height=%.2f studs (R6 body ~5), width=%.2f",
		model.Name, size.Y, size.X))
	-- Flag: height far from 5 = accidental ScaleTo or oversized hair.
end
```


## 2. Silhouette First

At TD distance the player sees a dark shape with 2–3 color blocks. Design
that shape before any texture work.

1. **Black-fill test.** Render/screenshot the unit pure black on white, at
   gameplay size (~40–80 px tall). Can you tell it apart from every other
   unit in the roster? If not, change hair mass, weapon, or shoulder/hip
   width — not the texture.
2. **Three silhouette hooks max.** Pick from: hair shape, weapon shape,
   shoulder pads, cape/scarf, skirt/robe flare, tail/wings, hat, oversized
   gloves/boots, floating accessories. More than three reads as noise.
3. **Asymmetry is a hook.** One pauldron, one long sleeve, a side ponytail,
   a weapon on one hip. Symmetric designs read as NPCs; one asymmetric
   element reads as a character. Keep it on the camera-facing side in idle.
4. **Negative space.** Gaps between arm and torso, between twin-tails and
   body, under a raised weapon. Filled silhouettes blob together when 30
   units cluster on a path bend.
5. **Weapon silhouette = role silhouette.** Long staff/spear = ranged/magic,
   huge blade = heavy melee, dual daggers = fast, book/orb = support,
   gun/cannon = sniper/AoE. Players must be able to guess the role from shape alone — test it black-silhouette, do not assume it.
6. **Hair is 40% of the silhouette.** Budget design time accordingly
   (Section 6). A great hair mass on a plain outfit beats the reverse.

## 3. Readability at TD Camera Distance

Assume: camera 60–120 studs, units 4–5 studs, phone screen, bright map,
attack VFX everywhere, 20–60 units placed.

| Distance / size | What survives | Design consequence |
|---|---|---|
| 100+ studs, ~30 px | Silhouette, 1–2 color blocks, aura glow | Element color must be a big block (hair, torso, or weapon), not trim |
| 60 studs, ~60 px | Hair shape, weapon, rarity aura, skin/hair contrast | Face is invisible; do not spend rarity budget on facial detail |
| 30 studs, ~120 px | Outfit archetype, accessories, expression decal | This is the "inspect" distance; detail pays off here |
| Card / thumbnail, 128–512 px | Face, hair, upper torso, weapon tip | Compose for bust-up framing (Section 10) |

- **Value contrast before hue contrast.** Squint/grayscale test: hair, skin,
  torso, legs should be four distinct values. Pale hair + pale skin + white
  outfit = one blob on a bright map.
- **Dark outline mass.** Dark hair, dark boots/gloves, or a dark cape edge
  frames the bright element color. Pure-bright characters wash out.
- **Element color placement:** one large block + one accent. E.g. fire =
  red/orange torso or hair (large) + gold trim (accent). Trim-only element
  coding fails at 100 studs.
- **Rarity must read without UI.** A player glancing at a teammate's base
  should sort common vs mythic by aura/accessory mass alone (Section 8).
- **Test on the brightest and darkest map**, and against the path color.
  Shadow units on a dark night map and light units on a snow map are the
  classic failures; give both a contrasting rim/accent block.
- **Idle pose is the design.** Units spend 90% of screen time in idle/attack
  loops. Check silhouette in the actual idle animation, not T-pose — arms
  crossed over the chest emblem or hair clipping the weapon only shows there.

## 4. Color Palettes by Element

Base recipe per unit: **60% neutral/archetype, 30% element, 10% accent**
(common–rare). Higher rarities invert toward element-dominant (Section 8).
Hex values are starting points; keep saturation high enough to survive
Roblox lighting (Future/ShadowMap + bloom desaturate mid-tones).

| Element | Primary (large block) | Secondary | Accent | Hair options | Avoid |
|---|---|---|---|---|---|
| Fire | `#E63B1F` crimson-red | `#F2762E` orange | `#FFC53D` gold | Black, deep red, ash-white | Pink-red (reads as "cute", not fire) |
| Water | `#1F6FE6` blue | `#35C4E8` cyan | `#EAF6FF` foam white | Blue, teal, white | Navy-only (reads shadow) |
| Lightning | `#FFD21F` yellow | `#FFF3A0` pale yellow | `#3A3F8F` indigo | Blond, white, indigo | Yellow+black stripes (hazard sign) |
| Shadow | `#2A2138` violet-black | `#6C3FD4` violet | `#C9A7FF` lilac glow | Black, violet, silver | Pure black `#000` (flat hole; no shading reads) |
| Light | `#FFF6D8` warm white | `#FFD76A` gold | `#7FD4FF` sky accent | Blond, white, pale pink | White-on-white outfit (vanishes on bright maps) |
| Nature | `#2E9E4F` green | `#8FD14F` leaf | `#6B4A2B` bark brown | Green, brown, mint | Yellow-green primary (reads poison) |
| Ice | `#AEE6FF` pale cyan | `#5FB8E6` ice blue | `#FFFFFF` + deep `#1F4E79` contrast | White, pale blue, silver | Identical to water — ice is paler, water is saturated |
| Earth (bonus) | `#A9713B` ochre | `#6B4A2B` brown | `#D9C08A` sand | Brown, rust, black | Muddy low-saturation everywhere |
| Wind (bonus) | `#7FE0C3` mint | `#E8FFF6` white | `#2E9E8F` teal | Mint, white, teal | Same palette as nature; wind is paler + airier |

Palette rules:

- **Skin tones:** vary across the roster; keep value distinct from hair and
  torso. Anime shading on skin: base + one shadow tone ~15% darker, painted
  in texture (see modeling skill), never pure white.
- **Hair color is the fastest element signal** when torso must stay neutral
  (e.g. school uniform archetype). Element-colored hair + neutral outfit is
  a valid, very readable formula.
- **Two units, same element:** differentiate by value (dark vs bright
  variant), hair shape, and accent — not by inventing a new hue.
- **Colorblind check:** fire vs nature and lightning vs nature are the
  risky pairs. Their silhouettes/aura shapes must differ, not just hue.
- **Aura/particle color = element primary, brightened.** If the aura color
  and outfit color disagree, players trust the aura. Keep them locked.

```luau
-- Single source of truth: element palettes as data, shared by design,
-- VFX, UI cards, and aura code. Never hard-code hex in three places.
local ELEMENTS = {
	Fire      = { Primary = Color3.fromHex("E63B1F"), Secondary = Color3.fromHex("F2762E"), Accent = Color3.fromHex("FFC53D") },
	Water     = { Primary = Color3.fromHex("1F6FE6"), Secondary = Color3.fromHex("35C4E8"), Accent = Color3.fromHex("EAF6FF") },
	Lightning = { Primary = Color3.fromHex("FFD21F"), Secondary = Color3.fromHex("FFF3A0"), Accent = Color3.fromHex("3A3F8F") },
	Shadow    = { Primary = Color3.fromHex("2A2138"), Secondary = Color3.fromHex("6C3FD4"), Accent = Color3.fromHex("C9A7FF") },
	Light     = { Primary = Color3.fromHex("FFF6D8"), Secondary = Color3.fromHex("FFD76A"), Accent = Color3.fromHex("7FD4FF") },
	Nature    = { Primary = Color3.fromHex("2E9E4F"), Secondary = Color3.fromHex("8FD14F"), Accent = Color3.fromHex("6B4A2B") },
	Ice       = { Primary = Color3.fromHex("AEE6FF"), Secondary = Color3.fromHex("5FB8E6"), Accent = Color3.fromHex("1F4E79") },
}
```

## 5. Face Design: Decals, Expressions, Eyes

The face is a decal/texture on the Head front (classic Roblox) or painted
into a custom head texture. It sells the card art; it does nothing at
100 studs. Design it for the card and the inspect distance.

- **Eye styles** (pick per personality, keep roster-consistent line weight):
  - *Shonen determined:* tall oval iris, thick upper lash line, small sharp
    highlight, angled brows.
  - *Cute/chibi:* huge round iris (60%+ of face height), double highlights,
    tiny/no nose, small open mouth.
  - *Cool/stoic:* half-lidded, flat upper lid, small iris, straight brows,
    flat mouth line.
  - *Mischievous:* upturned eyes, cat-mouth (ω), one brow raised.
  - *Elegant/ojou:* long lashes, gradient iris, beauty mark, calm smile.
- **Iris color = element accent** (or its complement for shadow/light).
  Heterochromia is a legendary+ signal — do not spend it on commons.
- **Expressions per state:** idle (default), attack (grit/shout), hurt,
  victory. Swap decal IDs at runtime; pre-upload all four or the swap pops.
  Keep eye position identical across expressions or the face "jumps".
- **Decal placement:** eyes sit lower than realistic — anime eyes center at
  ~40–45% from chin on the head front. Too high reads as a forehead face on
  the blocky R6 head. Test on the actual head mesh, not a flat quad.
- **Blush, fangs, bandages, scars, glasses:** personality markers, one per
  common, up to two at epic+. Glasses are geometry (accessory), not decal,
  if they must survive side views.
- **Mouth size scales with chibi-ness.** Semi-chibi: small. Full chibi: big
  open smile is half the charm. Stoic units: near-invisible mouth is fine.
- **Moderation:** faces are images — every expression decal goes through
  image moderation. Upload early, keep source PNGs, never bake text into a
  face decal.

## 6. Hair Shapes as Meshes

Hair is a sculpted/modeled mesh (accessory or welded MeshPart), never a
texture on the blocky Head and never layered clothing (R6 has none). Build from tapered
spike clumps: each clump is a stretched, bent cone/wedge with a sharp tip,
grouped in 5–12 clumps with a clear flow direction.

| Style | Construction approach | Silhouette hook | Watch out |
|---|---|---|---|
| Spiky (shonen) | 7–11 large tapered spikes radiating up/back, varied lengths, one hero spike forward | Instant "protagonist" read | Too many thin spikes = sea urchin; keep clumps fat |
| Long straight | Cap + back sheet mesh with 3–5 pointed tips, side locks framing face | Elegant, tall silhouette | Sheet clips torso/weapon in animations; split into 2–3 hinged sections or keep above waist |
| Twin-tails | Two tapered chains of 3–4 segments each side, high or low ties + tie accessory | Cute, wide silhouette, great motion | Width collides with neighbors in clusters; angle tails back 15° |
| Ponytail (high) | Cap swept back + single segmented tail, tie ring | Sporty, asymmetric if side-set | Tail must not cover back accessory slot |
| Ahoge | One thin bent spike/loop from crown, oversized 1.5× | Personality, comedy, mascot units | Invisible at distance — pair with another hook |
| Bob / hime cut | Cap with straight fringe + blunt side sheets, sharp bottom edge | Neat, stoic, shrine/school archetypes | Blunt edge needs clean geometry or it looks like a helmet |
| Messy / bedhead | Cap + random short clumps, one side flipped | Lazy, genius, support units | "Random" still needs flow; clumps point one way |
| Braid | Interlocking torus/wedge segments down one side or back | Gentle, nature/light units | Segment count = poly; fake with normal-ish texture shading at low rarity |
| Undercut / shaved side | Cap offset, one side flat against head | Streetwear, delinquent, lightning | Asymmetry must face camera in idle |

Construction rules:

- **Fat clumps, sharp tips.** Anime hair reads by clump silhouette, not
  strand detail. Minimum clump width ~0.15 studs at unit scale.
- **Fringe frames the face, never covers the eyes** in idle. One long
  center strand between the eyes is fine; a curtain over both eyes kills
  card readability (unless "mysterious" is the whole design, epic+).
- **Two-tone hair** (dark roots, element tips / gradient) is an epic+
  signal. Bake the gradient into vertex colors or texture; do not split
  into two meshes.
- **Hair color vs skin value gap:** at least ~30% value difference or the
  face disappears into the hair mass in thumbnails.
- **Physics/motion:** long hair as 2–3 welded segments animated by code
  sway beats skinned hair for TD units (cheap, no skinning). Keep sway subtle;
  40 units swaying wildly is visual noise.

## 7. Outfit Design Language (Archetypes)

Start from an archetype, then element-color it, then add ONE personal twist.
All designs original: archetype garments are genre vocabulary; specific
costumes from existing works are not.

| Archetype | Core shapes | Reads as | Element pairing | Personal twist ideas |
|---|---|---|---|---|
| School uniform | Blazer/sailor collar, pleated skirt or slacks, tie/ribbon, loafers | Youth, academy, slice-of-life | Any (neutral base, element hair/tie) | Element-colored ribbon, oversized cardigan, one rolled sleeve |
| Knight / armor | Breastplate, pauldrons, faulds, cape, greaves | Tank, melee, light/earth | Light, earth, ice | Asymmetric pauldron, glowing core gem, torn cape |
| Mage robes | Long coat/robe flare, wide sleeves, belt, hat or hood | AoE magic, support | Fire, shadow, ice, nature | Floating book, rune trim, split robe tails |
| Shrine / ceremonial | Layered wrap top, wide sleeves, hakama-like pants, ribbon | Healer, light, nature | Light, nature, water | Oversized back ribbon, bell accessories |
| Streetwear | Hoodie, jacket, shorts/cargo, sneakers, cap/headphones | Fast, lightning, modern | Lightning, wind, shadow | One neon element stripe, asymmetric jacket zip |
| Ninja / stealth | Wrap top, scarf mask, arm wraps, kunai pouch | Fast melee, crit | Shadow, wind, lightning | Long scarf as silhouette hook (original pattern) |
| Pirate / sailor | Coat, sash, boots, hat | Water, cannon, summoner | Water, wind | Element-colored coat lining, anchor-free original emblem |
| Scientist / engineer | Lab coat or apron, goggles, gloves, backpack device | Turret, debuff, support | Lightning, nature (alchemist) | Backpack tank in element color |
| Royal / noble | Long coat, fur/trim collar, sash, crown/diadem | Legendary+, buffer | Light, shadow, ice | Crown is a rarity signal — reserve it |
| Beast / tribal | Fur trim, claws, ears/tail, wraps | Nature, earth, berserker | Nature, earth, fire | Ears+tail count as one hook, not two |

- **Layer order for readability:** silhouette layer (cape, skirt flare,
  sleeves) → element color block (torso) → accent trim → tiny detail.
  Design in that order; stop when the budget for the rarity is spent.
- **Skirts/robes flare = free silhouette.** A cone flare at the hips reads
  at any distance and hides leg animation shortcuts. Use it.
- **No logos, no text, no copied emblems** on outfits. Invent a simple
  geometric emblem per faction/element (diamond, wave, bolt) and reuse it.
- **Skin exposure stays modest and moderation-safe.** Roblox avatar
  moderation rejects sexualized designs, especially on chibi proportions.
  When in doubt, add the layer.

## 8. Rarity Visual Escalation

Rarity is a visual budget. Spend it in the same order every time so players
learn the language: saturation → accessories → weapon → aura → particles.

| Tier | Palette | Accessories | Weapon | Aura / particles | Other |
|---|---|---|---|---|---|
| Common | Muted, 60/30/10 neutral-dominant, 1 accent | 0–1 small (tie, pouch) | Plain, human-scale, wood/iron | None | Plain hair, one-tone |
| Rare | Element block bigger, saturation +15% | 1 (scarf, hat, pauldron) | Element-tinted edge/blade | Faint ground ring or none | Two-tone trim |
| Epic | Element-dominant torso or hair, accent metal | 2, one is a silhouette hook | Oversized 1.3×, glowing core/edge | Small aura, slow particles (embers, motes) | Two-tone hair tips, heterochromia allowed |
| Legendary | Full element + gold/white metal, high saturation | 3, incl. back item (cape/wings) or crown | Oversized 1.6×, animated glow, trail on attack | Clear aura column, element particles, ground decal ring | Floating accessory (orb, shards) |
| Mythic | Element + inverted accent (black-gold, white-violet), unique hue twist | 3–4, animated/floating pieces | Oversized 1.8–2×, unique shape, idle animation | Large aura, dense particles, screen-space presence, idle VFX loop | Unique silhouette nobody else has; slight scale +5–10% |

Rules:

- **Never give a common an aura** "because it looks cool". It devalues every
  epic the player grinds for. Rarity language only works if it is honest.
- **Weapon size is the cheapest escalation.** Scale the same weapon mesh
  1.0 / 1.15 / 1.3 / 1.6 / 1.9× across tiers before modeling new weapons.
- **Saturation ladder:** export a strip of the same unit at all five tiers;
  each step must be obvious in grayscale-adjacent squint test, not just hue.
- **Particle budget scales with tier but caps hard** (see modeling skill):
  mythic idle aura ≤ ~60 particles alive; commons zero. 40 mythics placed
  must not melt a phone.
- **Card frame, name color, and in-world look must agree.** If UI says
  mythic and the model reads rare, players feel scammed.

## 9. Evolution and Shiny Variants

**Evolution = same character, escalated.** The player must recognize their
unit instantly and feel the upgrade.

- Keep: face, hair shape (may grow longer/add a clump), core palette hue,
  archetype. Change: outfit tier (add armor/coat layer), weapon size/shape,
  accessories +1–2, aura unlocked/upgraded, hair gains element tips or
  length, posture/idle animation more confident.
- Three-stage lines: Stage 1 plain archetype → Stage 2 element block +
  accessory + bigger weapon → Stage 3 legendary/mythic budget (Section 8).
  Design stage 3 first, then strip down — stripping is easier than adding.
- Age-up evolutions keep the same R6 body: sleeker hair, sharper face,
  longer coat, bigger weapon — never a different rig or body scale.
- Evolution reveal needs a before/after silhouette difference visible in a
  1-second flash: weapon + aura + one silhouette hook is the minimum.

**Shiny = palette swap with intent**, not random hue rotation.

- Swap primary↔accent or invert value (dark unit → pale shiny, pale unit →
  dark shiny). Hair and aura change together; outfit neutral stays.
- Shiny aura gets a distinct shape/sparkle (star glints) so it reads as
  shiny, not as a different element. Never make a shiny look like another
  element's normal palette (fire shiny must not read as ice).
- Implementation: palette data swap (Section 4 table) + texture tint or
  alternate texture; do not remodel. Budget shiny as data, not art.

```luau
-- Evolution/shiny as data deltas over a base unit definition.
local EVOLUTIONS = {
	EmberSquire = {
		Stage2 = { WeaponScale = 1.3, AddAccessories = { "EmberScarf" }, Aura = "EmberMotes" },
		Stage3 = { WeaponScale = 1.6, AddAccessories = { "EmberCape", "GoldPauldron" }, Aura = "EmberColumn", HairTips = "Fire" },
	},
}
local SHINY_SWAP = { Primary = "Accent", Accent = "Primary" } -- applied to element palette
```

## 10. Thumbnail and Card Readability

Cards sell the gacha. Design the bust-up composition while designing the
unit, not after.

- **Frame:** head + hair + shoulders + weapon tip in frame; face at upper
  third; element color behind/around (burst, gradient) matching aura.
- **Face must read at 64 px:** big eyes, clear expression, hair not covering
  eyes, value gap hair/skin. If the face fails at 64 px, fix the face, not
  the card background.
- **One pose per rarity tier** for card renders (common: neutral, epic:
  weapon raised, mythic: dynamic diagonal) so rarity reads in the grid.
- **Background contrast:** dark burst behind light units, bright burst
  behind shadow units. Same background for all = half the roster washes out.
- **No text baked into character art.** Name/rarity/element are UI; baked
  text fails localization and moderation re-uploads.
- Render cards from the actual in-game model (ViewportFrame or Studio
  screenshot pipeline) so card and unit never diverge.

## 11. Pitfalls

- **Copying a known character "with changes"** — the #1 project-killer.
  See IP rule. Genre archetype + element + twist, every time.
- **Detail-first design:** embroidered trim nobody sees, plain silhouette
  everybody sees. Black-fill test before texture work.
- **Rarity inflation:** auras on commons, crowns on rares. Honest ladder or
  the gacha economy reads as a scam.
- **Hair covering eyes / torso emblem** in idle pose. Check the real idle.
- **Element by trim only.** Invisible at 100 studs; use a color block.
- **Pure black / pure white** large areas: no shading, moderation-flat,
  bloom blowout. Use violet-black and warm white.
- **Mixed proportion languages** across the roster (Section 1).
- **Shiny = another element's palette.** Confuses team-building.
- **Designing only in close-up.** Every review includes a 60-stud screenshot
  and a 64-px card thumbnail, or it is not a review.
- **Sexualized chibi designs** — moderation rejection and worse. Modest by
  default, especially at chibi proportions.

## 12. Checklist

- [ ] Original design: passes the four-question IP test (silhouette, source,
      1:1 element, name)
- [ ] R6 body untouched (5-stud classic rig); chibi/normal achieved by hair/face/outfit styling, audited in studs
- [ ] Black-fill silhouette distinct from every other roster unit
- [ ] ≤3 silhouette hooks, one asymmetric element, negative space present
- [ ] Weapon shape signals role; weapon scale matches rarity tier
- [ ] Element color is a large block + accent; palette from element table
- [ ] Grayscale value test: hair / skin / torso / legs distinct
- [ ] Readable at 100 studs, 60 studs, and as 64-px card thumbnail
- [ ] Face: eye style fits personality, iris = element accent, eyes not
      covered by fringe, expressions share eye position
- [ ] Hair: fat clumps, sharp tips, construction matches style table,
      two-tone only if epic+
- [ ] Outfit: clear archetype + one personal twist, no logos/text,
      moderation-safe coverage
- [ ] Rarity budget honest: saturation / accessories / weapon / aura /
      particles match tier table, no aura below epic
- [ ] Evolution keeps identity (face, hair, hue) and adds visible escalation
- [ ] Shiny swaps palette without impersonating another element
- [ ] Card composition checked bust-up; background contrasts unit values
- [ ] Reviewed in actual idle pose, on brightest and darkest maps

## Proportion Presets on Fixed R6 (v1.9, measured)

R6 parts never resize individually (Motor6D/animation contract);
proportion language = whole-model `ScaleTo` + hair mass + face scale +
clothing trim width. Pick a preset per archetype, keep it roster-wide:

| Preset | ScaleTo | Hair | Face | Clothing | Reads as |
|---|---|---|---|---|---|
| Chibi cute | 0.88 | twin_tails/drill, td | happy, big iris | wide trim bands, short hem | mascot, economy, healer |
| Standard unit | 1.0 | any, td | determined/smirk | normal trim | DPS/support roster |
| Tall elegant | 1.08 | long_straight/side_braid | sleepy/neutral | long robe panels, thin trim | caster, oracle |
| Brute/boss | 1.25–1.45 | wild_mane/hooded, td | menacing | armor plate, wide belt | tank, boss (scale = threat) |
| Mass enemy | 0.85–1.0 | wild_mane/hooded, low | menacing | torn, desaturated | fodder — never out-groom units |

Hair top ≤+1.75 and width ≤2.65 studs (head-relative, pre-ScaleTo) are
gated by `check_r6_recipes.py`; bosses exceed via ScaleTo, not hair.
