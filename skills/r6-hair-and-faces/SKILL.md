---
name: r6-hair-and-faces
description: Build anime hair and expression faces for classic R6 Roblox characters — layered-strand hair construction recipes (11 styles incl. enemy wild_mane/hooded) with quality tiers (low/td/hero), cel-shading roles derived from one base color, sizes in studs relative to the 1.2-stud Head, proof renders with measured gates; plus a 9-expression face decal set (neutral, happy, angry, determined, hurt, surprised, smirk, sleepy, menacing) generated with PIL and swapped by unit state in Luau. Use when making hair for an R6 unit, fixing helmet hair or floating spikes, drawing faces, or wiring expression swaps for tower-defense units. Original characters only.
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.13.0 contract governs when older examples conflict. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# R6 Hair & Faces — Construction Recipes and Expression Sets

> **v1.11 PhoenixSuite R6 (Astra): also apply `phoenix-suite-r6`.**
> Read `skills/phoenix-suite-r6/R6.md`; run `examples/RigCheck.luau`
> `inspect` on the neutral mannequin BEFORE styling (any issue =
> STOP), measure the visible head (never a=1 from Part.Size), use
> the grouped-mass/Bézier-lock contract + fringe audit (iris
> coverage ≤.20) on top of the recipes below. NOT Studio-tested at
> integration; verify on the target rig.

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Hair budget | td tier 20-30 parts, low <=14, hero <=32; proof render + metrics gate mandatory (§9) |
| Face | 512x512 decal set, 9 expressions mandatory |
| Coordinate frame | R6 head weld/attachment named with offsets |
| Roster rule | hair mass + face readable across the whole roster at TD distance |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Apply coordinate frame + hard rules
2. [ ] Pick/derive style recipe with parameters
3. [ ] Translate to Blender blockout
4. [ ] Build full expression set
5. [ ] Wire face swapping for TD states
6. [ ] Pass hair+face quality gate
7. [ ] Check roster-scale readability

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Face-swap row only for a static display character (expression set still mandatory). Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Over-budget hair, single-expression face, or unreadable at TD distance = FAIL; missing attachment/offset spec = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Hair + face = identity on R6. The body is six identical slabs for every
unit in the roster; the hair silhouette and the face decal are what a
player actually recognizes. This skill is the build spec: exact part
counts and sizes, not vibes. Runnable companions:
`examples/hair_recipes.luau` (primitive builder + recipe tables) and
`examples/generate_faces.py` (expression set generator).

**IP rule:** original hairstyles/faces only. Genre vocabulary (twin-tails,
ahoge, spiky shonen hair) is fine; a specific copyrighted character's
exact hair + face + outfit combination is not — redesign into an
inspired-by original and say what changed.

## 1. Coordinate Frame and Hard Rules

Origin = Head center. Head is a **1.2 × 1.2 × 1.2 stud** cube:

| Landmark | Value |
|---|---|
| Head top | y = +0.60 |
| Head sides | x = ±0.60 |
| Face front | z = −0.60 (Front surface, −Z) |
| Head back | z = +0.60 |
| Eye line (decal) | y ≈ +0.05 to +0.15 — fringe bottom stays **above y = +0.18** |
| Chin | y = −0.60; neck/torso top below that |

Non-negotiables, every style:

- **Cap first.** A cap block ~1.34 × 0.5 × 1.34 at y ≈ +0.43 (0.07
  overhang per side). Wider than 1.45 or taller than 0.65 reads as a
  helmet/hat, not hair. The cap is what every clump overlaps.
- **No floating parts.** Every spike/clump base overlaps the cap (or its
  parent segment) by **≥ 0.15 studs**. A spike that merely touches at a
  point detaches visually the moment the Neck motor rotates.
- **Fat clumps, sharp tips.** Minimum clump width 0.30 studs for main
  spikes (0.12–0.15 only for ahoge/strand accents). Thin spikes read as
  sea urchin / crown of nails at TD distance.
- **Wedge = spike.** `WedgePart` (Luau) / prism extrude (Blender) with
  the slope facing the flow direction. Block = sheet/lock/cap. Ball =
  tie/bun/knot only. Cylinder = braid segment / hair ring only.
- **Silhouette budget.** Total hair width ≤ 2.2 studs (twin-tails are
  the widest legal style) and top ≤ y = +1.55 for roster units; bosses
  may exceed via whole-model `ScaleTo`, not bigger hair alone. Hair
  wider than the 2-stud torso collides visually with neighboring units
  on placement pads.
- **Color roles, not colors.** Every part is `Base`, `Shade` (Base
  darkened ~25%, hue shifted slightly blue), or `Accent` (ties, bands,
  tips). Two-tone gradient tips are an epic+ signal — do not spend them
  on commons. Hair value must differ from skin value by ≥ ~30% or the
  face disappears into the hair mass in thumbnails.
- **Attachment.** Blockout/primitive hair: `WeldConstraint` each part to
  the Head, `CanCollide/CanQuery/CanTouch = false`, `Massless = true`.
  Finished hair: one MeshPart in an `Accessory`, `HatAttachment` on the
  Head, weld offset so the recipe origin (Head center) lands correctly.
  Test in the real idle pose, not T-pose — Neck pitch moves fringe into
  or out of the eyes.

## 2. Style Recipes

Part counts include mirrored sides. Full size/offset/rotation tables
live in `examples/hair_recipes.luau` — build from there, tune here.
Sizes below are the load-bearing ones (studs).

### 2.1 Spiky — 12 parts (shonen protagonist, fire/lightning melee)

Cap + center fringe wedge (0.44×0.62) + mirrored fringe sides + hero
spike (0.46×1.05, pitched −28° forward over the fringe) + mirrored
crown spikes (0.48×0.95, roll ∓30°) + mirrored back spikes in Shade +
back-center spike + mirrored side spikes (roll ∓52°).

- Silhouette: starburst, tallest point y ≈ +1.5, one spike breaks the
  front outline (the hero spike) — without it, spiky reads as a crown.
- Flow: everything radiates up/back except the hero spike. Random
  directions = explosion, not hairstyle.
- Failures: spikes too thin/long (urchin); all spikes same length
  (sun icon); fringe spikes covering eyes (raise fringe, pitch back).

### 2.2 Long straight — 13 parts (elegant caster, healer, ice/light)

Cap + 3 fringe wedges + mirrored side locks (0.30×1.55 blocks at
x = ±0.70, z = −0.30, framing the face) with wedge tips + back sheet
(1.30×2.05×0.30 at z = +0.64, Shade) + 3 pointed back tips + accent
shine band across the fringe top.

- Silhouette: tall rectangle behind, face framed by two verticals.
  The side locks do the identity work from the front; the sheet does
  it from behind (TD camera often sees backs).
- Sheet bottom at y ≈ −1.55 (waist) maximum for TD units. Longer
  sheets clip the torso, weapon, and placement pad in attack/death
  animations. Hero units: split sheet into 2–3 hinged segments and
  sway by code; never skinned hair for mass units.
- Failures: sheet as one flat slab with square bottom (cape, not hair
  — pointed tips are mandatory); side locks behind the shoulders
  (invisible from front); shine band floating off the fringe.

### 2.3 Twin-tails — 14 parts (cute, fast, wind/water)

Cap + fringe + mirrored accent tie balls (0.34) at x = ±0.72,
y = +0.62 + mirrored 3-segment tails (0.46 → 0.40 → 0.32 wide wedges,
each segment overlapping the last, angled back ~12°) + mirrored short
side locks.

- Silhouette: widest style; tail tips at x ≈ ±1.05, y ≈ −1.55. The
  taper + inward curl of the last segment (roll reverses sign) is what
  makes it hair instead of two traffic cones.
- Tie height sets personality: high ties (y +0.62) = energetic; low
  ties (y +0.05, behind ears) = gentle. Pick one, commit.
- Failures: tails perfectly vertical (curtains); segments butt-joined
  without overlap (visible steps when Neck moves); ties same color as
  hair (the accent tie is the focal point — spend the trim color here).

### 2.4 Messy — 12 parts (lazy genius, support, comedy)

Offset cap (roll 4°) + asymmetric fringe (one long wedge to y ≈ +0.0,
one short) + 4 crown/back clumps + one flipped side clump + one flat
side + 2-segment ahoge in Accent.

- The rule that makes messy work: **80% of clumps flow one direction**
  (swept left in the recipe), 20% rebel. Truly random = damage.
- Ahoge is oversized on purpose (total ~0.9 studs of arc). A realistic
  ahoge is invisible at TD distance; pair it with the asymmetric fringe
  so the style still reads when the ahoge doesn't.
- Failures: clumps pointing at each other (collision read); fringe long
  wedge covering one eye completely (mysterious is epic+ only, and even
  then one eye stays visible).

### 2.5 Ponytail — 9 parts (sporty, archer, lightning/wind)

Swept cap (pitch 6°) + diagonal fringe sweep + one side lock + accent
tie ball at back-top (z = +0.62, y = +0.72) + 4 tail segments curving
down the back (z ≈ +1.0, tips y ≈ −1.85), Shade on lower segments.

- Silhouette: clean head from front, single tail hook from side/back.
  Cheapest style — good default for commons so rare styles stand out.
- Tail must not cover the back emblem / back accessory slot: offset
  tail x by +0.12 or shorten to 3 segments if the unit has a back
  emblem (see clothing generator — emblem lives on torso back).
- Failures: tie buried inside cap (invisible accent); tail segments
  in a straight line (rope, not hair — curve the z offsets); fringe
  sweep covering both brows (face reads sleepy).

### 2.6 Bob / hime — 10 parts (stoic, shrine, academy)

Flat cap (1.40×0.46) + straight fringe block (1.28×0.44 at z = −0.62)
with Shade band at its bottom edge + mirrored side sheets
(0.26×1.00×1.32) + back sheet + accent band at the bottom edge all
around (y = −0.46) + shine band.

- Silhouette: blunt rectangle, dead-level bottom edge. The accent
  bottom band is what separates "bob" from "helmet" — it draws the
  hairline where hair ends and neck begins.
- Sheets stay thin (0.26). Thick sheets + rounded cap = helmet, the
  #1 bob failure. Cap top stays flat; volume comes from width.
- Failures: fringe bottom below y +0.18 (eyes covered — hime fringe is
  straight but still above the eyes); side sheets shorter than back
  sheet (uneven edge reads as a mistake, not a style).

## 3. Blender Blockout Translation

Same recipe table, Blender units = studs, character facing −Y, feet at
Z = 0 (Head center at Z ≈ 4.4 on a 5-stud unit — or model hair alone
with origin at Head center and place on import):

| Luau part | Blender primitive | Notes |
|---|---|---|
| Block | Cube, scaled to Size | Bevel modifier 0.02–0.04, 2 segments — hard 90° edges read as boxes, slight bevel reads as sculpted clump |
| Wedge | Cube with top edge collapsed / prism extrude | 8 verts; taper the tip edge to ~30% width for a clump point, not a knife edge |
| Ball | UV sphere 12×8 | Ties/buns only; higher res is wasted at unit scale |
| Cylinder | Cylinder 10 sides | Braid segments, hair rings |

Workflow: block out from the recipe → screenshot front/back/side at TD
distance → fix silhouette (scale clumps 1.2× before adding parts) →
join, retopo/sculpt the winner into one MeshPart (hair ≤ ~2,000 tris
for roster units) → bake Base/Shade as vertex colors or a small
texture → export FBX scale 1.0 → import, weld via Accessory, verify
against a default R6 rig. Primitive-welded hair from the Luau builder
is acceptable for commons and blockout; it is not the hero-unit finish.

## 4. Face Expression Set

Generate the set with `examples/generate_faces.py` (PIL): six 512×512
transparent PNGs — **neutral, happy, angry, determined, hurt,
surprised** — plus a preview sheet on skin-tone head blocks. Look at
the sheet before uploading anything.

Geometry contract (why one script draws all six): eye centers, eye
size (86×118 tall ovals), and mouth center are **identical** in every
expression; only brows, lids, mouth, blush, and tears change. Drawn
separately, eye position drifts and the face jumps on swap.

- Eye centers at 55% of canvas height (≈45% from chin). Higher =
  forehead face on the blocky head.
- Iris gradient dark-top → bright-bottom, pupil, one big highlight
  upper-left + one small lower-right. Iris color = element accent.
- Brows carry emotion at distance: angry +26° inner-down, determined
  +18°, hurt −20° inner-up, surprised raised +30px. Mouth confirms.
- Lids narrow the eye for angry/determined: translucent warm-brown
  shadow clipped inside the eye ellipse — never a baked skin tone
  (the decal must work over any BodyColors skin).
- One personality marker per face (blush in the example). Fangs, scar,
  beauty mark: spec options for specific units, not defaults.
- Features stay in the central region of the 512 canvas so nothing
  wraps onto the head sides on the rounded default head mesh.

Re-skin per unit: change iris/brow/blush in the script's `SPEC`, re-run.
Keep line weight and eye size consistent across the roster; vary iris
color and one marker. Heterochromia is legendary+ only.

## 5. Face Swapping in TD Units

Upload each expression as a Decal image (moderation applies to every
one — upload early, keep source PNGs, no text in faces). Record IDs in
the unit config, preload by applying each once on a hidden dummy if
first-swap pop is visible, then swap `Decal.Texture`:

```luau
-- Unit config carries the set; controller hooks drive the state.
local FACES = {
	neutral = "rbxassetid://0",    -- replace with uploaded IDs
	determined = "rbxassetid://0",
	hurt = "rbxassetid://0",
	happy = "rbxassetid://0",
	angry = "rbxassetid://0",
	surprised = "rbxassetid://0",
}

local function setFace(unit: Model, state: string)
	local head = unit:FindFirstChild("Head")
	local decal = head and head:FindFirstChild("face")
	if decal and decal:IsA("Decal") and FACES[state] then
		decal.Texture = FACES[state]
	end
end

-- Wire to examples/td_animation_controller.luau:
--   OnFace = function(state) setFace(unit, state) end
-- Attack/ability -> determined, death -> hurt, back to idle -> neutral.
-- Victory/emote -> happy; ability charge (boss) -> angry; summon -> surprised.
```

Rules: swap on state change only (not per frame); hurt flash on damage
needs a timer back to neutral (0.35s) or the unit stays hurt forever;
never swap to an unmoderated/pending asset ID (blank face in game).

## 6. Quality Gate (Hair + Face)

Score before calling a unit's head done; below gate = iterate, not ship:

- [ ] Silhouette: style identifiable from black-fill front/back at TD
      distance; width ≤ 2.2 studs, top ≤ y +1.55 (roster units)
- [ ] No floating parts: every clump overlaps cap/parent ≥ 0.15 studs,
      checked with Neck pitched/rolled through idle + attack poses
- [ ] Fringe above eye line (y +0.18) in idle; eyes fully visible
- [ ] Cap not a helmet: width ≤ 1.45, overhang ≤ 0.12/side, bottom
      edge broken by fringe/sheets/band
- [ ] Hair/skin value gap ≥ ~30%; accent spent on ties/bands/tips only
- [ ] Face set: 6 expressions, identical eye geometry, brows read at
      thumbnail size, preview sheet inspected
- [ ] Swaps wired: attack→determined, hurt→hurt (with return timer),
      death→hurt, idle→neutral; all asset IDs moderated and recorded

Honest limit: primitive-welded hair and PIL faces are blockout-grade
identity, proven by preview sheets — not Studio-tested until the unit
is assembled on a real R6 rig and screenshot at TD distance.

## 7. Roster-Scale Hair + Face Quality

Per-unit recipes are §2; this is keeping a whole roster coherent
(worked roster: `examples/unit-roster-design.md`).

- **One hair silhouette per roster-mate.** Spiky / twin-tails / bob /
  long straight / ponytail / messy are six silhouettes; the 7th unit
  gets a variant that changes the outline (topknot, hood, ornament),
  not the same shape in a new colour. Black-fill row test: line the
  roster up, fill black, every head must be nameable.
- **Hair colour is identity, accent is rarity.** Base hair colour
  stays across tiers/evolution (tips/ornament may change); gold
  ornaments Legendary+, heterochromia Mythic-only, white/streaked
  hair reserved for Secret/frost archetypes so it keeps meaning.
- **Face markers: exactly one per unit.** Bandage cheek, scar brow,
  shrine dot, hairpin side, goggles. One marker reads at card size;
  two markers read as noise. Keep eye geometry/line weight identical
  across the roster (§4) — markers and iris colour carry identity.
- **Expression by role.** Determined = DPS attack; sleepy half-lids =
  slow/support idle; cheerful high brows = archer/economy; shadowed
  eyes = secret/control. Idle face is characterisation, not neutral
  by default. Attack/ability/hurt/death swaps per §5 for every unit.
- **Evolution hair delta.** Length, ornament, or knot changes —
  plus the clothing layer (clothing skill §13). Hair alone changing
  reads as a haircut, not an evolution.
- **Performance at roster scale.** 40 placed units × ~12 hair parts =
  ~480 welded parts before weapons. Budget: hair ≤14 parts/unit,
  WeldConstraints not Motor6D for hair, no per-part scripts, and an
  LOD rule (beyond 120 studs, hide tip/accent parts client-side).
  Classic clothing + primitive hair is why mass R6 units stay cheap;
  don't spend that budget back on hair detail nobody sees at 70 studs.
- **Quality gate addition:** roster row screenshot (all units, TD
  distance, backs to camera) — every unit nameable by hair +
  silhouette + trim alone. If two blur together, redesign the newer
  one, not the established one.

## 8. Drill Curls + Side Braid (Round 5)

Eight styles now: + `drill_curls` (mirrored tapered ball stacks,
outer x ≤1.05, segments shrink downward or it reads as twin-tails)
and `side_braid` (single segmented braid over one shoulder,
alternating x offset for the weave; asymmetry is the silhouette).
`check_r6_recipes.py` gates every style: 9–16 expanded parts, cap
present, width ≤2.6 studs, no floating offsets, fringe bottom above
the eye line. New roster hair must pass the checker before it ships,
not after the Studio screenshot embarrasses it.

## 9. v2 Layered-Strand System (v1.9 — supersedes §1–2 numbers)

User playtest verdict on v1: "hair especially bad." Root cause: 9–14
slabs/style; a WedgePart's front face is a rectangle, so cap + 3 fringe
wedges read as helmet + boxes. v2 (`examples/hair_recipes.luau`,
11 styles incl. enemy `wild_mane` + `hooded`) is built from:

- **Strands, not slabs.** Fringe = 5 separate strands, staggered
  lengths/rolls, `Deep` groove lines between them, `Deep` fringe-shadow
  strip on the forehead. Back/side hair = strand columns of varied
  length over a darker under-sheet. No flat bottom edge (bob excepted,
  and it gets grooves + segmented band).
- **Stepped cap recessed behind the fringe plane** (Shade core wider/
  lower, Base cap narrower/higher, front face z≈−0.57): fringe strands
  are the front surface; the cap only crowns the top. A cap whose front
  face is the front surface is the helmet failure.
- **Yaw spikes/clumps 18–26°** so the wedge slope facet shows from the
  front, and **stepped taper tips** (smaller wedge on each spike) —
  flat-topped rectangles are not spikes.
- **Cel roles derived from one Base** (`Hair.celPalette`): Base /
  Shade (V×0.72, hue+0.03) / Deep (V×0.48) / Highlight (V×1.28,
  desaturated, broken shine segments following flow — never one bar) /
  Tip (Base→Accent 0.38) / Accent (ties/bands).
- **Quality tiers by Layer:** `low` ≤14 parts (mass enemies), `td`
  20–30 (placed units, default), `hero` 22–32 (cards/bosses). Only
  layer 1 casts shadows. Cheaper = drop a tier, never delete td strands.
- **Proof render before Studio:** `python3 examples/render_r6_proof.py`
  renders every style front/side/back + TD-distance thumb from the same
  table Studio welds, and writes `output/hair_metrics.json`.
  `check_r6_recipes.py` gates it: td 20–30, low ≤14, width ≤2.65,
  top ≤1.75, bottom ≥−2.0, fringe ≥3 strands with bottom ≥+0.10 and
  stagger std ≥0.015 (bob/hooded exempt), ≥4 cel roles incl.
  Highlight+Deep, overlap graph = 1 component (no floating strands).
  LOOK at `output/hair_proof.png`; a recipe change without a render
  look is unverified. Orthographic render ≠ Studio (no perspective,
  engine light, or neck motion) — it proves silhouette/strands/cel.
- **Faces v2:** 9 expressions (+smirk/sleepy/menacing for DPS/support/
  enemies), eyes 98×134, tapered curved brows, iris rim + reflection,
  hatched blush, nose tick. Preview draws strand fringe over the face.
- **Enemies get heads too:** every `td_enemy_waves.luau` enemy carries
  `hairStyle/hairQuality/face`; mass enemies `low`, elites/bosses `td`,
  groomed worse than the roster (wild_mane/hooded, menacing face).

## 10. v3 CornerWedge Locks (v1.10 — supersedes §9 geometry)

v2 strands were pitched WedgeParts: front silhouette still a rectangle
with a diagonal bottom, cap still a flat Block — proof sheet read as
chopped slabs. v3 shapes in `hair_recipes.luau` expand to
**CornerWedgePart** (apex local +X/+Y/−Z), the only primitive with a
true point in front AND side silhouette:

- **Lock** = hanging lock, apex flipped down-inward; centre fringe
  splits into two halves whose points meet. **Spike** = apex
  up-outward. **Cap** = two corner wedges, apexes meeting top-centre
  (faceted hip-roof dome, built-in Base/Shade cel split). Rotation
  field is lean only; the builder owns the flip. Long columns
  (≥1.2 studs) stay Block + Lock tip — full-length taper reads as a
  cape, not hair. Bob fringe stays blunt Block on purpose; its side/
  back sheets are Locks now.
- **Seeded variation:** `Hair.build(head, style, colors, quality, seed)`
  — deterministic per-unit jitter, layer ≥2 only, ±0.015 studs /
  ±2.5° roll, fringe only lifts. Layer 1 silhouette never moves.
- **Attachment:** offsets authored for 1.2-stud Head, scaled by
  `head.Size.X/1.2`; welded to Head (rides Neck Motor6D), never
  Motor6D hair itself. Scalp coverage comes from the Cap dome base
  (bottom ≈ y+0.19, wider than Head) + fringe/side locks overlapping
  it — no gap at the hairline, fringe points ≥ y+0.10, eyes clear.

**STOP gates (fail = do not present the character):** fringe authored
as Wedge, or cap as Block; measured `fringe_taper` > 0.35 (slab ≈ 1.0,
lock ≈ 0.0; bob/hooded exempt); fringe bottom < +0.10 (covers eyes);
overlap components ≠ 1 (floating); no proof-render look. All are
machine-gated in `check_r6_recipes.py` — run it, then LOOK.

## wolf_cut (v1.14.0)

11th style: heavy layered crown (two stepped Caps), curtain
fringe parted at centre — no centre strand, the part is the
silhouette — jaw-length side locks, long jagged nape strands in
Tip for a two-tone back. Fringe pieces keep the `Fringe` name
prefix so the checker's fringe gates see them (a `Curtain*` name
silently produced fringe_min=None and crashed the checker).
Proof sheet rows are computed from the style count; never
hard-code them.
