--!strict
--[[
	Server-authoritative placement / upgrade / sell / target-mode system.

	The client only SENDS INTENT (unit id, position, placed-unit id). Every
	number that matters — currency, limits, spacing, ground validity,
	refunds — is decided here on the server. A client that lies about any
	of it gets a rejection reason, never a unit.

	Wiring (your game supplies these; this module owns the rules):
	  local Placement = require(ServerScriptService.TdPlacement)
	  local system = Placement.new({
	      units = require(ReplicatedStorage.UnitRoster).ById,
	      economy = { balance = ..., spend = ..., grant = ... },
	      ownsUnit = function(player, unitId) ... end,   -- inventory check
	      spawnRig = function(unit, tier, position, facing) -> Model end,
	      applyTierVisual = function(model, unit, tier) end, -- clothing swap
	      isMatchRunning = function() -> boolean end,
	  })
	  -- Remotes: connect RemoteFunctions to system:place/upgrade/sell/
	  -- setTargetMode and return (ok, reasonOrData) to the client.
	  -- Client ghost preview uses the same constants (MIN_SPACING etc.)
	  -- exported below, but its verdict is cosmetic only.

	NOT Studio-tested: raycast tags/attributes and rig spawning depend on
	your map. Ground contract: placeable surfaces carry attribute
	"TdPlaceable" = "Ground" | "Hill"; path/water/decoration carry none.
]]

local CollectionService = game:GetService("CollectionService")

export type Tier = {
	cost: number, damage: number, cooldown: number, range: number,
	canHitAir: boolean, canHitHidden: boolean, effect: string,
}
export type UnitDef = {
	id: string, rarity: string, role: string,
	placementType: string, placementLimit: number, sellRefund: number,
	targetingDefault: string, tiers: { Tier },
}
export type PlacedUnit = {
	uid: number,
	owner: Player,
	def: UnitDef,
	tier: number,
	totalInvested: number,
	position: Vector3,
	targetMode: string,
	model: Model,
	nextAttackAt: number,
	attackCount: number, -- for every-Nth-attack passives
	stunnedUntil: number, -- boss tolls etc. (match engine writes, server only)
	evolved: boolean, -- profile evolution owned (engine reads; round 5)
}
export type Deps = {
	units: { [string]: UnitDef },
	economy: {
		balance: (Player) -> number,
		spend: (Player, number) -> boolean, -- atomic; false = insufficient
		grant: (Player, number) -> (),
	},
	ownsUnit: (Player, string) -> boolean,
	isEvolved: ((Player, string) -> boolean)?, -- evolution form owned?
	sellRefundScale: (() -> number)?, -- e.g. 0.5 during boss waves
	spawnRig: (UnitDef, number, Vector3, number) -> Model, -- def, tier, pos, yaw
	applyTierVisual: (Model, UnitDef, number) -> (),
	isMatchRunning: () -> boolean,
}

local MIN_SPACING = 4 -- studs between unit centres (free placement)
local MAX_UNITS_PER_PLAYER = 40 -- global perf cap, on top of per-unit limits
local MAX_PLACE_DISTANCE = 250 -- sanity bound vs teleport-place exploits
local RATE_LIMIT_PER_SECOND = 6 -- place/upgrade/sell/mode actions per player

local System = {}
System.__index = System
export type System = typeof(setmetatable(
	{} :: {
		deps: Deps,
		placed: { [number]: PlacedUnit },
		nextUid: number,
		actionTimes: { [Player]: { number } },
	},
	System
))

function System.new(deps: Deps): System
	return setmetatable({
		deps = deps,
		placed = {},
		nextUid = 1,
		actionTimes = {},
	}, System)
end

-- Token-bucket-lite: keep timestamps of the last second of actions.
function System._rateOk(self: System, player: Player): boolean
	local now = os.clock()
	local times = self.actionTimes[player] or {}
	local kept = {}
	for _, t in times do
		if now - t < 1 then
			table.insert(kept, t)
		end
	end
	if #kept >= RATE_LIMIT_PER_SECOND then
		self.actionTimes[player] = kept
		return false
	end
	table.insert(kept, now)
	self.actionTimes[player] = kept
	return true
end

function System._countPlaced(self: System, player: Player, unitId: string?): number
	local n = 0
	for _, placed in self.placed do
		if placed.owner == player and (unitId == nil or placed.def.id == unitId) then
			n += 1
		end
	end
	return n
end

--[[
	Ground validation: raycast straight down from above the requested
	position. The hit part must declare itself placeable via attribute,
	and its kind must match the unit's placementType. This one check
	rejects path, water, roofs, decoration, and void — no whitelist of
	map part names to maintain. Exclude placed units and characters.
]]
function System._groundKind(self: System, position: Vector3): string?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude: { Instance } = {}
	for _, placed in self.placed do
		table.insert(exclude, placed.model)
	end
	for _, tagged in CollectionService:GetTagged("TdIgnoreRaycast") do
		table.insert(exclude, tagged)
	end
	params.FilterDescendantsInstances = exclude
	local origin = position + Vector3.new(0, 30, 0)
	local hit = workspace:Raycast(origin, Vector3.new(0, -60, 0), params)
	if not hit then
		return nil
	end
	-- Reject cliff-edge placements: surface must be near-flat.
	if hit.Normal.Y < 0.9 then
		return nil
	end
	-- Snap tolerance: clicked point must be close to the real surface,
	-- so clients cannot float units above the map.
	if math.abs(hit.Position.Y - position.Y) > 3 then
		return nil
	end
	local kind = hit.Instance:GetAttribute("TdPlaceable")
	if kind == "Ground" or kind == "Hill" then
		return kind
	end
	return nil
end

function System._spacingOk(self: System, position: Vector3): boolean
	for _, placed in self.placed do
		local delta = placed.position - position
		if Vector3.new(delta.X, 0, delta.Z).Magnitude < MIN_SPACING then
			return false
		end
	end
	return true
end

-- Returns (true, uid) or (false, reason). Reason strings are safe to
-- show the player; they never leak other players' state.
function System.place(
	self: System,
	player: Player,
	unitId: unknown,
	position: unknown,
	yaw: unknown
): (boolean, any)
	if typeof(unitId) ~= "string" or typeof(position) ~= "Vector3" then
		return false, "Invalid request"
	end
	-- NaN/inf guard: every comparison with NaN is false, so a NaN
	-- position would pass the bounds check below. Reject non-finite.
	if position.X ~= position.X or position.Y ~= position.Y
		or position.Z ~= position.Z
		or math.abs(position.X) == math.huge
		or math.abs(position.Z) == math.huge then
		return false, "Invalid request"
	end
	local facing = if typeof(yaw) == "number" and yaw == yaw
		and math.abs(yaw) ~= math.huge then yaw else 0
	if not self:_rateOk(player) then
		return false, "Too fast"
	end
	if not self.deps.isMatchRunning() then
		return false, "Match not running"
	end
	local def = self.deps.units[unitId]
	if not def then
		return false, "Unknown unit"
	end
	if not self.deps.ownsUnit(player, unitId) then
		return false, "You do not own this unit"
	end
	if position.Magnitude > MAX_PLACE_DISTANCE then
		return false, "Out of bounds"
	end
	if self:_countPlaced(player, unitId) >= def.placementLimit then
		return false, `Placement limit reached ({def.placementLimit})`
	end
	if self:_countPlaced(player, nil) >= MAX_UNITS_PER_PLAYER then
		return false, "Unit cap reached"
	end
	local kind = self:_groundKind(position)
	if not kind then
		return false, "Cannot place there"
	end
	if def.placementType ~= "Both" and def.placementType ~= kind then
		return false, `Needs {def.placementType} placement`
	end
	if not self:_spacingOk(position) then
		return false, "Too close to another unit"
	end
	-- Spend LAST, after every validation, so a rejected placement can
	-- never eat currency. spend() must be atomic (check + deduct).
	local cost = def.tiers[1].cost
	if not self.deps.economy.spend(player, cost) then
		return false, "Not enough currency"
	end
	local ok, model = pcall(self.deps.spawnRig, def, 1, position, facing)
	if not ok or not model then
		self.deps.economy.grant(player, cost) -- refund: spawn failed
		return false, "Spawn failed"
	end
	local uid = self.nextUid
	self.nextUid += 1
	self.placed[uid] = {
		uid = uid,
		owner = player,
		def = def,
		tier = 1,
		totalInvested = cost,
		position = position,
		targetMode = def.targetingDefault,
		model = model,
		nextAttackAt = 0,
		attackCount = 0,
		stunnedUntil = 0,
		evolved = if self.deps.isEvolved
			then self.deps.isEvolved(player, unitId) == true else false,
	}
	model:SetAttribute("TdUid", uid)
	model:SetAttribute("TdEvolved", self.placed[uid].evolved)
	return true, uid
end

function System.upgrade(self: System, player: Player, uid: unknown): (boolean, any)
	if typeof(uid) ~= "number" or uid % 1 ~= 0 then
		return false, "Invalid request"
	end
	if not self.deps.isMatchRunning() then
		return false, "Match not running"
	end
	if not self:_rateOk(player) then
		return false, "Too fast"
	end
	local placed = self.placed[uid]
	if not placed or placed.owner ~= player then
		return false, "Not your unit"
	end
	if placed.tier >= #placed.def.tiers then
		return false, "Already max tier"
	end
	local nextTier = placed.tier + 1
	local cost = placed.def.tiers[nextTier].cost
	if not self.deps.economy.spend(player, cost) then
		return false, "Not enough currency"
	end
	placed.tier = nextTier
	placed.totalInvested += cost
	-- Visual escalation is part of the upgrade contract: tier 3 and 5
	-- must LOOK different (clothing/accessory swap), not just hit harder.
	local ok = pcall(self.deps.applyTierVisual, placed.model, placed.def, nextTier)
	if not ok then
		warn(`[TdPlacement] tier visual failed for {placed.def.id} tier {nextTier}`)
	end
	placed.model:SetAttribute("TdTier", nextTier)
	return true, nextTier
end

-- Sell refund: floor(totalInvested * sellRefund). Selling frees the
-- placement slot immediately. No sell during boss-lock phases is a
-- game rule: gate it in isMatchRunning-style checks in your remote
-- handler if your design forbids it, and say so in the UI.
function System.sell(self: System, player: Player, uid: unknown): (boolean, any)
	if typeof(uid) ~= "number" or uid % 1 ~= 0 then
		return false, "Invalid request"
	end
	if not self.deps.isMatchRunning() then
		return false, "Match not running"
	end
	if not self:_rateOk(player) then
		return false, "Too fast"
	end
	local placed = self.placed[uid]
	if not placed or placed.owner ~= player then
		return false, "Not your unit"
	end
	local scale = if self.deps.sellRefundScale
		then math.clamp(self.deps.sellRefundScale() or 1, 0, 1) else 1
	local refund = math.floor(placed.totalInvested * placed.def.sellRefund * scale)
	self.placed[uid] = nil
	placed.model:Destroy()
	self.deps.economy.grant(player, refund)
	return true, refund
end

local VALID_MODES = { First = true, Last = true, Strongest = true, Closest = true }

function System.setTargetMode(
	self: System,
	player: Player,
	uid: unknown,
	mode: unknown
): (boolean, any)
	if typeof(uid) ~= "number" or uid % 1 ~= 0
		or typeof(mode) ~= "string" or not VALID_MODES[mode] then
		return false, "Invalid request"
	end
	if not self:_rateOk(player) then
		return false, "Too fast"
	end
	local placed = self.placed[uid]
	if not placed or placed.owner ~= player then
		return false, "Not your unit"
	end
	placed.targetMode = mode
	return true, mode
end

-- Snapshot for UI replication / attack loop. The attack loop reads
-- stats from def.tiers[tier] — never from client-replicated values.
function System.allPlaced(self: System): { PlacedUnit }
	local list = {}
	for _, placed in self.placed do
		table.insert(list, placed)
	end
	-- Sorted by uid: engine tick order must be deterministic, pairs()
	-- iteration order is not.
	table.sort(list, function(a, b) return a.uid < b.uid end)
	return list
end

-- Player left / match ended: remove their units, no refunds.
function System.clearPlayer(self: System, player: Player)
	for uid, placed in self.placed do
		if placed.owner == player then
			placed.model:Destroy()
			self.placed[uid] = nil
		end
	end
	self.actionTimes[player] = nil
end

return {
	new = System.new,
	MIN_SPACING = MIN_SPACING,
	MAX_UNITS_PER_PLAYER = MAX_UNITS_PER_PLAYER,
}
