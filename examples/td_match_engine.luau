--!strict
--[[
	Match engine: the server-authoritative runtime that ties the TD
	pieces together — roster (unit_roster.luau) + structured combat
	(td_combat_data.luau) + enemies/waves/bosses (td_enemy_waves.luau)
	+ maps (td_map_builder.luau layouts) + placement
	(td_placement_system.luau).

	Design rules:
	- PURE LOGIC, no Instances. Positions are {x, z}; the game layer
	  mirrors state to Models/parts and plays VFX from `events`. This
	  is what makes the same rules simulatable headlessly
	  (examples/simulate_td_match.py mirrors this file; if you change a
	  rule here, change it there and re-run the gate).
	- CLIENT SENDS INTENT ONLY: start-wave vote, speed vote. Placement/
	  upgrade/sell/target-mode go through td_placement_system, which
	  validates ownership, currency, ground, spacing and rate. This
	  engine reads placed units from that system every tick — it never
	  trusts a client-reported stat, position, or kill.
	- DETERMINISTIC given (seed, inputs): injected rng, fixed tick
	  order (spawn -> auras -> attacks -> specials -> movement ->
	  leaks -> wave end). Replays and balance sims reproduce exactly.
	- Enemy movement is progress-along-branch, never physics: slows,
	  stuns and First/Last targeting stay exact and cheap.

	State machine: Lobby -> Countdown -> Wave -> Intermission -> Wave
	... -> Victory (wave 30 cleared) | Defeat (base HP <= 0).
	Placement is allowed in Countdown/Wave/Intermission (isMatchRunning
	= state ~= Lobby/Victory/Defeat); selling during a boss wave is
	allowed but the refund is halved (anti cheese: no sell-rebuy to
	dodge a toll), and the UI must say so.

	Wiring:
	  local Engine = require(ServerScriptService.TdMatchEngine)
	  local match = Engine.new({
	      roster = require(...UnitRoster).ById,
	      combat = require(...TdCombatData),
	      waves = require(...TdEnemyWaves),
	      layout = require(...TdMapBuilder).Layouts.single,
	      placement = placementSystem,      -- td_placement_system
	      players = function() return #Players:GetPlayers() end,
	      grant = function(player, amount) ... end, -- kill/wave income
	      onEvent = function(ev) ... end,   -- VFX/UI replication
	      rng = Random.new(seed):NextNumber, -- () -> [0,1)
	      difficulty = "Normal",
	  })
	  match:start()
	  RunService.Heartbeat:Connect(function(dt) match:tick(dt) end)

	Round 5: actives (requestActive, server-validated) and evolutions
	(placed.evolved) are executed from td_combat_data Actives/
	Evolutions — before, they were prose the engine ignored. Passives
	are read from combat Passives (Mina's anti-air was missing: only
	Beni's was hard-coded). Spawns from kills/summons are DEFERRED to
	between phases (inserting into self.enemies mid-iteration was
	undefined behaviour), _kill is idempotent, shield blocks new
	statuses, boss branch alternates, wave income reaches owners
	(it used to grant(nil) in non-shared games), speed votes count
	connected players and are cleared on removePlayer, dt/rng are
	guarded and tick substeps at <=0.1s, events carry positions/shape
	for the VFX bridge (td_vfx_bridge.luau), stats() exposes balance
	telemetry. Phase Wraith + Gate shield + Mire split implemented.

	NOT Studio-tested: Model mirroring, replication bandwidth and
	animation hooks are the game layer's job. Balance numbers ARE
	simulation-tested (simulate_td_match.py, all 5 maps, 30 waves).
]]

export type Vec = { x: number, z: number }
export type EnemyState = {
	uid: number, defId: string, hp: number, maxHp: number, shield: number,
	branch: number, progress: number, pos: Vec, reward: number,
	slowPct: number, slowEndsAt: number, stunEndsAt: number,
	recentStuns: { number }, dots: { [string]: { dps: number, endsAt: number } },
	markPct: number, markEndsAt: number, spawnedAt: number,
	phase: number, summonAt: number, speedMult: number,
	regenOffUntil: number, dead: boolean, isBoss: boolean,
	def: any, leakDamage: number, vulnPct: number, vulnUntil: number,
	shieldEndsAt: number, shieldCycleAt: number, splitDone: boolean,
	enraged: boolean?,
}
export type Deps = {
	roster: { [string]: any },
	combat: any, -- td_combat_data module table
	waves: any, -- td_enemy_waves module table
	layout: any, -- one td_map_builder Layout
	placement: any, -- td_placement_system instance (allPlaced())
	players: () -> number,
	grant: (any, number) -> (), -- player (or nil = shared pool), amount
	sharedPool: boolean?, -- true: all income to grant(nil, n)
	onEvent: ({ [string]: any }) -> (),
	rng: () -> number,
	difficulty: string?,
	finalWave: number?,
}

local TICK_MAX = 0.25 -- clamp huge Heartbeat gaps (lag spike != teleport)
local INTERMISSION_SECONDS = 12
local COUNTDOWN_SECONDS = 10
local EARLY_CALL_BONUS_PER_SECOND = 2 -- call next wave early, get paid
local MAX_ENEMIES_ALIVE = 220 -- perf cap; spawns queue beyond this
local MAX_SUBSTEP = 0.1 -- tick integration step; lag != teleport

local Engine = {}
Engine.__index = Engine

local function dist2(ax: number, az: number, bx: number, bz: number): number
	local dx, dz = ax - bx, az - bz
	return dx * dx + dz * dz
end

local function isFinite(n: any): boolean
	return typeof(n) == "number" and n == n and n ~= math.huge and n ~= -math.huge
end

function Engine.new(deps: Deps)
	assert(typeof(deps) == "table", "Engine.new needs a deps table")
	for _, key in { "roster", "combat", "waves", "layout", "placement", "players", "grant", "onEvent", "rng" } do
		assert(deps[key] ~= nil, `Engine.new missing deps.{key}`)
	end
	assert(deps.layout.branches and #deps.layout.branches >= 1, "layout needs >= 1 branch")
	local difficulty = deps.difficulty or "Normal"
	assert(deps.waves.Constants.DIFFICULTY_HP[difficulty] ~= nil,
		`unknown difficulty {difficulty} (want Normal/Hard/Nightmare)`)
	assert(deps.finalWave == nil or (deps.finalWave >= 1 and deps.finalWave % 1 == 0),
		"finalWave must be a positive integer")
	local self = setmetatable({}, Engine)
	self.deps = deps
	self.state = "Lobby"
	self.time = 0
	self.wave = 0
	self.finalWave = deps.finalWave or 30
	self.baseHp = deps.waves.Constants.STARTING_BASE_HP
	self.enemies = {} :: { EnemyState }
	self.spawnQueue = {} :: { { at: number, defId: string, branch: number } }
	self.nextEnemyUid = 1
	self.stateEndsAt = 0
	self.waveStartedAt = 0
	self.speedVotes = {} :: { [any]: number }
	self.gameSpeed = 1
	self.spawnHead = 1 -- index into spawnQueue (table.remove(1) was O(n))
	self.pendingSpawns = {} -- deferred: splitter children, boss summons/split
	self.zones = {} -- burning ground / drench puddles / grove
	self.baseShield = 0 -- Hina Second Sunrise, absorbs leaks first
	self.activeReadyAt = {} :: { [number]: number }
	self.haste = {} :: { [number]: { untilAt: number, pct: number } }
	self.infernoUntil = {} :: { [number]: number }
	self.exhaustUntil = {} :: { [number]: number }
	self.highTideThrows = {} :: { [number]: number }
	self._stats = { kills = 0, leaks = 0, leakedHp = 0, damage = 0,
		activesUsed = 0, byUnit = {} :: { [string]: { damage: number, kills: number } } }
	-- Precompute branch lengths + cumulative segment lengths once.
	self.branchLengths = {}
	self.branchCum = {}
	for bi, branch in deps.layout.branches do
		local cum, total = { 0 }, 0
		for i = 2, #branch do
			local dx = branch[i][1] - branch[i - 1][1]
			local dz = branch[i][2] - branch[i - 1][2]
			total += math.sqrt(dx * dx + dz * dz)
			cum[i] = total
		end
		self.branchLengths[bi] = total
		self.branchCum[bi] = cum
	end
	return self
end

function Engine:_event(kind: string, fields: { [string]: any }?)
	local ev = fields or {}
	ev.kind = kind
	ev.time = self.time
	ev.wave = self.wave
	self.deps.onEvent(ev)
end

function Engine:isMatchRunning(): boolean
	return self.state == "Countdown" or self.state == "Wave"
		or self.state == "Intermission"
end

function Engine:start()
	assert(self.state == "Lobby", "match already started")
	self.state = "Countdown"
	self.stateEndsAt = self.time + COUNTDOWN_SECONDS
	self:_event("countdown", { seconds = COUNTDOWN_SECONDS })
end

-- Client intent: call the next wave early. Server decides the bonus
-- from its own clock; spamming it is harmless (state check first).
function Engine:requestEarlyCall(_player: any): (boolean, number)
	if self.state ~= "Intermission" then
		return false, 0
	end
	local remaining = math.max(0, self.stateEndsAt - self.time)
	local bonus = math.floor(remaining * EARLY_CALL_BONUS_PER_SECOND)
	self:_pay(_player, bonus) -- caller earns it (was grant(nil): lost)
	self:_beginWave(self.wave + 1)
	return true, bonus
end

-- Client intent: speed vote 1x/2x. Majority of connected players.
function Engine:requestSpeed(player: any, speed: unknown): boolean
	if speed ~= 1 and speed ~= 2 then
		return false
	end
	if player == nil then return false end
	self.speedVotes[player] = speed
	self:_recountSpeed()
	return true
end

-- Majority of CONNECTED players, not of whoever voted: one 2x vote
-- in a 4-player lobby must not speed up everyone else's game.
function Engine:_recountSpeed()
	local votes, cast = 0, 0
	for _, v in self.speedVotes do
		cast += 1
		if v == 2 then votes += 1 end
	end
	local connected = math.max(cast, math.floor(self.deps.players() or 0), 1)
	self.gameSpeed = if votes * 2 > connected then 2 else 1
end

-- Call on PlayerRemoving: stale votes must not hold 2x (or block it)
-- after their owner leaves.
function Engine:removePlayer(player: any)
	self.speedVotes[player] = nil
	self:_recountSpeed()
end

function Engine:_pay(owner: any, amount: number)
	if amount <= 0 then return end
	if self.deps.sharedPool then
		self.deps.grant(nil, amount)
	else
		self.deps.grant(owner, amount)
	end
end

-- Wave bonus paid in full to each distinct unit owner (shared pool: one
-- grant). Economy income goes to the economy unit's owner instead.
function Engine:_payWaveBonus(placed: { any }, amount: number)
	if amount <= 0 then return end
	if self.deps.sharedPool then
		self.deps.grant(nil, amount)
		return
	end
	local owners, seen = {}, {}
	for _, p in placed do
		if p.owner ~= nil and not seen[p.owner] then
			seen[p.owner] = true
			table.insert(owners, p.owner)
		end
	end
	if #owners == 0 then
		self.deps.grant(nil, amount) -- nobody placed: shared fallback
		return
	end
	-- Full bonus per owner, NOT split: enemy HP scales per player,
	-- so income must too or multiplayer is a poverty trap (sim gate).
	for _, owner in owners do
		self.deps.grant(owner, amount)
	end
end

function Engine:_rng01(): number
	local v = self.deps.rng()
	assert(isFinite(v) and v >= 0 and v < 1, `engine rng must return [0,1), got {tostring(v)}`)
	return v
end

function Engine:_beginWave(wave: number)
	self.wave = wave
	self.state = "Wave"
	self.waveStartedAt = self.time
	self.spawnQueue = {}
	self.spawnHead = 1
	local branches = #self.deps.layout.branches
	for _, entry in self.deps.waves.buildWave(wave) do
		for i = 1, entry.count do
			-- Boss takes branch (wave % branches): alternating, as the
			-- dual map notes promise. Before, i=1 always meant branch 1
			-- and one side ate every boss. Escorts split evenly.
			local isBossEntry = entry.count == 1 and entry.delay == 5
				and self:_defOf(entry.enemyId) ~= nil
				and self:_defOf(entry.enemyId).wave ~= nil
			table.insert(self.spawnQueue, {
				at = self.time + entry.delay + (i - 1) * entry.interval,
				defId = entry.enemyId,
				branch = if isBossEntry then (wave % branches) + 1
					else ((i - 1) % branches) + 1,
			})
		end
	end
	table.sort(self.spawnQueue, function(a, b) return a.at < b.at end)
	self:_event("waveStart", { enemies = #self.spawnQueue })
end

function Engine:_defOf(defId: string): any
	local def = self.deps.waves.Enemies[defId]
	if def then return def end
	for _, boss in self.deps.waves.Bosses do
		if boss.id == defId then return boss end
	end
	return nil
end

function Engine:_spawn(defId: string, branch: number, progress: number?, hpFrac: number?)
	local def = self:_defOf(defId)
	assert(def, `unknown enemy {defId}`)
	local players = math.max(1, self.deps.players())
	local hp: number
	local reward: number
	if def.isBoss or def.wave then -- boss def shape
		-- Difficulty/multiplayer scales come from td_enemy_waves
		-- Constants (single source; a duplicated table here drifted).
		local consts = self.deps.waves.Constants
		local diffHp = consts.DIFFICULTY_HP[self.deps.difficulty or "Normal"] or 1.0
		hp = self.deps.waves.gruntHp(self.wave) * def.hpMultiplier
			* self.deps.layout.enemyHpScale * diffHp
			* (1 + consts.MULTIPLAYER_HP_PER_EXTRA_PLAYER * (players - 1))
		reward = def.reward * self.deps.layout.rewardScale
	else
		hp = self.deps.waves.enemyHp(def, self.wave, players,
			self.deps.difficulty or "Normal") * self.deps.layout.enemyHpScale
		reward = self.deps.waves.enemyReward(def, self.wave)
			* self.deps.layout.rewardScale
	end
	local e: EnemyState = {
		uid = self.nextEnemyUid, defId = defId, hp = hp, maxHp = hp,
		shield = if defId == "shielded" then 0.4 * hp else 0,
		branch = branch, progress = 0, pos = { x = 0, z = 0 },
		reward = math.floor(reward), slowPct = 0, slowEndsAt = 0,
		stunEndsAt = 0, recentStuns = {}, dots = {}, markPct = 0,
		markEndsAt = 0, spawnedAt = self.time, phase = 1,
		summonAt = self.time + 20, speedMult = 1, regenOffUntil = 0,
		dead = false, isBoss = def.wave ~= nil,
		def = def, leakDamage = def.leakDamage, vulnPct = 0, vulnUntil = 0,
		shieldEndsAt = 0, shieldCycleAt = self.time + 25, splitDone = false,
	}
	if hpFrac then
		-- Split copy: HP, leak damage and reward all scale by the
		-- fraction (a 20% copy leaking for full 40 was a fairness bug).
		e.hp = e.maxHp * hpFrac
		e.leakDamage = math.floor(def.leakDamage * hpFrac)
		e.reward = math.floor(e.reward * hpFrac)
	end
	e.progress = progress or 0
	self.nextEnemyUid += 1
	e.pos = self:_posAt(branch, e.progress)
	table.insert(self.enemies, e)
	self:_event("spawn", { enemy = e.uid, defId = defId, branch = branch,
		x = e.pos.x, z = e.pos.z, isBoss = e.isBoss })
	return e
end

-- Deferred spawn: queued during attack/movement iteration, flushed
-- between phases so self.enemies is never mutated mid-loop.
function Engine:_queueSpawn(defId: string, branch: number, progress: number, hpFrac: number?)
	table.insert(self.pendingSpawns,
		{ defId = defId, branch = branch, progress = progress, hpFrac = hpFrac })
end

function Engine:_flushPendingSpawns()
	local pending = self.pendingSpawns
	self.pendingSpawns = {}
	for _, s in pending do
		local spawned = self:_spawn(s.defId, s.branch, s.progress, s.hpFrac)
		if s.hpFrac then
			spawned.splitDone = true -- split copy never re-splits
			spawned.summonAt = math.huge -- nor summons its own healers
		end
	end
end

function Engine:_isPhased(e: EnemyState): boolean
	-- Phase Wraith: 2s solid, 1s phased, from spawn (shimmer tell).
	return e.defId == "phase_wraith" and ((self.time - e.spawnedAt) % 3) >= 2
end

function Engine:_setVuln(e: EnemyState, pct: number, untilAt: number)
	if self.time >= e.vulnUntil or pct >= e.vulnPct then
		e.vulnPct, e.vulnUntil = pct, untilAt
	end
end

function Engine:_posAt(branch: number, progress: number): Vec
	local pts = self.deps.layout.branches[branch]
	local cum = self.branchCum[branch]
	for i = 2, #pts do
		if progress <= cum[i] then
			local segLen = cum[i] - cum[i - 1]
			local t = if segLen > 0 then (progress - cum[i - 1]) / segLen else 0
			return {
				x = pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t,
				z = pts[i - 1][2] + (pts[i][2] - pts[i - 1][2]) * t,
			}
		end
	end
	return { x = pts[#pts][1], z = pts[#pts][2] }
end

-- Damage pipeline, one place: shield -> mark -> armor (min 1) ->
-- execute. DoT calls with ignoreArmor. Returns true if killed.
function Engine:_hurt(e: EnemyState, dmg: number, ignoreArmor: boolean?): boolean
	if e.dead then return false end
	if e.shield > 0 then
		local absorbed = math.min(e.shield, dmg)
		e.shield -= absorbed
		dmg -= absorbed
		if e.shield <= 0 then
			self:_event("shieldBreak", { enemy = e.uid, x = e.pos.x, z = e.pos.z })
		end
	end
	if dmg > 0 then
		local def = e.def
		local armor = if ignoreArmor then 0 else (def.armor or 0)
		e.hp -= if ignoreArmor then dmg else math.max(1, dmg - armor)
	end
	return e.hp <= 0
end

function Engine:_applyStun(e: EnemyState, duration: number)
	if e.shield > 0 then return end -- shielded: CC-immune until break
	local def = e.def
	local kept = {}
	for _, t in e.recentStuns do
		if self.time - t < 10 then table.insert(kept, t) end
	end
	local eff = math.max(0.1, duration * 0.5 ^ #kept * (1 - (def.stunResistance or 0)))
	table.insert(kept, self.time)
	e.recentStuns = kept
	e.stunEndsAt = math.max(e.stunEndsAt, self.time + eff)
end

function Engine:_kill(e: EnemyState, killerOwner: any, killerUnitId: string?)
	if e.dead then return end -- idempotent: never pay twice
	e.dead = true
	self._stats.kills += 1
	if killerUnitId then
		local row = self._stats.byUnit[killerUnitId] or { damage = 0, kills = 0 }
		row.kills += 1
		self._stats.byUnit[killerUnitId] = row
	end
	self:_pay(killerOwner, e.reward)
	self:_event("kill", { enemy = e.uid, defId = e.defId, reward = e.reward,
		x = e.pos.x, z = e.pos.z, isBoss = e.isBoss })
	if e.defId == "splitter" then
		for _ = 1, 3 do
			self:_queueSpawn("runner", e.branch, e.progress)
		end
	end
end

-- Central damage: mark + vulnerability, stats, kill. Returns killed.
function Engine:_deal(e: EnemyState, dmg: number, owner: any, unitId: string?): boolean
	if e.dead or dmg <= 0 then return false end
	if self.time < e.markEndsAt then dmg *= 1 + e.markPct end
	if self.time < e.vulnUntil then dmg *= 1 + e.vulnPct end
	self._stats.damage += dmg
	if unitId then
		local row = self._stats.byUnit[unitId] or { damage = 0, kills = 0 }
		row.damage += dmg
		self._stats.byUnit[unitId] = row
	end
	if self:_hurt(e, dmg) then
		self:_kill(e, owner, unitId)
		return true
	end
	return false
end

-- Evolved damage multiplier: roster statMultiplier is EFFECTIVE power
-- (damage + mechanic delta); 70% of the jump lands as damage, the
-- delta carries the rest. Simulator uses the same formula.
function Engine:_evolvedDamageMult(placed: any): number
	if placed.evolved and placed.def.evolution then
		return 1 + (placed.def.evolution.statMultiplier - 1) * 0.7
	end
	return 1
end

function Engine:_evolutionDelta(placed: any): any
	if placed.evolved and self.deps.combat.Evolutions then
		return self.deps.combat.Evolutions[placed.def.id]
	end
	return nil
end

-- One unit attack: target selection + shape resolution + statuses.
-- `placedAll` is the tick's snapshot (no allPlaced() call per attack).
function Engine:_attack(placed: any, auraPct: number, rangeBonus: number,
	placedAll: { any }, auraDetection: boolean?)
	local def = placed.def
	local tier = def.tiers[placed.tier]
	local c = self.deps.combat.Combat[def.id][placed.tier]
	local passive = self.deps.combat.Passives[def.id] or {}
	local delta = self:_evolutionDelta(placed)
	local range = tier.range + rangeBonus
	-- Evolved Toma: adjacent Commons +10% range.
	if def.rarity == "Common" then
		for _, q in placedAll do
			local qd = self:_evolutionDelta(q)
			if q ~= placed and qd and qd.delta == "commonRangeAura"
				and dist2(placed.position.X, placed.position.Z,
					q.position.X, q.position.Z) <= (qd.radius or 10) ^ 2 then
				range += tier.range * (qd.rangeBonusPct or 0.10)
				break
			end
		end
	end
	local canHidden = tier.canHitHidden or auraDetection == true
	local px, pz = placed.position.X, placed.position.Z
	local targets, secondary = {}, {}
	for _, e in self.enemies do
		if not e.dead and dist2(px, pz, e.pos.x, e.pos.z) <= range * range then
			local edef = e.def
			if (not edef.isAir or tier.canHitAir)
				and (not edef.isHidden or canHidden) then
				-- Phased wraiths cannot be SELECTED, but splash/cone/
				-- chain secondary hits still land on them.
				if self:_isPhased(e) then
					table.insert(secondary, e)
				else
					table.insert(targets, e)
				end
			end
		end
	end
	if #targets == 0 then
		placed.nextAttackAt = self.time + 0.05 -- poll again soon, no whiff lock
		return
	end
	-- Cooldown: haste buffs + Mina tailwind + Kaen exhaustion.
	local speedMult = 1
	local haste = self.haste[placed.uid]
	if haste and self.time < haste.untilAt then speedMult += haste.pct end
	if delta and delta.delta == "tailwindHaste" then
		for _, e in targets do
			if e.def.isAir then speedMult += delta.hastePct or 0.10 break end
		end
	end
	local cooldown = tier.cooldown / speedMult
	if self.time < (self.exhaustUntil[placed.uid] or 0) then
		cooldown *= 1.5
	end
	placed.nextAttackAt = self.time + cooldown
	placed.attackCount = (placed.attackCount or 0) + 1
	local primary = targets[1]
	for _, e in targets do
		local better = false
		if placed.targetMode == "Strongest" then
			better = (e.hp + e.shield) > (primary.hp + primary.shield)
		elseif placed.targetMode == "Last" then
			better = e.progress < primary.progress
		elseif placed.targetMode == "Closest" then
			better = dist2(px, pz, e.pos.x, e.pos.z)
				< dist2(px, pz, primary.pos.x, primary.pos.z)
		else -- First
			better = e.progress > primary.progress
		end
		if better then primary = e end
	end
	local inferno = self.time < (self.infernoUntil[placed.uid] or 0)
	local highTide = (self.highTideThrows[placed.uid] or 0) > 0
	local dmg = tier.damage * (1 + auraPct) * self:_evolvedDamageMult(placed)
	if inferno then dmg *= 1.5 end
	if passive.drillPctPerAlly then -- Toma Drill Form, from Passives data
		local allies = 0
		for _, q in placedAll do
			if q ~= placed and q.def.id == def.id
				and dist2(px, pz, q.position.X, q.position.Z)
					<= (passive.drillRadius or 10) ^ 2 then
				allies += 1
			end
		end
		dmg *= 1 + math.min(passive.drillCap or 0.20,
			(passive.drillPctPerAlly or 0.10) * allies)
	end
	local shape = c.shape
	if inferno then shape = "inferno" end -- 360-degree cone
	local pool = {}
	for _, e in targets do table.insert(pool, e) end
	for _, e in secondary do table.insert(pool, e) end
	local hits: { { e: EnemyState, fall: number } } = { { e = primary, fall = 1 } }
	if shape == "inferno" then
		hits = {}
		for _, e in pool do table.insert(hits, { e = e, fall = 1 }) end
	elseif shape == "splash" then
		local radius = (c.splash or 0) + (if highTide then 4 else 0)
		hits = {}
		for _, e in pool do
			if dist2(primary.pos.x, primary.pos.z, e.pos.x, e.pos.z) <= radius ^ 2 then
				table.insert(hits, { e = e, fall = 1 })
			end
		end
	elseif shape == "chain" then
		local n = (c.chain or 1)
		if passive.staticEvery and placed.attackCount % passive.staticEvery == 0 then
			n += passive.staticExtraChain or 2 -- Vesper Static Charge
		end
		local jump = self.deps.combat.CHAIN_JUMP_RADIUS or 14
		local falloff = 1 - (self.deps.combat.CHAIN_FALLOFF or 0.25)
		local seen, cur, fall = { [primary] = true }, primary, 1
		for _ = 2, n do
			local best, bestD = nil, jump * jump
			for _, e in pool do
				if not seen[e] then
					local d = dist2(cur.pos.x, cur.pos.z, e.pos.x, e.pos.z)
					if d < bestD then best, bestD = e, d end
				end
			end
			if not best then break end
			-- Evolved Vesper: no falloff against flying enemies.
			if not (delta and delta.delta == "chainNoFalloffAir" and best.def.isAir) then
				fall *= falloff
			end
			seen[best] = true
			cur = best
			table.insert(hits, { e = best, fall = fall })
		end
	elseif shape == "cone" then
		hits = {}
		local ang0 = math.atan2(primary.pos.z - pz, primary.pos.x - px)
		for _, e in pool do
			local da = math.abs((math.atan2(e.pos.z - pz, e.pos.x - px) - ang0
				+ math.pi) % (2 * math.pi) - math.pi)
			if da <= math.rad(c.coneDeg or 70) / 2 then
				table.insert(hits, { e = e, fall = 1 })
			end
		end
	elseif shape == "pierceLine" then
		hits = {}
		local dx, dz = primary.pos.x - px, primary.pos.z - pz
		local len = math.max(0.001, math.sqrt(dx * dx + dz * dz))
		dx, dz = dx / len, dz / len
		local halfWidth = (self.deps.combat.PIERCE_LINE_WIDTH or 4) / 2
		for _, e in pool do
			local vx, vz = e.pos.x - px, e.pos.z - pz
			local along = vx * dx + vz * dz
			if along >= 0 and along <= range
				and math.abs(vx * dz - vz * dx) <= halfWidth then
				table.insert(hits, { e = e, fall = 1 })
			end
		end
	elseif (c.pierce or 1) > 1 then
		local rest = {}
		for _, e in targets do
			if e ~= primary then table.insert(rest, e) end
		end
		table.sort(rest, function(a, b) return a.progress > b.progress end)
		for i = 1, math.min(c.pierce - 1, #rest) do
			table.insert(hits, { e = rest[i], fall = 1 })
		end
	end
	if highTide then
		self.highTideThrows[placed.uid] -= 1
		if self.highTideThrows[placed.uid] <= 0 then
			local activeDef = self.deps.combat.Actives and self.deps.combat.Actives[def.id]
		placed.stunnedUntil = math.max(placed.stunnedUntil or 0,
			self.time + ((activeDef and activeDef.selfStunSec) or 1.5))
		end
	end
	self:_event("attack", { uid = placed.uid, unitId = def.id, tier = placed.tier,
		shape = shape, element = def.element, target = primary.uid, hits = #hits,
		fromX = px, fromZ = pz, toX = primary.pos.x, toZ = primary.pos.z,
		evolved = placed.evolved == true })
	for _, hit in hits do
		local e = hit.e
		if e.dead then continue end
		local d = dmg * hit.fall
		if passive.antiAirBonusPct and e.def.isAir then
			d *= 1 + passive.antiAirBonusPct -- Beni AND Mina, from data
		end
		local crit = false
		if c.critChance and self:_rng01() < c.critChance then
			d *= c.critMult or 2
			crit = true
		end
		if crit then
			self:_event("crit", { uid = placed.uid, enemy = e.uid,
				x = e.pos.x, z = e.pos.z })
		end
		if not self:_deal(e, d, placed.owner, def.id) then
			if c.executePct and not e.isBoss and e.hp < c.executePct * e.maxHp then
				self:_kill(e, placed.owner, def.id)
			elseif e.shield <= 0 then
				-- Shield blocks NEW statuses (slow/freeze/burn/mark).
				if c.slowPct then
					local eff = math.min(c.slowPct, 0.6) * (1 - (e.def.slowResistance or 0))
					if self.time >= e.slowEndsAt or eff >= e.slowPct then
						e.slowPct, e.slowEndsAt = eff, self.time + (c.slowSec or 2)
					end
				end
				if c.freezeChance and self:_rng01() < c.freezeChance then
					self:_applyStun(e, c.freezeSec or 0.8)
					if delta and delta.delta == "shatterMark" then
						self:_setVuln(e, delta.damageTakenPct or 0.25, e.stunEndsAt)
					end
				end
				if c.burnPct then
					local burnMult = (if inferno then 2 else 1)
						* (if highTide then 2 else 1)
					e.dots[`{placed.uid}`] = {
						dps = d * c.burnPct * burnMult,
						endsAt = self.time + (c.burnSec or 3) }
					e.regenOffUntil = self.time + 3
				end
				if c.markPct then
					local cur = if self.time < e.markEndsAt then e.markPct else 0
					e.markPct = math.min(0.5, cur + c.markPct)
					e.markEndsAt = self.time + (c.markSec or 4)
					e.regenOffUntil = self.time + 3
				end
			end
		end
	end
	-- Evolved Rin: splash leaves a drench puddle at the primary.
	if delta and delta.delta == "drenchPuddle" and shape == "splash" then
		table.insert(self.zones, { kind = "puddle", x = primary.pos.x,
			z = primary.pos.z, radius = delta.radius or 5,
			endsAt = self.time + (delta.durationSec or 4),
			dps = dmg * 0.12, owner = placed.owner, unitId = def.id,
			nextTickAt = self.time + 0.5 })
	end
	if c.stunEvery and placed.attackCount % c.stunEvery == 0 then
		local bossSec = passive.bossStunSec or 0.4
		for _, e in targets do
			self:_applyStun(e, if e.isBoss then bossSec else (c.stunSec or 1.2))
			if delta and delta.delta == "rootedVulnerable" and not e.isBoss then
				self:_setVuln(e, delta.damageTakenPct or 0.15, e.stunEndsAt)
			end
			if delta and delta.delta == "shatterMark" then
				self:_setVuln(e, delta.damageTakenPct or 0.25, e.stunEndsAt)
			end
		end
		self:_event("toll", { uid = placed.uid, unitId = def.id, x = px, z = pz,
			radius = range })
	end
end

-- Client intent: fire a placed unit's active. Server validates
-- ownership, cooldown, stun and match state; player=nil is the
-- trusted server/auto-cast path (never expose nil to a RemoteEvent).
-- Returns (true) or (false, reason) for UI feedback.
function Engine:requestActive(player: any, uid: unknown): (boolean, string?)
	if self.state ~= "Wave" then return false, "not in a wave" end
	if typeof(uid) ~= "number" or uid % 1 ~= 0 then return false, "bad uid" end
	local placed = nil
	for _, p in self.deps.placement:allPlaced() do
		if p.uid == uid then placed = p break end
	end
	if not placed then return false, "unit not placed" end
	if player ~= nil and placed.owner ~= player then return false, "not your unit" end
	local active = self.deps.combat.Actives
		and self.deps.combat.Actives[placed.def.id]
	if not active then return false, "unit has no active" end
	if self.time < (self.activeReadyAt[uid] or 0) then return false, "on cooldown" end
	if self.time < (placed.stunnedUntil or 0) then return false, "unit is stunned" end
	local def, tier = placed.def, placed.def.tiers[placed.tier]
	local px, pz = placed.position.X, placed.position.Z
	local range = tier.range
	local delta = self:_evolutionDelta(placed)
	local dmgBase = tier.damage * self:_evolvedDamageMult(placed)
	local function inRange(e: EnemyState, r: number): boolean
		return not e.dead and dist2(px, pz, e.pos.x, e.pos.z) <= r * r
			and (not e.def.isAir or tier.canHitAir)
			and (not e.def.isHidden or tier.canHitHidden)
	end
	local kind = active.kind
	if kind == "volley" then
		local cands = {}
		for _, e in self.enemies do
			if inRange(e, range) and not self:_isPhased(e) then
				table.insert(cands, e)
			end
		end
		table.sort(cands, function(a, b) return (a.hp + a.shield) > (b.hp + b.shield) end)
		for i = 1, math.min(active.targets or 8, #cands) do
			local e = cands[i]
			self:_deal(e, dmgBase * (active.damageMult or 1.5), placed.owner, def.id)
			if delta and delta.delta == "volleyChain" then
				local best, bestD = nil, 14 * 14
				for _, o in self.enemies do
					if o ~= e and not o.dead then
						local d = dist2(e.pos.x, e.pos.z, o.pos.x, o.pos.z)
						if d < bestD then best, bestD = o, d end
					end
				end
				if best then
					self:_deal(best, dmgBase * (active.damageMult or 1.5)
						* (delta.chainDamageMult or 0.5), placed.owner, def.id)
				end
			end
		end
	elseif kind == "hasteAura" or kind == "secondSunrise" then
		local radius = if kind == "hasteAura" then (active.radius or 14) else 16
		for _, q in self.deps.placement:allPlaced() do
			if dist2(px, pz, q.position.X, q.position.Z) <= radius * radius then
				self.haste[q.uid] = { untilAt = self.time + (active.durationSec or 6),
					pct = active.hastePct or 0.2 }
				if kind == "secondSunrise" then q.stunnedUntil = 0 end
			end
		end
		if kind == "secondSunrise" then
			self.baseShield = math.min(active.baseShield or 20,
				self.baseShield + (active.baseShield or 20))
		end
	elseif kind == "deepWinter" then
		for _, e in self.enemies do
			if inRange(e, range) then
				self:_applyStun(e, if e.isBoss then (active.bossStunSec or 0.5)
					else (active.stunSec or 1.5))
				if e.shield <= 0 then
					local eff = math.min(active.slowPct or 0.5, 0.6)
						* (1 - (e.def.slowResistance or 0))
					e.slowPct, e.slowEndsAt = eff, self.time + (active.slowSec or 4)
				end
				if delta and delta.delta == "shatterMark" then
					self:_setVuln(e, delta.damageTakenPct or 0.25, e.stunEndsAt)
				end
			end
		end
	elseif kind == "squall" then
		for _, e in self.enemies do
			if inRange(e, range) then
				local d = dmgBase * (active.damageMult or 2)
				if e.def.isAir then d *= active.airDamageMult or 2 end
				self:_deal(e, d, placed.owner, def.id)
			end
		end
	elseif kind == "inferno" then
		self.infernoUntil[uid] = self.time + (active.durationSec or 6)
		self.exhaustUntil[uid] = self.time + (active.durationSec or 6)
			+ (active.exhaustSec or 4)
		if delta and delta.delta == "burningGround" then
			table.insert(self.zones, { kind = "burning", x = px, z = pz,
				radius = delta.radius or 10,
				endsAt = self.time + (delta.durationSec or 5),
				dps = dmgBase * 0.3, owner = placed.owner, unitId = def.id,
				nextTickAt = self.time + 0.5 })
		end
	elseif kind == "foldMap" then
		local cands = {}
		for _, e in self.enemies do
			if e.dead then continue end
			if e.isBoss then
				self:_deal(e, dmgBase * (active.bossDamageMult or 4),
					placed.owner, def.id)
			else
				table.insert(cands, e)
			end
		end
		table.sort(cands, function(a, b) return a.progress > b.progress end)
		for i = 1, math.min(active.targets or 10, #cands) do
			local e = cands[i]
			e.progress = math.max(0, e.progress
				- (active.pushbackFrac or 0.25) * self.branchLengths[e.branch])
			e.pos = self:_posAt(e.branch, e.progress)
			if delta and delta.delta == "foldMarks" and e.shield <= 0 then
				e.markPct = math.min(0.5, (delta.markStacks or 3) * 0.08)
				e.markEndsAt = self.time + 4
			end
		end
	elseif kind == "lastToll" then
		for _, e in self.enemies do
			if not e.dead then
				self:_deal(e, dmgBase * (active.damageMult or 3), placed.owner, def.id)
				if not e.dead then
					self:_applyStun(e, if e.isBoss then (active.bossStunSec or 0.8)
						else (active.stunSec or 2.5))
				end
			end
		end
	elseif kind == "highTide" then
		self.highTideThrows[uid] = active.throws or 3
	elseif kind == "grove" then
		table.insert(self.zones, { kind = "grove", x = px, z = pz,
			radius = range, endsAt = self.time + (active.durationSec or 6),
			dps = 0, owner = placed.owner, unitId = def.id,
			nextTickAt = self.time, rootSec = active.rootSec or 1,
			rootEverySec = active.rootEverySec or 2,
			damageTakenPct = active.damageTakenPct or 0.2 })
	else
		return false, `unknown active kind {kind}`
	end
	self.activeReadyAt[uid] = self.time + active.cooldown
	if (active.selfStunSec or 0) > 0 and kind ~= "highTide" then
		placed.stunnedUntil = math.max(placed.stunnedUntil or 0,
			self.time + active.selfStunSec)
	end
	self._stats.activesUsed += 1
	self:_event("active", { uid = uid, unitId = def.id, activeKind = kind,
		durationSec = active.durationSec, x = px, z = pz, radius = range,
		evolved = placed.evolved == true })
	self:_flushPendingSpawns()
	return true, nil
end

function Engine:activeReadyIn(uid: number): number
	return math.max(0, (self.activeReadyAt[uid] or 0) - self.time)
end

-- Balance telemetry: per-unit damage/kills, leaks, actives. Plain
-- data; log it per match instead of guessing which unit carried.
function Engine:stats()
	return {
		kills = self._stats.kills, leaks = self._stats.leaks,
		leakedHp = self._stats.leakedHp, damage = self._stats.damage,
		activesUsed = self._stats.activesUsed, byUnit = self._stats.byUnit,
		baseHp = self.baseHp, baseShield = self.baseShield,
		wave = self.wave, state = self.state,
	}
end

function Engine:_bossLogic(e: EnemyState)
	local frac = e.hp / e.maxHp
	local phase = if frac <= 0.4 then 3 elseif frac <= 0.7 then 2 else 1
	if phase > e.phase then
		e.phase = phase
		-- Telegraph BEFORE the mechanic bites: game layer shows the ring.
		self:_event("bossTelegraph", { enemy = e.uid, defId = e.defId,
			phase = phase, seconds = 2, x = e.pos.x, z = e.pos.z, radius = 18 })
		if e.defId == "mire_matriarch" and phase == 3 and not e.splitDone then
			-- Split: two half-HP copies of the 40% remainder (total HP
			-- preserved: 20% + 20%). Deferred spawn, same progress.
			e.splitDone = true
			e.hp = e.maxHp * 0.2
			self:_queueSpawn(e.defId, e.branch, e.progress, 0.2)
			self:_event("bossSplit", { enemy = e.uid, x = e.pos.x, z = e.pos.z })
		end
		if phase == 3 then
			e.speedMult = if e.defId == "gate_warden" then 1.4 else 1.3
		end
	end
	-- Gate Warden phase 2: gate shield 8s every 25s (slow/status
	-- immune while up; DoT already applied keeps ticking).
	if e.defId == "gate_warden" and e.phase == 2
		and self.time >= e.shieldCycleAt then
		e.shield = math.max(e.shield, 0.15 * e.maxHp)
		e.shieldEndsAt = self.time + 8
		e.shieldCycleAt = self.time + 25
		self:_event("bossShield", { enemy = e.uid, x = e.pos.x, z = e.pos.z, seconds = 8 })
	end
	if self.time < e.summonAt then return end
	if e.defId == "gate_warden" and e.phase < 3 then
		for _ = 1, 4 do self:_queueSpawn("grunt", e.branch, e.progress) end
		e.summonAt = self.time + 20
	elseif e.defId == "mire_matriarch" then
		self:_queueSpawn("healer", e.branch, e.progress)
		e.summonAt = self.time + 25
	elseif e.defId == "bell_wraith" then
		self:_event("bossToll", { enemy = e.uid, radius = 18, stunSeconds = 1.5,
			x = e.pos.x, z = e.pos.z })
		for _, p in self.deps.placement:allPlaced() do
			if dist2(p.position.X, p.position.Z, e.pos.x, e.pos.z) <= 18 * 18 then
				p.stunnedUntil = math.max(p.stunnedUntil or 0, self.time + 1.5)
			end
		end
		if e.phase >= 2 then
			self:_queueSpawn("hidden", e.branch, e.progress)
			self:_queueSpawn("flyer", e.branch, e.progress)
		end
		e.summonAt = self.time + if e.phase == 3 then 10 else 20
	else
		e.summonAt = self.time + 20
	end
end

-- Ground zones (burning/puddle/grove): 0.5s pulses, never per-frame.
function Engine:_tickZones()
	local alive = {}
	for _, zone in self.zones do
		if self.time >= zone.endsAt then continue end
		table.insert(alive, zone)
		if self.time < zone.nextTickAt then continue end
		zone.nextTickAt = self.time + (zone.rootEverySec or 0.5)
		for _, e in self.enemies do
			if e.dead or dist2(zone.x, zone.z, e.pos.x, e.pos.z) > zone.radius ^ 2 then
				continue
			end
			if zone.kind == "grove" then
				self:_applyStun(e, if e.isBoss then 0.4 else (zone.rootSec or 1))
				self:_setVuln(e, zone.damageTakenPct or 0.2, self.time + 2)
			elseif zone.kind == "puddle" then
				if e.shield <= 0 then
					e.dots["puddle"] = { dps = zone.dps, endsAt = self.time + 1 }
					e.regenOffUntil = self.time + 3
				end
			else -- burning
				self:_deal(e, zone.dps * 0.5, zone.owner, zone.unitId)
			end
		end
	end
	self.zones = alive
end

function Engine:tick(rawDt: number)
	if self.state == "Lobby" or self.state == "Victory" or self.state == "Defeat" then
		return
	end
	if not isFinite(rawDt) or rawDt <= 0 then return end -- NaN dt poisoned time forever
	local total = math.min(rawDt, TICK_MAX) * self.gameSpeed
	-- Substep at <=0.1s (simulator dt): a lag spike or 2x speed must
	-- not tunnel enemies through ranges or skip contact windows.
	while total > 0 and self.state ~= "Victory" and self.state ~= "Defeat" do
		local step = math.min(total, MAX_SUBSTEP)
		total -= step
		self:_tickStep(step)
		if self.state == "Countdown" or self.state == "Intermission" then break end
	end
end

function Engine:_tickStep(dt: number)
	self.time += dt
	if self.state == "Countdown" and self.time >= self.stateEndsAt then
		self:_beginWave(1)
		return
	end
	if self.state == "Intermission" and self.time >= self.stateEndsAt then
		self:_beginWave(self.wave + 1)
		return
	end
	if self.state ~= "Wave" then return end
	-- Spawn (perf-capped; queue waits, never drops enemies).
	while self.spawnHead <= #self.spawnQueue
		and self.spawnQueue[self.spawnHead].at <= self.time
		and #self.enemies < MAX_ENEMIES_ALIVE do
		local s = self.spawnQueue[self.spawnHead]
		self.spawnHead += 1
		self:_spawn(s.defId, s.branch)
	end
	local placed = self.deps.placement:allPlaced()
	-- Auras: strongest Hina only, pct+range as a PAIR from that Hina
	-- (taking max of each separately invented a Hina that doesn't exist).
	local auraOf, rangeOf, detectOf = {}, {}, {}
	for _, p in placed do
		local c = self.deps.combat.Combat[p.def.id][p.tier]
		if c.auraPct then
			local radius = (self.deps.combat.Passives[p.def.id] or {}).auraRadius or 16
			local pDelta = self:_evolutionDelta(p)
			for _, q in placed do
				if q ~= p and dist2(p.position.X, p.position.Z,
					q.position.X, q.position.Z) <= radius * radius then
					if c.auraPct > (auraOf[q.uid] or 0) then
						auraOf[q.uid] = c.auraPct
						rangeOf[q.uid] = c.auraRangeBonus or 0
					end
					if pDelta and pDelta.delta == "auraDetection" then
						detectOf[q.uid] = true
					end
				end
			end
		end
	end
	for _, p in placed do
		if self.time >= (p.nextAttackAt or 0) and self.time >= (p.stunnedUntil or 0) then
			self:_attack(p, auraOf[p.uid] or 0, rangeOf[p.uid] or 0,
				placed, detectOf[p.uid])
		end
	end
	self:_flushPendingSpawns() -- splitter children from attack phase
	self:_tickZones()
	-- Specials + DoT + movement + leaks.
	local heralds = {}
	for _, e in self.enemies do
		if e.defId == "herald" and not e.dead and self.time >= e.stunEndsAt then
			table.insert(heralds, e)
		end
	end
	local survivors = {}
	for _, e in self.enemies do
		if e.dead then continue end
		for src, dot in e.dots do
			if self.time <= dot.endsAt then
				self:_hurt(e, dot.dps * dt, true)
			else
				e.dots[src] = nil
			end
		end
		if e.hp <= 0 then
			self:_kill(e, nil)
			continue
		end
		if e.defId == "healer" then
			for _, o in self.enemies do
				if o ~= e and not o.dead
					and dist2(e.pos.x, e.pos.z, o.pos.x, o.pos.z) <= 100 then
					o.hp = math.min(o.maxHp, o.hp + 0.02 * o.maxHp * dt)
				end
			end
		end
		if e.defId == "regenerator" and self.time >= e.regenOffUntil then
			e.hp = math.min(e.maxHp, e.hp + 0.015 * e.maxHp * dt)
		end
		if e.shieldEndsAt > 0 and self.time >= e.shieldEndsAt then
			e.shield, e.shieldEndsAt = 0, 0 -- gate shield expired
		end
		if e.isBoss then self:_bossLogic(e) end
		local def = e.def
		local mult = 1
		if self.time < e.stunEndsAt then
			mult = 0
		else
			local slow = if self.time < e.slowEndsAt then e.slowPct else 0
			for _, p in placed do -- chill aura, from Passives data
				local chill = (self.deps.combat.Passives[p.def.id] or {})
				if chill.chillAuraPct
					and dist2(p.position.X, p.position.Z, e.pos.x, e.pos.z)
						<= (chill.chillAuraRadius or 12) ^ 2 then
					slow = math.max(slow,
						chill.chillAuraPct * (1 - (def.slowResistance or 0)))
				end
			end
			mult = 1 - slow
			for _, h in heralds do
				if h ~= e and dist2(h.pos.x, h.pos.z, e.pos.x, e.pos.z) <= 144 then
					mult *= 1.20
					break
				end
			end
			mult *= e.speedMult
			if e.isBoss then
				if self.time - e.spawnedAt > (def.enrageSeconds or 150) then
					mult *= 1.5
					if not e.enraged then
						e.enraged = true
						self:_event("bossEnrage", { enemy = e.uid, x = e.pos.x, z = e.pos.z })
					end
				end
				mult *= self.deps.layout.bossSpeedScale
			end
		end
		e.progress += def.speed * mult * dt
		if e.progress >= self.branchLengths[e.branch] then
			local absorbed = math.min(self.baseShield, e.leakDamage)
			self.baseShield -= absorbed
			self.baseHp -= e.leakDamage - absorbed
			self._stats.leaks += 1
			self._stats.leakedHp += e.leakDamage - absorbed
			self:_event("leak", { enemy = e.uid, defId = e.defId,
				leakDamage = e.leakDamage, absorbed = absorbed,
				baseHp = self.baseHp, baseShield = self.baseShield,
				x = e.pos.x, z = e.pos.z })
			if self.baseHp <= 0 then
				self.state = "Defeat"
				self:_event("defeat", { wave = self.wave })
				return
			end
			continue
		end
		e.pos = self:_posAt(e.branch, e.progress)
		table.insert(survivors, e)
	end
	self.enemies = survivors
	self:_flushPendingSpawns() -- boss summons/split from movement phase
	-- Wave end: queue empty + field clear + nothing pending.
	if self.spawnHead > #self.spawnQueue and #self.enemies == 0
		and #self.pendingSpawns == 0 then
		local bonus = self.deps.waves.Constants.WAVE_CLEAR_BONUS_BASE
			+ self.deps.waves.Constants.WAVE_CLEAR_BONUS_PER_WAVE * self.wave
		local income = 0
		for _, p in placed do
			local inc = self.deps.combat.Combat[p.def.id][p.tier].income or 0
			income += inc
			if inc > 0 then self:_pay(p.owner, inc) end -- owner, not nil
		end
		self:_payWaveBonus(placed, bonus)
		self:_event("waveClear", { bonus = bonus, economyIncome = income,
			seconds = self.time - self.waveStartedAt })
		if self.wave >= self.finalWave then
			self.state = "Victory"
			self:_event("victory", { baseHp = self.baseHp })
		else
			self.state = "Intermission"
			self.stateEndsAt = self.time + INTERMISSION_SECONDS
		end
	end
end

-- Replication snapshot: plain data, safe to send to clients (they
-- render; they cannot act on it except through validated intents).
function Engine:snapshot()
	local enemies = {}
	for _, e in self.enemies do
		table.insert(enemies, {
			uid = e.uid, defId = e.defId, x = e.pos.x, z = e.pos.z,
			hpFrac = math.max(0, e.hp / e.maxHp),
			shieldFrac = e.shield / e.maxHp, branch = e.branch,
			slowed = self.time < e.slowEndsAt, stunned = self.time < e.stunEndsAt,
			marked = self.time < e.markEndsAt, phased = self:_isPhased(e),
			isBoss = e.isBoss, phase = if e.isBoss then e.phase else nil,
		})
	end
	return {
		version = 2,
		state = self.state, wave = self.wave, baseHp = self.baseHp,
		baseShield = self.baseShield, gameSpeed = self.gameSpeed,
		enemies = enemies,
		queued = math.max(0, #self.spawnQueue - self.spawnHead + 1),
		intermissionEndsAt = if self.state == "Intermission"
			then self.stateEndsAt else nil,
	}
end

return {
	new = Engine.new,
	MAX_ENEMIES_ALIVE = MAX_ENEMIES_ALIVE,
	INTERMISSION_SECONDS = INTERMISSION_SECONDS,
}
