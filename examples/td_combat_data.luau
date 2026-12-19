--!strict
--[[
	Structured combat behaviour for every roster unit, per tier.

	WHY THIS FILE EXISTS: unit_roster.luau `effect` strings are for
	humans/UI ("AoE r7, slow 20% 2s"). A match engine must never parse
	prose. This table is the machine-readable twin: td_match_engine.luau
	consumes it, and examples/simulate_td_match.py parses BOTH files and
	fails if a number here disagrees with the roster's effect string
	(splash radius, slow %, chain count, crit %, income, aura %...).
	Change a number in one place only and the simulation gate goes red.

	Field defaults (absent = 0 / false / shape "single"):
	  shape       "single" | "splash" | "chain" | "cone" | "pierceLine"
	  pierce      max targets along the shot (Toma line thrust)
	  splash      radius in studs around the primary target
	  chain       total targets hit, 25% damage falloff per jump,
	              next target = nearest unhit enemy within 14 studs
	  coneDeg     cone angle toward primary target, length = range
	  slowPct/slowSec, freezeChance/freezeSec   (status rules in
	              td_enemy_waves.luau: strongest slow, cap 60%, DR stuns)
	  burnPct     DoT as fraction of hit damage per second (Kaen burn,
              Rin drench — same pipeline, different VFX), burnSec long;
	              refreshes, never stacks from the same unit
	  critChance/critMult, markPct/markSec (cap +50% total, see waves file)
	  auraPct/auraRangeBonus  Hina: strongest aura only, radius 16
	  income      currency at wave end (Noa; never scales with other Noas)
	  stunEvery/stunSec       every Nth attack stuns all in range
	  executePct  non-boss below this HP fraction dies (Zev tier 5)

	Passives are structured too (one per unit, `passive` table below);
	the roster prose remains the player-facing description.

	Round 5: Actives + Evolutions are structured too. Before this,
	roster actives/evolutions were prose the engine silently ignored
	(a player pressing Crane Volley got nothing). Engine
	requestActive() consumes Actives; placed.evolved consumes
	Evolutions (damage multiplier from roster statMultiplier plus the
	mechanic delta key). Simulator auto-fires actives and gates an
	evolved Nightmare team, so both are balance-measured, not vibes.
	Active fields: kind (engine switch), cooldown (must equal roster),
	selfStunSec (channel/recoil/exhaustion lockout after firing).
]]

export type CombatTier = {
	shape: string,
	pierce: number?,
	splash: number?,
	chain: number?,
	coneDeg: number?,
	slowPct: number?,
	slowSec: number?,
	freezeChance: number?,
	freezeSec: number?,
	burnPct: number?,
	burnSec: number?,
	critChance: number?,
	critMult: number?,
	markPct: number?,
	markSec: number?,
	auraPct: number?,
	auraRangeBonus: number?,
	income: number?,
	stunEvery: number?,
	stunSec: number?,
	executePct: number?,
}

local Combat: { [string]: { CombatTier } } = {
	toma_spear_trainee = {
		{ shape = "single", pierce = 1 },
		{ shape = "single", pierce = 1 },
		{ shape = "single", pierce = 2 },
		{ shape = "single", pierce = 2 },
		{ shape = "single", pierce = 3 },
	},
	beni_crane_archer = {
		{ shape = "single" },
		{ shape = "single" },
		{ shape = "single" },
		{ shape = "single", critChance = 0.15, critMult = 2 },
		{ shape = "single", critChance = 0.20, critMult = 2 },
	},
	noa_clockwork_alchemist = {
		{ shape = "splash", splash = 5, income = 50 },
		{ shape = "splash", splash = 5, income = 75 },
		{ shape = "splash", splash = 6, income = 110 },
		{ shape = "splash", splash = 6, income = 160 },
		{ shape = "splash", splash = 7, income = 240 },
	},
	luma_frost_lantern = {
		{ shape = "splash", splash = 7, slowPct = 0.20, slowSec = 2 },
		{ shape = "splash", splash = 7, slowPct = 0.25, slowSec = 2 },
		{ shape = "splash", splash = 8, slowPct = 0.30, slowSec = 2.5 },
		{ shape = "splash", splash = 8, slowPct = 0.35, slowSec = 2.5 },
		{ shape = "splash", splash = 9, slowPct = 0.40, slowSec = 3, freezeChance = 0.10, freezeSec = 0.8 },
	},
	vesper_storm_kite = {
		{ shape = "chain", chain = 3 },
		{ shape = "chain", chain = 3 },
		{ shape = "chain", chain = 4 },
		{ shape = "chain", chain = 4 },
		{ shape = "chain", chain = 5 },
	},
	kaen_ember_ronin = {
		{ shape = "cone", coneDeg = 70, burnPct = 0.15, burnSec = 3 },
		{ shape = "cone", coneDeg = 70, burnPct = 0.15, burnSec = 3 },
		{ shape = "cone", coneDeg = 80, burnPct = 0.15, burnSec = 3 },
		{ shape = "cone", coneDeg = 80, burnPct = 0.15, burnSec = 3 },
		{ shape = "cone", coneDeg = 90, burnPct = 0.15, burnSec = 3 },
	},
	hina_solar_guardian = {
		{ shape = "single", auraPct = 0.10, auraRangeBonus = 0 },
		{ shape = "single", auraPct = 0.12, auraRangeBonus = 0 },
		{ shape = "single", auraPct = 0.15, auraRangeBonus = 2 },
		{ shape = "single", auraPct = 0.20, auraRangeBonus = 2 },
		{ shape = "single", auraPct = 0.25, auraRangeBonus = 3 },
	},
	zev_void_cartographer = {
		{ shape = "pierceLine", markPct = 0.08, markSec = 4 },
		{ shape = "pierceLine", markPct = 0.08, markSec = 4 },
		{ shape = "pierceLine", markPct = 0.08, markSec = 4 },
		{ shape = "pierceLine", markPct = 0.08, markSec = 4 },
		{ shape = "pierceLine", markPct = 0.08, markSec = 4, executePct = 0.05 },
	},
	ninth_bellkeeper = {
		{ shape = "single", stunEvery = 5, stunSec = 1.2 },
		{ shape = "single", stunEvery = 5, stunSec = 1.2 },
		{ shape = "single", stunEvery = 5, stunSec = 1.5 },
		{ shape = "single", stunEvery = 4, stunSec = 1.5 },
		{ shape = "single", stunEvery = 4, stunSec = 2.0 },
	},
	mina_paper_dart_scout = {
		{ shape = "single" },
		{ shape = "single" },
		{ shape = "single" },
		{ shape = "single" },
		{ shape = "single", critChance = 0.10, critMult = 2 },
	},
	rin_tidepool_gardener = {
		{ shape = "splash", splash = 6, burnPct = 0.12, burnSec = 3 },
		{ shape = "splash", splash = 6, burnPct = 0.12, burnSec = 3 },
		{ shape = "splash", splash = 7, burnPct = 0.12, burnSec = 3 },
		{ shape = "splash", splash = 7, burnPct = 0.12, burnSec = 3 },
		{ shape = "splash", splash = 8, burnPct = 0.12, burnSec = 3 },
	},
	sylva_rootbound_oracle = {
		{ shape = "single", stunEvery = 5, stunSec = 1.4 },
		{ shape = "single", stunEvery = 5, stunSec = 1.4 },
		{ shape = "single", stunEvery = 5, stunSec = 1.4 },
		{ shape = "single", stunEvery = 4, stunSec = 1.4 },
		{ shape = "single", stunEvery = 4, stunSec = 1.8 },
	},

}

-- Structured passives. Engine + simulator read these numbers; roster
-- prose must say the same thing (simulator spot-checks the keywords).
local Passives: { [string]: { [string]: number } } = {
	-- +10% damage per other Toma within 10 studs, max +20%
	toma_spear_trainee = { drillPctPerAlly = 0.10, drillRadius = 10, drillCap = 0.20 },
	-- +15% damage to flying enemies
	beni_crane_archer = { antiAirBonusPct = 0.15 },
	noa_clockwork_alchemist = {},
	-- enemies within 12 studs slowed 10% (strongest slow wins)
	luma_frost_lantern = { chillAuraPct = 0.10, chillAuraRadius = 12 },
	-- every 4th attack chains +2 extra jumps
	vesper_storm_kite = { staticEvery = 4, staticExtraChain = 2 },
	kaen_ember_ronin = {}, -- burn lives in the tier table
	hina_solar_guardian = { auraRadius = 16 }, -- auraPct lives in tiers
	zev_void_cartographer = { markStacks = 3 }, -- markPct lives in tiers
	ninth_bellkeeper = { bossStunSec = 0.4 }, -- stunEvery lives in tiers
	-- +20% damage to flying enemies (Common ground anti-air)
	mina_paper_dart_scout = { antiAirBonusPct = 0.20 },
	rin_tidepool_gardener = {}, -- drench DoT lives in the tier table
	sylva_rootbound_oracle = { bossStunSec = 0.4 }, -- stunEvery lives in tiers
}

-- Structured actives (roster `active` prose is the player text; these
-- numbers are what the engine executes). nil = no active (Common).
local Actives: { [string]: { [string]: any }? } = {
	toma_spear_trainee = nil,
	beni_crane_archer = { kind = "volley", cooldown = 35, targets = 8, damageMult = 1.5, selfStunSec = 1.2 },
	noa_clockwork_alchemist = { kind = "hasteAura", cooldown = 60, radius = 14, hastePct = 0.20, durationSec = 8, selfStunSec = 1.0 },
	luma_frost_lantern = { kind = "deepWinter", cooldown = 45, stunSec = 1.5, bossStunSec = 0.5, slowPct = 0.50, slowSec = 4, selfStunSec = 1.0 },
	vesper_storm_kite = { kind = "squall", cooldown = 40, damageMult = 2.0, airDamageMult = 2.0, selfStunSec = 0.8 },
	kaen_ember_ronin = { kind = "inferno", cooldown = 50, durationSec = 6, damageMult = 1.5, burnMult = 2.0, exhaustSec = 4, exhaustCooldownMult = 1.5, selfStunSec = 0 },
	hina_solar_guardian = { kind = "secondSunrise", cooldown = 70, baseShield = 20, hastePct = 0.30, durationSec = 6, selfStunSec = 1.5 },
	zev_void_cartographer = { kind = "foldMap", cooldown = 55, targets = 10, pushbackFrac = 0.25, bossDamageMult = 4.0, selfStunSec = 2.0 },
	ninth_bellkeeper = { kind = "lastToll", cooldown = 90, stunSec = 2.5, bossStunSec = 0.8, damageMult = 3.0, selfStunSec = 5.0 },
	mina_paper_dart_scout = nil,
	rin_tidepool_gardener = { kind = "highTide", cooldown = 45, throws = 3, splashBonus = 4, burnMult = 2.0, selfStunSec = 1.5 },
	sylva_rootbound_oracle = { kind = "grove", cooldown = 80, durationSec = 6, rootEverySec = 2, rootSec = 1.0, damageTakenPct = 0.20, selfStunSec = 6.0 },
}

-- Structured evolutions: delta key the engine implements. nil =
-- sideways/prestige only (Noa economy, Bellkeeper Secret): evolved
-- flag then changes visuals only, never power.
local Evolutions: { [string]: { [string]: any }? } = {
	toma_spear_trainee = { delta = "commonRangeAura", rangeBonusPct = 0.10, radius = 10 },
	beni_crane_archer = { delta = "volleyChain", chainDamageMult = 0.5 },
	noa_clockwork_alchemist = nil,
	luma_frost_lantern = { delta = "shatterMark", damageTakenPct = 0.25 },
	vesper_storm_kite = { delta = "chainNoFalloffAir" },
	kaen_ember_ronin = { delta = "burningGround", radius = 10, durationSec = 5 },
	hina_solar_guardian = { delta = "auraDetection" },
	zev_void_cartographer = { delta = "foldMarks", markStacks = 3 },
	ninth_bellkeeper = nil,
	mina_paper_dart_scout = { delta = "tailwindHaste", hastePct = 0.10 },
	rin_tidepool_gardener = { delta = "drenchPuddle", radius = 5, durationSec = 4 },
	sylva_rootbound_oracle = { delta = "rootedVulnerable", damageTakenPct = 0.15 },
}

return {
	Combat = Combat,
	Actives = Actives,
	Evolutions = Evolutions,
	Passives = Passives,
	CHAIN_JUMP_RADIUS = 14,
	CHAIN_FALLOFF = 0.25, -- damage x0.75 per jump
	PIERCE_LINE_WIDTH = 4, -- studs, Zev
}
