# Unit Visual Recipes — Build Every Roster Unit From Spec

Data: `unit_visual_recipes.luau` (machine-checked against
`unit_roster.luau` by `check_td_balance.py`: same hair/palette, aura
rarity discipline, part budget ≤45; and by `audit_td_fairness.py`:
palette contrast vs every map theme, rarity icon shapes, silhouette
bounding boxes, tier-5/evolution part budgets). Assembly code:
`r6-unit-assembly.luau`. Hair construction: `hair_recipes.luau`.
Clothing painting: `generate_clothing.py` + `roblox-clothing` skill.
All characters original; genre archetypes only.

## Shared R6 construction (every unit, exact)

| Part | Size (studs) | Notes |
|---|---|---|
| Head | 1.2 × 1.2 × 1.2 | face decal on front; hair cap 1.34 wide (0.07 overhang/side) |
| Torso | 2 × 2 × 1 | shirt texture wraps it; back is what players mostly see |
| Left/Right Arm | 1 × 2 × 1 | shirt sleeves; weapon welds to Right Arm (Beni: bow Left) |
| Left/Right Leg | 1 × 2 × 1 | pants texture; skirt pleats paint on **shirt hem**, where visible |
| HumanoidRootPart | 2 × 2 × 1 | invisible, centre 3 studs above feet, anchored for placed units |

Motor6Ds: RootJoint, Neck, Left/Right Shoulder, Left/Right Hip at
standard R6 C0/C1, so one animation set plays on every unit.
Assembly order: rig → skin colour → shirt/pants textures → face
decal → hair (welded to Head) → weapon (welded to arm) → accessories
→ aura. Placed units: `CanCollide/CanQuery/CanTouch = false`,
`Massless = true`, shadows on. Total height ≈5.2 studs + hair/weapon
silhouette. Budget: 6 rig + hair 9–14 + weapon 3–11 + accessories
0–9 = **21–33 parts/unit** at tier 1 (≤37 at T5/evolution); 40 placed units ≈1,100 parts worst case.

Palette discipline: 60% base / 30% secondary / 10% trim. Gold trim is
a rarity budget (Common none, Rare one buckle/clasp, Legendary+
lines, Secret dull gold only). Aura is Epic+ only; Common/Rare get
*event* VFX (coin sparkle, paper cranes), never a standing aura.
Tier 3 and tier 5 must change the model, not just numbers; evolution
grows the silhouette (up/out/back) and changes hair + clothing.

Readability contracts (round 4, audit-enforced — proxies for the
black-fill/squint tests, not replacements for Studio screenshots):
palette internal contrast ≥3.0; best palette colour vs each theme
ground ≥2.2 (actual worst: Beni/Hina/Mina ≈2.3 — pale units on
village/sky are the tight cases, their saturated secondary carries
them); rarity icon is a SHAPE (Common circle, Rare triangle, Epic
diamond, Legendary star, Mythic hexagon, Secret crescent) so rarity
never reads by colour alone; silhouette bounding boxes (`bboxW×bboxH`
in the data) are pairwise distinct — no two units within 0.3 studs
on both axes; part budget ≤45 at tier 1, tier 5 AND evolution
(actual max 37). Face markers unique; attack animation finishes
inside the tier-5 cooldown.

## Per-unit recipes

### Toma — Academy Spear Trainee (Common DPS, Ground)
Skin `#F5C99B`. Hair messy `#5B3A29` (12 parts). Palette
`#3E5C76 / #D9C7A7 / #C8553D`: slate academy jacket, cream wrap
front, rust belt; cream trousers, leg wraps. Face: determined grin,
**bandage on left cheek**. Weapon: training spear, shaft 4.6 studs
vertical at idle (tall thin line = "cheap melee" at any distance),
wood tip → steel at T3. No accessories, no aura. T5: rust headband
tails. Evolution (Gate Captain): headband knot + captain stripe +
shoulder guard.

### Beni — Crane Archer (Rare Sniper, Hill)
Skin `#F7D7B5`. Hair twin-tails `#B23A48` (14). Palette
`#F2E8CF / #B23A48 / #2E6E6A`: cream top, red wrap-skirt pleats on
shirt hem, teal sash; bare-leg pants, sandals. Face: cheerful high
brows, **teal hairpin**. Weapon: crane longbow span 4.8 (widest
horizontal silhouette), grip Left Arm, paper-crane fletching.
Accessory: crane charm on sash. No aura. T3 teal limb wraps, T5
crane tail-ties. Evolution: wing-span recurve + lengthened tails.

### Noa — Clockwork Alchemist (Rare Economy, Ground)
Skin `#C68863`. Hair bob `#2E6E6A` (10). Palette
`#6B4F2E / #E8DCC3 / #D9A441`: brown work coat, flask-pocket bands,
gold only on belt buckle. Face: curious, **goggles on forehead**
(accessory). Weapon: thrown amber flask (ball r0.32). Accessory:
backpack flask rack 1.6×1.8×0.7 + 4 mini flasks (boxy hump
silhouette). No aura; coin sparkle per economy tick. T3 gold liquid,
T5 brass goggles + rotating clockwork key. Evolution sideways only.

### Luma — Frost Lantern Keeper (Epic Slow, Ground)
Skin `#F2D5C4`. Hair long straight `#DCE9F2` (13). Palette
`#274156 / #DCE9F2 / #7FC8BC`: deep-blue coat, fur collar band,
pleated skirt hem, dark leggings. Face: sleepy half-lids, **pale
blue iris**. Weapon: lantern pole 5.2, lantern above head (only
weapon breaking the top line), teal neon flame + pooled PointLight.
Aura `#7FC8BC` frost motes rate 6. T3 moth hairpin, T5 bigger flame.
Evolution: white streaks, lantern doubles.

### Vesper — Storm Kite Engineer (Epic Chain, Both)
Skin `#E8B48C`. Hair ponytail `#3B2E5A` (9). Palette
`#3B2E5A / #E8DCC3 / #F2C14E`: violet jacket, cream scarf (paint +
wedge), cropped trousers. Face: sharp grin, **bolt hairclip**.
Weapon: diamond kite 2.6×3.2 hovering behind/above + wrist coil;
arcs jump kite→target (triangular top mass, unique in roster).
Aura `#F2C14E` coil sparks rate 8. T3 gold kite trim, T5 double
pennants. Evolution: coil rings in ponytail, second kite tail.

### Kaen — Ember Ronin (Legendary AoE, Ground)
Skin `#D9A066`. Hair spiky `#1F1B24` (12). Palette
`#2B2118 / #8C3B2E / #E8873A`: charcoal wrap coat (the
`ember_ronin` generator outfit), rust sash, wrapped forearms. Face:
narrow eyes, **scar through left brow**. Weapon: katana blade 3.4,
ember edge from T3, scabbard at hip, rested on shoulder at idle
(aggressive triangle with coat flare wedges). Aura `#E8873A` ember
motes rate 10. T5 shoulder guard. Evolution (Ember Shogun): topknot,
shoulder plates, back banner.

### Hina — Solar Guardian (Legendary Support, Ground)
Skin `#F7D7B5`. Hair long straight `#E8B34B` (13) — same recipe as
Luma, separated by colour + sun disc + sleeve wedges, never palette
alone. Palette `#F5EFE0 / #C8553D / #D9A441`: cream robes, vermilion
wrap bands, gold trim, long skirt hem. Face: gentle, **gold dot
under left eye**. Weapon: staff 5.0 + sun disc r0.85 with 4 rays
(vertical line + circle). Aura `#D9A441` ground ring showing aura
radius honestly. T3 longer rays, T5 inner disc ring. Evolution:
sun-disc hair ornament, gold-tipped hair, layered sleeves.

### Zev — Void Cartographer (Mythic Pierce, Both)
Skin `#E8C39E`. Hair messy `#241E33` (12) — same recipe as Toma,
separated by hood + scroll rig + aura. Palette
`#241E33 / #4A3B78 / #B8A9E8`: ink-violet long coat, pale map-line
trim (route lines + dots), high collar. Face: unimpressed,
**heterochromia** (Mythic-only marker). Weapon: quill-lance 4.2,
pale violet edge, ink line lingers 0.4s. Accessories: 3 floating
scroll tubes + open scroll + hood (hunched scholar triangle). Aura
`#B8A9E8` ring + ink dots. Evolution: violet hair tips, map-scroll
rig grows back.

### The Ninth Bellkeeper (Secret Control, Ground)
Skin `#D9C7B5`. Hair bob `#E8E4DA` (10) under hood. Palette
`#17171C / #3A3A44 / #C9B458`: black robes, dull-gold trim at
anchors only, rope belt, no bright colour. Face: **hood-shadowed,
pale eyes only**, flare on toll. Weapon: back-bell r1.15 h1.7 on
frame + padded mallet; widest/tallest silhouette in the game. Aura:
no particles, one faint ring pulse per 4s bell sway — stillness is
the effect. T3 bell trim, T5 second small bell. Prestige form
cosmetic only.

### Mina — Paper-Dart Scout (Common DPS, Both)
Skin `#E8B48C`. Hair ponytail `#243B4A` (9) under scout cap. Palette
`#2E6E6A / #F2E8CF / #E8873A`: teal jacket, cream front, orange
scarf/sash; no gold. Face: grin, **orange freckles**. Weapon: paper
darts + chest bandolier; cap brim + sideways scarf = horizontal dash
silhouette (bbox 3.6×5.3, circle icon). No aura. T5 longer scarf +
second dart row. Evolution: mail satchel, paper planes.

### Rin — Tidepool Gardener (Rare AoE, Ground)
Skin `#F5C99B`. Hair bob `#1B2A4A` (10) under wide-brim hat. Palette
`#1F4E79 / #A8D8EA / #F2C14E`: deep-blue coat, pale apron, yellow
rain boots; one shell clasp. Face: calm smile, **shell earring**.
Weapon: tidepool bucket, splash foam ring = radius tell. Hat disc
r1.6 is the widest flat top line (bbox 4.2×5.6, triangle icon). No
aura; drench = foam + drips on enemies. Evolution: shell crown,
barrel + crab.

### Sylva — Rootbound Oracle (Mythic Control, Ground)
Skin `#D9C7B5`. Hair long straight `#3E6B35` (13) + branch antlers.
Palette `#2F5233 / #E8DCC3 / #A8C686`: moss robes, cream wrap,
root-line trim. Face: serene, **leaf mark under right eye**
(heterochromia stays Zev's). Weapon: root staff with living bud;
lash rises from the ground. Antlers + root skirt = tree triangle
(bbox 3.6×7.2, hexagon icon). Aura leaf-mote ring = root range.
Evolution: moss/fireflies on antlers, second skirt layer.

## Build checklist per unit

- [ ] Black-fill silhouette unique vs roster-mates at 40/70/100 studs
- [ ] Exactly one face marker; expression matches role
- [ ] Palette 60/30/10, gold/aura within rarity budget
- [ ] Shirt hem carries skirt/coat detail; back view designed first
- [ ] Weapon dimensions + weld from the recipe; idle pose = silhouette
- [ ] T3/T5 model deltas exist; evolution grows silhouette
- [ ] Part budget ≤45 at T1/T5/evolution; readable on all 5 themes
- [ ] Rarity icon shape set; bbox distinct from every roster-mate
- [ ] Palette contrast: internal ≥3.0, vs each theme ground ≥2.2
      (`audit_td_fairness.py` prints the table)

## VFX recipe contract (round 5)

Every roster unit also has one recipe in `td_vfx_bridge.luau`: element
accent colour, worst-case peak particles, duration, priority and the
optional roblox-vfx kit preset it maps to. Peak caps are rarity-gated
(Common ≤18, Rare ≤26, Epic ≤40, Legendary ≤55, Mythic ≤70, Secret
≤40) and machine-checked by `check_r6_recipes.py`. Telegraph rings are
information and are never budget-shed; ordinary particles scale by
quality tier, distance and reduced-motion settings.
