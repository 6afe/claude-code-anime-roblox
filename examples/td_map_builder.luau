--!strict
--[[
	td_map_builder.luau — data-driven TD map builder: 4 path layouts x
	5 themes, generated from primitives (no toolbox models).

	Board: 160x160 studs centred on the origin, path width 8, ground
	top at y=0. Placement contract with td_placement_system.luau:
	- the ground slab carries attribute TdPlaceable = "Ground";
	- each hill platform (12x12, top y=4) carries TdPlaceable = "Hill";
	- path, blocked pads, props, portal and base carry NO attribute,
	  so the placement raycast rejects them with one check. The path
	  sits 0.24 studs proud of the ground, so a click on the path hits
	  the path first and is rejected; a click beside it places on the
	  ground. Unit centres can therefore sit ~5 studs from the path
	  centreline (melee range 12 still reaches), which is intended.

	Layouts (path lengths machine-checked by examples/check_td_maps.py,
	which parses the branch/hill/blocked tables below — keep them as
	plain { x, z } number pairs):
	- single: one serpentine, 424 studs. Beginner map, generous hills.
	- dual:   two 204-stud branches merging before the base. Split
	  attention is the difficulty; rewardScale compensates, bosses use
	  bossSpeedScale so enrage stays pressure, not an instant leak.
	- loop:   spiral inward, 554 studs, base near the centre. Inner
	  ring spots cover two passes of the path; outer spots cover one.
	- crossing: braided dual, 2x284 studs, branches cross at the centre
  so each side must defend the other's lane too (round 5).
- maze:   column lanes, 504 studs, walls block placement between
	  lanes (blocked rects) so pockets, not open field, are the puzzle.

	Themes change palette/material/lighting/props only — never path
	geometry, so balance data stays valid across reskins. Path colour
	must keep a big value gap vs ground in every theme (readability at
	TD camera distance beats realism; see skills/td-map-design).

	Usage (server):
		local MapBuilder = require(path.to.this.module)
		local map = MapBuilder.build("single", "village", Vector3.zero, 1234)
		map.model.Parent = workspace
		-- map.branches: { { Vector3 } } waypoint lists for the enemy
		-- system (PathProgress = cumulative studs along a branch).
]]

export type Layout = {
	id: string,
	displayName: string,
	difficulty: string,
	branches: { { { number } } }, -- per branch: list of { x, z } waypoints
	hills: { { number } }, -- { x, z } hill platform centres
	blocked: { { number } }, -- { minX, minZ, maxX, maxZ } no-placement rects
	enemyHpScale: number,
	rewardScale: number,
	bossSpeedScale: number,
	notes: string,
}

local BOARD_HALF = 80
local PATH_WIDTH = 8
local HILL_SIZE = 12
local HILL_HEIGHT = 4

local Layouts: { [string]: Layout } = {
	single = {
		id = "single",
		displayName = "Serpentine Village Road",
		difficulty = "Beginner",
		branches = {
			{ { -76, -48 }, { 44, -48 }, { 44, -16 }, { -44, -16 }, { -44, 16 }, { 44, 16 }, { 44, 48 }, { 76, 48 } },
		},
		hills = { { -24, -32 }, { 24, -32 }, { -24, 32 }, { 24, 32 } },
		blocked = {},
		enemyHpScale = 1.0,
		rewardScale = 1.0,
		bossSpeedScale = 1.0,
		notes = "Inside-corner spots see two lanes; hills sit between lanes so a hill sniper covers two passes.",
	},
	dual = {
		id = "dual",
		displayName = "Twin Gates",
		difficulty = "Intermediate",
		branches = {
			{ { -76, -52 }, { -28, -52 }, { -28, -16 }, { 16, -16 }, { 16, 0 }, { 76, 0 } },
			{ { -76, 52 }, { -28, 52 }, { -28, 16 }, { 16, 16 }, { 16, 0 }, { 76, 0 } },
		},
		hills = { { -52, -36 }, { -8, -36 }, { -52, 36 }, { -8, 36 }, { 36, -20 }, { 36, 20 } },
		blocked = {},
		enemyHpScale = 0.95,
		rewardScale = 1.15,
		bossSpeedScale = 0.7,
		notes = "Waves split evenly across branches (boss + escort take one branch, alternating). Merge lane x=16..76 is the shared choke; over-investing there starves both entries.",
	},
	loop = {
		id = "loop",
		displayName = "Spiral Shrine",
		difficulty = "Intermediate",
		branches = {
			{ { -76, 0 }, { -62, 0 }, { -62, -40 }, { 46, -40 }, { 46, 40 }, { -34, 40 }, { -34, -24 }, { 28, -24 }, { 28, 24 }, { -6, 24 }, { -6, 0 } },
		},
		hills = { { 0, -56 }, { 60, 0 }, { -52, 24 }, { 8, 8 } },
		blocked = {},
		enemyHpScale = 1.05,
		rewardScale = 1.1,
		bossSpeedScale = 1.0,
		notes = "Long path, so HP scale up slightly. Centre hill (8,8) is the premium spot: it sees the inner ring twice. Base near centre reads as 'defend the shrine'.",
	},
	maze = {
		id = "maze",
		displayName = "Hedge Labyrinth",
		difficulty = "Advanced",
		branches = {
			{ { -76, -48 }, { -60, -48 }, { -60, 32 }, { -30, 32 }, { -30, -32 }, { 0, -32 }, { 0, 32 }, { 30, 32 }, { 30, -32 }, { 60, -32 }, { 60, 48 }, { 76, 48 } },
		},
		hills = { { -45, -60 }, { -15, 48 }, { 15, -48 }, { 45, 56 } },
		blocked = {
			{ -48, -40, -42, 20 },
			{ -18, -20, -12, 20 },
			{ 12, -20, 18, 20 },
			{ 42, -20, 48, 40 },
		},
		enemyHpScale = 1.1,
		rewardScale = 1.2,
		bossSpeedScale = 1.0,
		notes = "Walls between lanes remove the open-field spots; placement pockets at lane ends are the puzzle. Hills are pushed to the rim on purpose: hill snipers are weaker here, ground AoE/chain stronger.",
	},
	crossing = {
		id = "crossing",
		displayName = "Hourglass Crossing",
		difficulty = "Advanced",
		branches = {
			{ { -76, -52 }, { -44, -52 }, { -44, 20 }, { 12, 20 }, { 12, -20 }, { 44, -20 }, { 44, 0 }, { 76, 0 } },
			{ { -76, 52 }, { -44, 52 }, { -44, -20 }, { 12, -20 }, { 12, 20 }, { 44, 20 }, { 44, 0 }, { 76, 0 } },
		},
		hills = { { -68, -36 }, { -16, 36 }, { -68, 36 }, { -16, -36 }, { 60, 20 }, { 60, -20 } },
		blocked = {},
		enemyHpScale = 0.95,
		rewardScale = 1.18,
		bossSpeedScale = 0.85,
		notes = "Braided branches cross at the centre: a unit at the braid sees both branches, but the entries are far apart so entry defence cannot be shared. Boss branch alternates by wave (engine).",
	},
}

export type Theme = {
	id: string,
	displayName: string,
	ground: string, -- hex
	path: string,
	pathEdge: string,
	hill: string,
	accent: string,
	propA: string,
	propB: string,
	groundMaterial: string, -- Enum.Material name
	pathMaterial: string,
	clockTime: number,
	fogColor: string,
	fogEnd: number,
	propKinds: { string }, -- built by buildProp below
	notes: string,
}

-- Palette rule: path vs ground value gap is large in every theme
-- (light path on mid ground, or dark path on pale ground). Enemy
-- silhouettes are dark/desaturated, units saturated: neither may
-- match the path colour or they vanish on it.
local Themes: { [string]: Theme } = {
	village = {
		id = "village", displayName = "Lantern Village",
		ground = "#7FA653", path = "#D9C7A7", pathEdge = "#A98F63",
		hill = "#8A7B5C", accent = "#C8553D", propA = "#5B3A29", propB = "#3E6B35",
		groundMaterial = "Grass", pathMaterial = "Sand",
		clockTime = 14.5, fogColor = "#CFE4F2", fogEnd = 600,
		propKinds = { "tree", "house", "lantern", "fence" },
		notes = "Warm daylight, red accents echo shrine units but never the path. Houses on blocked pads only.",
	},
	volcano = {
		id = "volcano", displayName = "Ember Caldera",
		ground = "#3A3230", path = "#8C7A6B", pathEdge = "#E8873A",
		hill = "#4A3B36", accent = "#E8873A", propA = "#241E1C", propB = "#C8553D",
		groundMaterial = "Slate", pathMaterial = "Cobblestone",
		clockTime = 17.8, fogColor = "#5A3428", fogEnd = 380,
		propKinds = { "rock", "crystal", "deadTree", "lantern" },
		notes = "Dark ground makes the pale path and ember edge-lines glow. Lava is decoration on blocked pads, never under placeable ground (players read it as damage).",
	},
	snow = {
		id = "snow", displayName = "Frost Academy Grounds",
		ground = "#DCE9F2", path = "#7A8CA3", pathEdge = "#F2F7FB",
		hill = "#B9CCDD", accent = "#7FC8BC", propA = "#274156", propB = "#FFFFFF",
		groundMaterial = "Snow", pathMaterial = "Slate",
		clockTime = 10.5, fogColor = "#E8F1F8", fogEnd = 450,
		propKinds = { "pine", "rock", "lantern", "snowman" },
		notes = "Inverted values: dark path on pale ground. White-haired units (Luma/Bellkeeper) need their dark clothing to read here — check the roster against this theme, not just village.",
	},
	sky = {
		id = "sky", displayName = "Sky Islands",
		ground = "#8FCB9B", path = "#F2E8CF", pathEdge = "#D9A441",
		hill = "#A98F63", accent = "#7FC8BC", propA = "#FFFFFF", propB = "#3E6B8C",
		groundMaterial = "Grass", pathMaterial = "Sand",
		clockTime = 12.0, fogColor = "#BFE3F2", fogEnd = 800,
		propKinds = { "cloud", "tree", "crystal", "lantern" },
		notes = "Floating island: underside cone + drifting clouds below board level. Edge of board is void (no ground slab beyond 160), so placement bounds and visuals agree.",
	},
	sakura = {
		id = "sakura", displayName = "Sakura Dusk Shrine",
		ground = "#4A3B5C", path = "#E8D8E8", pathEdge = "#E86AA8",
		hill = "#5C4A6E", accent = "#E86AA8", propA = "#3A2E4A", propB = "#F2B8D0",
		groundMaterial = "Grass", pathMaterial = "Cobblestone",
		clockTime = 18.2, fogColor = "#8A6AA8", fogEnd = 420,
		propKinds = { "tree", "lantern", "fence", "crystal" },
		notes = "Dusk violet ground, pale path: dark enemy silhouettes and saturated units both read; pink is accent/edge only, never the path fill (units with pink hair, Beni, must not vanish). Tree canopies take propB pink.",
	},
}

-- ---------------------------------------------------------------- helpers

local function hexColor(hex: string): Color3
	return Color3.fromHex(hex)
end

local function material(name: string): Enum.Material
	local ok, mat = pcall(function()
		return (Enum.Material :: any)[name]
	end)
	if ok and typeof(mat) == "EnumItem" then
		return mat
	end
	return Enum.Material.SmoothPlastic
end

local function makePart(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	mat: Enum.Material
): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = mat
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	-- CanQuery stays true: the placement raycast must hit ground/hill
	-- and be blocked by path/props. Set false only on pure VFX parts.
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

local function branchLength(branch: { { number } }): number
	local total = 0
	for i = 2, #branch do
		local dx = branch[i][1] - branch[i - 1][1]
		local dz = branch[i][2] - branch[i - 1][2]
		total += math.sqrt(dx * dx + dz * dz)
	end
	return total
end

local function distanceToBranch(x: number, z: number, branch: { { number } }): number
	local best = math.huge
	for i = 2, #branch do
		local ax, az = branch[i - 1][1], branch[i - 1][2]
		local bx, bz = branch[i][1], branch[i][2]
		local dx, dz = bx - ax, bz - az
		local len2 = dx * dx + dz * dz
		local t = if len2 == 0 then 0 else math.clamp(((x - ax) * dx + (z - az) * dz) / len2, 0, 1)
		local px, pz = ax + t * dx, az + t * dz
		best = math.min(best, math.sqrt((x - px) ^ 2 + (z - pz) ^ 2))
	end
	return best
end

local function distanceToPath(x: number, z: number, layout: Layout): number
	local best = math.huge
	for _, branch in layout.branches do
		best = math.min(best, distanceToBranch(x, z, branch))
	end
	return best
end

-- Fraction of total path length within `range` studs of a point.
-- Sampled every 2 studs; use it to rate spots and to prove no single
-- spot covers the whole map (check_td_maps.py does the same maths).
local function coverageAt(layout: Layout, x: number, z: number, range: number): number
	local inside, total = 0, 0
	for _, branch in layout.branches do
		for i = 2, #branch do
			local ax, az = branch[i - 1][1], branch[i - 1][2]
			local bx, bz = branch[i][1], branch[i][2]
			local segLen = math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2)
			local steps = math.max(1, math.floor(segLen / 2))
			for s = 0, steps - 1 do
				local t = s / steps
				local px, pz = ax + (bx - ax) * t, az + (bz - az) * t
				total += 1
				if math.sqrt((px - x) ^ 2 + (pz - z) ^ 2) <= range then
					inside += 1
				end
			end
		end
	end
	return if total == 0 then 0 else inside / total
end

-- ------------------------------------------------------------------- props
-- Every prop is primitives with a footprint pad (no TdPlaceable), so a
-- prop can never share a tile with a unit. Seeded placement below
-- keeps props >= 10 studs from the path centreline and off hills.

local function buildProp(kind: string, theme: Theme, rng: Random): Model
	local model = Instance.new("Model")
	model.Name = "Prop_" .. kind
	local pad = makePart(model, "Pad", Vector3.new(6, 0.3, 6), CFrame.new(0, 0.15, 0),
		hexColor(theme.hill), material(theme.pathMaterial))
	pad.CanQuery = true
	local scale = rng:NextNumber(0.85, 1.25)
	if kind == "tree" or kind == "pine" or kind == "deadTree" then
		local trunkColor = if kind == "deadTree" then hexColor(theme.propA) else hexColor("#5B3A29")
		-- Cylinder axis is X: size X is the height, rotate Z 90 to stand it up.
		local trunk = makePart(model, "Trunk", Vector3.new(4, 0.9, 0.9) * scale,
			CFrame.new(0, 2 * scale, 0), trunkColor, Enum.Material.Wood)
		trunk.Shape = Enum.PartType.Cylinder
		trunk.CFrame = CFrame.new(0, 2 * scale, 0) * CFrame.Angles(0, 0, math.rad(90))
		if kind == "tree" then
			for _, offset in { Vector3.new(0, 5.4, 0), Vector3.new(1.2, 4.4, 0.4), Vector3.new(-1.1, 4.6, -0.3) } do
				local ball = makePart(model, "Canopy", Vector3.new(3.6, 3.2, 3.6) * scale,
					CFrame.new(offset * scale), hexColor(theme.propB), Enum.Material.Grass)
				ball.Shape = Enum.PartType.Ball
			end
		elseif kind == "pine" then
			for i, y in { 3.6, 5.0, 6.4 } do
				local cone = makePart(model, "PineTier", Vector3.new(4.4 - i, 2.2, 4.4 - i) * scale,
					CFrame.new(0, y * scale, 0), hexColor(theme.propA), Enum.Material.Grass)
				cone.Shape = Enum.PartType.Ball
				local snow = makePart(model, "SnowCap", Vector3.new(4.0 - i, 0.5, 4.0 - i) * scale,
					CFrame.new(0, (y + 0.9) * scale, 0), hexColor(theme.propB), Enum.Material.Snow)
				snow.Shape = Enum.PartType.Ball
			end
		end
	elseif kind == "house" then
		makePart(model, "Walls", Vector3.new(5, 3.4, 4.4), CFrame.new(0, 1.7, 0),
			hexColor("#E8DCC3"), Enum.Material.WoodPlanks)
		local roof = Instance.new("WedgePart")
		roof.Name = "Roof"
		roof.Size = Vector3.new(5.8, 2.0, 5.2)
		roof.CFrame = CFrame.new(0, 4.4, 0) * CFrame.Angles(0, math.rad(90), 0)
		roof.Color = hexColor(theme.accent)
		roof.Material = Enum.Material.Slate
		roof.Anchored = true
		roof.CanCollide = false
		roof.Parent = model
	elseif kind == "lantern" then
		makePart(model, "Pole", Vector3.new(0.35, 4.6, 0.35), CFrame.new(0, 2.3, 0),
			hexColor(theme.propA), Enum.Material.Wood)
		local lamp = makePart(model, "Lamp", Vector3.new(1.1, 1.3, 1.1), CFrame.new(0, 5.0, 0),
			hexColor(theme.accent), Enum.Material.Neon)
		lamp.CanQuery = false
		local light = Instance.new("PointLight")
		light.Color = hexColor(theme.accent)
		light.Range = 14
		light.Brightness = 0.6
		light.Parent = lamp
	elseif kind == "rock" then
		local rock = makePart(model, "Rock", Vector3.new(3.4, 2.2, 2.8) * scale,
			CFrame.new(0, 0.9 * scale, 0) * CFrame.Angles(0, rng:NextNumber(0, 3.14), 0),
			hexColor(theme.propA), Enum.Material.Rock)
		rock.Shape = Enum.PartType.Ball
	elseif kind == "crystal" then
		for i = 1, 3 do
			local shard = Instance.new("WedgePart")
			shard.Name = "Shard"
			shard.Size = Vector3.new(0.9, 2.6 + i * 0.7, 0.9) * scale
			shard.CFrame = CFrame.new((i - 2) * 0.9, (1.3 + i * 0.35) * scale, 0)
				* CFrame.Angles(math.rad((i - 2) * 14), 0, math.rad((2 - i) * 10))
			shard.Color = hexColor(theme.accent)
			shard.Material = Enum.Material.Neon
			shard.Anchored = true
			shard.CanCollide = false
			shard.Parent = model
		end
	elseif kind == "cloud" then
		for _, offset in { Vector3.new(0, 0, 0), Vector3.new(2.2, -0.3, 0.5), Vector3.new(-2.1, -0.4, -0.4) } do
			local puff = makePart(model, "Puff", Vector3.new(4.4, 1.8, 3.4) * scale,
				CFrame.new(offset * scale), hexColor(theme.propA), Enum.Material.SmoothPlastic)
			puff.Shape = Enum.PartType.Ball
			puff.Transparency = 0.25
			puff.CanQuery = false
		end
	elseif kind == "fence" then
		for i = -2, 2 do
			makePart(model, "Post", Vector3.new(0.3, 1.6, 0.3), CFrame.new(i * 1.2, 0.8, 0),
				hexColor(theme.propA), Enum.Material.Wood)
		end
		makePart(model, "Rail", Vector3.new(5.6, 0.25, 0.2), CFrame.new(0, 1.25, 0),
			hexColor(theme.propA), Enum.Material.Wood)
	elseif kind == "snowman" then
		local body = makePart(model, "Body", Vector3.new(2.2, 2.2, 2.2), CFrame.new(0, 1.1, 0),
			hexColor(theme.propB), Enum.Material.Snow)
		body.Shape = Enum.PartType.Ball
		local head = makePart(model, "Head", Vector3.new(1.4, 1.4, 1.4), CFrame.new(0, 2.8, 0),
			hexColor(theme.propB), Enum.Material.Snow)
		head.Shape = Enum.PartType.Ball
	end
	return model
end

-- ------------------------------------------------------------------- build

export type BuiltMap = {
	model: Model,
	layout: Layout,
	theme: Theme,
	branches: { { Vector3 } }, -- world-space waypoints, y = 0
	spawnPoints: { Vector3 },
	basePoint: Vector3,
	pathLengths: { number },
}

local function build(layoutId: string, themeId: string, origin: Vector3, seed: number): BuiltMap
	local layout = Layouts[layoutId]
	local theme = Themes[themeId]
	assert(layout, "unknown layout: " .. layoutId)
	assert(theme, "unknown theme: " .. themeId)
	local rng = Random.new(seed)

	local model = Instance.new("Model")
	model.Name = "TdMap_" .. layoutId .. "_" .. themeId

	-- Ground: one slab, top at origin.Y. Attribute is the contract.
	local ground = makePart(model, "Ground",
		Vector3.new(BOARD_HALF * 2, 1, BOARD_HALF * 2),
		CFrame.new(origin + Vector3.new(0, -0.5, 0)),
		hexColor(theme.ground), material(theme.groundMaterial))
	ground:SetAttribute("TdPlaceable", "Ground")

	if themeId == "sky" then
		-- Island underside: inverted wedge cone under the slab.
		local under = Instance.new("WedgePart")
		under.Name = "IslandUnderside"
		under.Size = Vector3.new(BOARD_HALF * 1.7, 36, BOARD_HALF * 1.7)
		under.CFrame = CFrame.new(origin + Vector3.new(0, -19, 0)) * CFrame.Angles(0, 0, math.rad(180))
		under.Color = hexColor(theme.hill)
		under.Material = Enum.Material.Rock
		under.Anchored = true
		under.CanCollide = false
		under.CanQuery = false
		under.Parent = model
	end

	-- Path segments + corner discs + edge lines.
	local branches: { { Vector3 } } = {}
	local pathLengths: { number } = {}
	local spawnPoints: { Vector3 } = {}
	local basePoint = origin
	for branchIndex, branch in layout.branches do
		local waypoints: { Vector3 } = {}
		for _, point in branch do
			table.insert(waypoints, origin + Vector3.new(point[1], 0, point[2]))
		end
		table.insert(branches, waypoints)
		table.insert(pathLengths, branchLength(branch))
		table.insert(spawnPoints, waypoints[1])
		basePoint = waypoints[#waypoints]
		for i = 2, #branch do
			local a, b = branch[i - 1], branch[i]
			local mid = origin + Vector3.new((a[1] + b[1]) / 2, 0.12, (a[2] + b[2]) / 2)
			local dx, dz = b[1] - a[1], b[2] - a[2]
			local len = math.sqrt(dx * dx + dz * dz)
			local yaw = math.atan2(-dz, dx)
			-- Length + PATH_WIDTH so corners overlap instead of gapping.
			makePart(model, "Path", Vector3.new(len + PATH_WIDTH, 0.24, PATH_WIDTH),
				CFrame.new(mid) * CFrame.Angles(0, yaw, 0),
				hexColor(theme.path), material(theme.pathMaterial))
			for _, side in { -1, 1 } do
				local edgeOffset = Vector3.new(-dz / len, 0, dx / len) * (PATH_WIDTH / 2 - 0.3) * side
				local edge = makePart(model, "PathEdge", Vector3.new(len, 0.3, 0.6),
					CFrame.new(mid + edgeOffset + Vector3.new(0, 0.03, 0)) * CFrame.Angles(0, yaw, 0),
					hexColor(theme.pathEdge), Enum.Material.SmoothPlastic)
				edge.CanQuery = false
			end
		end
		-- Spawn portal: two pillars + lintel + neon veil (visual only).
		local spawn = waypoints[1]
		local dir = (waypoints[2] - waypoints[1]).Unit
		local side = Vector3.new(-dir.Z, 0, dir.X)
		for _, s in { -1, 1 } do
			makePart(model, "PortalPillar", Vector3.new(1.4, 9, 1.4),
				CFrame.new(spawn + side * 5 * s + Vector3.new(0, 4.5, 0)),
				hexColor(theme.hill), Enum.Material.Slate)
		end
		local lintel = makePart(model, "PortalLintel", Vector3.new(1.4, 1.4, 11.4),
			CFrame.lookAt(spawn + Vector3.new(0, 9.4, 0), spawn + side + Vector3.new(0, 9.4, 0)),
			hexColor(theme.accent), Enum.Material.SmoothPlastic)
		lintel.CanQuery = false
		local veil = makePart(model, "PortalVeil", Vector3.new(0.3, 8.6, 9),
			CFrame.lookAt(spawn + Vector3.new(0, 4.3, 0), spawn + dir + Vector3.new(0, 4.3, 0)),
			hexColor(theme.accent), Enum.Material.Neon)
		veil.Transparency = 0.45
		veil.CanQuery = false
		_ = branchIndex
	end

	-- Base: platform + floating crystal at the final waypoint.
	makePart(model, "BasePlatform", Vector3.new(12, 0.6, 12),
		CFrame.new(basePoint + Vector3.new(0, 0.3, 0)),
		hexColor(theme.hill), Enum.Material.Slate)
	local crystal = Instance.new("WedgePart")
	crystal.Name = "BaseCrystal"
	crystal.Size = Vector3.new(2.4, 6, 2.4)
	crystal.CFrame = CFrame.new(basePoint + Vector3.new(0, 5, 0)) * CFrame.Angles(0, math.rad(45), 0)
	crystal.Color = hexColor(theme.accent)
	crystal.Material = Enum.Material.Neon
	crystal.Anchored = true
	crystal.CanCollide = false
	crystal.CanQuery = false
	crystal.Parent = model

	-- Hills: the only "Hill" placement surfaces.
	for _, hill in layout.hills do
		local centre = origin + Vector3.new(hill[1], 0, hill[2])
		local platform = makePart(model, "Hill",
			Vector3.new(HILL_SIZE, HILL_HEIGHT, HILL_SIZE),
			CFrame.new(centre + Vector3.new(0, HILL_HEIGHT / 2, 0)),
			hexColor(theme.hill), Enum.Material.Rock)
		platform:SetAttribute("TdPlaceable", "Hill")
		local trim = makePart(model, "HillTrim",
			Vector3.new(HILL_SIZE + 0.6, 0.4, HILL_SIZE + 0.6),
			CFrame.new(centre + Vector3.new(0, HILL_HEIGHT - 0.2, 0)),
			hexColor(theme.accent), Enum.Material.SmoothPlastic)
		trim.CanQuery = false -- clicks must land on the platform top
	end

	-- Blocked rects: wall/pad with no attribute (maze lanes, decor).
	for _, rect in layout.blocked do
		local sizeX, sizeZ = rect[3] - rect[1], rect[4] - rect[2]
		local centre = origin + Vector3.new((rect[1] + rect[3]) / 2, 0, (rect[2] + rect[4]) / 2)
		makePart(model, "BlockedWall", Vector3.new(sizeX, 5, sizeZ),
			CFrame.new(centre + Vector3.new(0, 2.5, 0)),
			hexColor(theme.propB), material(theme.groundMaterial))
	end

	-- Seeded props on a jittered grid, clear of path/hills/blocked.
	local propCount = 0
	for gx = -72, 72, 12 do
		for gz = -72, 72, 12 do
			if propCount >= 56 then
				break
			end
			local x = gx + rng:NextNumber(-3, 3)
			local z = gz + rng:NextNumber(-3, 3)
			if distanceToPath(x, z, layout) < 11 then
				continue
			end
			local clear = true
			for _, hill in layout.hills do
				if math.abs(x - hill[1]) < 10 and math.abs(z - hill[2]) < 10 then
					clear = false
				end
			end
			for _, rect in layout.blocked do
				if x > rect[1] - 5 and x < rect[3] + 5 and z > rect[2] - 5 and z < rect[4] + 5 then
					clear = false
				end
			end
			if not clear or rng:NextNumber() < 0.35 then
				continue
			end
			local kind = theme.propKinds[rng:NextInteger(1, #theme.propKinds)]
			local prop = buildProp(kind, theme, rng)
			local y = if kind == "cloud" then rng:NextNumber(-14, -6) else 0
			prop:PivotTo(CFrame.new(origin + Vector3.new(x, y, z))
				* CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
			prop.Parent = model
			propCount += 1
		end
	end

	-- Lighting is the caller's job (one map active at a time); expose
	-- the theme values instead of mutating global Lighting here.
	return {
		model = model,
		layout = layout,
		theme = theme,
		branches = branches,
		spawnPoints = spawnPoints,
		basePoint = basePoint,
		pathLengths = pathLengths,
	}
end

return {
	Layouts = Layouts,
	Themes = Themes,
	build = build,
	branchLength = branchLength,
	distanceToPath = distanceToPath,
	coverageAt = coverageAt,
	Constants = {
		BOARD_HALF = BOARD_HALF,
		PATH_WIDTH = PATH_WIDTH,
		HILL_SIZE = HILL_SIZE,
		HILL_HEIGHT = HILL_HEIGHT,
	},
}
