## 1.13.0 · 2026-12-22

Anime TD unit style rebuild after Mohammed's verdict on the old proof
(normal proportions, plain outfit — not an anime TD unit). Researched
public Anime Adventures / Anime Vanguards summon-screen descriptions;
new `anime-td-unit-style` skill codifies the system: chibi shell
(head 1.5, hair ≥2.1 studs wide), layered geometry outfits,
oversized weapons with neon edge, rarity aura ladder
(ring → flames → shards → halo), posed stance, summon-card proof.
New `examples/td_unit_forge.py`: six original units Rare→Secret
(109–161 native-shape parts), renders `output/td_units_proof.png` +
`output/td_unit_hero.png` + metrics from the identical part tables
emitted to `examples/td_unit_forge.luau` (build() welds to R6 root).
Validator enforces the new skill/files/proofs. Honest: software
painter proof, NOT Studio-tested; aura is static neon geometry.

## 1.12.0 · 2026-12-18

R6 neutral joint verification, layered procedural hair linked to the TD assembler, avatar texture and Blender proof tests. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head. See CHANGES.md for verification and limits.

# Changelog

## 1.14.0 — 2026-12-22

- **New hair style `wolf_cut`** (11 styles): layered shag crown,
  centre-part curtain fringe, jaw side locks, two-tone Tip nape
  strands. Proof render + checker pass (low=11 td=29 hero=30,
  fringe_min=0.26, components=1). Fixed `render_r6_proof.py`
  sheet rows hard-coded to 5, which clipped style 11 off the
  proof sheet. Orthographic PIL proof, **not Studio-tested**.

- **New:** `scripts/selftest.mjs` — mutation self-test proving `validate.mjs` actually fails on version mismatch / missing skill description (with clean-tree positive control).

## 1.11.0 — 2026-12-18

PhoenixSuite R6 integration (Astra bundle 2026-12-18; local, nothing
uploaded). New `phoenix-suite-r6` skill (11 skills): `R6.md`
integrated verbatim except kit-path adaptation + integration note
(rig-lock table, visible-head guide, TD readability budgets,
grouped-mass Bézier hair + ten recipes + fringe audit, face
coordinates, 585×559 clothing crops, evolution ladder/gates).
`examples/RigCheck.luau`: neutral-R6 inspect (type/size/rest-position
issues) + single-limb WeldConstraint cosmetic attach. Wired into
r6-hair-and-faces skill; validator enforces markers + files. Honest
status: locally checked only, NOT Studio-tested; verify on the
target rig in Roblox Studio. Confirm redistribution terms before
publishing Astra-derived files as-is.

## 1.10.0 — 2026-12-17

Round 7: hair v3 CornerWedge locks (v2 proof still read as chopped
slabs — pitched WedgePart front is a rectangle, Block cap is a flat
helmet). Private/local; nothing uploaded, zip not rebuilt.

- **Lock/Spike/Cap primitives** (`hair_recipes.luau`): expand to
  CornerWedgeParts with a true point in front AND side silhouette —
  Lock apex down-inward (centre fringe halves meet), Spike apex
  up-outward, Cap = two corner wedges apexes meeting top-centre
  (faceted dome, Base/Shade cel split). Long columns stay Block +
  Lock tip; bob side/back sheets became Locks, blunt fringe kept.
- **Seeded variation** `Hair.build(..., seed)`: deterministic jitter,
  layer ≥2 only, ±0.015 studs/±2.5°, fringe only lifts (never eyes).
  Attachment scales by `head.Size.X/1.2`, welded to Head.
- **STOP gates:** checker fails Wedge fringe / Block cap vocabulary,
  measured `fringe_taper` > 0.35 (slab ≈1.0, lock ≈0.0), fringe
  bottom < +0.10, floating parts; skill §10 + character command carry
  the same STOP rules; validator markers extended.
- **Proof:** `render_r6_proof.py` mirrors the expansion exactly;
  iterated 2 render rounds (long-column taper, bob sheets, wild_mane
  fringe lift, twin-tail width). Honest score ≈7/10 primitive grade
  (wild_mane enemy reads menacing front/back; bob side view and
  cap "horn" facets remain weak). Orthographic PIL, NOT Studio-tested;
  hero units still want a sculpted MeshPart from the same recipe.
## 1.9.0 — 2026-12-17

Round 6: R6 character quality after user playtest ("hair especially
bad") — layered-strand hair, cel roles, proof renders with measured
gates, 9-expression faces, enemy outfits/heads, proportion presets
(private/local; nothing uploaded).

- **Hair rebuilt as layered strands** (`hair_recipes.luau` v2, 10
  styles incl. enemy `wild_mane`/`hooded`): 5-strand staggered fringe
  with Deep grooves + forehead shadow strip, strand columns over
  under-sheets, stepped cap recessed behind the fringe plane, yawed
  spikes with stepped taper tips (a WedgePart front is a rectangle —
  flat-topped slabs were the v1 failure). Quality tiers by Layer:
  low ≤14 parts (mass enemies), td 20–30 (placed units), hero 22–32;
  only layer 1 casts shadows.
- **Cel shading derived, not picked:** `Hair.celPalette` expands one
  Base (+Accent) into Base/Shade/Deep/Highlight/Tip/Accent with
  hue-shifted shadows and broken shine segments.
- **Proof renders + measured gates:** new `render_r6_proof.py` renders
  every style front/side/back + TD-distance thumb from the same table
  Studio welds (true WedgePart geometry) and writes
  `output/hair_metrics.json`; `check_r6_recipes.py` gates counts,
  width/top/bottom, fringe strands/stagger/eye clearance, cel-role
  coverage and overlap connectivity (no floating strands). Iterated
  3 render rounds locally (cap recess, spike yaw/tips, fringe grooves).
- **Faces v2:** 9 expressions (+smirk/sleepy/menacing), eyes 98×134,
  tapered curved brows, iris rim/reflection, hatched blush, nose tick;
  preview judges faces under strand fringe.
- **Clothing:** enemy `torn` + `armor` outfits (6 total), diagonal cel
  shadow, solar robe vermilion side panels; skin-blend now measured
  on torso pixels (<0.50 gate; solar 0.29 after panels) and the
  preview sheet carries a TD-distance strip.
- **TD integration:** every enemy carries buildable
  `hairStyle/hairQuality/face`; unit hairParts updated to td counts
  (read from measured metrics in the checker, never hand-copied);
  part budget 45 → 52 with the draw-call/shadow rationale documented.
  Proportion presets (chibi/standard/elegant/brute/mass-enemy) added
  to anime-character-design.
- **Honest caveats:** proof render is orthographic PIL — no
  perspective, engine lighting, neck-motor motion or Studio import;
  primitive strand hair is blockout/low-rarity grade, hero units
  still want a sculpted MeshPart from the same recipe. Not
  Studio/runtime tested.

## 1.8.0 — 2026-12-17

Round 5: executable TD depth — match engine/balance simulation,
units/enemies/maps, gacha fairness, R6 clothing/hair/animation recipes
and VFX-kit integration (private/local; nothing uploaded). Medium-effort
execution contracts unchanged and validator-enforced.

- **Actives/evolutions stopped being prose.** Structured `Actives` and
  `Evolutions` rows in `td_combat_data.luau` now drive
  `Engine:requestActive` (server validates owner/cooldown/stun; client
  sends uid only), evolved mechanic deltas, simulator mirroring and VFX
  events. All 10 active kinds are implemented; Toma/Mina intentionally
  have no active, Noa/Bellkeeper evolutions are sideways/prestige.
  Evolution damage applies 70% of the roster stat jump, with the
  mechanic delta carrying the rest.
- **Engine hardening/bug fixes:** deferred splitter/boss spawns (no
  mutation during iteration), idempotent kills, shield blocks new
  slow/stun/freeze/burn/mark, data-driven passives (Mina's missing
  anti-air bonus restored), aura pct/range taken as a pair, boss branch
  alternation, NaN/infinite dt and RNG guards, ≤0.1s tick substeps,
  deterministic placed-unit order, snapshot v2 and match telemetry.
- **Enemies/bosses:** roster 12 → 13 with Phase Wraith (wave 26; phased
  1s/3s, unselectable as primary target, secondary AoE/chain/DoT still
  land). Gate Warden gained its phase-2 gate shield; Mire Matriarch
  phase-3 split preserves total HP and the copy cannot re-split,
  re-summon, leak or pay as a full boss.
- **Maps/themes:** fifth layout `crossing` (Hourglass Crossing, two
  braided 284-stud branches, boss branch alternates) and fifth theme
  `sakura` (pink accent/edge only, never path fill). Map/fairness
  checkers cover geometry, coverage, hills, contrast and readability.
- **Multiplayer balance measured, not vibes:** wave bonus pays in full
  to each owner; starting currency and placement limits scale per
  player; speed votes are a majority of connected players and stale
  votes clear on disconnect. Enemy HP retuned +60% → +50% per extra
  player after simulation: 2p clears comfortably, uncoordinated 4p
  clears Normal with base 16.
- **Simulator mirror/gates:** actives with competent-use policy,
  evolutions, zones, phase/shield/boss-split rules, base shield,
  no-actives ablation, 2p/4p Normal, evolved Nightmare ceiling and
  `--quick` mode. Fixed a match-clock bug that left units stunned into
  later waves, a shop bug where a failed extra buy (occupied hills)
  abandoned shopping with money unspent, and boss-wave targeting/active
  holding in the auto-player. Full suite measured 2026-12-17 (2m25s):
  all 5 Normal maps clear (base 78–100), actives base 98 vs no-actives
  92, 2p base 100 / 4p base 16, Hard base 77, economy DPS 3625 vs
  no-economy 3600, restricted Common/Rare/Epic single base 48 / dual
  base 90, unevolved Nightmare defeats at wave 30 while the evolved
  ceiling clears at base 96, seeds 1–3 clear.
- **Gacha transparency:** `oddsBreakdown()` publishes per-unit base odds
  (featured 1.6% per summon before pity), `nextPullOdds()` and
  `pityStateText()` expose next-pull/pity counters. Fairness audit now
  cross-checks exact DP against 20,000 seeded Monte Carlo chases
  (42.7 expected featured pulls both ways), state-conditional
  expectations and per-unit odds summing to 100%.
- **VFX kit integration:** new `td_vfx_bridge.luau` consumes engine
  events with pooled primitive parts (max 64 allocated), rarity peak
  caps, protected telegraphs, reduced motion and optional roblox-vfx
  `BudgetGovernor`/`HitEffects`/`AuraSystem` injection; without the kit
  it uses the same particle caps internally. Active events carry
  `activeKind`/`durationSec`; channel auras stop on expiry.
- **R6 recipes:** hair 6 → 8 styles (`drill_curls`, `side_braid`);
  clothing 2 → 4 outfits/styles (wrap/blazer/robe/apron:
  ember_ronin, frost_academy, solar_guardian, tidepool_gardener);
  animation controller gained per-unit roster timing, five archetype
  pose sets, distance LOD and reduced motion. New
  `check_r6_recipes.py` gates hair geometry/fringe, clothing PNGs and
  palette gaps, animation timing/archetypes, VFX recipes/caps and
  active-kind handlers.
- **Honest caveats:** not Studio/runtime tested — replication, model
  mirroring, raycast placement, real R6 animation, VFX textures/pooling,
  clothing upload/moderation and TD-distance silhouettes still need
  Studio passes. VFX textures are placeholders. Evolved simulation is a
  ceiling test (materials/progression unmodelled), multiplayer
  auto-player is uncoordinated, and solar_guardian's cream base remains
  close in value to skin despite dark trim mitigation.

## 1.7.0 — 2026-12-17

Round 4: R6 TD depth — roster/maps/balance, visual recipes, gacha
fairness (private/local; nothing uploaded). Medium-effort execution
contracts unchanged and still validator-enforced; unit/map commands
gained fairness/spot-quality defaults + checklist steps.

- **Gacha fairness flaw found and fixed**: 50/50 + featured guarantee
  had NO worst case — repeated Mythic pulls reset Legendary pity
  forever without offering the featured flip (~1% of chases passed
  148 pulls, tail unbounded), so no honest worst-case cost could be
  published. Added spark ceiling (`SPARK_PULLS = 120`): featured
  guaranteed within 120 pulls since the last featured copy.
  Exact DP (`examples/audit_td_fairness.py`): expected 42.7 pulls,
  median 36, p90 89, worst 120 (spark hit by 3.3% of chases),
  worst-case cost 10,800 currency at ten-pull pricing — now in the
  generated disclosure text. Transactional pull/pullMany (compute on
  pity copy, commit after all draws; rng validated to [0,1), banner
  expiry checked, pity untouched on failure), `carryOverPity`,
  `isDupe`/`dupeTokens` in results, strict `validateBanner` (all
  pools non-empty, no duplicates, featured not a pool entry), and an
  audited `DefaultBanner` over the roster (Secret excluded).
- **Roster 9 → 12** to close pool/coverage holes: Mina (Common
  ground anti-air, Tailwind +20% vs flying — wave-6 flyers never
  gate on Rare+ luck), Rin (Rare Water splash/drench DoT), Sylva
  (second Mythic, Nature root control). Every banner rarity now has
  ≥2 obtainable units. Combat rows + passives + visual recipes +
  roster/visual docs for all three; engine anti-air passive is now
  data-driven (Beni/Mina), difficulty scales read from waves
  Constants (duplicated engine table removed).
- **Balance depth**: simulator restricted-roster gate
  (Common/Rare/Epic only clears Normal single+dual, base 97–100 —
  gacha buys ceiling, not permission) and Nightmare gate. Nightmare
  HP ×1.9 was never simmed and walled at wave 6; ×1.55 cliffs at
  wave 10 (opening economy spiral); retuned to ×1.5 (auto-player
  victory, base 37, 46 leaks) with the cliff documented in the waves
  file. Adversarial gacha invariants extended to Mythic-flood spark.
- **Visual recipes**: every recipe gains rarity icon SHAPE
  (circle/triangle/diamond/star/hexagon/crescent — never colour
  alone), silhouette bbox, tier-5/evolution extra part counts.
  Audit gates palette internal contrast ≥3.0, best palette colour
  vs every theme ground ≥2.2, path/ground ≥1.5, bbox pairwise
  distinctness, parts ≤45 at T1/T5/evolution, unique face markers,
  attack anim inside tier-5 cooldown.
- **Map depth**: checker adds spot-quality distribution (≥20 good
  melee spots, ≥3 quadrants; actual 24–105 spots, 4 quadrants),
  zero dead-lane path samples, dual branch-own hill fairness.
- Skills: tower-defense §18 (spark/pool/transactional), §23
  (readability proxies), §27 (restricted/Nightmare), §28 (roster
  depth rules); td-map §10 (spot quality). Validator requires the
  audit script + round-4 markers + ≥12 roster units.
- Honest caveats: contrast/bbox are machine proxies — Studio
  black-fill screenshots at 40/70/100 studs remain the real visual
  gate and are still untested; actives/evolutions are not simulated
  (auto-player is unevolved, so Nightmare margin for evolved teams
  is inferred, not measured); Sylva is band/audit-checked only
  (Normal must clear without her); multiplayer HP scaling is
  formula-only, not simulated (single shared wallet in sim).

## 1.6.0 — 2026-12-17

Round 3: complete TD game systems (private/local; nothing uploaded).
Medium-effort execution contracts unchanged and still validator-enforced.

- **Match engine**: new `examples/td_match_engine.luau` — pure-logic
  server runtime (no Instances, events out for Model/VFX mirroring):
  Lobby→Countdown→Wave→Intermission→Victory/Defeat, early-call bonus,
  speed vote, spawn queue with perf cap, dual-branch splitting,
  targeting modes, splash/chain/cone/pierce-line shapes, passives
  (Drill/High Ground/Static/Chill), status pipeline (shield→mark→
  armor→execute, DoT, slow cap, stun DR), enemy specials (healer/
  herald/regen/shield/splitter), boss phases/telegraphs/summons/
  tolls/enrage, wave-clear + economy income, replication snapshot.
  Client intents: early-call + speed vote only.
- **Structured combat data**: `examples/td_combat_data.luau` — machine
  row per unit/tier + passives; simulator fails if it disagrees with
  roster effect prose (radius/slow/chain/crit/income/aura/pierce).
- **Balance simulation**: `examples/simulate_td_match.py` plays 30
  waves on all 4 maps (tick sim, greedy auto-player spending only
  earned currency, legal placement, mid-wave shopping) + Hard +
  no-economy/ground-only ablations + seeded variance + adversarial-
  RNG gacha pity invariants. It exposed that static 100%-uptime
  balance was fantasy (opening leaks from wave 3, boss 10 leak), so
  numbers were retuned: grunt HP 60→45, growth 1.135→1.115, rewards
  12→18 ×1.05, starting currency 750→1000, denser grunt stream, boss
  multipliers 55/90/110→30/60/75, difficulty Hard 1.6→1.35 /
  Nightmare 2.4→1.9 (x1.6 walled the auto-player at wave 7). Static boss-TTK band recalibrated
  as a lower bound; simulation TTK (57–149s) is the real gate.
- **Server-authority hardening**: placement upgrade/sell now require
  match-running, NaN/inf position guard (NaN passes all comparisons),
  integer uid; gacha validates banner before mutating pity,
  `sanitizePity` for loaded saves, `pullMany` all-or-nothing;
  removed duplicated boss id line in enemy waves.
- Skills: tower-defense §26 (match engine) + §27 (simulation loop,
  v1.6 lesson), td-map §9 (engine integration); unit/map commands
  require sim results. Validator requires new files + wiring markers.
- Honest caveats: engine/simulator are logic- and maths-tested
  locally, not Studio-tested (Model mirroring, replication, raycast
  placement on built maps remain first Studio risks); auto-player is
  a competent baseline, not optimal human play; boss split/mire-pool
  mechanics are simplified in sim (speed/adds approximation).

## 1.5.0 — 2026-12-17

Medium-effort robustness pass (local/private; nothing uploaded).
Designed for Claude Opus at medium effort: quality workflow is now
structural, not dependent on the model choosing to be thorough.

- **Execution contract in all 16 entry points** (5 commands, 10 skills,
  1 agent): filled defaults (R6, Epic, tri/texture/PNG budgets,
  160x160 board, coverage caps), numbered checklist with evidence per
  box, anti-skip rules, explicit N/A whitelist, hard GATE (generic
  silhouette / hexless palette / copied signature = FAIL; comparison
  gate min 3 rounds, rows >=4, total >=25/30; checker not run =
  INCOMPLETE), mandatory closing status table + `Unverified:` line.
- **Optional language tightened**: accent must match VFX/UI rarity
  color; single atlas with documented exceptions only; one parameter
  slot per refinement iteration; missing comparison angle keeps the
  gate INCOMPLETE; TD units must be visual+animated, not physical;
  role must read from black silhouette.
- **README effort guidance**: medium = single character/outfit/unit/
  map; high = Mythic+evolution, detailed from-image, roster work;
  max = flagship unit, banner economy, IP-risky redesign.
- **Validator enforces the contract** markers + README effort
  guidance + changelog/version agreement.

## 1.4.0 — 2026-12-17

TD maps + enemy roster + unit visual recipes (10 skills, 5 commands,
1 agent). Still private/local testing; nothing uploaded. All
units/enemies/maps original (IP guardrail).

- **TD map design**: new `td-map-design` skill + `/anime-roblox:map`
  command + `examples/td_map_builder.luau` — 4 layouts (single
  serpentine 424 studs, dual merge 2×204, spiral loop 554, walled
  maze 504 with blocked rects) × 4 themes (village/volcano/snow/sky:
  palette hexes, materials, clockTime/fog, primitive prop recipes,
  path-readability rules), generated from primitives on a 160×160
  board. Placement zones honour the existing contract exactly:
  ground slab `TdPlaceable="Ground"`, 12×12 hill platforms (top y=4)
  `TdPlaceable="Hill"`, path/walls/props/portal/base no attribute.
  Seeded props, portal/base visuals, coverage helper, difficulty
  modifiers per layout (enemyHp/reward/bossSpeed scales).
- **Map checker**: `examples/check_td_maps.py` parses the layout
  tables and asserts length bands, grunt/boss traverse times
  (boss ≥100s so enrage is pressure not a leak), god-spot coverage
  caps (≤30% @range15, ≤42% @range26; actual best 8–17% / 19–31%),
  good melee spots, ≥200 candidate spots, hills ≥4 per map at
  6–26 studs from path and ≥16 apart, dual branches equal, modifier
  bands, harder geometry pays more.
- **Enemy roster depth**: `td_enemy_waves.luau` 9 → 12 types (Ash
  Banner Herald buffer w21, Mossback Penitent regenerator w23, Dusk
  Moth air+hidden w24), every enemy now carries `role`,
  `counteredBy` (≥2 units at ≥2 rarities), `weakTo`, and `visual`
  (R6 scale/silhouette/palette); bosses gain `telegraphSeconds`,
  `counterplay`, `weakWindow`; `timeToBase`/`dpsToKillBeforeBase`
  helpers tie enemies to map path lengths. New
  `examples/enemy-roster-design.md`: role/counter matrix, scaling
  formulas + HP/reward table, exposure maths, boss mechanic cards.
  Balance checker extended (counter ids/rarities, unique roles,
  air+hidden affordability: cheapest path Beni T3 1,750) and wave
  composition mirrored — wave 25 clear time 103s → 120s for the
  reference team, inside the 160s cap.
- **Unit visual recipes**: `examples/unit_visual_recipes.luau` +
  `examples/unit-visual-recipes.md` — all 9 roster units buildable
  from spec on exact R6 (Head 1.2³, Torso 2×2×1, limbs 1×2×1):
  skin hex, hair recipe/colour/part count, 60/30/10 palette,
  shirt/pants painting spec, face + one marker, weapon primitive
  construction with stud dimensions + weld, accessories, aura,
  tier-3/5 deltas, evolution delta. Checker enforces recipe
  hair/palette = roster, aura nil for Common/Rare, part budget
  ≤45 (actual 21–33).
- `tower-defense-units` §22–24 (enemy roster, visual recipes, map
  pointer) + checklist; validator requires the new skill/examples.
  Honest caveats: map builder and new enemy mechanics are
  maths/structure-checked locally, not Studio-tested (raycast
  placement on built maps, prop sightlines, aura/regen runtime
  behaviour are first Studio risks); coverage uses sampled path
  points, not live targeting.

## 1.3.0 — 2026-12-17

TD units depth (9 skills, 4 commands, 1 agent). Still private/local
testing; nothing uploaded. All units/characters original (IP guardrail).

- **Unit roster design system**: `tower-defense-units` §16 — role
  coverage, no role rarity-locked, counter-availability rule (≥2
  answers before each enemy debut), rarity distribution, DPS/100
  power bands by role, black-fill silhouette uniqueness, elements as
  verbs, designed synergy/counter web, evolution-form rules
  (silhouette grows, mechanic delta, 1.4–2.0×, hair+clothing change;
  economy/secret evolve sideways).
- **Complete unit examples**: `examples/unit_roster.luau` — 9 original
  units (Toma Common DPS, Beni Rare hill sniper, Noa Rare economy,
  Luma Epic slow, Vesper Epic chain, Kaen Legendary cone, Hina
  Legendary support, Zev Mythic pierce, Ninth Bellkeeper Secret
  control), each 5 tiers with exact stats/effects, passive + active,
  evolution form, visual spec (silhouette, hair recipe key, palette,
  clothing, face marker, weapon) and animation timing spec.
  `examples/unit-roster-design.md`: coverage matrix, per-unit cards,
  synergy/counter web. Kaen numbers in `unit-config.luau` synced to
  the roster (one source of truth).
- **Placement/upgrade/sell Luau**: `examples/td_placement_system.luau`
  — server-authoritative, injected deps, validation order with
  spend-last + refund on spawn failure, ground attribute contract
  (raycast, flatness, snap tolerance), spacing/limits/global cap,
  rate limiting, tier-visual swap hook, sell refund, target modes.
- **Enemy waves/boss design**: `examples/td_enemy_waves.luau` — 9
  enemy types introduced one at a time with counters available first,
  30-wave composition, HP ×1.135 / reward ×1.07 curves, 3 authored
  bosses (waves 10/20/30, 3 phases, telegraphs, enrage, CC resistance
  never immunity), multiplayer/difficulty scaling, one status-effect
  rule set (slow cap, stun DR, DoT stacking, mark cap).
- **Gacha/banner with pity + published odds**:
  `examples/td_gacha_banner.luau` — odds 55/30/11/3.2/0.8, Epic+ pity
  10, Legendary+ soft pity from 61 (+6/pull) / hard 80, featured
  50/50-then-guarantee, shiny 1%, dupe→token conversion, disclosure
  text generated from the roller constants, server-roll/atomicity and
  policy-check notes. Skill §18 documents the maths (expected ≈23.2
  pulls to Legendary+, median 17).
- **Balance checker**: `examples/check_td_balance.py` parses the Luau
  examples and asserts roster bands/coverage/evolution multipliers,
  odds sum to 100, exact pity expectation (DP) + seeded 60k-pull
  simulation, wave HP/clear time, boss TTK 35–120s, income vs
  reference spend, hidden-detection affordability. It caught real
  issues on first run (late-wave HP outran team DPS; boss-30 TTK
  207s) — HP growth and boss multiplier retuned until it passed.
- **Clothing/hair/face quality**: `roblox-clothing` §13 roster-scale
  rules (40/70/100-stud distance test, rarity trim budget, tier and
  evolution clothing layers, element accent discipline, back-view
  first); `r6-hair-and-faces` §7 (one hair silhouette per roster-mate,
  exactly one face marker per unit, expression by role, evolution
  hair delta, 40-unit perf budget + LOD, roster row test).
- Validator: requires the new examples and a ≥8-unit roster with full
  rarity spread. Honest caveats: Luau systems are not Studio-tested
  (raycast tags, rig spawning, DataStore atomicity depend on the
  game); balance is maths-checked against a documented reference
  team, not playtested.

## 1.2.0 — 2026-12-17

R6 character quality depth (9 skills, 4 commands, 1 agent). Still
private/local testing; nothing uploaded.

- **Clothing design quality**: `examples/generate_clothing.py` rebuilt
  — vertical value gradient + hard cel-shadow step per face, fold lines
  from tension points with highlight offsets, structural trim
  (collar/cuff/wrap bands, belt + buckle + stitch dashes) at shared
  y-anchors so bands wrap seams without jumps, and a palette-harmony
  gate in code (hue relation + value-gap checks, printed per outfit).
  Two worked outfits generated and visually inspected via a new
  front/back preview sheet (true-proportion head placeholder):
  `ember_ronin` wrap coat and `frost_academy` blazer + pleated skirt
  (pleats painted on the shirt hem, where they are actually visible).
  Rules documented in `roblox-clothing` §12.
- **Hair construction recipes**: new `r6-hair-and-faces` skill +
  `examples/hair_recipes.luau` — six styles (spiky 12 parts, long
  straight 13, twin-tails 14, messy 12, ponytail 9, bob 10) as data:
  sizes in studs vs the 1.2-stud Head, offsets/rotations, wedge/block/
  ball usage, mirror expansion, WeldConstraint builder, silhouette
  budgets (≤2.2 studs wide), attachment rules, Blender blockout
  translation, and named failures (helmet hair, floating spikes,
  fringe over eyes, urchin spikes).
- **Face expression set**: `examples/generate_faces.py` draws six
  512×512 transparent decals (neutral, happy, angry, determined, hurt,
  surprised) from one shared geometry block so swaps never jump;
  gradient iris, brow-driven emotion, ellipse-clipped lids, preview
  sheet inspected and iterated. Skill §5 covers Luau state swapping
  (attack→determined, hurt flash with return timer, death→hurt).
- **TD unit animation spec**: `anime-animation-style` §14 — idle
  (2.4s loop), attack (0.55s, contact 0.21s), ability (1.6s, contact
  0.85s), death (1.1s) timing tables with anticipation/strike/hold/
  recover phases and per-segment easing, R6 Motor6D joint-angle
  guidance, and `examples/td_animation_controller.luau`: procedural
  controller (no uploaded assets) with contact-frame callbacks,
  busy-return semantics, face-swap hooks, and cleanup.
- **Image-to-R6 comparison gate**: reference analysis now measures
  proportions in head-widths/studs and samples palette roles; the
  visual loop is a scored gate — minimum 3 rounds, rubric rows
  (silhouette, palette, hair, outfit, face, weapon/accessory) 0–5,
  done only at every row ≥4 and total ≥25/30, scores reported per
  round, never declared done below gate. `/from-image` updated to match.
- Validator: expects 9 skills and the new examples; checks generated
  PNG dimensions (clothing 585×559, faces 512×512, preview sheets
  present). Honest caveats: Luau examples are not Studio-tested yet;
  clothing/face PNGs are not uploaded or moderated.

## 1.1.0 — 2026-12-17

First-principles generation + R6 focus + image-to-Roblox pipeline
(8 skills, 4 commands, 1 agent). Still private/local testing.

- **First-principles generation**: new `first-principles-generation`
  skill encoding the core philosophy — don't rely on ready-made
  libraries/assets; decompose any description (or reference image)
  into design primitives and a tweakable parameter sheet, generate
  clothing textures/faces programmatically, build hair/accessories
  from primitives, vary with seeds (identity locked, execution
  jittered), translate vague feedback ("more anime", "cuter",
  "scarier villain", "more legendary") into concrete parameter
  changes, and refine via blockout → screenshot vs intent → adjust.
  IP guardrail retained throughout.
- **Design systems**: new `character-design-systems` skill — head-unit
  proportion ratios adapted to the fixed R6 rig (perceived-ratio
  levers), circle/square/triangle shape language with archetype mixes,
  palette generation math (hue harmony, value-contrast gaps, cel-shade
  derivation, rarity color coding), procedural hair (golden-angle
  spike placement, seeded style presets), face expression construction
  from primitives, outfit layering grammar.
- `examples/generate_palette.py`: stdlib-only seeded palette generator
  (harmony offsets, 60-30-10 roles, value-gap assertions, rarity
  saturation caps, gold reserved for epic+). Run and verified; sample
  `examples/output/sleepy_star_mage_palette.json`.
- Validator: expects 8 skills, checks for unknown skill folders,
  version agreement across plugin.json/marketplace.json/README/
  CHANGELOG, and the new example. Fixed stale R15 keyword in
  marketplace.json and R15 comment in `examples/unit-config.luau`.

- **Image-to-Roblox**: new `image-to-roblox-character` skill + 
  `/anime-roblox:from-image` command. User gives a picture; Claude
  analyzes it (vision), extracts a design spec, maps every element to
  R6 construction, generates clothing textures, builds hair/accessories
  at R6 scale, assembles the full rig, and iterates with a visual
  comparison loop. Prominent IP guardrail: copyrighted characters become
  original inspired-by designs; user's own OCs replicate closely.
- `examples/generate_clothing.py`: PIL generator drawing 585x559 shirt
  + pants templates from a design spec (exact template regions, seam-
  aligned bands, cel shading, emblem, hand/boot zones). Run and
  verified: sample ember-ronin PNGs in `examples/output/`.
- Clothing skill template regions corrected to exact coordinates
  (limbs in lower half, y 289-549) and reframed R6-first.

- Clarified per user: characters are **R6 specifically** — classic blocky
  6-part rig (Head, Torso, Left/Right Arm, Left/Right Leg), the anime
  tower-defense standard. Design + modeling skills rewritten R6-first
  (exact stud dimensions, Motor6D joints, classic clothing wrap, face
  decal, hair accessory welds, no Humanoid scaling, no layered clothing);
  R15 kept only as brief contrast.
- `examples/anime_blockout.py` rebuilt as true R6 blocky proportions.
- Added `examples/r6-unit-assembly.luau`: full R6 unit assembly
  (parts, Motor6Ds, Humanoid RigType R6, clothing, face, hair weld, aura).
- Command/agent/animation defaults switched from R15 to R6.


## 1.0.0 — 2026-12-17

Initial release (private/local testing).

- 5 skills: anime-character-design, roblox-character-modeling,
  roblox-clothing, tower-defense-units, anime-animation-style
- 3 commands: character, outfit, unit
- 1 agent: character-designer
- Examples: Luau TD unit config + spawner + targeting, Blender anime
  character blockout script (spiky hair, coat, katana, self-check),
  classic clothing 585×559 template guide
- Original-design IP guidance throughout
