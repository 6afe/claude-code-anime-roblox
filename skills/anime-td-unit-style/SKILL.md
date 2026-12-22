---
name: anime-td-unit-style
description: Anime Adventures / anime tower-defense unit look — chibi R6 shell, huge layered hair, oversized weapon, layered outfit, rarity aura tiers, summon-card proof. Use whenever a unit must read as an anime TD unit, not a plain R6 avatar.
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.13.0 contract governs when older examples conflict. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# Anime TD unit style (the Anime Adventures class)

## Execution contract (medium-effort proof) — mandatory, read first

### Default parameters

| Parameter | Default |
|---|---|
| Shell | chibi: head 1.5 studs, torso 1.5×1.25, short legs, total ≈5.5 studs before weapon/hair |
| Hair | width ≥2.1 studs (wider than shoulders), 3 value planes, fringe locks clear of both eyes |
| Weapon | oversized: blade/shaft breaks the top line or spans ≥60% of unit height |
| Outfit | ≥3 geometry layers over the torso (panels/sash/belt/skirt/coat tails), never one solid color block |
| Aura | by rarity tier below; Rare = ring only |
| Pose | stance legs apart, one arm raised/two-hand/pointing — never T-pose arms down |
| Proof | `python3 examples/td_unit_forge.py`, look at `examples/output/td_units_proof.png` |

### Numbered checklist

1. [ ] Pick rarity first; it sets aura tier, star count, banner color, gold/neon budget.
2. [ ] Build chibi shell (head share ≥0.22 of unit height excluding weapon).
3. [ ] Hair mass first, outfit second: silhouette must read at TD distance from hair + weapon alone.
4. [ ] Layer the outfit in geometry (coat panels, sash, belt+buckle, skirt pleats, sleeves, pauldrons, cape).
5. [ ] Oversized weapon with one neon edge/core; grip in the posed hand.
6. [ ] Face: big eyes (≥0.4 wide), thick angled lash, brow angle matches mood (determined = inner-down), blush, mouth/fang marker.
7. [ ] Aura per tier; ground ring always, flames Epic+, shards Mythic+, halo Secret only.
8. [ ] Render proof from the exact part table that Studio builds; check both eyes visible, no flat cap slab, no clipped weapon.
9. [ ] Emit/weld via `examples/td_unit_forge.luau` build(); verify in Studio at 12/40/60 studs.

### Anti-skip rules

1. Normal R6 proportions + solid-color torso = avatar, not a TD unit. FAIL, rebuild chibi.
2. Hair narrower than shoulders, flat box cap, or fringe covering an eye = FAIL.
3. Aura on a Rare beyond the ground ring, or a Secret without halo/double ring, breaks rarity readability = FAIL.
4. Original characters only: style system yes, franchise costume/emblem/weapon copies no.
5. **GATE:** proof image inspected by eye + metrics (parts, hair width, head share) recorded, or the unit is a sketch — label it INCOMPLETE.

## The style system (researched from public Anime Adventures /
Anime Vanguards summon-screen descriptions, 2026-12-22)

What makes those units read instantly, in order of importance:

1. **Head + hair is the silhouette.** Chibi proportions: the head is
   roughly a quarter of the unit, hair mass wider than the shoulders,
   spiky layered locks with a lighter top plane and darker back plane,
   fringe triangles over the forehead, cheek locks framing the face.
   Long hair = a sheet past the waist with strand tips; twin-tails
   hang outside the shoulders, never hidden behind the back.
2. **Oversized weapon.** Scythe crescent wider than the body, katana
   or greatsword breaking the top line, staff disc/spear above the
   head. One neon edge or core in the element color.
3. **Layered outfit, saturated palette.** Open coat panels with neon
   trim, diagonal sash, belt + buckle, pleated skirt or robe wedges,
   wide sleeves, pauldrons, cape/coat tails behind. 60-30-10 palette,
   element color repeated in hair accent + weapon glow + aura.
4. **Rarity is visible before stats.** Rare: ground ring only.
   Epic: + low flame tongues. Legendary: + second ring, taller
   flames. Mythic: + floating shards, full flame pillar. Secret:
   + halo, double ring, gold/red banner. Banner color + stars on
   the summon card match the tier.
5. **Pose sells it.** Legs in stance, weapon arm raised or two-hand
   grip, free arm counter-posed. Idle arms-down reads as a mannequin.
6. **Face markers.** Big iris + white + glint, thick lash line,
   mood brow, one unique marker (fang, scar, heterochromia at
   Mythic+, cheek bandage at low rarity).

## Generator

`examples/td_unit_forge.py` is the single source of geometry: six
original units (Rare twin-tail spear, Epic ember ronin, Legendary
solar guardian, Mythic void reaper + frost queen, Secret golden
king), 109–161 native-shape parts each. It renders
`output/td_units_proof.png` + `output/td_unit_hero.png` from the same
part tables it emits into `examples/td_unit_forge.luau`
(`build(unitId, root)` welds to an R6 HumanoidRootPart). To make a
new unit: copy a builder block, change hair function
(spiky/long/twin-tails), outfit style
(sailor/ronin/reaper/robe/queen/armor), weapon function and aura
tier — then re-render and LOOK before claiming anything.

Honest limits: software painter proof, not Studio; no engine
lighting, particles are static neon geometry (swap aura flames for
ParticleEmitters in Studio for the live game), part counts are
hero/summon grade — drop aura shards + fringe layer for mass
placement LOD. Mohammed's Studio test is the judge.

## Identity-anchor method (Dio round, 2026-12-22)

Mohammed rejected the six-unit sheet as "not like Anime Adventures" and
asked for Dio from JoJo. The sheet's failure: generic units, thin
paper-triangle hair spikes, stick limbs, symmetric idle, cute faces.
What fixed it — apply to every named/hero unit:

1. **Anchors first, oversized.** List the 3-4 things the character is
   read by at TD distance (Dio: swept-up blonde hair mass, green heart
   headband, black top + gold pants/heart belt, pointing pose,
   floating knives, gold aura). Build those 1.5x too big; support
   parts stay quiet.
2. **Hair = sculpted clumps.** Each clump: fat ball root + tapered
   corner-wedge body + tip, width >= 0.5 stud, 3 depth rows, 3 value
   planes. Thin spikes = paper = FAIL. Hair width target >= 3 studs
   for hero units (Dio: 3.44).
3. **Muscular chibi silhouette.** Trapezoid chest wider than waist,
   shoulder/bicep/forearm balls, thick tapered limbs (>= 0.5 stud),
   wide stance, exposed-detail zones (abs lines, creases) as geometry.
4. **Pose is the character.** Signature gesture (point, fist-on-hip,
   raised weapon) + counter-pose; never symmetric.
5. **Face attitude.** Sharp slanted eyes, heavy angled brows, smirk/
   fang, cheek/jaw planes. Round cute eyes kill a villain.
6. **Emblems as geometry** (heart = 2 neon balls + rotated box;
   lobes in front, flat neon so shading does not turn them to blobs).
7. **Proof render:** supersampled painter, soft outlines, seamless
   hair balls (no outline/highlight circles), summon-card framing,
   exact part table emitted to Luau.

Reference implementation: `examples/dio_td_unit.py` ->
`output/dio_hero.png` + `dio_td_unit.luau` (317 parts). Fan example
for local evaluation — do not ship franchise likeness in a public
release; ship the method with original characters.
