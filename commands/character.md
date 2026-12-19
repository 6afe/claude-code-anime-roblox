---
description: Design and plan the build of an original anime Roblox character from a description — concept, palette, hair, outfit, face, rarity, Blender build steps, clothing plan, and checklist.
argument-hint: "<character description, e.g. 'sleepy star mage girl, legendary, R6'>"
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.12.0 contract governs when older examples conflict. 

Neutral rig must be established before implementation. Finish with the evidence table and actual file paths. Run lune run examples/rig_check_test.luau. STOP on missing results.

Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# /character — Anime Roblox Character Design + Build Plan

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 classic blocky (R15 only on explicit user demand) |
| Rarity | Epic |
| Role | tower-defense unit |
| Hair budget | <=4k tris TD / <=8k hero, single material |
| Originality | original design, IP rule enforced before design starts |
| Hair/outfit recipes | one of 8 hair styles (incl. drill_curls/side_braid) or a checker-passing variant; outfit style wrap/blazer/robe/apron when generator-backed |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Lock concept (archetype, class, weapon, rarity budget, rig)
2. [ ] Pass silhouette test (recognizable black at 40 studs, 2-3 hooks named)
3. [ ] Fill palette table with hexes + 60-30-10 + contrast check
4. [ ] Specify hair (style, movement, build route, tri budget)
5. [ ] Specify outfit garment-by-garment with classic/accessory split
6. [ ] Specify face + expression variants
7. [ ] Write numbered Blender build steps
8. [ ] Write clothing plan
9. [ ] Add animation archetype/timing + VFX recipe peak within rarity cap
10. [ ] Run/check R6 recipe contracts where applicable (hair bounds/fringe, clothing PNG/palette)
11. [ ] Finish checklist + risks + IP note

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Layered-clothing rows: R6 has no layered clothing - welded accessory meshes instead, stated explicitly. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Generic silhouette, palette without hexes/contrast check, rarity budget exceeded, or any copied signature combo = FAIL and redesign at that stage; a skipped stage = INCOMPLETE output, never silently merged
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Design an original anime character for Roblox from this description:

**$ARGUMENTS**

If the description is missing key details (rig, rarity, role/class,
gender presentation, age vibe), make strong default choices, state
them up front as assumptions, and keep going — do not stall with
questions. Defaults: R6 rig (classic blocky), epic rarity, tower-defense unit.

Generate from first principles (see `first-principles-generation` and
`character-design-systems` skills): decompose the description into a
parameter sheet and build every element procedurally — no premade/free
-model assets, no copied designs.

## Original-design IP rule (non-negotiable)

Create an **original** character. Do not reproduce, trace, or closely
imitate any existing anime/manga/game character — no signature hair +
outfit + color combos, names, symbols, weapons, or poses tied to a
franchise. Genre tropes are fine (school uniform, maid café, shrine
maiden, cyber-ninja); a specific character is not. If $ARGUMENTS asks
for a known character, redesign it into an original character that
keeps only generic genre elements, and say plainly what you changed
and why. Roblox moderation removes infringing assets and can strike
the account/group — originality is also practical protection.

## Staged workflow

Work through these stages in order. Do not skip ahead to build steps
before the design is locked; each stage feeds the next.

### Stage 1 — Concept lock
- One-sentence concept: who they are, their fantasy, their role.
- Personality archetype (cocky, shy, hot-blooded, elegant, feral,
  sleepy, royal, cheerful…) — this drives pose, face, and idle.
- Class/role and weapon or signature prop.
- Rarity tier (Common / Rare / Epic / Legendary / Mythic) and what
  visual budget that buys: Common = classic clothing only; Epic =
  + custom hair/accessory; Legendary = + welded accessory pieces, aura,
  flourish idle; Mythic = + unique rig touches, floating props,
  impact-frame ultimate. State the budget explicitly.
- Rig: R6 always (classic 6-part blocky) unless user explicitly demands R15; styling (chibi / normal) via hair/face/outfit,
  and consistency note vs the existing roster if known.

### Stage 2 — Silhouette first
- Describe the silhouette in words: hair mass shape, shoulder line,
  skirt/coat/cape volume, weapon angle, one asymmetry.
- Silhouette test: recognizable pure-black at 40 studs in a crowd?
  Name the 2–3 shape features that make them identifiable.
- If the silhouette is generic, fix it here — color cannot save it.

### Stage 3 — Palette
- Palette table: role (primary / secondary / accent / hair / skin /
  eyes / weapon glow), color name, hex, and where it appears.
- 60-30-10 discipline: dominant, supporting, pop accent. Accent =
  rarity/element color; it must match VFX and UI rarity color exactly.
- Contrast check: hair vs outfit vs skin must separate at distance;
  avoid muddy mid-tone-on-mid-tone. Note dark-mode/night-map safety.

### Stage 4 — Hair
- Style: length, volume, parting, ahoge/twin-tails/ponytail/bob/
  spiky/etc., and how it moves (sway, bounce, near-still).
- Build route: sculpted mesh in Blender (preferred for signature
  hair) vs catalog accessory. Triangle budget target (≤ 4k tris for
  TD units, ≤ 8k heroes), single material, vertex-color or one
  texture. Attachment point and offset plan.
- Hair color treatment: flat, gradient tips, streaks — and how it's
  achieved (vertex colors / texture painting / separate mesh).

### Stage 5 — Outfit design
- Garment list head-to-toe: top, bottom, footwear, gloves, belt,
  cape/coat, accessories. For each: shape, palette role, material
  feel (cloth, leather, metal, glowing trim).
- Split the outfit into: (a) classic clothing texture (shirt/pants
  template), (b) welded accessory meshes (skirt/coat volume), (c) rigid accessories
  (hat, shoulder pads, weapon). Justify each split by rarity budget
  and performance (many TD units = fewer welded pieces).
- Element/rarity signaling: trim glow, floating ornaments, aura —
  scaled to tier, never Common units with Mythic effects.

### Stage 6 — Face
- Face style: classic decal face vs dynamic head. Expression:
  eyes shape/color, brows, mouth — matched to archetype.
- If custom face texture: layout notes (eyes/brows/mouth placement
  on the head UV), blink variant if supported, expression variants
  for attack/ultimate if budget allows.
- Skin tone and any markings (freckles, scar, face paint) — keep
  readable, not noisy, at TD distance.

### Stage 7 — Blender build steps
Concrete, ordered steps a builder can follow:
1. Blockout on the chosen rig proportions (import rig reference,
   match scale: Roblox studs, character ~5 studs tall standard).
2. Hair sculpt/model → retopology → UV → vertex color/texture.
3. Welded accessory pieces (if any): model, weld/attachment offsets (no layered clothing on R6),
   welds/attachments on R6 parts, test clipping in extreme poses
   (slash, crouch, arms overhead).
4. Rigid accessories + weapon: model, origin/pivot placement,
   attachment naming (HatAttachment, RightGripAttachment, etc.).
5. Materials: single texture atlas (any exception documented with its
   memory/draw-call cost), PBR values that
   survive Roblox lighting (avoid pure black/white).
6. Export: FBX/mesh format settings, scale check, import to Studio,
   accessory fitting, clipping test against idle/attack animations.
7. Publish under the correct owner (group vs user) and record IDs.

### Stage 8 — Clothing plan
- Classic template plan: what goes on the shirt template, what on
  pants, seam/edge considerations, resolution, where details sit
  relative to torso/arm/leg UV regions.
- Welded accessory pieces list with weld/clipping notes, or "none — classic
  only" with the performance reason.
- How it is applied in game (HumanoidDescription / Shirt+Pants IDs /
  accessory IDs) — hand off details to `/outfit` if the user wants
  the full clothing set spec.

### Stage 9 — Animation & VFX hooks (brief)
- Idle attitude (archetype pose), attack type, flourish if rare+.
- Aura/VFX accent color tied to palette; floating props if any.
- Full unit stats/abilities are `/unit` territory — note the hook,
  don't design the whole unit here unless asked.

### Stage 10 — Checklist & risks
- Build checklist (checkboxes) covering design lock → model →
  clothing → import → in-game test at distance → publish/IDs.
- Risks: clipping, deformation, palette muddiness, performance,
  IP similarity — each with the mitigation chosen.

## Output format

Reply with exactly these sections, in order:

1. **Assumptions** (only if defaults were chosen; else omit)
2. **Concept** — one sentence + archetype, class, weapon, rarity,
   rig, proportions
3. **Silhouette** — description + the identifying shape features
4. **Palette** — table (Role | Color | Hex | Used on)
5. **Hair** — style, movement, build route, tri budget
6. **Outfit** — garment list + classic/welded-accessory/rigid split
7. **Face** — expression, style, variants
8. **Blender build steps** — numbered, followable
9. **Clothing plan** — template plan + welded accessory pieces
10. **Animation/VFX hooks** — idle, attack, aura
11. **Checklist** — checkboxes
12. **IP note** — one line confirming original design (and what was
    changed if $ARGUMENTS referenced an existing character)

Be specific: hex codes, tri budgets, attachment names, frame counts
where relevant. Vague adjectives without numbers are not a plan.

## Quality proof (v1.10, mandatory)

Hair is layered strands, never slabs: use `hair_recipes.luau` quality
tiers (low/td/hero) and cel roles. Before calling a character/unit
done, run `python3 examples/render_r6_proof.py`, LOOK at
`output/hair_proof.png` (front/side/back + TD-distance thumb), and
pass `python3 examples/check_r6_recipes.py`. Clothing: judge the
preview sheet's TD-distance strip and the measured skin-blend gate.
No render look = unverified, say so.

STOP: hair fringe must be Lock/Cap CornerWedge geometry from
`hair_recipes.luau` (v3) — a Wedge/Block fringe or Block cap is the
slab/helmet failure and fails validation. Measured fringe taper must
be ≤0.35 (bob blunt exempt), fringe bottom ≥ +0.10 (eyes clear), and
`check_r6_recipes.py` must pass before presenting. Optional per-unit
seed for variation; layer-1 silhouette is never jittered.
