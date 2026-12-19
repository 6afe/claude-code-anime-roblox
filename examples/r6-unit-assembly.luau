--!strict
--[[
	r6-unit-assembly.luau — assemble a complete anime tower-defense unit
	on the classic Roblox R6 rig, entirely from code.

	R6 = 6 blocky parts: Head (2x1x1), Torso (2x2x1), Left/Right Arm
	(1x2x1), Left/Right Leg (1x2x1), plus invisible HumanoidRootPart.
	Joints are Motor6Ds: RootJoint, Neck, Left/Right Shoulder,
	Left/Right Hip — standard C0/C1 values, so any R6 animation plays
	on every unit built this way.

	Outfit = classic Shirt/Pants textures wrapping the slabs (R6 has no
	layered clothing). Identity = face decal on the Head front + hair
	accessory welded to the Head + weapon welded to the Right Arm +
	element aura. Replace every rbxassetid://0 placeholder with your
	uploaded asset IDs (meshes/textures go through moderation — upload
	early, original designs only).

	Usage (server Script or ModuleScript):
		local assemble = require(path.to.this.module)
		local unit = assemble({
			Name = "EmberRonin",
			Position = Vector3.new(0, 0, 0), -- ground position
			Facing = CFrame.Angles(0, math.rad(180), 0),
			SkinColor = Color3.fromHex("F5C99B"),
			ShirtTemplate = "rbxassetid://0",
			PantsTemplate = "rbxassetid://0",
			FaceTexture = "rbxassetid://0",
			HairMeshId = "rbxassetid://0",
			HairColor = Color3.fromHex("D9401F"),
			WeaponMeshId = "rbxassetid://0",
			AuraColor = Color3.fromHex("F2762E"),
			Scale = 1, -- >1 for bosses (whole-model ScaleTo)
		})
		unit.Parent = workspace
]]

export type R6UnitConfig = {
	Name: string,
	Position: Vector3, -- ground position (feet), root sits 3 studs above
	Facing: CFrame?,
	SkinColor: Color3,
	ShirtTemplate: string, -- classic shirt texture id, "rbxassetid://0" = none
	PantsTemplate: string,
	FaceTexture: string, -- face decal id, "rbxassetid://0" = none
	HairMeshId: string, -- hair MeshPart mesh id, "rbxassetid://0" = procedural locks
	HairColor: Color3,
	HairStyle: string?,
	HairSeed: number?,
	WeaponMeshId: string, -- "rbxassetid://0" = none
	AuraColor: Color3?, -- nil = no aura (commons/rare: keep it nil!)
	Scale: number?,
}

local function makePart(
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3
): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	-- Placed TD units are visual only: no collision/query/touch cost.
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Massless = true
	part.CastShadow = true
	return part
end

local function motor(
	name: string,
	part0: BasePart,
	part1: BasePart,
	c0: CFrame,
	c1: CFrame
): Motor6D
	local joint = Instance.new("Motor6D")
	joint.Name = name
	joint.Part0 = part0
	joint.Part1 = part1
	joint.C0 = c0
	joint.C1 = c1
	joint.Parent = part0
	return joint
end

local function weldTo(part: BasePart, target: BasePart, offset: CFrame)
	part.CFrame = target.CFrame * offset
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = target
	weld.Part1 = part
	weld.Parent = part
end

local function assembleR6Unit(config: R6UnitConfig): Model
	local model = Instance.new("Model")
	model.Name = config.Name

	-- Root: HumanoidRootPart center is 3 studs above the feet on R6
	-- (legs 2 + half torso 1). Facing rotates around that center.
	local facing = config.Facing or CFrame.identity
	local rootCFrame = CFrame.new(config.Position + Vector3.new(0, 3, 0)) * facing

	local root = makePart("HumanoidRootPart", Vector3.new(2, 2, 1), rootCFrame, config.SkinColor)
	root.Transparency = 1
	root.Anchored = true -- placed unit: root fixed, limbs follow Motor6Ds
	root.CastShadow = false
	root.Parent = model
	model.PrimaryPart = root

	-- The 6 R6 parts at exact standard dimensions/positions.
	local torso = makePart("Torso", Vector3.new(2, 2, 1), rootCFrame, config.SkinColor)
	local head = makePart(
		"Head",
		Vector3.new(2, 1, 1),
		rootCFrame * CFrame.new(0, 1.5, 0),
		config.SkinColor
	)
	local leftArm = makePart(
		"Left Arm",
		Vector3.new(1, 2, 1),
		rootCFrame * CFrame.new(-1.5, 0, 0),
		config.SkinColor
	)
	local rightArm = makePart(
		"Right Arm",
		Vector3.new(1, 2, 1),
		rootCFrame * CFrame.new(1.5, 0, 0),
		config.SkinColor
	)
	local leftLeg = makePart(
		"Left Leg",
		Vector3.new(1, 2, 1),
		rootCFrame * CFrame.new(-0.5, -2, 0),
		config.SkinColor
	)
	local rightLeg = makePart(
		"Right Leg",
		Vector3.new(1, 2, 1),
		rootCFrame * CFrame.new(0.5, -2, 0),
		config.SkinColor
	)
	for _, part in { torso, head, leftArm, rightArm, leftLeg, rightLeg } do
		part.Parent = model
	end

    -- Joint offsets here are in the assembly's local neutral basis.
    -- Check animation axes against a live R6 before reusing uploaded clips.
    local shape = Instance.new("SpecialMesh")
    shape.MeshType = Enum.MeshType.Head
    shape.Scale = Vector3.new(1.25,1.25,1.25)
    shape.Parent = head
	motor("RootJoint", root, torso, CFrame.new(0, 0, 0), CFrame.new(0, 0, 0))
	motor("Neck", torso, head, CFrame.new(0, 1, 0), CFrame.new(0, -0.5, 0))
	motor("Left Shoulder", torso, leftArm, CFrame.new(-1, 0.5, 0), CFrame.new(0.5, 0.5, 0))
	motor("Right Shoulder", torso, rightArm, CFrame.new(1, 0.5, 0), CFrame.new(-0.5, 0.5, 0))
	motor("Left Hip", torso, leftLeg, CFrame.new(-0.5, -1, 0), CFrame.new(0, 1, 0))
	motor("Right Hip", torso, rightLeg, CFrame.new(0.5, -1, 0), CFrame.new(0, 1, 0))

	-- Humanoid (RigType R6) for nameplate/health/animations. For 40+
	-- placed units consider AnimationController instead — cheaper.
	local humanoid = Instance.new("Humanoid")
	local animator=Instance.new("Animator")
    animator.Parent=humanoid
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.Parent = model

	-- Classic clothing: shirt wraps Torso + Arms, pants wrap Legs +
	-- Torso bottom. This IS the R6 outfit system (no layered clothing).
	if config.ShirtTemplate ~= "rbxassetid://0" then
		local shirt = Instance.new("Shirt")
		shirt.ShirtTemplate = config.ShirtTemplate
		shirt.Parent = model
	end
	if config.PantsTemplate ~= "rbxassetid://0" then
		local pants = Instance.new("Pants")
		pants.PantsTemplate = config.PantsTemplate
		pants.Parent = model
	end

	-- Face decal on the flat Head front (Front face = -Z of the part).
	if config.FaceTexture ~= "rbxassetid://0" then
		local face = Instance.new("Decal")
		face.Name = "face"
		face.Texture = config.FaceTexture
		face.Face = Enum.NormalId.Front
		face.Parent = head
	end

	-- Hair: Accessory with a MeshPart Handle, welded to the Head.
	-- HatAttachment sits on top of the R6 head; the weld offset places
	-- the hair mesh origin there. Model hair in Blender around that
	-- origin (see examples/anime_blockout.py).
    if config.HairMeshId == "rbxassetid://0" then
        local Hair = require(script.Parent:WaitForChild("hair_recipes"))
        Hair.build(head, config.HairStyle or "spiky", { Base=config.HairColor }, "td", config.HairSeed or 7)
    else
        local hair=Instance.new("Accessory")
        hair.Name="Hair"
        local handle=Instance.new("Part")
        handle.Name="Handle"
        handle.Size=Vector3.one
        handle.Massless=true
        handle.CanCollide=false
        handle.CanTouch=false
        handle.CanQuery=false
        handle.Color=config.HairColor
        local mesh=Instance.new("SpecialMesh")
        mesh.MeshType=Enum.MeshType.FileMesh
        mesh.MeshId=config.HairMeshId
        mesh.Parent=handle
        handle.Parent=hair
        hair.Parent=model
        weldTo(handle,head,CFrame.new(0,.5,0))
    end

	-- Weapon welded to the Right Arm hand zone (bottom of the slab).
	if config.WeaponMeshId ~= "rbxassetid://0" then
		local weapon = Instance.new("Part")
        weapon.Size=Vector3.one
		weapon.Name = "Weapon"
		local mesh=Instance.new("SpecialMesh")
        mesh.MeshType=Enum.MeshType.FileMesh
        mesh.MeshId=config.WeaponMeshId
        mesh.Parent=weapon
		weapon.CanCollide = false
		weapon.CanQuery = false
		weapon.CanTouch = false
		weapon.Massless = true
		weapon.Parent = model
		-- Grip at hand (arm center Y -0.8), blade modeled extending +Y.
		weldTo(weapon, rightArm, CFrame.new(0, -0.8, 0))
	end

	-- Element aura (epic+ only — rarity language must stay honest).
	if config.AuraColor then
		local auraAttachment = Instance.new("Attachment")
		auraAttachment.Name = "AuraAttachment"
		auraAttachment.Position = Vector3.new(0, -2.9, 0) -- at the feet
		auraAttachment.Parent = root

		local emitter = Instance.new("ParticleEmitter")
		emitter.Name = "Aura"
		emitter.Color = ColorSequence.new(config.AuraColor)
		emitter.LightEmission = 1
		emitter.Rate = 24 -- cap alive particles; 40 units must not melt phones
		emitter.Lifetime = NumberRange.new(0.7, 1.2)
		emitter.Speed = NumberRange.new(1.5, 2.5)
		emitter.SpreadAngle = Vector2.new(35, 35)
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.55),
			NumberSequenceKeypoint.new(1, 0),
		})
		emitter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.25),
			NumberSequenceKeypoint.new(1, 1),
		})
		emitter.Parent = auraAttachment

		local glow = Instance.new("PointLight")
		glow.Name = "AuraGlow"
		glow.Color = config.AuraColor
		glow.Brightness = 1.2
		glow.Range = 7
		glow.Parent = torso
	end

	local scale = config.Scale or 1
	if scale ~= 1 then
		model:ScaleTo(scale) -- whole-model only; R6 has no proportion scaling
	end

	return model
end

return assembleR6Unit
