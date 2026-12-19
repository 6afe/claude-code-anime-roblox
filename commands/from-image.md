---
description: Recreate a character from a reference image as a finished Roblox R6 anime tower-defense unit — analyze image, extract design spec, generate clothing textures, build hair/accessories, assemble full R6 rig, iterate visually against the reference.
argument-hint: "<reference image> [notes, e.g. 'my OC, legendary rarity, fire element']"
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.12.0 contract governs when older examples conflict. 

Neutral rig must be established before implementation. Finish with the evidence table and actual file paths. Run lune run examples/rig_check_test.luau. STOP on missing results.

Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# /anime-roblox:from-image — Reference Image → Finished R6 Unit

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 (Head 1.2^3, Torso 2x2x1, Arms/Legs 1x2x1, ~5 studs) |
| Rarity | Epic |
| Role | tower-defense unit |
| Clothing PNGs | 585x559 verified |
| Face PNG | 512x512 |
| Comparison gate | min 3 rounds, every row >=4, total >=25/30 |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Run IP check before any building and state verdict
2. [ ] Extract design spec (palette hexes, hair, face, outfit, emblem, weapon) marking inferred parts
3. [ ] Map every element to R6 construction in a table
4. [ ] Generate clothing textures and verify 585x559
5. [ ] Build hair/accessories/weapon at R6 scale within poly budgets
6. [ ] Assemble full R6 rig Luau config ready to run
7. [ ] Run visual comparison gate rounds with per-row scores

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Aura row only below Epic rarity; weapon row only for a provably weaponless design. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Copyrighted character copied 1:1, unverified PNG size, or declaring done below the comparison gate (or before 3 rounds) = FAIL; no screenshots = INCOMPLETE, list exactly what to capture
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


The user provides a picture of a character (attached image or path) plus
optional notes in $ARGUMENTS. Recreate it in Roblox on the classic R6
rig with clothing and everything, designed to R6 measurements, full
Motor6D rig. Follow the `image-to-roblox-character` skill end to end.

Defaults if unspecified: R6 rig, epic rarity, tower-defense unit,
original-design rules enforced (below).

## Step 0 — IP check (before any building)

Decide whose character this is:

- User's own/original character → replicate closely, say so.
- Copyrighted anime/manga/game character → do NOT copy 1:1. State
  plainly that Roblox moderation removes infringing assets and risks
  the account, then propose the inspired-by redesign: keep archetype/
  vibe, change emblem (always original), exact color scheme, and the
  signature hair+outfit combination. Build the redesign.
- Uncertain → ask one question, or default to inspired-by.

## Step 1 — Analyze and write the design spec

Use vision on the image. Output the spec in chat before building:
archetype/role, hex palette, hair (style/clumps/color/fringe), face
(eyes/brows/mouth/marks), outfit top/bottom piece by piece with trim
placement, emblem (flagged for redesign if copied), accessories,
weapon, aura/element, silhouette hooks. Note anything inferred
(back view, occluded parts) as inferred.

## Step 2 — Map to R6 construction

Table every spec element → R6 construction: shirt texture regions,
pants texture, hair mesh, face decal, accessory meshes, weapon weld,
aura. R6 body is fixed (Head 1.2³, Torso 2×2×1, Arms/Legs 1×2×1,
≈5 studs); identity lives in hair/texture/accessories. Name what
cannot transfer (realistic anatomy, fingers, cloth sim) honestly.

## Step 3 — Generate clothing textures

Fill the SPEC in `examples/generate_clothing.py` from the design spec
(extend the drawing code for design-specific details: stripes, buttons,
two-tone sleeves, scarf print). Run it; verify both PNGs are 585×559.
Show the user the generated templates. Upload steps: Creator Hub →
Shirts/Pants; record asset IDs. Seams: bands at identical y across
faces; cel shadow tone; original emblem; hand/boot zones painted.

## Step 4 — Hair, accessories, weapon

Adapt `examples/anime_blockout.py` parameters (spike count/length,
colors, flare, weapon) or write the bpy build for this character.
Origins at weld points, R6 scale, poly budgets respected. Export FBX,
import in Studio, verify against a default R6 rig. Face decal: draw
512×512 PNG per spec (eyes ~40–45% from chin), upload, Decal on Head
front.

## Step 5 — Assemble the unit

Fill the config in `examples/r6-unit-assembly.luau` (skin hex, shirt/
pants/face/hair/weapon IDs, aura color if epic+, scale if boss) and
give the user the ready-to-run Luau. Full rig: 6 parts, Motor6Ds
(RootJoint, Neck, Shoulders, Hips), RigType R6, clothing, face, hair
weld, weapon weld, aura. Idle/attack animation check for clipping.

## Step 6 — Visual comparison gate

Ask for / take Studio screenshots: front, back, side, TD distance,
thumbnail (generator preview sheets are round 1 evidence). Score each
round 0–5 per row — silhouette, palette, hair, outfit, face,
weapon/accessory — against the measured spec, fix the lowest row,
one change per round. **Minimum 3 rounds; done only when every row
≥ 4 and total ≥ 25/30** (see `image-to-roblox-character` §6). Report
scores per round; end by naming remaining R6-inherent differences
honestly. Never declare done below the gate.

## Output format

1. IP verdict + any redesign changes
2. Design spec (as extracted)
3. R6 construction map
4. Generated clothing templates (files + how to upload)
5. Hair/accessory/weapon build (script + import steps)
6. Assembly Luau config, ready to run
7. Comparison-loop instructions + what to screenshot for iteration
