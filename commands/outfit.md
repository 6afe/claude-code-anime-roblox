---
description: Design a complete Roblox clothing set — classic shirt/pants template plan, welded accessory pieces, colors, texture notes, and Luau code to apply it.
argument-hint: "<outfit description, e.g. 'crimson cyber-ninja outfit, R6, epic rarity'>"
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.12.0 contract governs when older examples conflict. 

Neutral rig must be established before implementation. Finish with the evidence table and actual file paths. Run lune run examples/rig_check_test.luau. STOP on missing results.

Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# /outfit — Roblox Clothing Set Design

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 classic clothing textures + welded accessory meshes (no layered clothing on R6) |
| Rarity | Epic |
| Templates | 585x559 shirt+pants |
| Texture cap | 1024x1024 TD piece, 512 Common |
| Originality | no franchise outfit/emblem/logo, redesign stated |
| Generator style | wrap/blazer/robe/apron when using generate_clothing.py; palette value gap ≥0.22; check_r6_recipes.py for worked outfits |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Lock concept + rarity visual budget
2. [ ] Fill palette table (hexes, 60-30-10, 40-stud contrast)
3. [ ] Break down garments head-to-toe with classic/accessory delivery + why
4. [ ] Write shirt+pants template plan (regions, seams, transparency, deliverable files)
5. [ ] Specify accessory meshes (tri budgets, welds, clipping poses) or state none + performance reason
6. [ ] Write texture notes (atlas, cel shading, glow restraint, upload owner)
7. [ ] Provide apply-in-Luau config + cleanup code
8. [ ] If generator-backed, name style/outfit and run/check 585×559 outputs + palette gap
9. [ ] Finish checklist + pitfalls + IP note

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Accessory-mesh stage only when budget is classic-only, with the performance reason stated. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Layered-clothing plan for R6, seam-critical detail unaddressed, duplicate-stacking apply code, or copied emblem/outfit = FAIL; missing template region plan = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Design a complete, buildable clothing set from this description:

**$ARGUMENTS**

Defaults if unspecified: R6 (classic clothing textures + accessory meshes), epic rarity, anime tower-defense unit,
original design. State assumptions up front and proceed.

## Original-design IP rule

Original outfit only. Genre elements are fine; reproducing a specific
franchise character's signature outfit, emblems, or color blocking is
not. If $ARGUMENTS references an existing character, redesign into an
original outfit keeping only generic genre elements, and say what
changed. No logos, brand marks, or copyrighted symbols on textures.

## Staged workflow

### Stage 1 — Outfit concept
- One-sentence concept, wearer archetype, class/role, rarity tier.
- Visual budget by rarity: Common = classic template only; Rare =
  classic + 1 accessory; Epic = classic + welded top/skirt/coat mesh;
  Legendary = full welded set + glow trim; Mythic = welded set +
  floating ornaments/aura hooks. State the budget and obey it —
  TD games render dozens of units; welded 3D pieces are the most
  expensive choice per unit.
- Rig: R6 classic clothing only (no layered clothing); body proportions are the fixed R6 slabs
  the outfit is designed for.

### Stage 2 — Palette & materials
- Palette table: Role | Color | Hex | Used on. 60-30-10 discipline;
  accent color = element/rarity color, matching VFX/UI.
- Material feel per garment: matte cloth, glossy leather, metal
  trim, glowing accents (emissive-look via bright color + Surface-
  Appearance emissive map, or neon parts for rigid pieces).
- Contrast check at 40 studs: top vs bottom vs skin vs hair must
  separate. Flag any muddy combinations and fix them.

### Stage 3 — Garment breakdown
Head-to-toe list. For each garment: shape/silhouette contribution,
palette role, and which delivery method:
- **Classic texture** (shirt/pants template paint)
- **Welded accessory mesh** (3D volume welded to an R6 part; no layered clothing on R6)
- **Rigid accessory** (hat, pads, belt buckle, weapon, tail, wings)
Explain each choice: volume needs mesh, flat detail needs texture,
hard surface needs rigid. Painted-on volume (fake 3D shading on the
template) is the budget move for Common/Rare — say where it's used.

### Stage 4 — Classic template plan
- **Shirt template** (585×559): what is painted where — torso front/
  back/sides, arms. Collar, chest detail, belt line, sleeve cuffs,
  back emblem (original symbol only). Note seam behavior at torso
  sides and under arms; keep critical detail away from seams.
- **Pants template**: hips, legs front/back/sides, shoes/boots
  painted vs mesh, skirt-over-pants tricks (painted skirt hem on
  hips + welded skirt mesh if budget allows).
- Resolution and style: flat anime cel shading painted in (2-tone
  shadow shapes, clean line work), no photographic textures, no
  noise. Line weight that survives downscaling in game.
- Skin showing through: where template is transparent (sleeveless,
  midriff, thigh-high gap) and skin-tone assumptions.
- File deliverables: `shirt.png`, `pants.png` at template size,
  plus source file (PSD/Krita) kept in repo.

### Stage 5 — Welded accessory pieces plan (budget-gated, never skipped silently)
For each welded piece: mesh shape, tri budget (≤2k per piece TD,
≤4k hero), welded accessory meshes on R6 parts,
deformation test poses (arms overhead, crouch, torso twist),
clipping risks vs hair/weapon/other pieces, texture/atlas plan,
SurfaceAppearance maps (color, normal if needed, emissive trim).
If no welded pieces: say so and give the performance reason.

### Stage 6 — Texture notes
- Atlas strategy: one texture per piece vs shared atlas; max
  1024×1024 per piece for TD units, 512 for commons.
- Cel-shading approach: painted shadow shapes vs Roblox lighting;
  keep base colors slightly desaturated so lighting doesn't blow out.
- Glow trim: emissive map areas, accent hex, intensity restraint
  (glow everywhere = glow nowhere).
- Upload: moderation-safe (no text that reads as profanity/branding,
  no real-world logos), publish under correct owner (group vs user),
  record asset IDs.

### Stage 7 — Applying it in Luau
Provide working Luau for the chosen delivery mix:
- Classic: `Shirt`/`Pants` instances with `ShirtTemplate`/
  `PantsTemplate` IDs, or `HumanoidDescription` fields.
- Welded accessories: `Accessory` instances parented to character,
  or `Humanoid:AddAccessory`, with attachment names.
- A config-table pattern (outfit = data) so units swap outfits by
  ID lookup, plus cleanup when re-applying (remove old Shirt/Pants/
  accessories first — stacking duplicates is the classic bug).
- Note client vs server application and replication for TD units
  (apply on server at spawn, or client-side cosmetic for previews).

### Stage 8 — Checklist & pitfalls
Checkbox list: design → palette → template paint → welded-piece model →
weld/clipping test → texture → upload/moderation → IDs recorded → apply
code tested → in-game check at distance, in crowd, night lighting.
Pitfalls to address: seam misalignment, stretched template areas
(shoulders/hips), welded-piece clipping in attack poses, palette mud,
glow overuse, wrong publish owner, duplicate clothing on re-apply.

## Output format

Reply with exactly these sections, in order:

1. **Assumptions** (only if defaults were chosen; else omit)
2. **Concept & budget** — concept, archetype, rarity, rig, budget
3. **Palette** — table (Role | Color | Hex | Used on) + materials
4. **Garment breakdown** — table (Garment | Shape | Palette |
   Delivery: classic/welded/rigid | Why)
5. **Classic template plan** — shirt regions, pants regions, seams,
   transparency, deliverable files
6. **Welded accessory pieces** — per-piece spec, or "none" + reason
7. **Texture notes** — atlas, resolution, cel shading, glow, upload
8. **Apply in Luau** — config table + apply/cleanup code block
9. **Checklist** — checkboxes
10. **IP note** — one line confirming original design

Be specific: hex codes, template regions, tri budgets, attachment
names, asset-ID placeholders (`rbxassetid://0 -- TODO publish`).

## Quality proof (v1.9, mandatory)

Hair is layered strands, never slabs: use `hair_recipes.luau` quality
tiers (low/td/hero) and cel roles. Before calling a character/unit
done, run `python3 examples/render_r6_proof.py`, LOOK at
`output/hair_proof.png` (front/side/back + TD-distance thumb), and
pass `python3 examples/check_r6_recipes.py`. Clothing: judge the
preview sheet's TD-distance strip and the measured skin-blend gate.
No render look = unverified, say so.
