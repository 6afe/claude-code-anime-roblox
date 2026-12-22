---
name: roblox-character-modeling
description: Build stylized anime characters in Blender for Roblox tower-defense units — classic R6 rig (6 blocky parts), exact part dimensions and Motor6D joints in studs, MeshPart workflow, classic clothing textures vs accessories/welded meshes, UV and hand-painted cel textures, skinned meshes, FBX export and 3D import, poly/texture budgets for many units on screen, attachments, and unit collision flags. Use when modeling, UV unwrapping, texturing, rigging, exporting, or importing a Roblox character/unit, budgeting polygons/textures, or debugging import scale, normals, pivots, or deformation.
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.13.0 contract governs when older examples conflict. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# Roblox Character Modeling in Blender (Anime TD Units)

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 part names/dimensions/joints exact |
| Layered clothing | not on R6, welded accessories instead |
| MeshPart budget | well under platform limits, TD unit totals capped |
| Texture | one atlas per character unless exception documented with cost |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Confirm R6 dimensions/joints
2. [ ] Run MeshPart workflow end to end
3. [ ] Choose custom part vs accessory per piece with reason
4. [ ] UV + hand-paint anime texture
5. [ ] Apply no-layered-clothing rule via welded meshes
6. [ ] Rig accessories/skinned meshes
7. [ ] Verify poly + texture budgets for many units on screen

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Skinned-mesh row only when no deforming piece exists. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Layered-clothing plan on R6, wrong part dimensions, or over-budget unit = FAIL; atlas exception without documented cost = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


A TD unit is not a showcase avatar. It is one of 20–60 animated models on a
phone screen, seen from 60–120 studs. Every decision below — rig, poly
count, texture size, clothing type — is made against that budget. Model
beautifully inside the budget; never blow the budget for close-up detail.

## 1. R6 Is the Rig (R15 Only as Contrast)

**Build for R6.** Anime tower-defense units use the classic 6-part rig:
Head, Torso, Left Arm, Right Arm, Left Leg, Right Leg. It is cheaper,
animates snappily with 6 Motor6Ds, takes classic shirt/pants textures, and
matches the look players expect from the genre. R15 (15 parts, elbows and
knees, layered clothing, avatar scaling) exists for player avatars and
showcase NPCs — if a request says R15, confirm it is really wanted before
switching; everything in this skill assumes R6 unless stated.

| Factor | R6 (default here) | R15 (contrast only) |
|---|---|---|
| Parts | 6 slabs | 15, split torso/limbs, hands/feet |
| Joints | Neck, 2 Shoulders, 2 Hips, RootJoint | + waist, elbows, wrists, knees, ankles |
| Clothing | Classic shirt/pants textures wrap the slabs | Classic + layered clothing with cages |
| Anime look | Blocky-charming; hair/outfit carry identity | Smoother, less iconic for TD |
| Performance | Fewest parts/Motor6Ds per unit | More parts, more animation keys |
| Scaling | Whole-model `ScaleTo` only | HumanoidDescription scales |

Do not use a live `Humanoid` per placed unit unless you need its features
(health bar, nameplate). A `Model` with an `AnimationController` +
`Animator`, anchored HumanoidRootPart, and code-driven placement is far
cheaper for 40+ units. If a Humanoid is present (lobby NPC, player), set
`RigType = Enum.HumanoidRigType.R6` and author animations against the
6-joint layout. Never mix rigs inside one roster.


## 2. R6 Part Names, Dimensions, and Joints (Studs)

Standard R6 dimensions — model to these exactly; anime identity comes from
hair, textures, accessories, and weapon, not from reshaping the body.

| R6 part | Size X×Y×Z (studs) | Notes |
|---|---|---|
| Head | 1.2 × 1.2 × 1.2 | Face decal on front; hair accessory on top |
| Torso | 2.0 × 2.0 × 1.0 | Shirt texture wraps all faces; element billboard |
| Left Arm / Right Arm | 1.0 × 2.0 × 1.0 | Sleeve + hand zone from shirt template |
| Left Leg / Right Leg | 1.0 × 2.0 × 1.0 | Pants + shoe zone from pants template |
| HumanoidRootPart | 2.0 × 2.0 × 1.0 | Invisible, anchored, same center as Torso |

Total height ≈ 5 studs. Motor6D joints (Part0 → Part1, standard C0/C1):

| Joint | Part0 → Part1 | C0 | C1 |
|---|---|---|---|
| RootJoint | HumanoidRootPart → Torso | (0, 0, 0) | (0, 0, 0) |
| Neck | Torso → Head | (0, 1, 0) | (0, -0.5, 0) |
| Left Shoulder | Torso → Left Arm | (-1, 0.5, 0) | (0.5, 0.5, 0) |
| Right Shoulder | Torso → Right Arm | (1, 0.5, 0) | (-0.5, 0.5, 0) |
| Left Hip | Torso → Left Leg | (-0.5, -1, 0) | (0, 1, 0) |
| Right Hip | Torso → Right Leg | (0.5, -1, 0) | (0, 1, 0) |

So: arm pivots at the top-inner corner of the arm slab, leg pivots at the
top-center of the leg slab, head pivots at its bottom-center-ish. Author
animations and accessory welds against these pivots. In Blender, model
1 unit = 1 stud, character facing -Y (Roblox front), feet at Z=0, and
export per §9. Verify in Studio after every import — trust the ruler, not
the export dialog.

**No Humanoid scaling on R6.** There are no Height/Width/Head scale values
reshaping an R6 body; proportions are the table above, period. Bigger unit
= `Model:ScaleTo()` (uniform, whole model). Chibi look = hair/face/outfit
styling on the same body (see `anime-character-design`).


## 3. MeshPart Workflow (End to End)

1. **Blockout in Blender** from primitives at stud scale (§13 script).
   Check proportions/silhouette before any detail. Screenshot at TD size.
2. **Model each part as its own object**, named exactly as the R6 part or
   accessory it becomes (`Torso`, `Left Arm`, `Hair`, `Weapon`, …). One object =
   one MeshPart. Joined-everything meshes cannot animate per-limb.
3. **Origin/pivot at the joint** (§10). Apply transforms (Ctrl+A) before
   export; unapplied scale is the #1 cause of "imported at wrong size".
4. **UV unwrap** (§5), paint texture, assign one material per part.
5. **Export FBX** with §9 settings, one file per part (or one file with
   multiple objects for the 3D Importer to split — test which your pipeline
   handles; per-part files are the reliable default).
6. **Import in Studio** via Avatar/3D Importer or Asset Manager (§9),
   verify scale against a default rig, check normals/shading in both
   edit and play mode, under game lighting (not Studio default noon).
7. **Assemble**: weld/Motor6D parts to rig, add attachments, set flags
   (§11), save as a template Model in ServerStorage/ReplicatedStorage.
8. **Runtime spawn** clones the template (§14 Luau). Never build units by
   uploading assets at runtime.

MeshPart limits to respect: a single MeshPart mesh must stay well under
Roblox's per-mesh triangle cap (historically ~20k tris; treat 10k as a hard
ceiling and §8 budgets as the real target). Collision fidelity `Box` or
`Hull` for units; `PreciseConvexDecomposition` is wasted on placed units.

## 4. Custom Parts vs Accessories vs Layered Clothing

| Need | Use | Why | Cost / risk |
|---|---|---|---|
| Body shape itself (anime head, torso, limbs) | Custom body MeshParts | Only way to change proportions/silhouette of the body | Must match joint positions; animations authored to it |
| Hair, hat, horns, ears | Accessory (Hat/Hair type) or welded MeshPart | Swappable per evolution/shiny; standard attachments | Accessory upload + moderation per item if sold/UGC; welded part avoids catalog but is game-local |
| Cape, wings, backpack, floating orb | Back accessory / welded part | Silhouette hook, rarity signal | Clipping with hair/tails; animate sway by code |
| Pauldrons, gauntlets, boots as armor | Shoulder/waist accessory or part of limb mesh | Limb-mesh version never clips; accessory version is swappable | Choose per evolution plan: if stage 3 adds armor, accessory |
| Jacket, robe, skirt | Baked texture + flare/cone mesh at hip line | R6 has no layered clothing; a welded flare mesh gives the silhouette | Static flare can clip legs in extreme poses; keep it above knee line |
| Outfit for a fixed unit body | Bake into body part meshes/textures | Cheapest, zero deformation bugs, full art control | Not swappable; new outfit = new meshes |
| Weapon | Welded MeshPart + grip attachment | Scale per rarity, swap per evolution | Grip pivot precision matters (§10) |
| Classic shirt/pants texture | Classic clothing (the R6 outfit system) | Wraps Torso/Arms/Legs slabs; fast, cheap | Flat look; silhouette comes from hair/accessories; texture moderation |

**TD default: custom body parts + baked outfit + accessory/welded hair,
weapon, and rarity add-ons.** Layered clothing earns its cost only when
players dress their own avatar or units share swappable outfits. For fixed
units it adds deformation risk and per-unit cost for zero player-visible gain.

## 5. UV Unwrapping and Hand-Painted Anime Textures

The cel/anime look comes from the **texture**, not from lighting. Roblox
lighting (even Future) will not give you two-tone cel shading; paint it in.

- **Unwrap for painting, not for texel perfection.** Seams at the back,
  under arms, under hair. Front of torso and face get the most UV area.
  Mirror symmetric parts (arms, legs, hair clumps) onto shared UV space to
  double effective resolution.
- **Paint two tones minimum:** base + shadow tone (~15–25% darker, slightly
  hue-shifted — shadows go cooler/violet, highlights warmer). Hard edge
  between tones = cel look. Soft airbrush = muddy at distance.
- **Fake AO in texture:** darken under chin, under hair fringe, armpits,
  skirt underside, boot tops. This survives every lighting setting.
- **Rim/edge accent:** a lighter strip along hair clump edges and shoulder
  tops painted in texture reads as anime rim light from the TD camera.
- **Face:** decal on head front or painted into head texture. Painted-in
  avoids decal z-fighting and one moderation upload, but expression swaps
  then need whole-head texture swaps. Decals swap cheaply; choose per §5 of
  the design skill.
- **Material settings:** `Material = SmoothPlastic` (or `Fabric` sparingly),
  roughness high, no metalness on skin/cloth. Metal accents: low roughness
  only on small trim, or bloom blows them out. `TextureID` on MeshPart;
  keep `Color` white or it multiplies/tints your painted texture.
- **Texture bleeding:** pad UV islands 8–16 px at final texture size,
  background-fill the texture with edge colors (not transparent/black), and
  keep islands off the texture border. Mipmaps will sample the padding.
- **Alpha:** hair tips, skirt hems, cape edges can use alpha-cutout texture
  (`Transparency` via texture alpha on MeshPart is limited — test; often
  real geometry tips look better and sort correctly).

## 6. Layered Clothing: Not on R6

Layered clothing (skinned garment meshes with inner/outer cages) is an
R15-only system. R6 units cannot wear it — do not author cages for this
plugin's characters. The R6 outfit stack is: classic shirt texture (Torso +
Arms) + classic pants texture (Legs + Torso bottom) + welded/accessory
meshes for anything with silhouette (hair, skirt flare, cape, pauldrons,
boots, weapon). If a user insists on layered clothing, that is an R15
project — flag the rig change and its animation/clothing consequences
before proceeding.


## 7. Accessories and Skinned Meshes

Accessory types and their attachments (place the `Attachment` in the
accessory Handle at the matching point; names must match exactly):

| Accessory type | Attachment on body | Typical TD use |
|---|---|---|
| Hat / Hair | `HatAttachment` (Head) | Hair mass, hats, horns, ears |
| Face | `FaceFrontAttachment` | Glasses, masks |
| Neck | `NeckAttachment` (Torso) | Scarves, collars, necklaces |
| Shoulder | `LeftShoulderAttachment` / `RightShoulderAttachment` | Pauldrons, shoulder pet |
| Front | `BodyFrontAttachment` | Chest emblem, harness |
| Back | `BodyBackAttachment` | Cape, wings, backpack, floating orb |
| Waist | `WaistCenterAttachment` / side variants | Belt, skirt, pouch, tail base |

- **Skinned meshes** (bones + weights) suit capes, long hair, skirt/robe
  tails, and tails that must bend. For TD units, 2–4 bones with code-driven
  sway usually beats full skinning: cheaper, predictable, no weight-paint
  bugs across 40 clones. Reserve true skinned accessories for hero units.
- If you skin: max ~4 influences/vertex, normalize weights, name bones to
  match the rig convention your importer expects, test extreme animation
  poses before export. Unweighted vertices collapse to origin in Studio —
  the classic "spike to 0,0,0" bug.
- Rigid welded parts (Motor6D/WeldConstraint) are the default for hair,
  weapons, and armor. Animate the weld `C0/C1` or a sway script, not bones.

## 8. Poly and Texture Budgets (Many Units on Screen)

Do the math for your worst case, not your average case:
`units_on_screen × tris_per_unit` must fit a low-end phone alongside map,
VFX, and UI. Example: 50 units × 6,000 tris = 300k tris of units alone —
already heavy for low-end Android. Target **3,000–6,000 tris per unit**
total; mythics may reach 8,000 because players field fewer of them.

| Part | Common–Rare tris | Epic–Mythic tris | Notes |
|---|---|---|---|
| Head (blocky, decal face) | 12–100 | 12–100 | R6 head is a slab; face is a decal, spend tris on hair |
| Hair | 600–1,200 | 1,200–2,000 | Fat clumps; biggest silhouette budget |
| Torso + skirt/coat flare | 100–400 | 400–800 | Outfit is shirt texture; flare mesh carries silhouette |
| Arms (both slabs + glove boxes) | 50–200 | 200–400 | Sleeve texture; oversized glove boxes at slab bottoms |
| Legs (both slabs + boot boxes) | 50–200 | 200–400 | Pants texture; boot boxes over slab bottoms |
| Weapon | 200–500 | 500–1,000 | Scale sells rarity more than detail |
| Accessories (all) | 0–400 | 400–1,200 | Cape/wings are the expensive ones |
| **Unit total** | **~2,500–4,500** | **~5,000–8,000** | Bosses: 15k–25k, only 1–3 on screen |

Texture budgets (per unit, all parts):

| Tier | Texture sizes | Total texture memory guide |
|---|---|---|
| Common–Rare | One 512×512 atlas or 2× 256×256 | ≤ ~1 MB GPU |
| Epic | 512×512 body + 256×256 hair/weapon | ~1–2 MB |
| Legendary–Mythic | 1024×1024 body max + 512 hair | ~3–5 MB; few fielded |
| Boss / showcase | 1024×1024, face 512 | No unit cap pressure |

- **Atlas aggressively:** one texture per unit (all parts share UV atlas)
  beats eight 256s — fewer draw calls, one upload, one moderation pass.
- 50 units sharing 10 unique unit templates = 10 textures loaded, not 50.
  Unique-unit count drives memory; placed count drives tris/draw calls.
- Draw calls: ~8–15 parts per unit × 50 units = 400–750 draw calls before
  map/VFX. Merge static rarity add-ons into body parts where swappability
  is not needed; keep part count per unit ≤ 15.

## 9. Export (FBX) and Import

Blender FBX export settings for Roblox:

| Setting | Value | Why |
|---|---|---|
| Format | FBX Binary | Studio importer standard |
| Scale | 1.0, Apply Unit / scene units metric | 1 Blender unit = 1 stud (§2) |
| Forward / Up | -Z Forward, Y Up (FBX default for Roblox) | Wrong axis = unit lying on its back |
| Apply Transform | On (or Ctrl+A apply before export) | Prevents scale/rotation surprises |
| Geometry | Apply Modifiers on; Triangulate faces on | Roblox triangulates anyway; control it yourself |
| Smoothing | Face smoothing / normals exported | Preserves your smooth/flat choices |
| Armature | Only if skinned; deform bones only | Extra bones break skin import |
| Embed textures | Off; upload texture separately | Studio assigns TextureID explicitly |

Import routes:

- **3D Importer (Avatar tab / Import 3D):** best for multi-object FBX,
  skinned meshes. Check its scale preview against an R6 rig.
- **Asset Manager → Bulk Import:** best for many per-part FBX/texture files;
  gives asset IDs for MeshPart `MeshId`/`TextureID`.
- After import, always: compare height to a default rig, check pivot,
  flip through animations, view under game lighting, check texture on
  front/back (mirrored UVs show here), then save the assembled template.

## 10. Pivots and Attachments

- **Body part pivot = R6 joint position** (§2 table: shoulder top-inner
  corner of arm, hip top-center of leg, neck at head base). Use the
  standard C0/C1 values so animations transfer between every unit.
- **Hair/hat pivot = HatAttachment point** (top-center of head, slightly
  above skull). Model hair in place on the head, set origin there, export.
- **Weapon pivot = grip point** where the hand closes, blade extending +Y
  or -Z consistently across the roster. Inconsistent weapon axes make every
  attack animation per-weapon work.
- **Cape/back pivot = BodyBackAttachment** (upper back center).
- In Blender: `Shift+S` cursor to joint → Object → Set Origin to 3D Cursor.
  Then apply transforms. Verify pivot in Studio by rotating the part —
  it must rotate around the joint, not its geometric center.

## 11. Unit Flags, Collision, and Scaling

Placed TD units must be visual + animated, not physical:

```luau
-- Apply to every BasePart of a placed unit template.
local function configureUnitPart(part: BasePart)
	part.Anchored = false          -- root anchored; limbs follow Motor6D
	part.CanCollide = false        -- units never block pathing/players
	part.CanQuery = false          -- raycasts (placement, targeting) skip limbs
	part.CanTouch = false          -- no touch events from unit bodies
	part.Massless = true           -- if any physics remains, keep it free
	part.CastShadow = true         -- grounding shadow sells placement; disable on low-end setting
end
-- HumanoidRootPart: Anchored = true, CanCollide/CanQuery/CanTouch = false,
-- Transparency = 1. Placement raycast targets the ground/path only.
-- Selection ring / click target: one invisible CanQuery=true hitbox part
-- per unit, sized to the unit, instead of querying every part.
```

- **Scaling:** scale the whole Model (`Model:ScaleTo`) for boss/giant
  variants; scale weapon/accessory welds for rarity (§8 design skill).
  Non-uniform part scale distorts UVs and normals — bake size into the
  mesh in Blender for permanent proportions.
- **HumanoidDescription scales** do not reshape R6; size variation is
  whole-model `ScaleTo` only.

## 12. Pitfalls

- **Normals flipped / inside-out faces:** black or see-through patches in
  Studio. Blender: Mesh → Normals → Recalculate Outside; check Face
  Orientation overlay (blue = good) before export.
- **Non-manifold geometry** (internal faces, duplicate verts, zero-area
  tris): import errors, shading artifacts, import failures. Merge by distance,
  delete loose geometry, run 3D-Print Toolbox checks.
- **Scale units:** Blender meters vs studs, unapplied object scale, FBX
  unit conversion — the 100× or 0.01× unit. Apply transforms, export at
  scale 1, verify against a rig in Studio every time.
- **Origin at world 0,0,0** instead of the joint: part orbits when animated.
  Set origin per §10 before export.
- **Texture bleeding / mip shimmer:** unpadded UV islands, black texture
  background. Pad 8–16 px, edge-color fill (§5).
- **Smooth shading everywhere:** anime shapes need flat faces + sharp edges
  (bevel + weighted normals / split normals) or everything looks like clay.
- **Moderation:** meshes and textures are moderated; suggestive shapes,
  copied IP (see design skill), text/logos, and gore get rejected or the
  asset removed. Upload early in production, keep source files, never
  depend on a single unmoderated asset at launch.
- **Too many unique textures** for commons nobody inspects. Atlas (§8).
- **Testing only in Blender viewport.** Roblox lighting, bloom, and TD
  camera distance change everything. Final check is always in-game.

## 13. Blender Blockout Script (bpy)

Use `examples/anime_blockout.py` in this plugin: it builds the true R6
body (6 boxes at exact stud dimensions: Head 1.2³, Torso 2×2×1,
Arms/Legs 1×2×1, feet at Z=0, facing -Y) plus anime hair spikes, coat
flare, shoulder pads, and a back katana, with a self-check printout.
Model over that blockout; keep the 6 body boxes' dimensions and pivots
untouched so Studio assembly and animations line up.

## 14. Luau: Assemble a Unit at Runtime

Clone a template, attach rarity accessories/weapon, apply palette/shiny,
configure flags. Templates live in `ReplicatedStorage/Units` (client-visible
for placement preview) or `ServerStorage` (server-authoritative spawns).

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")

type UnitDef = {
	Template: string,
	WeaponScale: number,
	Accessories: { string },        -- names in ReplicatedStorage/Accessories
	Palette: { [string]: Color3 },  -- part-name -> tint (shiny/evolution)
	Scale: number,
}

local function attachAccessory(model: Model, accessory: Accessory)
	local handle = accessory:FindFirstChild("Handle") :: BasePart
	local accAttachment = handle:FindFirstChildOfClass("Attachment")
	-- Find the body attachment with the same name (HatAttachment, etc.)
	for _, part in model:GetChildren() do
		if part:IsA("BasePart") then
			local bodyAttachment = part:FindFirstChild(accAttachment.Name)
			if bodyAttachment and bodyAttachment:IsA("Attachment") then
				handle.CFrame = bodyAttachment.WorldCFrame
					* accAttachment.CFrame:Inverse()
				local weld = Instance.new("WeldConstraint")
				weld.Part0, weld.Part1 = part, handle
				weld.Parent = handle
				accessory.Parent = model
				return
			end
		end
	end
	warn("No matching attachment for", accessory.Name)
end

local function spawnUnit(def: UnitDef, position: Vector3, facing: CFrame): Model
	local template = ReplicatedStorage.Units:FindFirstChild(def.Template)
	local model = template:Clone() :: Model
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
			part.Massless = true
			local tint = def.Palette[part.Name]
			if tint then part.Color = tint end -- tint only untextured parts
		end
	end
	for _, name in def.Accessories do
		local acc = ReplicatedStorage.Accessories:FindFirstChild(name)
		if acc then attachAccessory(model, acc:Clone()) end
	end
	local weapon = model:FindFirstChild("Weapon") :: BasePart?
	if weapon then
		weapon.Size *= def.WeaponScale -- rarity weapon escalation
	end
	if def.Scale ~= 1 then model:ScaleTo(def.Scale) end
	model:PivotTo(CFrame.new(position) * facing)
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	root.Anchored = true
	model.Parent = workspace.Units
	return model
end
```

Notes: weld accessories once at spawn, never per-frame. Cache cloned
templates per unit type if spawn rate is high. Animation via
`AnimationController`/`Animator` on the model; attack/idle clips authored
against the same joint layout as the template.

## 15. Checklist

- [ ] R6 rig throughout (6 parts, standard dimensions/joints §2); units
      use AnimationController, not per-unit Humanoids, unless required
- [ ] Blockout at stud scale checked for silhouette before detail work
- [ ] Part names match rig/accessory convention; one object per MeshPart
- [ ] Pivots at joints / HatAttachment / weapon grip; transforms applied
- [ ] Classic clothing vs accessory/welded mesh chosen per §4 table
- [ ] UV seams hidden, symmetric parts mirrored, islands padded 8–16 px
- [ ] Texture hand-painted cel: base + shadow tone, fake AO, rim accent;
      `Color` white on textured parts, SmoothPlastic material
- [ ] No layered clothing (R6 does not support it): outfit = classic
      shirt/pants textures + welded flare/accessory meshes
- [ ] Poly total within tier budget; worst-case on-screen math done
- [ ] Texture atlas per unit within tier budget; unique-unit memory counted
- [ ] FBX export: scale 1, -Z forward/Y up, triangulated, modifiers applied
- [ ] Import verified in Studio: height vs rig, normals, pivot rotation,
      texture orientation, game lighting, TD camera distance
- [ ] Attachments named exactly (HatAttachment, BodyBackAttachment, …)
- [ ] Unit flags: CanCollide/CanQuery/CanTouch false, Massless, root
      anchored, single invisible hitbox if clickable
- [ ] Normals outward, manifold, no loose/duplicate geometry
- [ ] Assets uploaded early for moderation; sources backed up; IP original
- [ ] Runtime assembly tested: accessories weld, weapon scales, palette/
      shiny swap, animation plays on cloned template
