--!strict
--[[
	Example anime tower-defense unit: config schema + spawner + targeting.
	Original character ("Kaen, Ember Ronin") — genre-inspired, not copied IP.
	Server-side only: damage, targeting, and economy must never trust the client.
	Drop into ServerScriptService; requires a unit model template in
	ServerStorage/Units/KaenEmberRonin (R6 rig + accessories + weapon).
]]

export type Rarity = "Common" | "Rare" | "Epic" | "Legendary" | "Mythic"
export type Element = "Fire" | "Water" | "Lightning" | "Shadow" | "Light" | "Nature" | "Ice" | "None"
export type TargetMode = "First" | "Last" | "Strongest" | "Closest"

export type UpgradeLevel = {
	cost: number,        -- upgrade cost to REACH this level (level 1 = placement cost)
	damage: number,
	cooldown: number,    -- seconds per attack (SPA)
	range: number,       -- studs
	ability: string?,    -- unlocked ability id at this level, if any
}

export type UnitConfig = {
	id: string,
	displayName: string,
	rarity: Rarity,
	element: Element,
	modelName: string,          -- template name in ServerStorage/Units
	placementLimit: number,     -- max copies one player may place
	sellRefund: number,         -- fraction of total invested returned on sell
	levels: { UpgradeLevel },
	evolution: { toId: string, materials: { [string]: number } }?,
	animations: { idle: string, attack: string, ability: string? }, -- rbxassetid://
}

local Kaen: UnitConfig = {
	id = "kaen_ember_ronin",
	displayName = "Kaen, Ember Ronin",
	rarity = "Legendary",
	element = "Fire",
	modelName = "KaenEmberRonin",
	placementLimit = 3,
	sellRefund = 0.7,
	-- Numbers match examples/unit_roster.luau (checked by check_td_balance.py).
	levels = {
		{ cost = 900,  damage = 40,  cooldown = 1.2,  range = 14 },
		{ cost = 800,  damage = 65,  cooldown = 1.15, range = 15 },
		{ cost = 1600, damage = 110, cooldown = 1.1,  range = 16, ability = "ember_slash_aoe" },
		{ cost = 3200, damage = 185, cooldown = 1.0,  range = 17 },
		{ cost = 6400, damage = 320, cooldown = 0.9,  range = 19, ability = "inferno_domain" },
	},
	evolution = { toId = "kaen_ember_shogun", materials = { ember_core = 3, ronin_blade = 1 } },
	animations = {
		idle = "rbxassetid://0",   -- replace with your published animation ids
		attack = "rbxassetid://0",
		ability = "rbxassetid://0",
	},
}

-- DPS sanity check used by balancers: dps = damage / cooldown.
-- Kaen L1: 33.3 dps @900 | L5: ~356 dps @12900 total invested (cone AoE).
local function dps(level: UpgradeLevel): number
	return level.damage / level.cooldown
end

--------------------------------------------------------------------------------
-- Spawner
--------------------------------------------------------------------------------

local ServerStorage = game:GetService("ServerStorage")

local function spawnUnit(config: UnitConfig, position: Vector3, owner: Player): Model
	local template = ServerStorage:WaitForChild("Units"):FindFirstChild(config.modelName)
	assert(template, `Missing unit template {config.modelName}`)
	local unit = template:Clone() :: Model
	unit:SetAttribute("UnitId", config.id)
	unit:SetAttribute("OwnerUserId", owner.UserId)
	unit:SetAttribute("Level", 1)
	unit:SetAttribute("TotalInvested", config.levels[1].cost)
	-- Units should not collide with players/enemies or be touchable.
	for _, part in unit:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
			part.CanTouch = false
			part.Anchored = part.Name == "HumanoidRootPart"
		end
	end
	unit:PivotTo(CFrame.new(position))
	unit.Parent = workspace:WaitForChild("PlacedUnits")
	return unit
end

--------------------------------------------------------------------------------
-- Targeting (server authoritative)
--------------------------------------------------------------------------------

type Enemy = { model: Model, root: BasePart, health: number, progress: number }

local function pickTarget(
	unitRoot: BasePart,
	range: number,
	mode: TargetMode,
	enemies: { Enemy }
): Enemy?
	local best: Enemy? = nil
	local bestScore = -math.huge
	for _, enemy in enemies do
		local dist = (enemy.root.Position - unitRoot.Position).Magnitude
		if dist > range or enemy.health <= 0 then
			continue
		end
		local score = if mode == "First" then enemy.progress
			elseif mode == "Last" then -enemy.progress
			elseif mode == "Strongest" then enemy.health
			else -dist -- Closest
		if score > bestScore then
			bestScore = score
			best = enemy
		end
	end
	return best
end

--------------------------------------------------------------------------------
-- Attack loop sketch (one task per placed unit; stop when unit removed)
--------------------------------------------------------------------------------

local function runUnit(unit: Model, config: UnitConfig, getEnemies: () -> { Enemy })
	local root = unit:WaitForChild("HumanoidRootPart") :: BasePart
	local humanoid = unit:WaitForChild("Humanoid") :: Humanoid
	local animator = humanoid:WaitForChild("Animator") :: Animator

	local function loadAnim(id: string): AnimationTrack?
		if id == "rbxassetid://0" then
			return nil
		end
		local anim = Instance.new("Animation")
		anim.AnimationId = id
		return animator:LoadAnimation(anim)
	end

	local idle = loadAnim(config.animations.idle)
	if idle then
		idle.Looped = true
		idle.Priority = Enum.AnimationPriority.Idle
		idle:Play()
	end
	local attack = loadAnim(config.animations.attack)
	if attack then
		attack.Priority = Enum.AnimationPriority.Action
	end

	while unit.Parent do
		local level = config.levels[unit:GetAttribute("Level") :: number]
		local target = pickTarget(root, level.range, "First", getEnemies())
		if target then
			-- Face the target (yaw only) for readable anime poses.
			local look = Vector3.new(target.root.Position.X, root.Position.Y, target.root.Position.Z)
			root.CFrame = CFrame.lookAt(root.Position, look)
			if attack then
				attack:Play(0.05, 1, 1 / level.cooldown) -- fit anim to cooldown
			end
			-- Apply damage server-side at the animation's hit moment.
			-- (In production: schedule with task.delay(hitTime) and re-check range.)
			target.health -= level.damage
			task.wait(level.cooldown)
		else
			task.wait(0.15) -- idle polling; cheaper than Heartbeat for many units
		end
	end
end

return {
	Kaen = Kaen,
	dps = dps,
	spawnUnit = spawnUnit,
	pickTarget = pickTarget,
	runUnit = runUnit,
}
