# anime-roblox 1.14.0

Anime TD units in the Anime Adventures class (1.14.0): chibi R6 shell, huge layered hair, oversized weapons, layered outfits, rarity aura tiers — `examples/td_unit_forge.py` renders proof from the exact part tables emitted to `examples/td_unit_forge.luau`. See `skills/anime-td-unit-style/SKILL.md` and `examples/output/td_units_proof.png`.

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.14.0 contract governs when older examples conflict. See CHANGES.md for the tested scope.

## Execution contract · 1.14.0

1. Use a clean neutral R6. Specify physical Head 2×1×1 centered at y=1.5 from torso, Torso and HumanoidRootPart 2×2×1, arms and legs 1×2×1. A 1.2 cube in older art sections means the visible stylized shell only. Use a neutral Studio rig for uploaded animation axis compatibility.
2. Put hair_recipes beside r6-unit-assembly. Choose a new silhouette and fork rhythm from the brief. For no mesh ID use HairStyle and HairSeed. Start with 3 large masses, 6 staggered fringe blades, 2 side locks and 3 value planes. At least two visible eye corners. Make one 585×559 shirt and pants pair and align seams on the assembled character. Keep front decals separate.
3. Run python examples/generate_clothing.py, generate_faces.py and render_r6_proof.py from examples as appropriate. Run python examples/check_r6_recipes.py. Use python examples/prep_body_tex.py RUN/_tex hero_spiky then blender -b --factory-startup --python-exit-code 1 -P examples/render_hair_blender.py -- RUN hero_spiky hero. The OBJ clump path and the Luau recipe path require separate proof.
4. Run RigCheck.inspect(model,.025) before scaling. Expect an empty issue list. Then check 12, 40 and 60 studs, 20 simultaneous units, one attack, one evolution and one sell. Eliminate eye overlap, detached locks, floating limbs and unannounced damage.

Before handoff run `python scripts/evidence_gate.py --init run/evidence.json` in a fresh run directory. Replace the blanks with measured results, relative artifact filenames and SHA-256 digests. Set accepted only after the corresponding test and visual or listening review pass. Run `python scripts/evidence_gate.py run/evidence.json`. A missing row, pending value, changed file or failed review blocks release. This verifies evidence integrity only.

### Required evidence

| Check | Required result | Measured result | Artifact and run |
|---|---|---|---|
| Neutral rig | 6 correct parents and bind errors ≤.025 studs | pending | pending |
| Hair and clothing | counts, fringe metrics, front/side/back captures | pending | pending |
| TD play | 20 units, readable tiers and one sell | pending | pending |
| lune run examples/rig_check_test.luau | three defective rigs rejected | pending | pending |

Replace every pending cell. Blank, guessed, stale or unavailable evidence = STOP. Report the last measured failure and next repair. Keep predecessor runs. No release on a weighted average.


# anime-roblox — Claude Code plugin for anime Roblox characters

Expert knowledge for [Claude Code](https://code.claude.com) to design and
build **anime-style 3D characters for Roblox**, especially tower-defense
unit games: character design with rarity escalation, Blender-to-Roblox
modeling on the classic **R6 rig** (6 blocky parts — Head, Torso,
Arms, Legs), classic clothing textures, TD unit systems
(stats, targeting, evolutions), TD map design (layouts, placement
zones, themes), enemy roster design, and anime animation language.

Built by [Mohammed Alshehri](https://github.com/6afe). MIT licensed.
Version 1.11.0 — PhoenixSuite R6 integrated (Astra 2026-12-18):
`skills/phoenix-suite-r6/` (R6.md rig-lock/TD/hair/face/clothing/
evolution guide) + `examples/RigCheck.luau` (rig inspect + cosmetic
attach). NOT Studio-tested at integration.

**Philosophy: generate from first principles.** Don't rely on
ready-made libraries, free models, or copied assets. Claude decomposes
your description into design primitives and tweakable parameters
(silhouette, palette, hair mass, outfit layers), then generates the
character — clothing textures and faces drawn programmatically, hair
and accessories built from primitives, seeded variation for families
of units — and refines it against your intent.

> **Status: private / local testing.** This plugin is not published yet.
> Install it from a local checkout (below) while it is being tested and
> improved.

## Install (local)

In Claude Code:

```
/plugin marketplace add /path/to/claude-code-anime-roblox
/plugin install anime-roblox
```

Skills activate automatically on relevant tasks; commands and the agent
live under the `anime-roblox` namespace:

- `/anime-roblox:character <description>` — full character design + build plan
- `/anime-roblox:outfit <description>` — clothing set design
- `/anime-roblox:unit <description>` — complete tower-defense unit
- `/anime-roblox:map <description>` — TD map: layout maths, zones, theme, builder data
- `/anime-roblox:from-image <image>` — recreate a character from a
  reference picture as a finished R6 unit (clothing, hair, face, rig)

## Skills

| Skill | Covers |
|---|---|
| `first-principles-generation` | Generation mindset: description → parameter sheet, procedural clothing/faces/hair instead of premade assets, seeded variation, vague feedback → parameter changes, blockout→screenshot→adjust loop |
| `character-design-systems` | Design math: head-unit ratios on fixed R6, circle/square/triangle shape language, palette harmony + value contrast + rarity coding, procedural hair spike math, face-from-primitives, outfit layering grammar |
| `anime-character-design` | R6 proportions (chibi vs normal styling), silhouette, element/rarity palettes, decal faces, hair shapes, outfit archetypes, rarity + evolution visual escalation |
| `roblox-character-modeling` | R6 dimensions + Motor6D joints, MeshParts, UV/hand-painted anime shading, accessories, import, poly/texture budgets, attachments |
| `roblox-clothing` | 585×559 classic templates, layered clothing, texture workflow, outfit sets, roster-scale clothing quality (distance test, rarity trim budget, tier/evolution layers), UGC + moderation |
| `tower-defense-units` | Roster design system (12 units, rarity/role/pool coverage, executable actives/evolutions), balancing math + machine-checked balance script, placement/upgrade/sell, targeting, abilities, 13-enemy roster (roles/counters/scaling/boss mechanics incl. Phase Wraith, gate shield, Mire split), gacha banner with pity + spark ceiling + per-unit odds/pity counters/worst-case cost, unit visual recipes with contrast/icon/silhouette audit, shiny/traits, complete match engine + structured combat data, VFX event bridge, full-match balance simulation incl. restricted-roster, multiplayer, evolved-ceiling and Nightmare gates |
| `td-map-design` | Path layouts (single serpentine / dual merge / spiral loop / walled maze / braided crossing) with length/exposure/coverage maths + god-spot caps + spot-quality distribution/dead-lane/dual hill fairness, placement zones (Ground/Hill attributes, hills, blocked rects, chokes), themes (village/volcano/snow/sky/sakura palettes, materials, lighting, primitive prop recipes), difficulty modifiers, data-driven Luau map builder |
| `image-to-roblox-character` | Reference image → measured design spec → R6 construction map, programmatic clothing, hair/accessory build, scored visual comparison gate (≥3 rounds, never done below gate), IP guardrail |
| `anime-animation-style` | Exaggerated poses, anticipation/smears, TD unit timing spec (idle/attack/ability/death tables, Motor6D angles), per-unit procedural timing + melee/archer/caster/support/control archetypes + distance LOD/reduced motion, Animation Editor / Moon Animator |
| `anime-td-unit-style` | Anime Adventures-class unit look: chibi proportions, hair-as-silhouette, oversized weapon, layered outfit, rarity aura ladder (ring→flames→shards→halo), summon-card proof gate |
| `phoenix-suite-r6` | Astra R6 guide: lock neutral rig before styling (measured sizes, visible-head guide), TD readability, grouped Bézier hair locks + ten recipes + fringe audit, face coordinates, clothing crops, evolution gates; RigCheck.luau inspect/attach (not Studio-tested at integration) |
| `r6-hair-and-faces` | Per-style hair construction recipes (spiky, long straight, twin-tails, messy, ponytail, bob, drill curls, side braid: part counts, stud sizes vs 1.2 Head, wedge/block/ball, silhouette rules, helmet/floating/fringe failures) + 6-expression face decal set, state swapping, roster-scale hair/face quality (unique silhouettes, one face marker per unit, perf budget) |

Plus a `character-designer` agent and runnable examples in `examples/`
(12-unit original roster Luau + roster design doc, per-unit visual
recipes Luau + build guide (R6 construction, hair, palette, weapon
dimensions, aura, icon shape, silhouette bbox, tier/evolution deltas
+ part counts), server-authoritative
placement/upgrade/sell Luau, 13-enemy roster + waves + 3 bosses Luau
with roles/counters/visuals + enemy design doc, TD map builder Luau
(5 layouts × 5 themes from primitives) + Python map checker (path
length, traverse, coverage caps, spot-quality distribution, dead
lanes, dual hill fairness), gacha banner with pity + spark ceiling +
published-odds/worst-case disclosure + audited default pools Luau,
Python balance checker that
parses the Luau and verifies DPS/cost bands, pity maths, wave HP,
boss TTK, enemy counters and visual-recipe contracts, a fairness
audit (exact featured-pull distribution + worst-case cost, pool
audit, palette contrast vs all themes, icon/silhouette/part
contracts), server-
authoritative match engine Luau (state machine, targeting/shapes/
status/boss phases/economy, server-validated actives/evolutions,
multiplayer economy/speed votes, pure logic + events) with structured
per-tier combat data, a pooled/budgeted VFX bridge for engine events
(optional roblox-vfx BudgetGovernor/HitEffects/AuraSystem integration),
and a full-match simulator that plays 30 waves on all 5 maps with a
greedy auto-player (Normal/Hard/Nightmare, restricted Common/Rare/Epic
roster, no-actives ablation, 2p/4p multiplayer, evolved Nightmare
ceiling, adversarial-RNG pity+spark invariants), Luau unit config +
spawner, R6 unit assembly Luau, Blender R6 anime blockout script, PIL
clothing generator — gradient + cel shading, fold lines, seam-aligned
trim, palette-harmony check, six outfits across wrap/blazer/robe/apron/torn/armor (incl. two enemy outfits)
with a front/back preview sheet — PIL 9-expression face generator with
preview sheet, layered-strand Luau hair builder for ten styles (low/td/hero quality tiers, cel roles, enemy wild_mane/hooded) with a PIL proof renderer + measured metrics, procedural TD
animation controller with per-unit timing, archetype poses, distance
LOD, reduced motion, contact-frame callbacks and face-swap hooks, seeded
palette generator, clothing template guide, and an R6 recipe checker for
hair geometry/clothing/animation/VFX caps/active handlers).

## Example prompts

- "Here is a picture of my OC — build her in Roblox R6 with the same
  outfit, hair, and weapon."
- "Design a Mythic lightning swordswoman unit — twin-tails, academy
  uniform, evolution form — with full build plan and stats."
- "My unit looks muddy at TD camera distance. Fix the palette and
  silhouette."
- "Write the Luau config and targeting for a Rare ice archer with a
  slow AoE on upgrade 3."
- "Plan a long coat for an R6 unit: shirt texture + welded flare mesh
  that does not clip the legs."

## Effort guidance (medium is the design target)

Every command, skill, and agent in this plugin opens with a mandatory
**execution contract**: filled default parameters (R6, Epic, budgets),
a numbered checklist, anti-skip rules, and a hard gate. That structure
exists so **medium effort cannot skip quality steps** — silhouette,
palette hexes, balance math, and the comparison gate happen at every
effort level; effort changes depth, never which steps exist.

| Effort | Use for | Examples |
|---|---|---|
| **Medium** (default) | Single character/outfit/unit/map from a clear brief | `/anime-roblox:character`, `/anime-roblox:outfit`, one Epic unit, one village map, palette/face fixes |
| **High** | Roster-level coherence, evolutions, hard references | Mythic unit + evolution, `/anime-roblox:from-image` with a detailed OC, new map archetype, roster rebalance |
| **Max** | Identity-defining or launch-critical work | Flagship Mythic/Secret unit, full roster visual rebalance, gacha banner economy, IP-risky redesign of a known-character request |

Escalation rule: if the visual comparison gate or balance checker
fails twice at medium, raise effort before the next round — do not
lower the gate (rows >= 4, total >= 25/30) to fit the effort.

## Honest scope

- This plugin gives Claude **design knowledge, workflows, and code**:
  character plans, bpy blockout scripts, clothing layout guidance, Luau
  unit systems, animation timing. It does not generate finished meshes
  or textures by itself — modeling/painting still happens in Blender
  and an image editor, guided step by step.
- Stylized, game-ready anime units: yes. Film-quality sculpted anime
  figures: still artist craft.
- Pair with a Blender workflow (and optionally an MCP bridge) for the
  modeling half; pair with Roblox Studio for import, rigging checks,
  and playtesting.

- **Not Studio/runtime proven yet.** Luau logic, balance and recipe
  geometry are locally checked/simulated; model mirroring, replication,
  raycast placement, real R6 animation, VFX textures/pooling, clothing
  upload/moderation and hair silhouettes at TD camera distance still
  need Studio passes. VFX particle textures are placeholders.
- **Simulation limits are explicit.** The evolved-team Nightmare run is
  a ceiling test (all units evolved from wave 1; materials/progression
  are not modelled). Unevolved Nightmare currently walls at the wave-30
  boss. The multiplayer auto-player is uncoordinated; 4p Normal clears
  with low base HP at +50% enemy HP per extra player.
- **Known visual caveat:** the solar-guardian robe's cream base is close
  in value to skin. Dark trim/collar/hem mitigate it, but hands against
  sleeves need visual verification.

## IP rule — original characters only

Design characters **inspired by the anime genre**, never copies of
copyrighted anime characters, costumes, emblems, or logos. Roblox
moderation removes infringing assets and repeat offenses risk your
account and game. Original designs are also better business: they can
become your game's own identity and merchandisable IP.

## Validate

```
node scripts/validate.mjs
node scripts/selftest.mjs     # mutation self-test: validator must FAIL on broken contracts
python3 -m py_compile examples/*.py
python3 examples/generate_clothing.py  # 4 outfits, 585x559 PNGs + preview sheet
python3 examples/generate_faces.py     # 6 expressions, 512x512 + preview sheet
python3 examples/generate_palette.py   # seeded palette + value-gap checks
python3 examples/check_td_balance.py   # roster bands, pity, wave/boss, counters, visuals
python3 examples/check_td_maps.py      # layout geometry, coverage, spot quality, hills
python3 examples/audit_td_fairness.py  # exact + Monte Carlo featured odds, pools, contrast
python3 examples/render_r6_proof.py    # hair proof sheet front/side/back + TD thumb + metrics
python3 examples/check_r6_recipes.py   # layered hair metrics/faces/enemy heads/clothing/animation/VFX
python3 examples/simulate_td_match.py --quick  # single+dual/Hard/restricted/Nightmare/gacha
python3 examples/simulate_td_match.py  # full: 5 maps + ablations + MP + evolved Nightmare
```
