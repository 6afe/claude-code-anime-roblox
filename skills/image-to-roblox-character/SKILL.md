---
name: image-to-roblox-character
description: Recreate a character from a reference image as a Roblox R6 anime tower-defense unit — analyze the image with vision, extract a design spec (hair, face, outfit, accessories, weapon, palette), map every element to R6 construction (classic clothing textures generated programmatically, hair/accessory meshes at R6 scale, face decal, aura), build in Blender/Studio, and iterate with a visual comparison loop against the reference. Use when the user provides a picture of a character and wants it built in Roblox, converted to an R6 unit, or matched as closely as possible with clothing and full rig.
---

# Image → Roblox R6 Character

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 fixed measurements |
| Clothing | 585x559 verified PNGs |
| Face | 512x512, eyes ~40-45% from chin |
| Gate | min 3 comparison rounds, rows >=4, total >=25/30 |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Run IP guardrail before anything
2. [ ] Analyze reference into written design spec (inferred parts marked)
3. [ ] Map every element to R6 construction
4. [ ] Generate clothing textures programmatically + verify sizes
5. [ ] Build hair/accessories/weapon in Blender at R6 scale
6. [ ] Assemble full R6 unit
7. [ ] Run visual comparison gate to threshold

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Aura only below Epic; back-view details marked inferred, never invented as fact. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** 1:1 copy of copyrighted character, wrong PNG dimensions, or done declared below gate = FAIL; missing comparison screenshots = INCOMPLETE with exact shot list
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


The user gives you a picture. Your job: a finished R6 unit in Roblox that
reads as that character — same hair, face, outfit, colors, weapon, aura —
built on the classic 6-part blocky rig (Head, Torso, Left/Right Arm,
Left/Right Leg) at exact R6 measurements, fully rigged with Motor6Ds.

Pipeline: **analyze → spec → map to R6 → generate/build → compare → iterate.**
Never skip the spec step: it is what makes iteration converge instead of
random tweaking.

## ⚠️ IP Guardrail — Check Before Anything Else

> **Whose character is in the picture?**
>
> - **User's own / original character** (their drawing, commission, OC,
>   AI-generated for them): replicate as closely as R6 allows. Full speed.
> - **Copyrighted anime/manga/game character**: do NOT recreate it 1:1.
>   Roblox moderation removes infringing clothing/meshes/faces, and repeat
>   offenses risk the account and the game. Instead build an **original
>   inspired-by design**: keep the genre/archetype and general vibe, change
>   the distinctive combination — emblem/logo (always invent your own),
>   exact color scheme, signature hairstyle+outfit pairing, weapon shape,
>   name. Tell the user plainly what you changed and why, before building.
> - **Uncertain**: ask, or default to inspired-by. "Everyone does it" is
>   not a defense when the takedown lands.
>
> Practical test: could a fan name the source character from your finished
> unit's silhouette + colors + emblem? If yes, change at least two of the
> three. This rule overrides "match the picture exactly" requests.

## 1. Analyze the Reference Image (Vision)

Look at the image and extract a written design spec. Be exhaustive and
specific — hex colors, not "reddish"; shapes, not "cool hair".

```markdown
## Design Spec — <name>
- Archetype/role: ronin swordsman, melee DPS
- Palette: primary #1A1A26, secondary #2E2E42, accent #F2762E,
  emblem #FFC53D, skin #F5C99B
- Hair: spiky, swept back, 12-14 fat clumps, ember red #D9401F,
  fringe above eyes, ahoge; length to shoulders
- Face: determined shonen eyes, amber iris, angled brows, small smirk,
  scar on left cheek
- Outfit top: long dark coat, V opening, orange collar/hem trim,
  belt, gold diamond emblem on back
- Outfit bottom: dark pants, orange side stripe, black boots to shin
- Accessories: shoulder pad (right only), long scarf, back katana
- Weapon: katana, black handle, orange guard, oversized 1.4x
- Aura/VFX: orange ember motes, ground ring
- Silhouette hooks: hair mass, coat flare, back katana diagonal
```

Extraction checklist:

- [ ] Hair: style, clump count/direction, length, color(s), fringe, ahoge
- [ ] Face: eye shape/color, brows, mouth, marks (scar, blush, bandage)
- [ ] Skin tone hex; outfit pieces top→bottom with colors per piece
- [ ] Trim/accent placement (collar, cuffs, hem, belt, stripes)
- [ ] Emblem/logo: shape, color, position — **flag for IP redesign**
- [ ] Accessories: hat, scarf, pads, cape, tail, ears, floating items
- [ ] Weapon: type, size vs body, colors, carry position
- [ ] Aura/element: color, particles, ground effect
- [ ] Proportions in image vs R6: what must be exaggerated/ignored
      (R6 body is fixed; identity moves to hair/texture/accessories)

If the image is a single front view, infer back/sides from the archetype
(back emblem, coat tails) and say what you inferred. If details are
occluded, design them consistent with the visible language — do not stall.

### 1.1 Measure, don't eyeball

The spec must carry numbers the build and the scoring gate (§6) can
check. Measure from the reference before building:

- **Proportions in head-widths:** hair width vs head width (target
  1.1–1.8× on R6; >1.85× breaks the 2.2-stud hair budget), hair top
  height above head, tail/skirt/coat bottom as a fraction of body
  height, weapon length vs body height (TD weapons 0.5–0.9× body).
  Convert to studs against the fixed R6 body (Head 1.2, total ≈5) and
  write the stud values into the spec — "big hair" is not a spec,
  "hair 1.9 studs wide, top y +1.4, twin-tail tips y −1.5" is.
- **Palette by sampling:** pick hex from flat-lit areas (not highlights
  or shadow), one value per role: hair base/shade/accent, outfit
  base/secondary/trim, skin, iris, weapon. Note each color's share of
  the silhouette (60-30-10 check) and the base↔trim hue relation
  (analogous/triadic/split-complementary/complementary). Game lighting
  washes color out: plan +10–15% saturation over the sampled hex.
- **Silhouette hooks ranked:** list the 2–3 shapes that identify the
  character at black-fill (hair mass, weapon diagonal, skirt flare).
  Everything else is detail budget. If a hook can't exist on R6
  (flowing dress, thin limbs), name its R6 substitute now (painted
  pleat hem, flare cone, oversized accessory), not after building.

## 2. Map Every Element to R6 Construction

R6 measurements (studs): Head 1.2×1.2×1.2, Torso 2×2×1, Arms 1×2×1,
Legs 1×2×1, total height ≈5. Joints: RootJoint, Neck, Left/Right
Shoulder, Left/Right Hip (standard C0/C1 — see `roblox-character-modeling`).

| Reference element | R6 construction | How |
|---|---|---|
| Coat/jacket/uniform top | Shirt texture (585×559) | Generate with `examples/generate_clothing.py` SPEC: base/secondary/trim, jacket V, collar, belt, emblem on back |
| Sleeves, cuffs, gloves | Shirt template arm regions | Sleeve base + trim band + skin/glove hand zone (bottom 30px of arm faces) |
| Pants, skirt print, boots print | Pants texture (585×559) | Same generator: base, side stripe, boot zone bottom ~34px of leg faces |
| Skirt/coat flare, robe tails | Welded cone/flare mesh at hip line | Blender blockout (`examples/anime_blockout.py`), weld to Torso |
| Hair | Accessory/welded MeshPart over Head | Tapered cone clumps in Blender at R6 scale, origin at scalp, weld to Head |
| Face | Decal on Head front | Draw 512×512 PNG: eyes/brows/mouth per spec, upload, Decal Face=Front |
| Hat, horns, ears, scarf, pads | Accessory meshes | Blender primitives → MeshPart, weld to Head/Torso/Arm |
| Cape, wings, back weapon | Welded MeshPart on Torso back | Diagonal carry reads best; keep clear of hair |
| Weapon in hand | Welded MeshPart to Right Arm | Grip at hand zone (arm center Y-0.8), scale per rarity |
| Skin tone | Part Color on all 6 parts | Hex from spec; clothing transparency shows it at neck/hands |
| Aura, element glow | ParticleEmitter + PointLight | Color = accent; rate capped (≤24 idle), epic+ only |
| Body proportions | **Nothing — R6 is fixed** | Chibi/normal feel via hair mass, face size, outfit; boss scale via Model:ScaleTo |

What does NOT transfer from image to R6: realistic anatomy, fingers,
flowing cloth simulation, fine fabric detail, gradients smaller than
~8px on the template. Say so when the user expects them; sell the
stylized read instead — at TD camera distance, bold shapes win.

## 3. Generate the Clothing Textures Programmatically

Do not hand-wave the outfit: generate it. `examples/generate_clothing.py`
(PIL) draws both 585×559 templates from a SPEC dict extracted in Step 1.

Template regions (exact, x/y top-left, identical for shirt and pants):

| Region | Position | Size |
|---|---|---|
| Torso up / front / back / down | (231,8) / (231,74) / (427,74) / (231,204) | 128×64 / 128×128 / 128×128 / 128×64 |
| Torso right / left side | (165,74) / (361,74) | 64×128 |
| Right limb faces L/back/R/front | x 19/85/151/217, y 355 | 64×128 each |
| Left limb faces front/L/back/R | x 308/374/440/506, y 355 | 64×128 each |
| Limb up / down caps | (217,289)/(217,485) and (308,289)/(308,485) | 64×64 |

Rules that make generated clothing look designed, not filled:

- **Seams:** any horizontal band (collar, belt, cuff, boot top) must sit
  at the **same y** on every face it crosses, or it breaks at the wrap.
  The generator does this by construction — keep it that way when editing.
- **Cel shading:** one hard shadow tone (base × ~0.78) along bottom/side
  edges of each region. Roblox lighting will not anime-shade for you.
- **Emblem** centered on torso back (and front only if no jacket opening);
  keep 6–8px margin from region edges. Original emblem only (IP rule).
- **Hand zone:** bottom ~30px of arm faces = skin or glove color.
  **Boot zone:** bottom ~34px of leg faces + sole cap, all four faces.
- **Transparency** shows skin: neckline, torn sleeves, open jacket sides.
  Keep real coverage — fully transparent clothing fails moderation.
- Extend the generator for the specific design (stripes, buttons, pocket,
  scarf print, two-tone sleeves) rather than settling for flat color.
  Bold shapes, 2–3 tones; fine detail dies at 585×559 and TD distance.

Upload: Creator Hub → Development Items → Shirts/Pants → upload PNG
(exactly 585×559). Note the asset IDs; they go into the assembly config.
Clothing uploads are moderated — original designs only, upload early.

## 4. Build Hair, Accessories, Weapon (Blender at R6 Scale)

Start from `examples/anime_blockout.py`: true R6 boxes (feet Z=0, facing
-Y) + hair spikes + coat flare + katana, self-check prints dimensions.
Adapt parameters to the spec: spike count/length/tilt, hair color,
flare size, weapon type/scale, pads/scarf/cape pieces.

- Hair clumps: fat tapered cones, sharp tips, clear flow direction,
  fringe above the eye line (face front is -Y; eyes ≈ z 4.35).
- Model each accessory as its own object, origin at its weld point
  (scalp for hair, torso back for cape/katana, hand for weapon).
- Export FBX per part (scale 1, -Z forward/Y up, triangulated), import
  via Asset Manager/3D Importer, verify size against a default R6 rig.
- Budgets: unit total ~2,500–4,500 tris common–rare, hair ≤ ~2,000.
  Many units on screen is the constraint, not close-up beauty.

## 5. Assemble the Full R6 Unit (Studio / Luau)

Use `examples/r6-unit-assembly.luau`: builds the 6 parts at exact
dimensions, Motor6D joints with standard C0/C1, Humanoid RigType R6,
Shirt/Pants instances, face Decal, hair Accessory welded to Head,
weapon welded to Right Arm, aura emitter + light, unit flags
(CanCollide/CanQuery/CanTouch false, Massless, anchored root).

Fill the config from the spec: skin hex, shirt/pants/face/hair/weapon
asset IDs, hair color, aura color (epic+ only), scale (bosses only).
Animations: any R6 clip plays on this rig — idle/attack from the
`anime-animation-style` skill; check hair/weapon clipping in the real
idle pose, not T-pose.

## 6. Visual Comparison Gate (Score, Iterate, Never Declare Early)

Building once and declaring done is how units end up "close enough"
and wrong. The gate: **minimum 3 comparison rounds**, each scored
against the rubric below, and the unit is not done below the gate —
no exceptions for "looks fine to me".

### 6.1 The loop (each round)

1. Screenshot the unit: front, back, side, three-quarter — the same
   angles as the reference (a missing angle keeps the gate INCOMPLETE,
   it is never scored from imagination) — plus TD distance
   (~60 studs) and card thumbnail size. Before Studio exists, the
   generators' preview sheets (`clothing_preview.png`,
   `faces_preview.png`) are round 1's evidence.
2. Score every rubric row 0–5 against the **measured spec** (§1.1),
   writing the evidence ("hair 1.6 studs wide vs spec 1.9 — narrow"),
   not adjectives.
3. Fix the **lowest-scoring** row first, one change per round:
   adjust generator spec, hair recipe parameters, or weld offsets;
   re-upload/re-import only what changed.
4. Re-screenshot, re-score. Rounds continue past 3 until the gate
   passes; remaining differences must be R6-inherent (blocky limbs,
   flat face) and named honestly in the handover.

### 6.2 Scoring rubric and gate

| Row | 5 = | 3 = | 0–1 = |
|---|---|---|---|
| Silhouette | Hooks read at black-fill, TD distance; measured widths within 10% of spec | Hooks present but undersized/oversized | Generic R6 blob; hook missing |
| Palette | Hex roles match spec (+lighting saturation), 60-30-10 holds, trim pops | Right hues, muddy values or trim lost | Wrong element read; colors clash/wash |
| Hair | Style, mass, fringe, ties match recipe; no floating/helmet | Right style, mass or fringe off | Wrong style or helmet hair |
| Outfit | Blocks, trim bands seam-aligned, emblem correct side, back designed | Archetype reads, details/seams off | Flat color slabs; back blank |
| Face | Expression set reads at thumbnail, eyes at 40–45% from chin | Reads close-up only | Forehead face / eyes covered by fringe |
| Weapon/accessory | Size vs body matches spec, grip welded to hand zone, no clip in attack pose | Present, size/grip off | Floating, clipping, or missing |

**Gate: every row ≥ 4 and total ≥ 25/30, after ≥ 3 rounds.** A row at
3 means "recognizable but not respectable" — iterate it. Report the
scores per round in the handover; a single final score with no round
history is not evidence. If the gate cannot pass (reference demands
non-R6 anatomy, IP redesign moved the design), say which row, why,
and what the user must decide — never silently lower the gate.

Common first-round failures: hair too small (scale clumps up 1.2×),
colors washed out under game lighting (raise saturation 10–15%),
emblem mirrored on back (draw it unflipped), belt misaligned
shirt↔pants (same y in both generators), face eyes too high, weapon
grip floating (weld offset to hand zone), skirt painted on the pants
torso region where the shirt hides it (paint it on the shirt hem).

## 7. Deliverables Checklist

- [ ] IP check done: original/own character, or inspired-by redesign
      with changes stated to the user
- [ ] Written design spec extracted from the image (hex palette, hair,
      face, outfit, accessories, weapon, aura, silhouette hooks)
- [ ] Shirt + pants PNGs generated at 585×559, seams aligned, cel shading,
      emblem original; uploaded, asset IDs recorded
- [ ] Hair/accessory/weapon meshes built at R6 scale, budgets respected,
      imported and size-verified against a default R6 rig
- [ ] Face decal drawn per spec, uploaded, on Head front
- [ ] Unit assembled: 6 R6 parts exact dimensions, Motor6Ds standard
      C0/C1, RigType R6, clothing/face/hair/weapon/aura attached
- [ ] Idle/attack animation plays without clipping hair/weapon
- [ ] Comparison gate passed: ≥3 scored rounds, every rubric row ≥4,
      total ≥25/30, round scores reported, R6-inherent differences named
- [ ] Readability: silhouette distinct, element/rarity read at distance,
      aura only if epic+
