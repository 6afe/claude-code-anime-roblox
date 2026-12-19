--!strict
--[[
	td_vfx_bridge.luau — client VFX consumer for td_match_engine events.

	The engine is pure logic and emits events (attack/crit/kill/leak/
	active/toll/bossTelegraph/bossToll/shieldBreak/spawn). Before round
	5 nothing consumed them: a game built from this plugin had damage
	numbers in a table and silence on screen. This bridge turns each
	event into a budgeted, pooled effect and is the integration point
	for the sibling roblox-vfx plugin (claude-code-roblox-vfx):

	  local Bridge = require(ReplicatedStorage.TdVfxBridge)
	  local bridge = Bridge.new({
	      governor = BudgetGovernor.new("Mobile"), -- optional, vfx kit
	      hitEffects = HitEffects,                 -- optional, vfx kit
	      auraSystem = AuraSystem,                 -- optional, vfx kit
	      getUnitModel = function(uid) ... end,    -- uid -> Model?
	      getEnemyModel = function(uid) ... end,
	      cameraPosition = function() return workspace.CurrentCamera.CFrame.Position end,
	      qualityTier = "Mobile",                  -- Low|Mobile|High|Ultra
	      reducedMotion = false,                   -- accessibility
	      onLeak = function(ev) ... end,           -- HUD/shake hook
	  })
	  -- server forwards engine events (RemoteEvent) -> bridge:handleEvent(ev)
	  RunService.Heartbeat:Connect(function(dt) bridge:tick(dt) end)

	Kit signatures used (verified against claude-code-roblox-vfx
	examples): BudgetGovernor governor:admit({peak,duration,distance,
	isTelegraph,priority}) -> {quality,shapeOnly,id}, governor:tick(dt);
	HitEffects.hitFlash(model,color), .damageNumber(part,amount,opts);
	AuraSystem.start(model,name,{color,intensity,rateScale}),
	.stop(model,name). All three are OPTIONAL: without the kit the
	bridge uses its own ledger (same caps: Low 250 / Mobile 450 /
	High 800 / Ultra 1200 live particles) and primitive pooled parts.

	Rules (medium-effort proof — do not improvise around them):
	- Telegraphs (bossTelegraph/bossToll/toll) are PROTECTED: never
	  shed by budget or distance. A telegraph you cannot see is a
	  fairness bug, not a performance feature.
	- No Instance.new per swing: beam/ring/burst parts come from a
	  pool (max 64); pool exhaustion sheds the effect, never allocates.
	- Rarity buys particles, capped: Common/Rare attacks are shape +
	  small burst; only Epic+ get standing-aura hooks. 40 units must
	  not melt a phone (see recipes: peak = worst-case live particles).
	- Reduced motion: no hit-flash, no shake hook, particles x0.4,
	  telegraph rings stay (they are information, not decoration).
	- Event positions are engine {x,z} on the map plane; deps.origin
	  (Vector3, default zero) + deps.groundY place them in the world.

	NOT Studio-tested: particle textures are placeholders (rbxassetid
	0 = invisible in some contexts — swap in your uploaded soft-circle
	/ spark textures), tween timings and pool behaviour need a Studio
	pass with 40 units attacking. Budget maths is unit-checked by
	examples/check_r6_recipes.py (recipe completeness + peak caps).
]]

local TweenService = game:GetService("TweenService")

export type Recipe = {
	color: string, -- hex, element accent (matches unit_visual_recipes aura/trim)
	peak: number, -- worst-case live particles for one attack effect
	duration: number, -- seconds the peak roughly holds
	priority: number, -- 3 ult/active, 2 skill, 1 attack, 0 ambient
	kitPreset: string, -- roblox-vfx example this maps to, for the artist
}

-- One recipe per roster unit. Peak caps by rarity are enforced by
-- check_r6_recipes.py: Common <= 18, Rare <= 26, Epic <= 40,
-- Legendary <= 55, Mythic <= 70, Secret <= 40 (restraint is the flex).
local Recipes: { [string]: Recipe } = {
	toma_spear_trainee = { color = "#C8553D", peak = 10, duration = 0.35, priority = 1, kitPreset = "SlashEffect (thin thrust streak)" },
	mina_paper_dart_scout = { color = "#E8873A", peak = 12, duration = 0.4, priority = 1, kitPreset = "SlashEffect (paper trail)" },
	beni_crane_archer = { color = "#B23A48", peak = 16, duration = 0.5, priority = 1, kitPreset = "SlashComboTrails (crane arrow)" },
	noa_clockwork_alchemist = { color = "#D9A441", peak = 22, duration = 0.6, priority = 1, kitPreset = "ExplosionBuilder (small amber splash)" },
	rin_tidepool_gardener = { color = "#7FC8BC", peak = 24, duration = 0.7, priority = 1, kitPreset = "HitEffects + foam ring (drench)" },
	luma_frost_lantern = { color = "#7FC8BC", peak = 34, duration = 0.8, priority = 2, kitPreset = "AuraSystem (frost motes, rate-capped)" },
	vesper_storm_kite = { color = "#F2C14E", peak = 38, duration = 0.45, priority = 2, kitPreset = "BeamClash (chain arcs, jump to jump)" },
	kaen_ember_ronin = { color = "#E8873A", peak = 48, duration = 0.6, priority = 2, kitPreset = "SlashEffect (ember cone arc) + trail" },
	hina_solar_guardian = { color = "#D9A441", peak = 44, duration = 0.7, priority = 2, kitPreset = "AuraSystem (honest aura-radius ring)" },
	zev_void_cartographer = { color = "#B8A9E8", peak = 52, duration = 0.5, priority = 2, kitPreset = "BeamClash (ink line, 0.4s linger)" },
	sylva_rootbound_oracle = { color = "#A8C686", peak = 46, duration = 0.9, priority = 2, kitPreset = "EnvironmentalVFX (root lash + leaf ring)" },
	ninth_bellkeeper = { color = "#C9B458", peak = 30, duration = 0.8, priority = 2, kitPreset = "UiAdjacentVFX (single ring pulse, stillness)" },
}

local CAPS = { Low = 250, Mobile = 450, High = 800, Ultra = 1200 }
local TIER_QUALITY = { Low = 0.35, Mobile = 0.55, High = 0.85, Ultra = 1 }
local MAX_POOL = 64
local TEXTURE = "rbxassetid://0" -- TODO(Studio): uploaded soft-circle/spark

export type Deps = {
	governor: any?, -- roblox-vfx BudgetGovernor instance
	hitEffects: any?, -- roblox-vfx HitEffects module
	auraSystem: any?, -- roblox-vfx AuraSystem module
	getUnitModel: ((number) -> Model?)?,
	getEnemyModel: ((number) -> Model?)?,
	cameraPosition: (() -> Vector3)?,
	qualityTier: string?,
	reducedMotion: boolean?,
	origin: Vector3?,
	groundY: number?,
	onLeak: (({ [string]: any }) -> ())?,
}

local Bridge = {}
Bridge.__index = Bridge
Bridge.Recipes = Recipes
Bridge.CAPS = CAPS

local function hexColor(hex: string): Color3
	return Color3.fromHex(hex)
end

function Bridge.new(deps: Deps?)
	local d: Deps = deps or {}
	local tier = d.qualityTier or "Mobile"
	assert(CAPS[tier] ~= nil, `unknown qualityTier {tier}`)
	local self = setmetatable({
		deps = d, tier = tier, pool = {}, allocated = 0, live = 0,
		reservations = {}, nextId = 0, time = 0,
		stats = { spawned = 0, reused = 0, shed = 0, shapeOnly = 0, telegraphs = 0 },
	}, Bridge)
	return self
end

function Bridge:_world(x: number, z: number, y: number?): Vector3
	local origin = self.deps.origin or Vector3.zero
	return origin + Vector3.new(x, (self.deps.groundY or 0) + (y or 2), z)
end

function Bridge:_distance(pos: Vector3): number
	if not self.deps.cameraPosition then return 40 end
	return (self.deps.cameraPosition() - pos).Magnitude
end

-- Admission: kit governor if present, else internal ledger with the
-- same caps/distance rules. Returns quality 0..1 (0 = shape-only).
function Bridge:_admit(peak: number, duration: number, distance: number,
	isTelegraph: boolean, priority: number): number
	if self.deps.governor then
		local decision = self.deps.governor:admit({
			peak = peak, duration = duration, distance = distance,
			isTelegraph = isTelegraph, priority = priority,
		})
		if decision.shapeOnly then self.stats.shapeOnly += 1 end
		return decision.quality
	end
	if isTelegraph then return TIER_QUALITY[self.tier] end
	local quality = TIER_QUALITY[self.tier]
	if distance > 300 then quality = 0
	elseif distance > 120 then quality *= 0.25
	elseif distance > 60 then quality *= 0.5 end
	local spendable = CAPS[self.tier] * 0.75 - self.live
	if peak * quality > spendable then
		quality = if peak > 0 then spendable / peak else 0
	end
	if quality < 0.2 then
		self.stats.shapeOnly += 1
		return 0
	end
	local reserved = math.floor(peak * quality + 0.5)
	self.nextId += 1
	self.reservations[self.nextId] = { amount = reserved, expiresAt = self.time + duration }
	self.live += reserved
	return quality
end

function Bridge:tick(dt: number)
	if typeof(dt) ~= "number" or dt ~= dt or dt <= 0 then return end
	self.time += dt
	if self.deps.governor then self.deps.governor:tick(dt) end
	for id, r in self.reservations do
		if self.time >= r.expiresAt then
			self.live -= r.amount
			self.reservations[id] = nil
		end
	end
end

-- Pooled primitive: beam (stretched box), ring (flat cylinder),
-- burst (invisible anchor + emitter). CanQuery/CanCollide always off.
function Bridge:_acquire(kind: string): BasePart?
	local part = table.remove(self.pool)
	if part then
		self.stats.reused += 1
		part.Name = "TdVfx_" .. kind
		return part
	end
	if self.allocated >= MAX_POOL then
		self.stats.shed += 1
		return nil -- shed, never allocate past the pool cap
	end
	self.allocated += 1
	self.stats.spawned += 1
	local p = Instance.new("Part")
	p.Name = "TdVfx_" .. kind
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = "Burst"
	emitter.Texture = TEXTURE
	emitter.Rate = 0 -- burst-only via :Emit
	emitter.Lifetime = NumberRange.new(0.3, 0.7)
	emitter.Speed = NumberRange.new(4, 9)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.LightEmission = 1
	emitter.Parent = p
	return p
end

function Bridge:_release(part: BasePart)
	part.Transparency = 1
	part.Parent = nil
	if #self.pool < MAX_POOL then
		table.insert(self.pool, part)
	else
		self.allocated -= 1
		part:Destroy()
	end
end

function Bridge:_burst(pos: Vector3, color: Color3, count: number, size: number?)
	local part = self:_acquire("burst")
	if not part then return end
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.new(0.4, 0.4, 0.4)
	part.Color = color
	part.Transparency = 1
	part.CFrame = CFrame.new(pos)
	part.Parent = workspace
	local emitter = part:FindFirstChild("Burst") :: ParticleEmitter
	emitter.Color = ColorSequence.new(color)
	emitter.Size = NumberSequence.new(size or 0.7)
	if count > 0 then emitter:Emit(count) end
	task.delay(0.8, function() self:_release(part) end)
end

function Bridge:_beam(from: Vector3, to: Vector3, color: Color3, thickness: number)
	local part = self:_acquire("beam")
	if not part then return end
	local mid = (from + to) / 2
	local length = math.max(0.1, (to - from).Magnitude)
	part.Shape = Enum.PartType.Block
	part.Size = Vector3.new(thickness, thickness, length)
	part.Color = color
	part.Transparency = 0.25
	part.CFrame = CFrame.lookAt(mid, to)
	part.Parent = workspace
	local tween = TweenService:Create(part, TweenInfo.new(0.22),
		{ Transparency = 1 })
	tween:Play()
	task.delay(0.25, function() self:_release(part) end)
end

-- Ground ring: the honest-radius shape (telegraphs, tolls, auras).
function Bridge:_ring(pos: Vector3, radius: number, color: Color3,
	duration: number, shrink: boolean?)
	local part = self:_acquire("ring")
	if not part then return end
	part.Shape = Enum.PartType.Cylinder
	local startR = if shrink then radius * 2 else radius * 2
	local endR = if shrink then 1 else radius * 2
	part.Size = Vector3.new(0.25, startR, startR)
	part.Color = color
	part.Transparency = 0.45
	part.CFrame = CFrame.new(pos.X, (self.deps.groundY or 0) + 0.15
		+ (self.deps.origin and self.deps.origin.Y or 0), pos.Z)
		* CFrame.Angles(0, 0, math.rad(90))
	part.Parent = workspace
	local tween = TweenService:Create(part, TweenInfo.new(duration),
		{ Size = Vector3.new(0.25, endR, endR), Transparency = 0.85 })
	tween:Play()
	task.delay(duration + 0.05, function() self:_release(part) end)
end

local function recipeFor(unitId: string?): Recipe
	return Recipes[unitId or ""] or {
		color = "#FFFFFF", peak = 16, duration = 0.4, priority = 1,
		kitPreset = "HitEffects (generic)",
	}
end

function Bridge:handleEvent(ev: { [string]: any })
	local kind = ev.kind
	local motionScale = if self.deps.reducedMotion then 0.4 else 1
	if kind == "attack" then
		local recipe = recipeFor(ev.unitId)
		local from = self:_world(ev.fromX or 0, ev.fromZ or 0, 3)
		local to = self:_world(ev.toX or 0, ev.toZ or 0, 2)
		local quality = self:_admit(recipe.peak, recipe.duration,
			self:_distance(to), false, recipe.priority)
		local color = hexColor(recipe.color)
		-- Shape always renders (readability); particles scale.
		if ev.shape == "chain" or ev.shape == "pierceLine" or ev.shape == "single" then
			self:_beam(from, to, color, if ev.evolved then 0.32 else 0.2)
		end
		if ev.shape == "splash" or ev.shape == "cone" or ev.shape == "inferno" then
			self:_ring(to, 4, color, 0.35, false)
		end
		self:_burst(to, color,
			math.floor(recipe.peak * quality * motionScale), 0.7)
	elseif kind == "crit" then
		if self.deps.reducedMotion then return end
		local model = self.deps.getEnemyModel and self.deps.getEnemyModel(ev.enemy)
		if model and self.deps.hitEffects then
			self.deps.hitEffects.hitFlash(model, Color3.fromRGB(255, 210, 80))
		else
			self:_burst(self:_world(ev.x or 0, ev.z or 0, 3),
				Color3.fromRGB(255, 210, 80), math.floor(8 * motionScale), 0.5)
		end
	elseif kind == "kill" then
		local pos = self:_world(ev.x or 0, ev.z or 0, 2)
		local peak = if ev.isBoss then 70 else 18
		local quality = self:_admit(peak, 0.7, self:_distance(pos),
			ev.isBoss == true, if ev.isBoss then 3 else 1)
		self:_burst(pos, Color3.fromRGB(240, 240, 255),
			math.floor(peak * quality * motionScale), 0.9)
		if ev.isBoss then self:_ring(pos, 10, Color3.fromRGB(255, 210, 80), 0.9, false) end
	elseif kind == "active" then
		local recipe = recipeFor(ev.unitId)
		local pos = self:_world(ev.x or 0, ev.z or 0, 3)
		local quality = self:_admit(recipe.peak * 2, 1.2,
			self:_distance(pos), false, 3)
		self:_ring(pos, ev.radius or 10, hexColor(recipe.color), 0.8, false)
		self:_burst(pos, hexColor(recipe.color),
			math.floor(recipe.peak * 2 * quality * motionScale), 1.1)
		-- Standing aura for channelled actives via the kit, keyed so
		-- it never stacks. The bridge owns expiry: inferno/grove both
		-- carry durationSec in the engine event (default 6s).
		local model = self.deps.getUnitModel and self.deps.getUnitModel(ev.uid)
		if model and self.deps.auraSystem
			and (ev.activeKind == "inferno" or ev.activeKind == "grove") then
			local auraName = "TdActive_" .. tostring(ev.uid)
			self.deps.auraSystem.start(model, auraName, {
				color = hexColor(recipe.color), intensity = 1.2,
				rateScale = quality * motionScale,
			})
			task.delay(ev.durationSec or 6, function()
				if model.Parent then
					self.deps.auraSystem.stop(model, auraName)
				end
			end)
		end
	elseif kind == "toll" or kind == "bossToll" then
		self.stats.telegraphs += 1
		local pos = self:_world(ev.x or 0, ev.z or 0, 1)
		self:_admit(24, 0.8, self:_distance(pos), true, 3)
		self:_ring(pos, ev.radius or 12,
			Color3.fromRGB(255, 120, 90), 0.8, false)
	elseif kind == "bossTelegraph" then
		self.stats.telegraphs += 1
		local pos = self:_world(ev.x or 0, ev.z or 0, 1)
		self:_admit(24, ev.seconds or 2, self:_distance(pos), true, 3)
		-- Shrinking ring = countdown the player can read at a glance.
		self:_ring(pos, ev.radius or 18,
			Color3.fromRGB(255, 70, 60), ev.seconds or 2, true)
	elseif kind == "bossShield" or kind == "shieldBreak" or kind == "bossSplit" then
		local pos = self:_world(ev.x or 0, ev.z or 0, 3)
		self:_burst(pos, Color3.fromRGB(160, 200, 255),
			math.floor(20 * motionScale), 0.8)
		self:_ring(pos, 5, Color3.fromRGB(160, 200, 255), 0.6, false)
	elseif kind == "leak" then
		local pos = self:_world(ev.x or 0, ev.z or 0, 2)
		self:_ring(pos, 6, Color3.fromRGB(255, 60, 50), 0.7, false)
		if self.deps.onLeak and not self.deps.reducedMotion then
			self.deps.onLeak(ev)
		end
	elseif kind == "spawn" and ev.isBoss then
		local pos = self:_world(ev.x or 0, ev.z or 0, 3)
		self:_ring(pos, 8, Color3.fromRGB(180, 120, 255), 1.2, false)
		self:_burst(pos, Color3.fromRGB(180, 120, 255),
			math.floor(30 * motionScale), 1)
	end
	-- countdown/waveStart/waveClear/victory/defeat: HUD, not VFX.
end

function Bridge:stats()
	return {
		spawned = self.stats.spawned, reused = self.stats.reused,
		shed = self.stats.shed, shapeOnly = self.stats.shapeOnly,
		telegraphs = self.stats.telegraphs, poolSize = #self.pool,
		allocated = self.allocated,
		liveEstimate = self.live,
	}
end

return Bridge
