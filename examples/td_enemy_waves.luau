--!strict
--[[
	Enemy roster (13 types, roles/counters/visuals) + 30-wave structure
	+ boss design + status-effect rules.

	Balance contract (machine-checked by examples/check_td_balance.py,
	which parses the constants below — keep them as plain `local NAME = N`):
	- Enemy HP grows ~x1.115/wave; rewards grow slower, so late waves are
	  won by upgrades/evolutions, not by placing more tier-1 units.
	- A "reasonable team" (documented DPS curve in the checker) clears
	  each wave's total HP with margin, and boss TTK lands in 40-100s.
	- Every enemy type is introduced alone, with a counter available in
	  the starter roster BEFORE it appears (air -> wave 6, hidden -> 12;
	  Beni/Luma/Vesper answer air, Toma tier 4 / Beni tier 3 answer hidden).

	Pathing: enemies follow waypoints; PathProgress = cumulative studs
	travelled (segment lengths precomputed once). Movement is server-side
	and deterministic — never physics — so slows/stuns stay exact and
	First/Last targeting is a cheap max-scan over PathProgress.
]]

-- Scaling constants (parsed by check_td_balance.py — do not rename).
local BASE_GRUNT_HP = 45
local HP_GROWTH_PER_WAVE = 1.115
local BASE_REWARD = 18
local REWARD_GROWTH_PER_WAVE = 1.05
local WAVE_CLEAR_BONUS_BASE = 200
local WAVE_CLEAR_BONUS_PER_WAVE = 25
local STARTING_CURRENCY = 1000 -- Toma (250) + Beni (450) + first upgrade, 100 spare (sim-tuned v1.6)
local STARTING_BASE_HP = 100
local MULTIPLAYER_HP_PER_EXTRA_PLAYER = 0.5 -- +50% HP per extra player
-- Sim-measured round 5 (simulate_td_match.py players=2/4): at 0.6 with
-- split wave bonus, 4p walled at wave 15 (income was solo-sized vs
-- 2.8x HP). Wave bonus now pays in full per owner and 0.5 clears:
-- 2p base 100, 4p base 10 (uncoordinated auto-player; humans split
-- lanes and do better). Do not raise without re-running the MP gate.
-- Sim-tuned (simulate_td_match.py): Hard x1.35 clears with margin,
-- Nightmare x1.5 clears the unevolved auto-player at base 37 with 46
-- leaks; x1.55 cliffs at wave 10 (opening economy spiral: kills land
-- late, income stalls, leaks compound). HP-only difficulty cannot go
-- higher without starting-currency/reward changes — do not raise
-- Nightmare on vibes, re-run the sim.
local DIFFICULTY_HP = { Normal = 1.0, Hard = 1.35, Nightmare = 1.5 }

export type EnemyDef = {
	id: string,
	displayName: string,
	hpMultiplier: number, -- vs grunt HP at same wave
	speed: number, -- studs/sec along path
	rewardMultiplier: number,
	leakDamage: number, -- base HP lost if it reaches the end
	isAir: boolean,
	isHidden: boolean,
	isBoss: boolean,
	armor: number, -- flat damage reduction per hit (min 1 damage through)
	slowResistance: number, -- 0..1, fraction of slow ignored
	stunResistance: number, -- 0..1, fraction of stun duration ignored
	special: string,
	introducedWave: number,
	-- Roster-design fields (v1.4): every enemy tests one roster slot
	-- and names its answers. check_td_balance.py asserts >= 2 counters
	-- at >= 2 rarities, all real roster ids, available before debut.
	role: string, -- the roster slot this enemy tests
	counteredBy: { string }, -- unit ids from unit_roster.luau
	weakTo: string, -- mechanic that answers it, in player language
	visual: { scale: number, silhouette: string, palette: string,
		-- v1.9: buildable head spec — hair_recipes.luau style + quality
		-- tier (mass enemies "low", bosses/elites "td") + face decal
		-- expression from generate_faces.py. Enemies get the same
		-- layered-strand grammar as units, groomed worse on purpose.
		hairStyle: string, hairQuality: string, face: string },
}

local Enemies: { [string]: EnemyDef } = {
	grunt = {
		id = "grunt", displayName = "Hollow Grunt", hpMultiplier = 1.0, speed = 6,
		rewardMultiplier = 1.0, leakDamage = 1, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Baseline. Teaches placement and First targeting.",
		introducedWave = 1,
		role = "Fodder", counteredBy = {"toma_spear_trainee", "noa_clockwork_alchemist"},
		weakTo = "Any early DPS at a choke; no special answer needed.",
		visual = { scale = 1.0, silhouette = "Hunched R6, arms low, torn hood: the baseline every other silhouette differs from.", palette = "#4A4A52 / #8C8C94", hairStyle = "wild_mane", hairQuality = "low", face = "menacing" },
	},
	runner = {
		id = "runner", displayName = "Skitter Runner", hpMultiplier = 0.55, speed = 11,
		rewardMultiplier = 0.9, leakDamage = 1, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Fast and fragile: punishes slow-SPA-only teams, rewards slow/CC.",
		introducedWave = 3,
		role = "Rusher", counteredBy = {"toma_spear_trainee", "luma_frost_lantern"},
		weakTo = "Slow/CC and fast-attack units; slow-SPA-only teams leak it.",
		visual = { scale = 0.85, silhouette = "Leaned-forward sprint pose, long arms, scarf streaming back.", palette = "#6B5A4A / #A98F63", hairStyle = "messy", hairQuality = "low", face = "menacing" },
	},
	tank = {
		id = "tank", displayName = "Ironbound Brute", hpMultiplier = 6.0, speed = 3.5,
		rewardMultiplier = 4.0, leakDamage = 5, isAir = false, isHidden = false,
		isBoss = false, armor = 2, slowResistance = 0.3, stunResistance = 0.5,
		special = "HP sponge. Strongest targeting and mark effects earn their keep.",
		introducedWave = 5,
		role = "Brute", counteredBy = {"beni_crane_archer", "zev_void_cartographer"},
		weakTo = "Big single hits, mark/vulnerability, Strongest targeting.",
		visual = { scale = 1.45, silhouette = "Widest shoulders in the roster, iron bands on arms, small head sunk between them.", palette = "#3A3A44 / #8C3B2E", hairStyle = "wild_mane", hairQuality = "td", face = "menacing" },
	},
	flyer = {
		id = "flyer", displayName = "Paper Kite Wraith", hpMultiplier = 0.8, speed = 8,
		rewardMultiplier = 1.3, leakDamage = 2, isAir = true, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Only canHitAir units touch it. First appears wave 6, after Beni is affordable.",
		introducedWave = 6,
		role = "Flyer", counteredBy = {"mina_paper_dart_scout", "beni_crane_archer", "vesper_storm_kite"},
		weakTo = "Anti-air (canHitAir) only; ground melee cannot touch it.",
		visual = { scale = 0.9, silhouette = "Paper-kite diamond wings above a small body; pale so it reads against sky and ground.", palette = "#D9C7A7 / #8C7A6B", hairStyle = "hooded", hairQuality = "low", face = "surprised" },
	},
	armored = {
		id = "armored", displayName = "Bellplate Knight", hpMultiplier = 2.2, speed = 4.5,
		rewardMultiplier = 2.0, leakDamage = 3, isAir = false, isHidden = false,
		isBoss = false, armor = 8, slowResistance = 0.2, stunResistance = 0.3,
		special = "Flat armor crushes fast small hits; slow big hits (Beni/Zev) counter it. DoT ignores armor.",
		introducedWave = 8,
		role = "Armored", counteredBy = {"beni_crane_archer", "kaen_ember_ronin"},
		weakTo = "Slow big hits and burn/DoT (ignores flat armor); fast small hits chip for 1.",
		visual = { scale = 1.15, silhouette = "Bell-shaped helm + plate skirt; the bell reads 'armor' before the stats do.", palette = "#6B7280 / #C9B458", hairStyle = "hooded", hairQuality = "low", face = "determined" },
	},
	healer = {
		id = "healer", displayName = "Mire Acolyte", hpMultiplier = 1.4, speed = 5,
		rewardMultiplier = 2.2, leakDamage = 2, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Heals allies within 10 studs for 2% max HP/sec. Kill first (Last targeting or focus).",
		introducedWave = 11,
		role = "Support", counteredBy = {"beni_crane_archer", "zev_void_cartographer"},
		weakTo = "Focus fire (Last/Strongest), pierce lines through the pack, burst before it tops allies up.",
		visual = { scale = 1.0, silhouette = "Hood + raised mire flask; green glow is the only saturated enemy colour — kill-me sign.", palette = "#3E5C4A / #7FC8BC", hairStyle = "side_braid", hairQuality = "low", face = "sleepy" },
	},
	hidden = {
		id = "hidden", displayName = "Veiled Stalker", hpMultiplier = 1.1, speed = 7.5,
		rewardMultiplier = 1.6, leakDamage = 2, isAir = false, isHidden = true,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Only canHitHidden units target it. Wave 12: Toma T4 / Beni T3 detection must be reachable.",
		introducedWave = 12,
		role = "Stealth", counteredBy = {"toma_spear_trainee", "beni_crane_archer"},
		weakTo = "Hidden detection (canHitHidden): Toma T4 or Beni T3, both reachable before wave 12.",
		visual = { scale = 0.95, silhouette = "Veiled, semi-transparent (0.35), pale eyes only; shimmer trail so leaks feel fair.", palette = "#241E33 / #4A3B78", hairStyle = "hooded", hairQuality = "td", face = "menacing" },
	},
	splitter = {
		id = "splitter", displayName = "Cracked Idol", hpMultiplier = 2.8, speed = 4,
		rewardMultiplier = 1.8, leakDamage = 3, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0.1, stunResistance = 0.2,
		special = "Splits into 3 runners on death. AoE/cone units counter; single-target overkill wastes.",
		introducedWave = 15,
		role = "Splitter", counteredBy = {"rin_tidepool_gardener", "noa_clockwork_alchemist", "kaen_ember_ronin"},
		weakTo = "AoE/cone/splash for the 3 runners inside; single-target overkill is wasted.",
		visual = { scale = 1.25, silhouette = "Cracked stone idol, ember light in the cracks widening as HP falls.", palette = "#7A7268 / #E8873A", hairStyle = "wild_mane", hairQuality = "low", face = "angry" },
	},
	shielded = {
		id = "shielded", displayName = "Aegis Revenant", hpMultiplier = 3.2, speed = 4,
		rewardMultiplier = 2.6, leakDamage = 4, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0.4, stunResistance = 0.6,
		special = "Shield = 40% of HP, immune to slow/stun while shielded. Burst it down, then CC works.",
		introducedWave = 18,
		role = "Shielded", counteredBy = {"beni_crane_archer", "zev_void_cartographer"},
		weakTo = "Burst the shield (40% HP) first; slow/stun only work after it breaks.",
		visual = { scale = 1.2, silhouette = "Tower shield carried front, pale rim; shield visibly cracks at 50%/25% shield HP.", palette = "#4A5568 / #B8C9E8", hairStyle = "bob", hairQuality = "low", face = "determined" },
	},
	herald = {
		id = "herald", displayName = "Ash Banner Herald", hpMultiplier = 2.6, speed = 4.5,
		rewardMultiplier = 2.4, leakDamage = 3, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0.2, stunResistance = 0.3,
		special = "Banner aura: allies within 12 studs +20% speed (does not stack, off while stunned). Slow negates the aura; killing the herald slows the whole pack.",
		introducedWave = 21,
		role = "Buffer", counteredBy = {"luma_frost_lantern", "sylva_rootbound_oracle", "ninth_bellkeeper"},
		weakTo = "Slow (cancels the speed aura), stun (aura drops), focus fire on the banner.",
		visual = { scale = 1.1, silhouette = "Tall ash-red banner on the back: the only enemy whose silhouette is a flag.", palette = "#5A2E2E / #C8553D", hairStyle = "ponytail", hairQuality = "low", face = "angry" },
	},
	regenerator = {
		id = "regenerator", displayName = "Mossback Penitent", hpMultiplier = 4.5, speed = 3.8,
		rewardMultiplier = 3.4, leakDamage = 5, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0.3, stunResistance = 0.4,
		special = "Regenerates 1.5% max HP/sec; regeneration stops for 3s after burn or mark damage. Chip damage loses; burst or burn wins.",
		introducedWave = 23,
		role = "Regenerator", counteredBy = {"rin_tidepool_gardener", "kaen_ember_ronin", "zev_void_cartographer"},
		weakTo = "Burn/mark to switch regeneration off, then burst; never spread chip damage across two.",
		visual = { scale = 1.3, silhouette = "Hunched moss-covered back, head bowed; moss visibly regrows (scale pulse) while regenerating.", palette = "#4A5C3A / #8FA653", hairStyle = "wild_mane", hairQuality = "td", face = "hurt" },
	},
	dusk_moth = {
		id = "dusk_moth", displayName = "Dusk Moth", hpMultiplier = 1.3, speed = 8.5,
		rewardMultiplier = 2.0, leakDamage = 3, isAir = true, isHidden = true,
		isBoss = false, armor = 0, slowResistance = 0, stunResistance = 0,
		special = "Air AND hidden: needs canHitAir + canHitHidden on the same unit (Beni T3+, Vesper T3+, Luma T4+). Debuts wave 24, long after both answers are affordable.",
		introducedWave = 24,
		role = "StealthFlyer", counteredBy = {"mina_paper_dart_scout", "beni_crane_archer", "vesper_storm_kite", "luma_frost_lantern"},
		weakTo = "Units with anti-air and detection together; a team that split the two jobs leaks it.",
		visual = { scale = 0.9, silhouette = "Moth wings with pale eye-spots, semi-transparent body; wing flutter is the tell.", palette = "#3B2E5A / #B8A9E8", hairStyle = "hooded", hairQuality = "low", face = "surprised" },
	},
	phase_wraith = {
		id = "phase_wraith", displayName = "Phase Wraith", hpMultiplier = 1.9, speed = 7,
		rewardMultiplier = 2.6, leakDamage = 4, isAir = false, isHidden = false,
		isBoss = false, armor = 0, slowResistance = 0.2, stunResistance = 0.2,
		special = "Phases out 1s in every 3s (2s solid, 1s phased, telegraphed by a rising shimmer): single-target units cannot SELECT it while phased, but splash/cone/chain secondary hits and DoT already applied still land. Debuts wave 26, after AoE answers are core.",
		introducedWave = 26,
		role = "Phaser", counteredBy = {"rin_tidepool_gardener", "kaen_ember_ronin", "vesper_storm_kite", "luma_frost_lantern"},
		weakTo = "AoE/cone/chain secondary hits and DoT; pure single-target snipers waste shots on the phase window.",
		visual = { scale = 1.05, silhouette = "Tall hooded figure split by a vertical seam of light; seam widens as the phase window approaches (the tell).", palette = "#2E2A4A / #9FE8E0", hairStyle = "hooded", hairQuality = "td", face = "menacing" },
	},
}

--[[
	Bosses: authored, not scaled grunts. Three phases each (100/70/40% HP),
	one new behaviour per phase, telegraphed 2s before it happens.
	CC resistance is high but never full immunity — a stun that does
	nothing feels broken; a stun that does 40% feels like a boss.
	Enrage at 150s: +50% speed, so stall-forever is not a strategy.
]]
export type BossDef = {
	id: string, displayName: string, wave: number,
	hpMultiplier: number, speed: number, leakDamage: number,
	slowResistance: number, stunResistance: number,
	phases: { string }, enrageSeconds: number, reward: number,
	telegraphSeconds: number, -- every phase mechanic warns this long
	counterplay: string, -- what the player is meant to DO about it
	weakWindow: string, -- when actives/burst are worth spending
}

local Bosses: { BossDef } = {
	{
		id = "gate_warden", displayName = "The Gate Warden", wave = 10,
		hpMultiplier = 30, speed = 2.8, leakDamage = 25,
		slowResistance = 0.5, stunResistance = 0.6,
		phases = {
			"100%: slow advance, summons 4 grunts every 20s (telegraph: bell ring).",
			"70%: raises gate shield (immune to slow) for 8s every 25s; burn/DoT still ticks.",
			"40%: speed +40%, stops summoning. Burn phase: spend actives now.",
		},
		enrageSeconds = 150, reward = 1200,
		telegraphSeconds = 2,
		counterplay = "Kill bell-summoned grunts with AoE, keep burn ticking through the gate shield, save actives for the 40% speed phase.",
		weakWindow = "40% phase: no shield, no summons — full burn window.",
	},
	{
		id = "mire_matriarch", displayName = "Mire Matriarch", wave = 20,
		hpMultiplier = 60, speed = 2.6, leakDamage = 40,
		slowResistance = 0.6, stunResistance = 0.7,
		phases = {
			"100%: spawns a healer acolyte every 25s; kill adds or she out-heals chip damage.",
			"70%: mire pools slow UNIT attack speed 20% in a radius (move support auras).",
			"40%: splits into two half-HP copies at 40% (once). AoE value spikes.",
		},
		enrageSeconds = 150, reward = 3000,
		telegraphSeconds = 2,
		counterplay = "Snipe the healer adds (Last targeting), keep support auras out of mire pools, hold AoE actives for the 40% split.",
		weakWindow = "Just after the split: two half-HP copies inside one AoE radius.",
	},
	{
		id = "bell_wraith", displayName = "Wraith of the Ninth Bell", wave = 30,
		hpMultiplier = 75, speed = 2.4, leakDamage = 100,
		slowResistance = 0.7, stunResistance = 0.8,
		phases = {
			"100%: tolls every 20s — units in 18 studs stunned 1.5s (telegraph ring shrinks 2s).",
			"70%: summons hidden stalkers + flyers together: detection AND anti-air check.",
			"40%: tolls twice as often, speed +30%. Final burn; Hina shield / Zev fold decide it.",
		},
		enrageSeconds = 180, reward = 8000,
		telegraphSeconds = 2,
		counterplay = "Spread units so one toll cannot stun the whole team, keep detection + anti-air up for the 70% summon, shield through tolls you cannot avoid.",
		weakWindow = "Between tolls at 40%: toll cadence doubles, so burst in the gap, not during the ring.",
	},
}

--[[
	Wave composition: formula for count, authored unlocks for types.
	Deterministic per (wave, seed) so replays/tests are reproducible;
	seed varies composition order, never total HP budget by >10%.
]]
local function gruntHp(wave: number): number
	return BASE_GRUNT_HP * (HP_GROWTH_PER_WAVE ^ (wave - 1))
end

local function enemyHp(def: EnemyDef, wave: number, players: number, difficulty: string): number
	local diff = DIFFICULTY_HP[difficulty] or 1.0
	local multi = 1 + MULTIPLAYER_HP_PER_EXTRA_PLAYER * math.max(0, players - 1)
	return gruntHp(wave) * def.hpMultiplier * multi * diff
end

local function enemyReward(def: EnemyDef, wave: number): number
	return math.floor(BASE_REWARD * (REWARD_GROWTH_PER_WAVE ^ (wave - 1)) * def.rewardMultiplier)
end

export type SpawnEntry = { enemyId: string, count: number, interval: number, delay: number }

local function buildWave(wave: number): { SpawnEntry }
	-- Boss waves: boss + light escort, nothing else. The boss IS the wave.
	for _, boss in Bosses do
		if boss.wave == wave then
			return {
				{ enemyId = boss.id, count = 1, interval = 0, delay = 5 },
				{ enemyId = "grunt", count = 6 + wave // 2, interval = 4, delay = 10 },
			}
		end
	end
	local entries: { SpawnEntry } = {}
	local function add(id: string, count: number, interval: number, delay: number)
		if count > 0 then
			table.insert(entries, { enemyId = id, count = count, interval = interval, delay = delay })
		end
	end
	-- Core stream grows, then plateaus; variety replaces raw count late.
	add("grunt", math.min(8 + wave * 2, 40), math.max(0.45, 1.15 - wave * 0.02), 0)
	if wave >= 3 then add("runner", 3 + wave // 2, 0.5, 8) end
	if wave >= 5 then add("tank", 1 + wave // 6, 6, 12) end
	if wave >= 6 then add("flyer", 2 + wave // 3, 1.2, 15) end
	if wave >= 8 then add("armored", wave // 4, 3, 10) end
	if wave >= 11 then add("healer", 1 + wave // 10, 10, 14) end
	if wave >= 12 then add("hidden", 2 + wave // 4, 1.0, 18) end
	if wave >= 15 then add("splitter", wave // 5, 4, 12) end
	if wave >= 18 then add("shielded", wave // 6, 7, 16) end
	if wave >= 21 then add("herald", 1 + wave // 12, 12, 6) end
	if wave >= 23 then add("regenerator", wave // 10, 14, 20) end
	if wave >= 24 then add("dusk_moth", 2 + wave // 8, 1.4, 24) end
	if wave >= 26 then add("phase_wraith", 1 + wave // 10, 5, 20) end
	return entries
end

--[[
	Status effects — one rule set, server-side, no exceptions:
	- Slow: strongest slow wins, total capped at 60% before resistance.
	- Stun: diminishing returns — each stun within 10s is halved
	  (1.0, 0.5, 0.25...), floor 0.1s. Bosses also apply resistance.
	- DoT: refresh duration, never stack from the same source; different
	  sources stack to a cap of 3. Ticks ignore armor, cannot crit.
	- Mark/vulnerability: additive %, capped at +50% total.
- Shield (Aegis / Gate Warden phase 2): while shield > 0 the enemy
  is immune to NEW slow/stun/freeze/burn/mark (round 5: engine and
  simulator agree; before, freeze/burn/mark leaked through shield).
  DoT applied before the shield rose keeps ticking into the shield.
- Phase Wraith: phased 1s per 3s cycle from spawn; cannot be
  selected as a primary target while phased, secondary AoE/chain
  hits and existing DoT still apply. Snapshot exposes `phased`.
]]
export type StatusState = {
	slowPercent: number, slowEndsAt: number,
	stunEndsAt: number, recentStuns: { number },
	dots: { [string]: { dps: number, endsAt: number } },
	markPercent: number, markEndsAt: number,
}

local function newStatus(): StatusState
	return {
		slowPercent = 0, slowEndsAt = 0, stunEndsAt = 0,
		recentStuns = {}, dots = {}, markPercent = 0, markEndsAt = 0,
	}
end

local function applySlow(state: StatusState, def: EnemyDef, percent: number, duration: number, now: number)
	local effective = math.min(percent, 0.6) * (1 - def.slowResistance)
	if now >= state.slowEndsAt or effective >= state.slowPercent then
		state.slowPercent = effective
		state.slowEndsAt = now + duration
	end
end

local function applyStun(state: StatusState, def: EnemyDef, duration: number, now: number): number
	local kept = {}
	for _, t in state.recentStuns do
		if now - t < 10 then
			table.insert(kept, t)
		end
	end
	local factor = 0.5 ^ #kept
	local effective = math.max(0.1, duration * factor * (1 - def.stunResistance))
	table.insert(kept, now)
	state.recentStuns = kept
	state.stunEndsAt = math.max(state.stunEndsAt, now + effective)
	return effective
end

-- Seconds from spawn to base on a path of `pathLength` studs at full
-- speed (map layouts: single 424, dual 204/branch, loop 554, maze
-- 504 — see td_map_builder.luau). DPS needed to solo-kill before the
-- base = HP / timeToBase; compare against unit DPS in the roster.
local function timeToBase(def: EnemyDef, pathLength: number): number
	return pathLength / def.speed
end

local function dpsToKillBeforeBase(def: EnemyDef, wave: number, pathLength: number): number
	return enemyHp(def, wave, 1, "Normal") / timeToBase(def, pathLength)
end

local function speedMultiplier(state: StatusState, now: number): number
	if now < state.stunEndsAt then
		return 0
	end
	if now < state.slowEndsAt then
		return 1 - state.slowPercent
	end
	return 1
end

return {
	Enemies = Enemies,
	Bosses = Bosses,
	buildWave = buildWave,
	gruntHp = gruntHp,
	enemyHp = enemyHp,
	enemyReward = enemyReward,
	newStatus = newStatus,
	applySlow = applySlow,
	applyStun = applyStun,
	speedMultiplier = speedMultiplier,
	timeToBase = timeToBase,
	dpsToKillBeforeBase = dpsToKillBeforeBase,
	Constants = {
		STARTING_CURRENCY = STARTING_CURRENCY,
		STARTING_BASE_HP = STARTING_BASE_HP,
		WAVE_CLEAR_BONUS_BASE = WAVE_CLEAR_BONUS_BASE,
		WAVE_CLEAR_BONUS_PER_WAVE = WAVE_CLEAR_BONUS_PER_WAVE,
		DIFFICULTY_HP = DIFFICULTY_HP,
		MULTIPLAYER_HP_PER_EXTRA_PLAYER = MULTIPLAYER_HP_PER_EXTRA_PLAYER,
	},
}
