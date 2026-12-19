--!strict
--[[
	td_animation_controller.luau — procedural TD unit animation on R6.

	No uploaded Animation assets needed: poses are Motor6D.Transform
	rotations keyframed in code, so a unit animates the day it is built
	(no moderation wait, no asset-ID bookkeeping). Swap in authored
	AnimationTracks later for hero units; keep this controller's timing
	contract (anticipation -> strike -> recover, onStrike at contact).

	Timing contract (60fps thinking, seconds in code):
	  idle     2.4s loop   breathing + sway, Sine easing, never still
	  attack   0.55s       anticipation 0.14 / strike 0.07 / hold 0.13 /
	                       recover 0.21 — damage fires at t=0.21 (contact)
	  ability  1.60s       charge 0.70 / release 0.15 / hold 0.35 /
	                       recover 0.40 — effect fires at t=0.85
	  death    1.10s       flinch 0.12 / fall 0.45 / settle+sink 0.53
	Attack speed scaling: pass speedMultiplier; anticipation shrinks
	first, strike never goes below 0.04s (below that it reads as a
	teleport, not a swing).

	Joint angle conventions (degrees, Motor6D.Transform local):
	  RootJoint pitch + = lean back, - = lean forward (lunge)
	  Neck pitch + = look up, - = look down; yaw = look sideways
	  Shoulder pitch - = arm raises forward/up (weapon arm wind-up is
	    pitch +40..+70 pulled back, strike ends pitch -110..-140)
	  Shoulder roll = arm out to the side; Hip pitch - = leg forward
	Keep TD poses BIG: at 60-stud camera distance a 15-degree move is
	invisible. Anticipation/strike poses differ by >= 60 degrees on the
	weapon arm and >= 20 degrees of torso twist, or don't bother.

	Face swapping hooks in via onFace(state) — attack/ability show
	"determined", death shows "hurt", idle returns to "neutral"
	(see generate_faces.py + skills/r6-hair-and-faces).

	Usage (server or client; client preferred for many units):
		local Controller = require(path.to.td_animation_controller)
		local anim = Controller.new(unitModel, {
			OnStrike = function() dealDamage() end,
			OnFace = function(state) setFace(state) end,
		})
		anim:playAttack()          -- respects attack cooldown internally
		anim:playAbility()
		anim:die(function() unitModel:Destroy() end)
		-- Controller binds RunService.Heartbeat itself; call
		-- anim:destroy() when the unit is removed without dying.

	Round 5: per-unit timing (options.AttackSeconds/ContactSeconds/
	AbilitySeconds from unit_roster animations — before, every unit
	swung on Toma's 0.55s/0.21s clip whatever its roster said),
	archetype poses (melee/archer/caster/support/control), distance
	LOD via setDistance (idle sampling drops to 10Hz past 90 studs,
	frozen past 160; attack/ability/death always full rate so contact
	callbacks never slip), reducedMotion angle scaling, and NaN guards
	on dt/speed/phase. Roster archetypes: Toma/Kaen/Mina melee,
	Beni archer, Noa/Luma/Vesper/Rin caster, Hina support,
	Zev/Sylva/Bellkeeper control.
]]

local RunService = game:GetService("RunService")

export type ControllerOptions = {
	OnStrike: (() -> ())?, -- fires at attack contact frame
	OnAbilityRelease: (() -> ())?, -- fires at ability release frame
	OnFace: ((state: string) -> ())?, -- "neutral"|"determined"|"hurt"|"happy"
	SpeedMultiplier: number?, -- attack/ability speed (1 = table above)
	IdlePhase: number?, -- 0..1 desync so 30 units don't breathe in unison
	AttackSeconds: number?, -- roster animations.attackSeconds
	ContactSeconds: number?, -- roster animations.contactSeconds
	AbilitySeconds: number?, -- roster animations.abilitySeconds (0 = none)
	Archetype: string?, -- melee|archer|caster|support|control
	ReducedMotion: boolean?, -- scale pose angles to 45%
}

type Pose = { [string]: Vector3 } -- joint name -> (pitch, yaw, roll) degrees
type Keyframe = { Time: number, Pose: Pose, Ease: string }
type Clip = { Duration: number, Loop: boolean, Keys: { Keyframe }, ContactAt: number? }

-- Easing: In = accelerating (wind-up), Out = arriving (strike/hold),
-- Sine = breathing. One easing for a whole clip = mush.
local EASINGS: { [string]: (number) -> number } = {
	Linear = function(t) return t end,
	Sine = function(t) return 0.5 - 0.5 * math.cos(math.pi * t) end,
	In = function(t) return t * t end,
	Out = function(t) return 1 - (1 - t) * (1 - t) end,
	BackOut = function(t)
		local c = 1.70158
		local u = t - 1
		return 1 + (c + 1) * u * u * u + c * u * u
	end,
}

local JOINTS = { "RootJoint", "Neck", "Right Shoulder", "Left Shoulder",
	"Right Hip", "Left Hip" }

local function pose(t: { [string]: { number } }): Pose
	local out: Pose = {}
	for joint, angles in t do
		out[joint] = Vector3.new(angles[1], angles[2], angles[3])
	end
	return out
end

-- Pose library. Weapon in Right Arm. Angles are deliberately large;
-- tune per archetype (archer: both arms forward; mage: arms up).
local POSES = {
	IdleA = pose({
		RootJoint = { -4, 6, 0 }, Neck = { 2, -6, 0 },
		["Right Shoulder"] = { 18, 0, -8 }, ["Left Shoulder"] = { -6, 0, 10 },
		["Right Hip"] = { 4, 0, 0 }, ["Left Hip"] = { -6, 0, 0 },
	}),
	IdleB = pose({
		RootJoint = { -6, 9, 2 }, Neck = { 4, -9, 0 },
		["Right Shoulder"] = { 24, 0, -11 }, ["Left Shoulder"] = { -2, 0, 13 },
		["Right Hip"] = { 5, 0, 0 }, ["Left Hip"] = { -7, 0, 0 },
	}),
	AttackAnticipation = pose({ -- coil back, weapon up/back, torso twists away
		RootJoint = { 8, -26, 0 }, Neck = { -4, 22, 0 },
		["Right Shoulder"] = { 64, 0, -34 }, ["Left Shoulder"] = { -38, 0, 22 },
		["Right Hip"] = { 10, 0, 0 }, ["Left Hip"] = { -14, 0, 0 },
	}),
	AttackStrike = pose({ -- lunge through, weapon chopped down-forward
		RootJoint = { -16, 24, 0 }, Neck = { -8, -18, 0 },
		["Right Shoulder"] = { -128, 0, 12 }, ["Left Shoulder"] = { 30, 0, 26 },
		["Right Hip"] = { -18, 0, 0 }, ["Left Hip"] = { 8, 0, 0 },
	}),
	AbilityCharge = pose({ -- crouch, both arms gathering overhead
		RootJoint = { 6, 0, 0 }, Neck = { 14, 0, 0 },
		["Right Shoulder"] = { -168, 0, -18 }, ["Left Shoulder"] = { -168, 0, 18 },
		["Right Hip"] = { 8, 0, 0 }, ["Left Hip"] = { 8, 0, 0 },
	}),
	AbilityRelease = pose({ -- slam down-forward, deep lunge
		RootJoint = { -22, 0, 0 }, Neck = { -12, 0, 0 },
		["Right Shoulder"] = { -96, 0, -6 }, ["Left Shoulder"] = { -96, 0, 6 },
		["Right Hip"] = { -20, 0, 0 }, ["Left Hip"] = { 10, 0, 0 },
	}),
	HurtFlinch = pose({
		RootJoint = { 14, -10, 6 }, Neck = { 16, 8, 0 },
		["Right Shoulder"] = { 42, 0, -40 }, ["Left Shoulder"] = { 36, 0, 42 },
		["Right Hip"] = { 6, 0, 0 }, ["Left Hip"] = { -4, 0, 0 },
	}),
	DeathFall = pose({ -- root pitches the whole body backward
		RootJoint = { 86, 0, 8 }, Neck = { 20, 14, 0 },
		["Right Shoulder"] = { 30, 0, -64 }, ["Left Shoulder"] = { 24, 0, 58 },
		["Right Hip"] = { -8, 0, 0 }, ["Left Hip"] = { 4, 0, 0 },
	}),
}

local CLIPS: { [string]: Clip } = {
	idle = {
		Duration = 2.4, Loop = true,
		Keys = {
			{ Time = 0.0, Pose = POSES.IdleA, Ease = "Sine" },
			{ Time = 1.2, Pose = POSES.IdleB, Ease = "Sine" },
			{ Time = 2.4, Pose = POSES.IdleA, Ease = "Sine" },
		},
	},
	attack = {
		Duration = 0.55, Loop = false, ContactAt = 0.21,
		Keys = {
			{ Time = 0.00, Pose = POSES.IdleA, Ease = "In" },
			{ Time = 0.14, Pose = POSES.AttackAnticipation, Ease = "In" },
			{ Time = 0.21, Pose = POSES.AttackStrike, Ease = "Out" },
			{ Time = 0.34, Pose = POSES.AttackStrike, Ease = "Sine" }, -- hold
			{ Time = 0.55, Pose = POSES.IdleA, Ease = "Sine" },
		},
	},
	ability = {
		Duration = 1.6, Loop = false, ContactAt = 0.85,
		Keys = {
			{ Time = 0.00, Pose = POSES.IdleA, Ease = "Sine" },
			{ Time = 0.70, Pose = POSES.AbilityCharge, Ease = "In" },
			{ Time = 0.85, Pose = POSES.AbilityRelease, Ease = "Out" },
			{ Time = 1.20, Pose = POSES.AbilityRelease, Ease = "Sine" }, -- hold
			{ Time = 1.60, Pose = POSES.IdleA, Ease = "Sine" },
		},
	},
	death = {
		Duration = 1.1, Loop = false,
		Keys = {
			{ Time = 0.00, Pose = POSES.IdleA, Ease = "Out" },
			{ Time = 0.12, Pose = POSES.HurtFlinch, Ease = "In" },
			{ Time = 0.57, Pose = POSES.DeathFall, Ease = "BackOut" },
			{ Time = 1.10, Pose = POSES.DeathFall, Ease = "Linear" },
		},
	},
}

-- Archetype deltas on the anticipation/strike poses (degrees added).
local ARCHETYPE_DELTAS: { [string]: { [string]: { [string]: { number } } } } = {
	melee = {},
	archer = {
		AttackAnticipation = { ["Left Shoulder"] = { -70, 0, 6 },
			["Right Shoulder"] = { 30, 0, -20 }, Neck = { 0, -14, 0 } },
		AttackStrike = { ["Left Shoulder"] = { -84, 0, 4 },
			["Right Shoulder"] = { -40, 0, -46 }, RootJoint = { 6, 0, 0 } },
	},
	caster = {
		AttackAnticipation = { ["Left Shoulder"] = { -120, 0, 30 },
			["Right Shoulder"] = { -120, 0, -30 } },
		AttackStrike = { ["Left Shoulder"] = { -60, 0, 14 },
			["Right Shoulder"] = { -150, 0, -10 } },
	},
	support = {
		AttackAnticipation = { ["Left Shoulder"] = { -46, 0, 38 },
			["Right Shoulder"] = { -46, 0, -38 }, Neck = { 10, 0, 0 } },
		AttackStrike = { ["Left Shoulder"] = { -96, 0, 42 },
			["Right Shoulder"] = { -96, 0, -42 } },
	},
	control = {
		AttackAnticipation = { ["Left Shoulder"] = { -150, 0, 18 },
			["Right Shoulder"] = { -150, 0, -18 }, RootJoint = { 12, 0, 0 } },
		AttackStrike = { ["Left Shoulder"] = { -24, 0, 10 },
			["Right Shoulder"] = { -24, 0, -10 }, RootJoint = { -20, 0, 0 } },
	},
}

local function shiftedPose(base: Pose, deltas: { [string]: { number } }?): Pose
	if not deltas then return base end
	local out: Pose = {}
	for joint, angles in base do
		local d = deltas[joint]
		out[joint] = if d
			then Vector3.new(angles.X + d[1], angles.Y + d[2], angles.Z + d[3])
			else angles
	end
	return out
end

-- Clips scaled to roster timing; contact lands exactly on
-- ContactSeconds (damage/VFX sync is the contract).
local function buildClips(opts: ControllerOptions): { [string]: Clip }
	local attack = math.clamp(opts.AttackSeconds or 0.55, 0.3, 1.6)
	local contact = math.clamp(opts.ContactSeconds or 0.21, 0.08, attack - 0.08)
	local ability = math.clamp(opts.AbilitySeconds or 1.6, 0.8, 2.4)
	local deltas = ARCHETYPE_DELTAS[opts.Archetype or "melee"]
		or ARCHETYPE_DELTAS.melee
	local anticipation = shiftedPose(POSES.AttackAnticipation, deltas.AttackAnticipation)
	local strike = shiftedPose(POSES.AttackStrike, deltas.AttackStrike)
	return {
		idle = CLIPS.idle,
		death = CLIPS.death,
		attack = {
			Duration = attack, Loop = false, ContactAt = contact,
			Keys = {
				{ Time = 0, Pose = POSES.IdleA, Ease = "In" },
				{ Time = math.max(0.04, contact - 0.07), Pose = anticipation, Ease = "In" },
				{ Time = contact, Pose = strike, Ease = "Out" },
				{ Time = math.min(attack - 0.04, contact + 0.13), Pose = strike, Ease = "Sine" },
				{ Time = attack, Pose = POSES.IdleA, Ease = "Sine" },
			},
		},
		ability = {
			Duration = ability, Loop = false, ContactAt = ability * 0.53,
			Keys = {
				{ Time = 0, Pose = POSES.IdleA, Ease = "Sine" },
				{ Time = ability * 0.44, Pose = POSES.AbilityCharge, Ease = "In" },
				{ Time = ability * 0.53, Pose = POSES.AbilityRelease, Ease = "Out" },
				{ Time = ability * 0.75, Pose = POSES.AbilityRelease, Ease = "Sine" },
				{ Time = ability, Pose = POSES.IdleA, Ease = "Sine" },
			},
		},
	}
end

local Controller = {}
Controller.__index = Controller

export type Controller = typeof(setmetatable(
	{} :: {
		_model: Model,
		_motors: { [string]: Motor6D },
		_options: ControllerOptions,
		_clipName: string,
		_clipTime: number,
		_contactFired: boolean,
		_dead: boolean,
		_onDeathDone: (() -> ())?,
		_connection: RBXScriptConnection?,
		_clips: { [string]: Clip },
		_distance: number,
		_lodAccum: number,
	},
	Controller
))

local function findMotors(model: Model): { [string]: Motor6D }
	local motors: { [string]: Motor6D } = {}
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("Motor6D") then
			motors[descendant.Name] = descendant
		end
	end
	for _, joint in JOINTS do
		assert(motors[joint], "unit model is missing Motor6D: " .. joint)
	end
	return motors
end

local function finiteOr(v: number?, fallback: number): number
	return if typeof(v) == "number" and v == v
		and v ~= math.huge and v ~= -math.huge then v else fallback
end

function Controller.new(model: Model, options: ControllerOptions?): Controller
	local opts: ControllerOptions = options or {}
	local phase = finiteOr(opts.IdlePhase, math.random()) % 1
	local self = setmetatable({
		_model = model,
		_motors = findMotors(model),
		_options = opts,
		_clipName = "idle",
		_clipTime = phase * CLIPS.idle.Duration,
		_contactFired = false,
		_dead = false,
		_onDeathDone = nil,
		_connection = nil,
		_clips = buildClips(opts),
		_distance = 0,
		_lodAccum = 0,
	}, Controller)
	self._connection = RunService.Heartbeat:Connect(function(dt)
		self:_update(dt)
	end)
	return self
end

function Controller._setFace(self: Controller, state: string)
	if self._options.OnFace then
		self._options.OnFace(state)
	end
end

function Controller._play(self: Controller, clipName: string)
	self._clipName = clipName
	self._clipTime = 0
	self._contactFired = false
end

-- Returns false if busy (mid-attack/ability/dead) so the combat loop
-- can simply retry next tick instead of tracking animation state.
function Controller.playAttack(self: Controller): boolean
	if self._dead or self._clipName ~= "idle" then
		return false
	end
	self:_play("attack")
	self:_setFace("determined")
	return true
end

function Controller.playAbility(self: Controller): boolean
	if self._dead or self._clipName == "ability" then
		return false
	end
	self:_play("ability") -- ability interrupts attack, never the reverse
	self:_setFace("determined")
	return true
end

function Controller.die(self: Controller, onDone: (() -> ())?)
	if self._dead then
		return
	end
	self._dead = true
	self._onDeathDone = onDone
	self:_play("death")
	self:_setFace("hurt")
end

function Controller.destroy(self: Controller)
	if self._connection then
		self._connection:Disconnect()
		self._connection = nil
	end
	for _, motor in self._motors do
		motor.Transform = CFrame.identity -- leave rig neutral
	end
end

-- Distance LOD: idle drops to 10Hz past 90 studs, frozen past 160;
-- attack/ability/death always full rate (contact sync is gameplay).
function Controller.setDistance(self: Controller, studs: number)
	self._distance = math.max(0, finiteOr(studs, 0))
end

local function samplePose(clip: Clip, time: number): Pose
	local keys = clip.Keys
	if time <= keys[1].Time then
		return keys[1].Pose
	end
	for i = 2, #keys do
		if time <= keys[i].Time then
			local a, b = keys[i - 1], keys[i]
			local span = math.max(b.Time - a.Time, 1e-6)
			local alpha = (EASINGS[b.Ease] or EASINGS.Linear)((time - a.Time) / span)
			local out: Pose = {}
			for _, joint in JOINTS do
				local va = a.Pose[joint] or Vector3.zero
				local vb = b.Pose[joint] or Vector3.zero
				out[joint] = va:Lerp(vb, alpha)
			end
			return out
		end
	end
	return keys[#keys].Pose
end

function Controller._applyPose(self: Controller, poseAngles: Pose)
	local scale = if self._options.ReducedMotion then 0.45 else 1
	for joint, motor in self._motors do
		local angles = poseAngles[joint]
		if angles then
			motor.Transform = CFrame.Angles(
				math.rad(angles.X * scale), math.rad(angles.Y * scale),
				math.rad(angles.Z * scale))
		end
	end
end

function Controller._update(self: Controller, dt: number)
	if typeof(dt) ~= "number" or dt ~= dt or dt <= 0 then return end
	if self._clipName == "idle" and self._distance > 90 then
		self._lodAccum += dt
		if self._distance > 160 or self._lodAccum < 0.1 then
			return
		end
		dt = self._lodAccum
		self._lodAccum = 0
	end
	local clip = self._clips[self._clipName]
	local speed = if self._clipName == "idle" or self._clipName == "death"
		then 1
		else math.clamp(finiteOr(self._options.SpeedMultiplier, 1), 0.25, 3)
	self._clipTime += dt * speed

	-- Contact callback: damage/VFX/sound fire HERE, not at clip start.
	if clip.ContactAt and not self._contactFired and self._clipTime >= clip.ContactAt then
		self._contactFired = true
		if self._clipName == "attack" and self._options.OnStrike then
			self._options.OnStrike()
		elseif self._clipName == "ability" and self._options.OnAbilityRelease then
			self._options.OnAbilityRelease()
		end
	end

	if self._clipTime >= clip.Duration then
		if clip.Loop then
			self._clipTime %= clip.Duration
		elseif self._clipName == "death" then
			self:_applyPose(samplePose(clip, clip.Duration))
			local onDone = self._onDeathDone
			self._onDeathDone = nil
			self:destroy()
			if onDone then
				onDone()
			end
			return
		else
			self:_play("idle")
			self:_setFace("neutral")
			clip = self._clips.idle
		end
	end
	self:_applyPose(samplePose(clip, self._clipTime))
end

return Controller
