---
name: tower-defense-units
description: Design, balance, and implement original anime-inspired tower-defense units for Roblox — unit roster design systems (rarity/role coverage, evolution forms), stat schema, DPS-per-cost balancing with a machine-checked balance script, placement/upgrade/sell systems, targeting, server-authoritative attack loops, AoE/DoT/CC abilities, enemy roster design (roles/counters/scaling/boss mechanics), gacha banners with pity and published odds, shiny variants, traits, unit cards/UI, and unit visual recipes, TD map layout/placement-zone basics (see td-map-design skill for depth), and performance with many units. Use when creating TD units, rosters, enemies or maps, balancing damage/cooldown/range/cost/upgrades, writing Luau unit configs, placement systems, wave tables or summon banners, implementing targeting/abilities/evolution, or debugging client-trusted damage and O(n^2) targeting.
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.12.0 contract governs when older examples conflict. Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# Tower Defense Units — Anime-Inspired System Design

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rarity spread | Common..Mythic with disclosed pull ethics + pity |
| Stats schema | one typed config shape for every unit |
| Balance | DPS-per-cost bands per rarity, efficiency falls tier1->max |
| Authority | server-authoritative attack loop |
| Placement limit | stated per unit, Mythic 1-2 |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Set rarity tier + pull/pity rules
2. [ ] Fill stats schema completely
3. [ ] Run balancing math (DPS/$, TTK, coverage, status uptime)
4. [ ] Wire placement system under TdPlaceable contract
5. [ ] Define targeting modes
6. [ ] Build server-authoritative attack loop
7. [ ] Specify abilities/effects with costs
8. [ ] Specify evolution/shiny/traits
9. [ ] Verify roster overlap + silhouette differentiation
10. [ ] Run balance checker when joining roster

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Evolution/shiny only when the game provably lacks them (state it). Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Client-authoritative damage, permanent-stun chain, AoE beating single-target DPS/$, or stats without balance math = FAIL; checker not run for roster units = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Original archetypes only (flame swordsman, frost mage, mecha pilot…).
Never copy copyrighted characters, names, costumes, or signature
abilities from an existing series — genre inspiration, invented identity.
See the `roblox-clothing` skill for the full IP rules.

---

## 1. Rarity Tiers & Pull-Rate Ethics

| Rarity | Example pull rate* | Role | Placement limit | Power budget |
|---|---|---|---|---|
| Common | 55% | Early filler, teaches systems | 6–10 | Baseline 1.0× |
| Rare | 30% | Solid mid-game | 5–8 | ~1.6× |
| Epic | 11% | Build-around synergy | 4–6 | ~2.6× |
| Legendary | 3.5% | Carry / support anchor | 3–4 | ~4.5× |
| Mythic | 0.5% | Chase unit, unique mechanic | 2–3 | ~7× |
| Secret | ≤0.1% or event-only | Prestige, not required to clear | 1–2 | ~8×, mostly flair |

\* Illustrative — tune to your economy; whatever you choose, **publish
the exact rates in-game** next to the summon button.

Ethics / trust rules (also platform/policy risk if ignored):

- **Pity system:** guarantee Epic+ within e.g. 10 pulls and Legendary+
  within e.g. 80 (the worked banner in §18), with a visible counter
  that never resets silently. Soft pity (rate ramps after N pulls)
  feels fairer than a hard cliff.
- **No predatory design:** no fake "limited" pressure on children, no
  obscured odds, no paid-only power that free players cannot earn,
  no duplicate-dead-ends (dupes convert to evolution material/currency).
- **Earnable currency:** summons purchasable with gameplay currency at a
  sane grind rate; Robux is a shortcut, not the only door.
- **Bad-luck protection on banners:** featured-unit guarantee (e.g.
  50/50 then guaranteed featured next Legendary), banner history shown.
- Respect Roblox policy on paid random items / loot-box disclosure and
  regional rules; check current Creator Hub policy before shipping.
- A unit required to beat normal content must not be Mythic/Secret-only.
  Skill and placement should clear; rarity speeds it up.

## 2. Stats Schema

Every unit, every upgrade tier, is data — never hard-coded in scripts.

| Field | Type | Meaning |
|---|---|---|
| `id`, `name`, `archetype`, `rarity` | string/enum | Identity; original name |
| `damage` | number | Per hit, before multipliers |
| `spa` | number | Seconds per attack (cooldown); attacks/sec = 1/spa |
| `range` | number | Studs, from unit center |
| `cost` | number | Placement cost (in-match currency) |
| `upgradeCost` | number | Cost to reach *this* tier from previous |
| `maxPlacements` | number | Per player (or per team — decide once) |
| `targetingDefault` | enum | First / Last / Strongest / Closest |
| `attackType` | enum | Single, AoE circle/cone/line/full, DoT, support… |
| `aoeRadius` / `aoeAngle` / `aoeLength` | number? | Shape parameters |
| `effects` | table | Slow %, stun s, DoT dps+duration, buff %… |
| `canHitAir` / `canHitHidden` | bool | Enemy-type permissions |
| `visual` | table | Shirt/pants/accessory IDs per tier (clothing skill) |
| `animations` | table | Idle / attack / ability animation IDs |
| `sellValueRatio` | number | Usually 0.7 of total invested |

Upgrade tiers **1–5** minimum (some games 1–6/7): each tier changes at
least two of {damage, spa, range, effect, AoE} and tier 3 or 5 adds a
visible change (new clothing/accessory/attack VFX). A tier that is only
"+5% damage" feels like a tax.

## 3. Balancing Math: DPS per Cost

```
DPS            = damage / spa
TotalCost(t)   = cost + sum(upgradeCost[2..t])
Efficiency     = DPS / TotalCost        -- compare within same role
EffectiveDPS   = DPS × uptime × targetsHitAvg × (1 - overkillWaste)
```

Worked example (single-target, no effects):

| Unit | Tier | Dmg | SPA | DPS | Total cost | DPS/100 cost |
|---|---|---|---|---|---|---|
| Academy Brawler (Rare) | 1 | 12 | 0.8 | 15.0 | 300 | 5.0 |
| Academy Brawler | 3 | 30 | 0.7 | 42.9 | 300+250+600=1150 | 3.7 |
| Academy Brawler | 5 | 75 | 0.6 | 125 | 1150+1400+3000=5550 | 2.3 |
| Flame Swordsman (Legendary) | 1 | 40 | 1.2 | 33.3 | 900 | 3.7 |
| Flame Swordsman | 5 | 260 | 1.0 | 260 | 900+…=9800 | 2.7 |

Reading the table:

- **Efficiency falls as you upgrade** (5.0 → 2.3) — correct: upgrades
  buy concentrated power in limited placement slots, not raw efficiency.
  If max-tier efficiency beats tier-1 spam, placement limits are pointless.
- Legendary starts less efficient than Rare but ends stronger per slot —
  correct for a carry.
- Adjust for reality: AoE unit hitting avg 3 targets triples EffectiveDPS;
  slow/stun units are valued by *damage enabled*, not own DPS; long
  range = higher uptime; slow SPA = more overkill waste on weak enemies.
- Balance against **enemy HP curves per wave**, not in a vacuum: define
  wave HP budget, then check a "reasonable team at wave N" clears with
  ~20–40% margin for good play, fails when badly placed.

## 4. Placement System

- **Grid vs free:** grid (e.g. 4-stud cells, snapped) = readable, easy
  collision/occupancy, classic TD feel. Free placement = expressive but
  needs overlap checks and can create pixel-perfect cheese. Anime TD
  usually: free placement with a **minimum spacing radius** per unit.
- Validate **on the server**: position on valid ground (raycast down,
  surface whitelist), not on path/water/decoration, spacing vs other
  units, placement limit, player has currency, match phase allows it.
  Client shows ghost + range ring; server decides.
- **Placement limits** per unit type (rarity table §1) plus a global cap
  for performance (e.g. 40 units/player). Show "3/4 placed" in UI.
- **Selling:** refund `floor(totalInvested × 0.7)`, remove unit, free the
  slot. Confirm-click or sell-mode to prevent accidents. No selling
  during a boss-lock phase if your design forbids it — state it in UI.
- Rotation: allow rotate-before-place for cone/line units; facing matters.
- Placement animation + range ring preview; invalid = red ghost + reason.

## 5. Targeting Modes

| Mode | Picks enemy with… | Best for |
|---|---|---|
| First | Greatest path progress (closest to base) | Default; stops leaks |
| Last | Least path progress | Cleanup / DoT spread |
| Strongest | Highest current HP (or max HP — pick one, document it) | Boss killers |
| Closest | Shortest distance to unit | Melee / cone facing |

Implementation sketch — progress is precomputed per enemy each tick
(distance travelled along path), so targeting is a cheap max-scan:

```lua
export type TargetMode = "First" | "Last" | "Strongest" | "Closest"

local function pickTarget(unit, enemies: {Enemy}): Enemy?
	local best, bestScore = nil, -math.huge
	local pos = unit.Root.Position
	for _, e in enemies do
		if e.HP <= 0 or not unit.Config.canHitAir and e.IsAir then continue end
		local dist = (e.Root.Position - pos).Magnitude
		if dist > unit.Stats.range then continue end
		local score
		if unit.TargetMode == "First" then score = e.PathProgress
		elseif unit.TargetMode == "Last" then score = -e.PathProgress
		elseif unit.TargetMode == "Strongest" then score = e.HP
		else score = -dist end -- Closest
		if score > bestScore then best, bestScore = e, score end
	end
	return best
end
```

- Let players change mode per placed unit (click unit → mode buttons);
  replicate choice to server, server stores it.
- Sticky targeting option: keep current target until dead/out of range
  to avoid thrash on Strongest; retarget only on cooldown-ready ticks.

## 6. Attack Loop — Server-Authoritative

**The server owns damage, cooldowns, currency, and enemy HP. Always.**
Clients render animations/VFX/projectiles as cosmetics only.

```lua
-- Server: one heartbeat loop over all placed units (not one loop per unit)
RunService.Heartbeat:Connect(function(dt)
	local now = os.clock()
	for _, unit in placedUnits do
		if now < unit.NextAttackAt then continue end
		local target = pickTarget(unit, aliveEnemies)
		if not target then continue end
		unit.NextAttackAt = now + unit.Stats.spa
		applyAttack(unit, target) -- damage/effects here, server-side
		ReplicatedEvents.UnitAttacked:FireAllClients(unit.Id, target.Id)
	end
end)
```

- Client receives `UnitAttacked` → plays animation, projectile, sound,
  damage number. If a client lags/exploits, damage is unaffected.
- Projectile travel time: either instant-hit with cosmetic projectile,
  or server schedules damage at `now + dist/projectileSpeed` and
  re-validates target alive. Never "client says projectile hit".
- Cooldown from server clock; attack-rate buffs modify server `spa`.
- Rate-limit client→server remotes (place/upgrade/sell/target-mode)
  and validate every argument (types, ownership, distance, currency).

## 7. Abilities & Effects

| Shape | Parameters | Use |
|---|---|---|
| Single | — | Boss DPS, snipers |
| AoE circle | radius around target/impact | Mages, explosions |
| AoE cone | angle + length from unit | Melee cleave, breath |
| AoE line / pierce | length + width, max pierce | Spear, beam, railgun |
| Full (global) | all in range / whole map | Ultimates, expensive cooldown |
| Chain | jumps + falloff % | Lightning archetype |

Effect rules:

- **DoT:** burn/poison ticking server-side; define stack rule (refresh
  vs stack to cap) and whether ticks can crit. Store `{dps, endsAt, source}`.
- **Slow:** strongest slow wins (no multiplicative stacking to 0 speed);
  cap total slow (e.g. 60%); bosses slow-resistant (e.g. 50% effect).
- **Stun/freeze:** diminishing returns on repeated stun; bosses immune
  or shortened. Hard CC chains trivialize bosses — design against it.
- **Buffs:** aura (range/damage/spa %) from support units; buffs don't
  stack from same source; show buff icon on unit card. Economy units
  (generate currency per wave) are support too — cap their count hard.
- **Ultimate/ability button:** manual activation, long cooldown,
  server-validated; charge meter replicated, not client-computed.

## 8. Evolution, Shiny, Traits

- **Evolution:** base unit + materials (from dupes, raids, events) +
  currency → evolved form: stat jump (~1.5–2× effective), new clothing
  set/palette, new attack VFX, sometimes new mechanic (gains AoE).
  Evolved unit is a separate config entry referencing `evolvesFrom`.
  Show material costs and preview before confirming; irreversible = warn.
- **Shiny variants:** rare pull variant (e.g. 1% of pulls, or 0.1%
  absolute — publish it): alternate palette clothing + sparkle VFX +
  small stat bonus (≤5%, or purely cosmetic to avoid pay-to-win anger).
  Shiny must read instantly on the card (rainbow border/icon).
- **Traits/passives:** rolled on obtain (e.g. +10% damage, -10% spa,
  +15% range, +1 placement, crit chance). Reroll with earned currency;
  publish trait odds; cap stacking so a perfect trait ≠ double power.
  Traits stored per owned unit instance, applied server-side at placement.

## 9. Unit Cards & UI Data

Card shows, without opening a menu: portrait (rendered rig image),
name, rarity color/border, level/evolution stage, shiny/trait icons,
placement cost. Detail panel: damage, SPA, range, DPS (computed),
targeting mode, upgrade preview (stat deltas green), sell value,
placements used/max. Data comes from the same config table the server
uses — UI never maintains a second copy of stats. Colorblind-safe
rarity cues: icon/letter (C/R/E/L/M) in addition to color.

## 10. Enemies & Pathing Interaction

- Enemies follow waypoint path; `PathProgress` = cumulative distance
  travelled (segment lengths precomputed) — this powers First/Last.
- Enemy types: normal, fast, tank, air (only `canHitAir`), hidden
  (only detection units / tier unlock), shielded, healer, boss.
  Introduce one new type at a time with a tutorial wave.
- Enemy speed/HP scale per wave from a wave table; unit balance is
  meaningless without the wave HP budget (§3).
- Slows modify enemy speed multiplier server-side; pathing stays
  deterministic — no physics-based enemy movement for core path.

## 11. Performance With Many Units

Target: 100+ placed units + 100+ enemies without frame collapse.

- **Targeting cost:** naive units×enemies = O(n²) (100×100 = 10k
  checks/tick is fine; 300×300 = 90k with allocations is not).
  Optimize: spatial grid buckets for enemies, only retarget on
  cooldown-ready, stagger unit ticks across frames, cache positions.
- **One server loop**, arrays of units/enemies, no per-unit
  `while true` loops, no `Instance.new` in hot paths.
- **VFX pooling:** reuse projectile/impact parts & particle emitters
  from a pool; cap simultaneous emitters; distance-based VFX culling.
- **Animation LOD:** far/small units → lower animation priority or
  freeze idle; only animate attack for units near camera on client.
- Classic clothing over layered meshes for mass units (clothing skill).
- Damage numbers: pooled billboards, throttled (aggregate per 0.2 s).
- Profile in Studio with a stress place: max units + max enemies +
  all VFX; measure server heartbeat time and client FPS separately.

## 12. Luau Unit Config (Typed) + Spawner

```lua
-- ReplicatedStorage/UnitConfig.luau  (shared data; server trusts its own copy)
export type UnitStats = {
	damage: number, spa: number, range: number,
	cost: number, upgradeCost: number,
	attackType: string, aoeRadius: number?,
	slowPercent: number?, slowDuration: number?,
	canHitAir: boolean, canHitHidden: boolean,
}
export type UnitConfig = {
	id: string, name: string, rarity: string,
	maxPlacements: number, targetingDefault: string,
	tiers: {UnitStats},           -- index 1..5
	shirtIds: {number}, pantsIds: {number}, -- per tier visuals
	evolvesFrom: string?,
}

local Units: {[string]: UnitConfig} = {
	flame_swordsman = {
		id = "flame_swordsman", name = "Flame Swordsman",
		rarity = "Legendary", maxPlacements = 3,
		targetingDefault = "First",
		tiers = {
			{damage=40, spa=1.2, range=14, cost=900, upgradeCost=0,
			 attackType="Cone", aoeRadius=8, canHitAir=false, canHitHidden=false},
			{damage=70, spa=1.15, range=15, cost=900, upgradeCost=800,
			 attackType="Cone", aoeRadius=9, canHitAir=false, canHitHidden=false},
			-- tiers 3-5 ...
		},
		shirtIds = {0, 0, 0, 0, 0}, pantsIds = {0, 0, 0, 0, 0},
	},
}
return Units
```

```lua
-- Server spawner: validate everything, then build the rig
local function placeUnit(player: Player, unitId: string, position: Vector3)
	local cfg = Units[unitId]
	if not cfg then return false, "Unknown unit" end
	if not playerOwnsUnit(player, unitId) then return false, "Not owned" end
	if countPlaced(player, unitId) >= cfg.maxPlacements then
		return false, "Placement limit"
	end
	if not isValidGround(position) or isTooCloseToOtherUnit(position) then
		return false, "Invalid position"
	end
	local tier1 = cfg.tiers[1]
	if not spendCurrency(player, tier1.cost) then return false, "No funds" end

	local rig = UnitRigTemplate:Clone()
	rig:PivotTo(CFrame.new(position))
	applyClassicClothing(rig, cfg.shirtIds[1], cfg.pantsIds[1]) -- clothing skill
	rig.Parent = workspace.Units
	registerPlacedUnit(player, cfg, rig) -- stats, cooldown, target mode
	return true
end
```

## 13. Balancing Spreadsheet Columns

One row per unit per tier; keep it the source of truth, export to Luau.

```
unit_id | name | rarity | role | tier | damage | spa | dps(formula)
range | attack_type | aoe | effects | cost | upgrade_cost
total_cost(formula) | dps_per_100(formula) | max_placements
can_air | can_hidden | notes | wave_tested | verdict
```

Review cadence: sort by `dps_per_100` within role; outliers >25% from
role median get justified (AoE/CC/range) or tuned. Re-test after every
economy or enemy-HP change. Version the sheet; note *why* each change.

## 14. Pitfalls

- **Client-trusted damage/currency/cooldowns** → exploiters one-shot
  bosses and dupe currency. Server owns all numbers (§6).
- **O(n²) targeting with allocations** → server heartbeat spikes at
  high unit/enemy counts. Bucket, stagger, cache (§11).
- **Stat inflation:** each new banner stronger than the last makes old
  units trash and content unbalanceable. New units = new *mechanics/
  synergy*, similar power budget; buff old units instead.
- Upgrade tiers that are pure taxes; placement limits ignored in balance.
- CC stacking trivializing bosses; slow to zero speed; infinite DoT stacks.
- Economy units uncapped → infinite money, all costs meaningless.
- Hidden/air enemies with no counter available to new players.
- Copying a known series' characters/abilities → IP takedown (see top).
- Balancing by feel without DPS/cost + wave HP budget; no stress test.

## 16. Roster Design System (Design the Roster, Not Units)

A roster is a coverage system. Design the matrix first, characters
second. Worked example: `examples/unit_roster.luau` (9 original units,
Common→Secret) + `examples/unit-roster-design.md` (matrix, cards,
synergy web) + `examples/check_td_balance.py` (machine-checks every
contract below by parsing the Luau — run it after any stat change).

- **Role coverage:** DPS, Sniper, AoE, Chain, Slow/CC, Support,
  Economy, Pierce, Control. One primary role per unit; hybrids pay in
  their DPS/cost band (support reads ~half a carry's DPS/100).
- **No role is rarity-locked.** Cheap DPS, cheap anti-air, and cheap
  economy exist at Common/Rare. Rarity buys ceiling + a unique
  mechanic, never permission to play. A unit required to clear normal
  content must not be Mythic/Secret-only.
- **Counter availability rule:** every enemy type has ≥2 answers at
  different rarities, obtainable and affordable *before* its debut
  wave (air wave 6 ← Rare sniper tier 1; hidden wave 12 ← Rare T3 or
  Common T4 detection, total invested checked vs cumulative income).
- **Rarity distribution:** roughly Common 25% / Rare 30% / Epic 25% /
  Legendary 15% / Mythic 5% of roster count; Secret event-only.
  Placement limits shrink as rarity rises (§1 table).
- **Power bands by role** (max-tier single-target DPS per 100 total
  cost): DPS/Sniper ~2.0–3.0, Pierce ~1.8–2.7, AoE/Chain ~1.2–3.0
  (value = targets hit), Slow ~1.0–2.0, Support ~0.8–1.8, Economy
  ~0.4–1.2, Control ~0.8–1.7. Efficiency must *fall* from tier 1 to
  max tier, or tier-1 spam beats upgrading and limits are pointless.
- **Silhouette uniqueness:** every unit identifiable in black-fill at
  TD distance (spear line, bow arc, lantern pole, kite diamond,
  back-bell…). Palette alone never separates roster-mates.
- **Elements are verbs:** Fire = burn (ignores armor), Ice =
  slow/freeze, Lightning = chain, Light = aura/shield, Shadow =
  mark/control. A new element must bring a mechanic, not a recolour.
- **Synergy/counter web is designed, not discovered:** write 3+
  intended synergies and the counter to each unit before balancing.
- **Evolution forms:** silhouette grows (up/out/back — never a
  recolour), one mechanic delta that changes placement decisions,
  1.4–2.0× effective power, hair ornament + clothing layer both
  change. Economy/Secret units evolve sideways/cosmetically so they
  never become mandatory power.

## 17. Enemy Waves & Boss Design

Worked example: `examples/td_enemy_waves.luau` (12 enemy types,
30 waves, 3 authored bosses, status rules) +
`examples/enemy-roster-design.md` (matrix, scaling table, boss cards). The checker verifies wave
HP budgets and boss TTK against a documented reference-team DPS curve.

- **HP curve:** grunt HP ×~1.115/wave, rewards ×~1.05/wave (sim-tuned v1.6). Rewards
  growing slower than HP is what makes upgrades/evolutions matter;
  if income keeps pace, players just place more tier-1s.
- **Introduce one type at a time**, alone first, with its counter
  already available: runner (speed) → tank (HP) → flyer (anti-air) →
  armored (flat reduction; big slow hits + DoT counter) → healer
  (focus fire) → hidden (detection) → splitter (AoE) → shielded
  (CC-immune until shield breaks). Each type tests a different
  roster slot; a type that tests nothing is a reskin.
- **Composition:** formula counts (core stream plateaus, variety
  replaces raw count late), deterministic per seed, total HP budget
  per wave known and checked — never hand-waved.
- **Bosses are authored:** 3 phases (100/70/40% HP), one new behaviour
  per phase, 2s telegraphs, summon/shield/speed phases, enrage timer
  (150–180s) so stall-forever fails. CC resistance high (50–80%) but
  never full immunity — a stun that does 40% feels like a boss, a
  stun that does nothing feels broken. Boss TTK target 60–180s *in simulation* for a
  reasonable team (static 100%-uptime TTK reads 15–26s and lies;
  see §27); the boss wave is boss + light escort, nothing else.
- **Scaling:** multiplayer HP +50% per extra player (not +100%:
  coordination is imperfect), difficulty multipliers on HP only
  (Normal 1.0 / Hard 1.35 / Nightmare 1.5, sim-tuned: x1.55 cliffs
  at wave 10, the old x1.9 walled at wave 6 — never raise on vibes).
- **Status rules, one set, server-side:** strongest slow wins, cap
  60% before resistance; stun diminishing returns (halving within
  10s, floor 0.1s); DoT refreshes, stacks across sources to 3,
  ignores armor, never crits; vulnerability marks additive, cap +50%.

## 18. Gacha / Banner System With Pity + Published Odds

Worked example: `examples/td_gacha_banner.luau`. The disclosure text
players see is *generated from the same constants the roller uses* —
hand-typed odds in UI drift from logic and become a trust/policy bug.

- **Published odds, in-game, next to the button:** e.g. Common 55 /
  Rare 30 / Epic 11 / Legendary 3.2 / Mythic 0.8 (sums to 100 —
  checker-enforced). Shiny rate (1%) and dupe conversion published too.
- **Pity math (worked banner):** Epic+ guaranteed every 10 pulls;
  Legendary+ base 4.0%, soft pity from pull 61 (+6 points/pull:
  61→10%, 65→34%, 70→64%), hard pity 80. Expected pulls to
  Legendary+ ≈ 23.2, median 17 — compute these exactly (DP over pity
  states, as the checker does), don't guess. If the median player
  hits soft pity, your base rate is too low for your ramp.
- **Featured guarantee:** featured unit is 50% of Legendary results;
  losing the flip guarantees the next Legendary is featured
  (expected 1.5 Legendary pulls to featured). Pity counters visible,
  persist across banners of the same type, never reset silently.
- **Spark ceiling (the worst case must exist):** 50/50 + guarantee
  alone has NO worst case — repeated Mythic pulls reset Legendary
  pity forever while never offering the featured flip, so ~1% of
  chases pass 148 pulls and the tail is unbounded. Add a spark:
  featured guaranteed within `SPARK_PULLS` (worked banner: 120)
  pulls since the last featured copy, whatever intervened. Exact DP
  (`audit_td_fairness.py`): expected 42.7 pulls, median 36, p90 89,
  worst 120 (hit by 3.3% of chases), worst-case cost 10,800 currency
  at ten-pull pricing — publish that ceiling next to the odds.
- **Pool audit:** every banner rarity ≥2 obtainable units (pool +
  featured) or it is a single-unit dupe trap; featured unit is NOT a
  pool entry (losing the 50/50 must not roll it from the pool while
  also banking the guarantee); no duplicates within/across pools
  (they skew uniform pool odds); Secret stays out. The worked
  `DefaultBanner` is audited against the roster by the audit script.
- **Transactional pulls:** validate banner + expiry before mutation,
  compute on a copy of pity, commit only after every draw succeeds;
  rng draws validated to [0,1) (NaN/out-of-range errors, never
  clamps into a rigged-looking result); results carry `isDupe` +
  `dupeTokens` from the caller's owned set.
- **Dupes convert** to evolution tokens by rarity (1/3/10/40/120) —
  never a dead pull. Summon currency earnable at a sane grind rate;
  Robux is a shortcut, not the only door. No fake "limited" pressure
  aimed at children, no obscured odds, no paid-only required power.
- **Server rolls, atomically:** client sends intent only; currency
  spend + inventory grant + pity update are one profile transaction
  (a crash must not eat currency). Audit log per pull (banner, pity
  before/after, result) for support disputes.
- **Policy:** before shipping paid summons, check *current* Roblox
  policy on paid random items and regional restrictions in Creator
  Hub — disclosure rules change and some regions restrict them.

## 19. Placement / Upgrade / Sell System (Server-Authoritative)

Worked example: `examples/td_placement_system.luau` — injected
dependencies (roster data, economy, ownership, rig spawner), so the
rules are testable without a map. Client sends intent; server decides.

- **Validation order:** types → rate limit (6 actions/s/player) →
  match phase → unit exists → owned → bounds → per-unit limit →
  global cap (40/player) → ground → spacing (≥4 studs) → *spend last*.
  Spend-last + atomic spend means a rejected placement can never eat
  currency; spawn failure refunds.
- **Ground contract:** raycast down; surface must carry attribute
  `TdPlaceable = "Ground"|"Hill"` matching the unit's placement type,
  near-flat normal, clicked Y within 3 studs of surface (no floating
  units). One attribute check rejects path/water/roofs/decoration.
- **Upgrade:** server checks ownership + tier + funds; tier 3 and 5
  must swap visuals (clothing/accessory) — an upgrade that only
  changes numbers feels like a tax. Sell: `floor(invested × 0.7)`,
  slot freed immediately, confirm-click in UI against accidents.
- **Target mode** changes are validated server-side per placed unit.
  Every remote argument is type-checked (`unknown` in, narrow, then
  act); rejection reasons are player-safe strings.
- **Ghost preview** on the client uses the same exported constants
  (spacing, limits) but its verdict is cosmetic — the server re-checks
  everything, always.

## 20. Balance Verification Loop

1. Edit stats in the roster/wave/banner Luau (data only).
2. Run `python3 examples/check_td_balance.py` — roster bands,
   coverage, odds sum, pity expectation + seeded simulation, wave
   HP/clear time, boss TTK, income vs reference spend.
3. A failure is a design question, not a checker bug: either the
   number is wrong or the documented reference team/band is wrong.
   Change one, say which, in the changelog/commit.
4. Then playtest: the checker proves the maths is coherent, Studio
   proves it feels right. Neither substitutes for the other.


## 22. Enemy Roster Design (Roles, Counters, Scaling)

Worked example: `examples/td_enemy_waves.luau` (13 types) +
`examples/enemy-roster-design.md`. The checker asserts every enemy
names ≥2 counter units at ≥2 rarities (real roster ids), unique
roles, visual scale in band, and that combined-flag enemies debut
only after an affordable combined answer exists.

- **Each enemy tests one roster slot** (`role` in data): Fodder,
  Rusher (speed), Brute (HP), Flyer (anti-air), Armored (flat
  reduction; big hits + DoT), Support/healer (focus fire), Stealth
  (detection), Splitter (AoE), Shielded (burst, then CC), Buffer
  (herald: +20% speed aura, slow cancels it, stun drops it),
  Regenerator (1.5%/s, burn/mark switches it off — chip damage
  loses), StealthFlyer (air+hidden on one unit). A type that tests
  nothing is a reskin; delete it or give it a question.
- **Counter contract in data**: `counteredBy` (unit ids) + `weakTo`
  (player language) + `visual` (scale/silhouette/palette) on every
  enemy. Counters affordable *before* debut: air w6 ← Rare sniper,
  hidden w12 ← Common T4/Rare T3 detection (≤1,800 invested),
  air+hidden w24 ← Beni T3 (1,750) long since affordable. Never
  rarity-lock the only answer.
- **Scaling**: `gruntHp = 45 × 1.115^(wave-1)`, rewards ×1.05 (slower,
  so upgrades win late), multiplayer +50% HP/extra player,
  difficulty HP-only (1.0/1.35/1.5, sim-tuned). Exposure maths per map:
  `timeToBase = pathLength / speed`, solo-kill DPS = HP/timeToBase —
  compare against roster DPS at debut so no enemy needs a unit the
  player cannot have yet (regenerator debut needs ~39 DPS of team
  focus on the 424-stud map; dusk moth ~29 with both flags).
- **Boss mechanics**: authored, 3 phases, one new behaviour each,
  2s telegraphs, enrage 150–180s, CC resistance never immunity.
  Data carries `counterplay` + `weakWindow` strings — if you cannot
  write what the player *does* and when burst is worth it, the
  mechanic is not designed. Phase transitions clear slow, keep
  DoT/mark. Summon budgets stay small vs boss HP. TTK 35–120s.
- **Enemy visuals**: R6 × scale 0.85–1.45, dark/desaturated, one
  silhouette hook, mechanic state visible (shield cracks, splitter
  glow, regen pulse, banner droop when stunned, hidden shimmer).
  A mechanic with no visual state cannot be learned.

## 23. Unit Visual Recipes (Buildable From Spec)

Worked example: `examples/unit_visual_recipes.luau` +
`examples/unit-visual-recipes.md` — every roster unit specified to
build: skin hex, hair recipe key + colour + part count, palette
60/30/10, shirt/pants painting spec, face expression + one marker,
weapon primitive construction with stud dimensions + weld, accessories,
aura, tier-3/5 model deltas, evolution delta. Checker enforces:
recipe hair/palette identical to roster (one source of truth), aura
nil for Common/Rare, part budget 6+hair+weapon+accessories ≤45
(actual roster: 21–33).

- A unit spec that says "cool sword" is not buildable; "blade
  3.4×0.08×0.22, ember edge strip tier 3+, guard disc r0.26, handle
  0.9, scabbard at left hip, rested on shoulder at idle" is.
- Same hair recipe twice is fine (Luma/Hina long straight, Toma/Zev
  messy) if silhouette hooks differ — weapon/hood/scrolls separate
  them, never palette alone. Black-fill test at 40/70/100 studs.
- Aura communicates: Hina's ring shows aura radius, Zev's shows mark
  range, Bellkeeper's near-absence *is* the Secret tell. Standing
  auras are Epic+; Common/Rare get event VFX only.
- Check every unit against snow and volcano themes (pale hair on
  snow, ember coat on volcano) before calling the recipe done.
- **Machine readability proxies** (`audit_td_fairness.py`, round 4):
  palette internal contrast ≥3.0; best palette colour vs EVERY theme
  ground ≥2.2 (tight cases are pale units on village/sky, ≈2.3 —
  the saturated secondary carries them); rarity icon is a shape
  (circle/triangle/diamond/star/hexagon/crescent), never colour
  alone; silhouette `bboxW×bboxH` pairwise distinct (no two units
  within 0.3 studs on both axes); part budget ≤45 at tier 1, tier 5
  AND evolution (deltas add parts — count them); face markers
  unique; attack animation ≤ tier-5 cooldown. These proxies catch
  muddy/invisible units in CI; Studio screenshots at 40/70/100 studs
  remain the real gate.

## 24. Maps (Pointer)

Layout/zone/theme depth lives in the `td-map-design` skill +
`examples/td_map_builder.luau` (single/dual/loop/maze ×
village/volcano/snow/sky) + `examples/check_td_maps.py` (path
length, traverse times, god-spot coverage caps, hills 6–26 studs
from path, modifier bands). Unit-design consequences: hill-only
units need ≥4 hills on *every* map; slow/control value is choke
value; dual maps split the team so economy/support pockets must
exist per branch; map modifiers (`enemyHpScale`, `rewardScale`,
`bossSpeedScale`) compensate geometry in data, published on the
map-select card — never retune waves per map.


## 26. Match Engine (Complete TD Runtime)

Worked example: `examples/td_match_engine.luau` + structured combat
data `examples/td_combat_data.luau`. Roster `effect` strings are
human/UI prose — an engine must never parse prose, so every tier also
has a machine row (shape, splash/chain/cone/pierce, slow/burn/mark/
crit/aura/income/stunEvery/execute) and the simulator fails if the
two disagree.

- **State machine:** Lobby → Countdown → Wave → Intermission (12s,
  early-call pays 2/s remaining, server clock) → Victory/Defeat.
  Placement allowed except Lobby/ended; speed is a majority vote.
- **Pure logic, no Instances:** positions are {x,z}, progress-along-
  branch movement (never physics), events out (`spawn/attack/kill/
  leak/bossTelegraph/bossEnrage/waveClear`) for the game layer to
  mirror into Models/VFX. Deterministic given seed + inputs.
- **Tick order is a contract:** spawn (perf cap 220 alive, queue
  waits) → auras (strongest Hina) → attacks (targeting modes, shapes,
  passives: Drill/High Ground/Static/Chill) → specials (healer,
  herald aura, regen, shield CC-immunity, splitter) → boss phases/
  summons/tolls/enrage → movement → leaks → wave-clear income
  (bonus + Noa). Damage pipeline in one place: shield → mark →
  armor (min 1) → execute; DoT ignores armor.
- **Authority:** client intents are early-call + speed vote only.
  Placement/upgrade/sell/mode validate in `td_placement_system`
  (now also: match-running on upgrade/sell, NaN/inf position guard —
  NaN passes every comparison — integer uid). Gacha validates the
  banner *before* mutating pity, sanitizes loaded pity, `pullMany`
  is all-or-nothing.

## 27. Balance Simulation (Play It, Don't Just Band-Check It)

`examples/simulate_td_match.py` plays all 30 waves on all 5 maps:
tick sim (dt=0.1) with a documented greedy auto-player that spends
only earned currency, places on legal spots (ground/hill/spacing/
blocked/limits), shops mid-wave, and fights with real targeting,
shapes, status, armor and boss phases. Gates: Normal victory on
every map with base ≥40, boss TTK 15–200s, Hard defeat no earlier
than wave 24, ablations bite (no-economy ends weaker; ground-only
leaks flyers), seeded crit/freeze variance never flips Normal, and
gacha pity invariants hold under adversarial RNG (always-0 /
always-0.999 / always-Mythic: Epic gap <10, Legendary+ by hard pity,
featured guarantee after a lost 50/50, spark forces featured by
pull 120 under a Mythic flood). Round 4 adds: **restricted-roster
runs** (Common/Rare/Epic only) must clear Normal on single + dual —
gacha luck buys ceiling, never permission to finish — and a
**Nightmare** run (HP ×1.5; the previously unsimmed ×1.9 walled at
wave 6 and ×1.55 cliffs at wave 10, so HP-only difficulty is capped
by the opening economy spiral, documented in the waves file).

**Why this exists (v1.6 lesson):** the static checker said boss TTK
43–87s and wave 1 clearable; the simulation showed the opening team
leaking from wave 3 and boss 10 walking through — 100%-uptime DPS
is a fantasy because units engage sequentially as enemies cross
their ranges. Retune that followed: grunt HP 60→45, growth
1.135→1.115, rewards 12→18 ×1.05, starting currency 750→1000,
denser grunt stream, boss HP multipliers 55/90/110 → 30/60/75.
Result: Normal victory on all maps (base 89–100), boss TTK 57–149s;
Hard x1.6 walled at wave 7, retuned to x1.35 (Nightmare later
sim-tuned x1.9→x1.5 in round 4, same lesson).
Rule: **any stat/wave/map change re-runs the simulation, not just
the band checker**; a change that only passes bands is unverified.

## 28. Roster Depth Rules (Round 4: 12 Units)

The roster grew 9 → 12 to close pool/coverage holes, not for volume:
Mina (Common ground anti-air — wave-6 flyers never gate on Rare+
luck), Rin (Rare Water splash/drench — splitter/regenerator answer
below Epic), Sylva (second Mythic, Nature root control — Mythic pool
is a choice, not a dupe trap). Rules any roster expansion must pass:

- Every banner rarity ≥2 obtainable units; every enemy ≥2 counters
  at ≥2 rarities; no role/answer rarity-locked (air, hidden,
  air+hidden, regen-off, pack control all exist at Rare/Epic or below
  except the prestige Secret).
- New element = new verb in structured combat data + engine + sim
  (Water drench reuses the DoT pipeline with its own VFX; Nature
  root reuses stunEvery with boss cap). Prose-only mechanics are
  rejected by the sim's prose↔combat agreement gate.
- New units enter the restricted-roster sim plan (Mina/Rin do) or
  are explicitly band-only with a reason (Sylva: Mythic ceiling,
  Normal must clear without her).
- Visual recipe complete on day one: icon shape, bbox, contrast vs
  all themes, T5/evolution part counts — audit script, not eyeballs.

## 29. Actives, Evolutions, Multiplayer, VFX (Round 5)

Actives and evolutions are structured data (`td_combat_data.luau`
Actives/Evolutions), executed by `Engine:requestActive` (server
validates owner/cooldown/stun; client sends uid only) and
`placed.evolved`. Roster prose that the engine ignores is a dead
button — every active kind needs an engine handler and a simulator
mirror (checker-enforced). Auto-fire policy is part of balance:
damage/CC actives held for bosses/packs/late-path leaks; firing on
cooldown measured net-negative (self-stun + healer bunching).
Evolution damage = `1 + (statMultiplier-1)*0.7`; the mechanic delta
carries the rest. Evolved team is the Nightmare answer (sim gate);
unevolved Nightmare now walls at the wave-30 boss, by design.

Multiplayer: HP +50%/extra player, wave bonus paid IN FULL per
owner, starting currency and placement limits per player. At +60%
with split bonus, 4p walled at wave 15 — income must scale with HP.
Sim gates 2p and 4p Normal victory. Speed votes are majority of
CONNECTED players; `removePlayer` clears stale votes.

Engine invariants: deferred spawns (never mutate enemy list
mid-iteration; split copies never re-split/re-summon, leak/reward
scale by fraction), idempotent kill, shield blocks new statuses,
boss branch alternates, aura pct+range as a pair, passives read from
data (Mina anti-air), dt/rng guarded, tick substeps ≤0.1s, placed
timers on match clock. Phase Wraith (w26): phased 1s/3s, cannot be
selected, secondary AoE/chain/DoT still land.

VFX: engine events feed `examples/td_vfx_bridge.luau` (pooled,
budgeted, telegraphs protected, reduced-motion). Optional roblox-vfx
kit injection (BudgetGovernor/HitEffects/AuraSystem); without it the
bridge's own ledger uses the same caps. Gacha: publish per-unit
odds (`oddsBreakdown`, featured 1.6% base) and pity counters
(`pityStateText`); audit cross-checks DP vs Monte Carlo and
state-conditional expectations.

## 25. Checklist

- [ ] Original archetype/name/look/ability; no franchise copying
- [ ] Rarity, published pull rates, pity + featured guarantee, dupe value
- [ ] Config row per tier 1–5: damage/spa/range/cost/effects/visuals
- [ ] DPS & DPS/100-cost checked vs role median and wave HP budget
- [ ] Placement validated server-side: ground, spacing, limit, currency
- [ ] Targeting modes work; First uses path progress; mode changeable
- [ ] Attack loop server-authoritative; client only cosmetics
- [ ] AoE shape, DoT/slow/stun stacking + boss resistance defined
- [ ] Evolution materials/preview, shiny odds, trait odds published
- [ ] Unit card/detail UI reads from shared config; rarity icon + color
- [ ] Enemy types introduced fairly; air/hidden counters exist
- [ ] Stress-tested: max units/enemies, VFX pooled, animation LOD on
- [ ] Spreadsheet updated with rationale; no silent stat inflation
- [ ] Roster matrix audited: role/rarity coverage, counter availability
      before each enemy debut, unique black-fill silhouettes
- [ ] `check_td_balance.py` passes (bands, odds sum, pity, wave/boss TTK)
- [ ] Waves: one new enemy type at a time; bosses phased + telegraphed
      + enrage; status stacking rules enforced server-side
- [ ] Banner: odds disclosure generated from roller constants, pity
      counters visible/persistent, dupes convert, policy re-checked
- [ ] Placement/upgrade/sell validated server-side in order, spend
      last, refund on spawn failure, rate-limited remotes
- [ ] Every enemy: one role tested, ≥2 counters at ≥2 rarities named
      in data, affordable before debut, visual state for its mechanic
- [ ] Bosses: counterplay + weakWindow written, telegraphs, enrage,
      sim TTK 60–180s, summon budget small vs boss HP
- [ ] Every unit buildable from its visual recipe (hair/palette =
      roster, aura rarity discipline, part budget ≤45, T3/T5 deltas)
- [ ] Map: layout bands + god-spot caps + hills pass
- [ ] Combat data row per tier agrees with effect prose (sim gate)
- [ ] `simulate_td_match.py` passes: all maps Normal victory, Hard
      late, ablations bite, pity invariants under adversarial RNG
- [ ] Restricted roster (no Legendary+) clears Normal; Nightmare
      simmed, not vibed (HP-only difficulty cliff documented)
- [ ] Banner spark ceiling published; pools audited vs roster
      (`audit_td_fairness.py`): expected/median/p90/worst featured
      pulls + worst-case cost, dupe EV, ≥2 units per rarity
- [ ] Visual audit: contrast vs all themes, icon shapes, bbox
      distinctness, T1/T5/evolution part budgets ≤45
- [ ] Match engine wired: state machine, events mirrored, client
      intents only (early-call/speed), snapshot replication
      `check_td_maps.py`; modifiers published, themes readable

## v1.9 Visual Budget + Enemy Heads

- Part budget raised 45 → **52** (6 R6 + td-tier layered hair 20–30 +
  weapon + accessories, tier-5/evolution included): layered-strand
  hair was the user's #1 quality complaint and costs ~10 static welded
  parts; only layer-1 hair casts shadows and distant units drop to
  `low` hair, so the cost is draw calls, not shadow map. Gated in
  `check_td_balance.py` (hair counts read from measured
  `output/hair_metrics.json`, never hand-copied) and
  `audit_td_fairness.py`.
- Every enemy carries a buildable head (`hairStyle/hairQuality/face`
  in `td_enemy_waves.luau`): mass enemies `low` quality wild_mane/
  hooded + menacing face, elites/bosses `td`. Enemy silhouettes must
  differ from unit silhouettes at TD distance — proof-render both.
