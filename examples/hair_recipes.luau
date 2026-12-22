--!strict
--[[
	hair_recipes.luau — layered-strand R6 anime hair from primitives (v3).

	WHY v3: v2 strands were still pitched WedgeParts — front silhouette
	a rectangle with a diagonal bottom, cap a flat Block. Proof sheet
	read as chopped slabs. v3 Lock/Spike/Cap expand to CornerWedgeParts
	(true point front AND side); see piecesOf. STOP: never author fringe
	as Wedge/Block (bob blunt excepted) or a cap as Block — the checker
	gates fringe taper and shape vocabulary, not taste.

	WHY v2 (user playtest verdict: "hair especially bad"): v1 was 9-14
	big slabs per style — one flat cap block, 3 fringe wedges, one back
	sheet. From the front a WedgePart is a RECTANGLE, so v1 read as
	helmet + boxes, not hair. Anime hair reads through four things v1
	lacked, and every v2 recipe is built from them:

	1. STRANDS, not slabs. Fringe = 5 separate pointed strands at
	   staggered lengths/rolls (zigzag bottom edge, gaps of forehead
	   showing). Back/side hair = overlapping strand columns of varied
	   length over a darker under-sheet. No single flat bottom edge
	   anywhere except bob (where blunt is the style, and even there
	   grooves + a segmented band break it).
	2. LAYERS with depth. Stepped cap (Shade core wider+lower, Base cap
	   narrower+higher) so a dark cel outline rims the silhouette;
	   under-layer strands in Shade/Deep sit behind/inside Base strands.
	3. CEL ROLES, derived not picked: Base / Shade / Deep / Highlight /
	   Tip / Accent (see celPalette). Highlight = broken shine segments
	   following the flow (never one straight bar); Deep = fringe shadow
	   strip on the forehead + inner/nape strands; Tip = gradient ends.
	4. QUALITY TIERS by Layer field: "low" = layer 1 only (mass enemies,
	   ~11-14 parts), "td" = layers 1+2 (placed units, ~22-30 parts,
	   the default), "hero" = all layers (~28-38, cards/bosses/showcase).
	   Only layer 1 casts shadows; strands/details are shadow-free, so
	   the part increase is draw calls, not shadow-map cost. If a unit
	   must be cheaper, drop a tier — never delete strands from "td",
	   that is exactly the v1 failure.

	Coordinate frame: origin = Head center, Head = 1.2 cube
	(top y=+0.6, sides x=+-0.6, face front z=-0.6). Rotations degrees
	(x=pitch: + tips top backward, y=yaw, z=roll). Mirror=true spawns
	both sides (x/yaw/roll negated). Fringe strand bottoms stagger
	between y=+0.16 and +0.34 — points may touch the brow line
	(y~+0.14) but never cover the eyes (eye top ~y=+0.02 on the decal).

	Proof, not promises: examples/render_r6_proof.py renders every style
	front/side/back from THIS table (true WedgePart/Block/Ball
	projection, cel roles, face + R6 body) and writes measured metrics
	(width, height, fringe zigzag, role coverage, overlap graph).
	check_r6_recipes.py gates those metrics. Judge the render sheet,
	then Studio — in that order.

	Usage:
		local Hair = require(path.to.hair_recipes)
		local hair = Hair.build(unit.Head, "twin_tails", {
			Base = Color3.fromHex("E86AA8"),
			Accent = Color3.fromHex("C22E4A"),
		}, "td") -- quality optional, default "td"
		hair.Parent = unit
]]

export type HairColors = {
	Base: Color3,
	Shade: Color3?, -- default: celPalette derivation
	Deep: Color3?,
	Highlight: Color3?,
	Tip: Color3?,
	Accent: Color3?, -- ties/bands; default Base
}

type PartSpec = {
	Name: string,
	Shape: string, -- "Lock"|"Spike"|"Cap" (CornerWedge) | "Block"|"Wedge"|"Ball"|"Cylinder"
	Size: Vector3,
	Offset: Vector3, -- from Head center
	Rotation: Vector3, -- degrees
	Role: string, -- Base|Shade|Deep|Highlight|Tip|Accent
	Mirror: boolean,
	Layer: number, -- 1 core silhouette, 2 strands, 3 detail
}

local function p(
	name: string,
	shape: string,
	sx: number, sy: number, sz: number,
	x: number, y: number, z: number,
	rx: number, ry: number, rz: number,
	role: string?,
	mirror: boolean?,
	layer: number?
): PartSpec
	return {
		Name = name,
		Shape = shape,
		Size = Vector3.new(sx, sy, sz),
		Offset = Vector3.new(x, y, z),
		Rotation = Vector3.new(rx, ry, rz),
		Role = role or "Base",
		Mirror = mirror or false,
		Layer = layer or 2,
	}
end

-- Cel palette derivation: one Base (+ optional Accent) in, six roles
-- out. Shadows shift hue toward blue/violet (+0.03) and saturate;
-- highlight desaturates and lifts value; Tip blends toward Accent so
-- gradient ends tie hair to the outfit trim. render_r6_proof.py
-- mirrors these exact formulas — change both or neither.
local function celPalette(base: Color3, accent: Color3?): { [string]: Color3 }
	local h, s, v = base:ToHSV()
	local function hsv(hh: number, ss: number, vv: number): Color3
		return Color3.fromHSV(hh % 1, math.clamp(ss, 0, 1), math.clamp(vv, 0, 1))
	end
	local acc = accent or base
	return {
		Base = base,
		Shade = hsv(h + 0.03, s * 1.10, v * 0.72),
		Deep = hsv(h + 0.05, s * 1.15, v * 0.48),
		Highlight = hsv(h - 0.015, s * 0.62, math.min(1, v * 1.28 + 0.10)),
		Tip = base:Lerp(acc, 0.38),
		Accent = acc,
	}
end

local RECIPES: { [string]: { PartSpec } } = {

	-- SPIKY (shonen protagonist): stepped cap, 5-strand fringe, hero
	-- spike leaning over the fringe, crown spikes in two depths.
	spiky = {
		p("Cap", "Cap", 1.34, 0.68, 1.34, 0, 0.52, 0.07, 0, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.06, 0.15, 0.06, 0, 0.31, -0.61, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Lock", 0.34, 0.68, 0.3, 0, 0.46, -0.6, 8, 0, 0, "Base", false, 1),
		p("FringeInner", "Lock", 0.32, 0.62, 0.28, 0.34, 0.47, -0.58, 4, 0, -16, "Base", true, 1),
		p("FringeOuter", "Lock", 0.3, 0.52, 0.28, 0.6, 0.43, -0.5, 0, 0, -32, "Shade", true, 2),
		p("FringeGroove", "Block", 0.05, 0.48, 0.05, 0.17, 0.45, -0.71, 18, 0, -7, "Deep", true, 2),
		p("Sideburn", "Lock", 0.22, 0.58, 0.34, 0.67, 0.04, -0.36, 6, 0, -8, "Shade", true, 2),
		p("HeroSpike", "Spike", 0.42, 1.16, 0.42, -0.1, 0.98, -0.18, -28, -22, 14, "Base", false, 1),
		p("HeroTip", "Spike", 0.26, 0.5, 0.26, -0.34, 1.42, -0.4, -42, -22, 22, "Tip", false, 2),
		p("CrownSpike", "Spike", 0.44, 1.06, 0.44, 0.46, 0.92, 0.08, 6, 26, -38, "Base", true, 1),
		p("CrownInner", "Spike", 0.33, 0.88, 0.33, 0.2, 1, -0.06, -14, 20, -18, "Base", true, 2),
		p("CrownTip", "Spike", 0.25, 0.46, 0.25, 0.72, 1.3, 0.12, 8, 26, -46, "Tip", true, 2),
		p("BackSpike", "Spike", 0.44, 0.92, 0.44, 0.38, 0.87, 0.46, 40, 24, -20, "Shade", true, 1),
		p("BackCenter", "Lock", 0.48, 0.95, 0.44, 0, 0.91, 0.52, 44, 0, 0, "Shade", false, 1),
		p("SideSpike", "Spike", 0.32, 0.74, 0.4, 0.74, 0.4, 0.04, 0, 0, -60, "Shade", true, 2),
		p("NapeStrand", "Lock", 0.3, 0.56, 0.26, 0.34, 0.08, 0.62, 24, 0, -10, "Deep", true, 2),
		p("ShineA", "Block", 0.36, 0.07, 0.06, -0.24, 0.76, -0.5, 24, 0, 20, "Highlight", false, 2),
		p("ShineB", "Block", 0.22, 0.06, 0.06, 0.3, 0.82, -0.44, 24, 0, -26, "Highlight", false, 3),
	},

	-- LONG STRAIGHT (elegant caster/healer): strand columns over a Deep
	-- under-sheet, double side locks (Base outer, Shade inner), pointed
	-- staggered hem. Sheet bottom ~y=-1.85 (waist); longer clips torso.
	long_straight = {
		p("Cap", "Cap", 1.34, 0.68, 1.34, 0, 0.52, 0.07, 0, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.06, 0.15, 0.06, 0, 0.32, -0.61, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Lock", 0.32, 0.62, 0.28, 0, 0.47, -0.6, 6, 0, 0, "Base", false, 1),
		p("FringeInner", "Lock", 0.3, 0.56, 0.28, 0.33, 0.48, -0.58, 3, 0, -13, "Base", true, 1),
		p("FringeOuter", "Lock", 0.28, 0.5, 0.26, 0.58, 0.44, -0.5, 0, 0, -27, "Shade", true, 2),
		p("FringeGroove", "Block", 0.05, 0.48, 0.05, 0.17, 0.45, -0.71, 18, 0, -7, "Deep", true, 2),
		p("SideLock", "Block", 0.3, 1.5, 0.44, 0.7, -0.4, -0.28, 0, 0, 3, "Base", true, 1),
		p("SideLockInner", "Block", 0.2, 1.28, 0.3, 0.6, -0.34, -0.44, 0, 0, 2, "Shade", true, 2),
		p("SideLockTip", "Lock", 0.28, 0.44, 0.4, 0.74, -1.28, -0.28, 0, 0, 3, "Tip", true, 2),
		p("BackUnder", "Block", 1.32, 1.9, 0.26, 0, -0.45, 0.7, 3, 0, 0, "Deep", false, 1),
		p("BackStrand", "Block", 0.4, 1.78, 0.24, 0.44, -0.4, 0.58, 3, 0, 2, "Shade", true, 1),
		p("BackStrandCenter", "Block", 0.42, 1.9, 0.24, 0, -0.46, 0.56, 3, 0, 0, "Base", false, 2),
		p("BackTip", "Lock", 0.36, 0.52, 0.24, 0.46, -1.48, 0.64, 3, 0, 2, "Tip", true, 2),
		p("BackTipCenter", "Wedge", 0.38, 0.58, 0.24, 0, -1.6, 0.62, 183, 0, 0, "Tip", false, 2),
		p("CrownStrand", "Spike", 0.34, 0.62, 0.4, 0.3, 0.78, 0.18, 30, 0, -18, "Base", true, 2),
		p("ShineA", "Block", 0.4, 0.08, 0.06, -0.2, 0.72, -0.52, 22, 0, 14, "Highlight", false, 2),
		p("ShineB", "Block", 0.26, 0.07, 0.06, 0.34, 0.66, -0.54, 22, 0, -18, "Highlight", false, 3),
		p("StrandGroove", "Block", 0.07, 1.7, 0.06, 0.22, -0.5, 0.44, 3, 0, 0, "Deep", true, 3),
	},

	-- TWIN-TAILS (cute/fast): each tail = main column + front strand +
	-- tip, so it twists instead of reading as a cone. Ties are Accent.
	twin_tails = {
		p("Cap", "Cap", 1.34, 0.68, 1.34, 0, 0.52, 0.07, 0, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.06, 0.15, 0.06, 0, 0.32, -0.61, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Lock", 0.32, 0.62, 0.28, 0, 0.47, -0.6, 7, 0, 0, "Base", false, 1),
		p("FringeInner", "Lock", 0.3, 0.55, 0.28, 0.33, 0.48, -0.58, 3, 0, -14, "Base", true, 1),
		p("FringeOuter", "Lock", 0.28, 0.48, 0.26, 0.58, 0.44, -0.5, 0, 0, -28, "Shade", true, 2),
		p("FringeGroove", "Block", 0.05, 0.48, 0.05, 0.17, 0.45, -0.71, 18, 0, -7, "Deep", true, 2),
		p("SideLock", "Lock", 0.24, 0.82, 0.38, 0.68, -0.14, -0.32, 0, 0, 4, "Shade", true, 2),
		p("SideLockTip", "Lock", 0.24, 0.36, 0.36, 0.71, -0.68, -0.32, 0, 0, 4, "Tip", true, 3),
		p("Tie", "Ball", 0.36, 0.36, 0.36, 0.72, 0.64, 0.06, 0, 0, 0, "Accent", true, 1),
		p("TieBow", "Wedge", 0.34, 0.22, 0.14, 0.72, 0.84, -0.16, 0, 20, -24, "Accent", true, 3),
		p("TailTop", "Lock", 0.54, 0.88, 0.48, 0.89, 0.2, 0.14, 12, 0, -24, "Base", true, 1),
		p("TailTopStrand", "Lock", 0.3, 0.78, 0.3, 0.8, 0.16, -0.1, 16, 0, -18, "Highlight", true, 2),
		p("TailMid", "Lock", 0.48, 0.84, 0.42, 1, -0.52, 0.22, 12, 0, -10, "Base", true, 1),
		p("TailMidStrand", "Lock", 0.26, 0.72, 0.26, 0.94, -0.56, 0, 14, 0, -6, "Shade", true, 2),
		p("TailLow", "Lock", 0.35, 0.74, 0.35, 1.01, -1.18, 0.28, 12, 0, 4, "Shade", true, 1),
		p("TailTip", "Lock", 0.26, 0.52, 0.26, 0.97, -1.66, 0.32, 10, 0, 12, "Tip", true, 2),
		p("ShineA", "Block", 0.36, 0.07, 0.06, -0.2, 0.74, -0.52, 22, 0, 16, "Highlight", false, 2),
		p("ShineB", "Block", 0.22, 0.06, 0.06, 0.32, 0.68, -0.54, 22, 0, -20, "Highlight", false, 3),
	},

	-- MESSY (lazy genius/support): 80% of strands sweep one way, 20%
	-- rebel; ahoge is oversized on purpose (invisible at TD otherwise).
	messy = {
		p("Cap", "Cap", 1.36, 0.68, 1.36, -0.05, 0.52, 0.07, 0, 0, 4, "Base", false, 1),
		p("FringeShadow", "Block", 1.06, 0.15, 0.06, -0.04, 0.3, -0.61, 0, 0, 3, "Deep", false, 2),
		p("FringeLong", "Lock", 0.34, 0.72, 0.3, -0.34, 0.5, -0.6, 12, 0, 14, "Base", false, 1),
		p("FringeMid", "Lock", 0.32, 0.58, 0.28, 0.02, 0.48, -0.6, 6, 0, 6, "Base", false, 1),
		p("FringeShort", "Lock", 0.3, 0.46, 0.28, 0.36, 0.5, -0.57, 2, 0, -8, "Base", false, 2),
		p("FringeSide", "Lock", 0.3, 0.54, 0.28, 0.6, 0.43, -0.5, 0, 0, -26, "Shade", false, 2),
		p("FringeRebel", "Lock", 0.26, 0.5, 0.26, -0.62, 0.46, -0.48, 4, 0, 34, "Shade", false, 2),
		p("ClumpA", "Spike", 0.42, 0.86, 0.42, -0.48, 0.9, -0.1, -16, -24, 36, "Base", false, 1),
		p("ClumpB", "Spike", 0.4, 0.78, 0.4, 0.02, 0.98, 0.02, -8, 18, 18, "Base", false, 1),
		p("ClumpC", "Spike", 0.38, 0.68, 0.38, 0.48, 0.86, 0.16, 10, 24, -24, "Shade", false, 1),
		p("ClumpInner", "Spike", 0.3, 0.66, 0.3, -0.2, 0.94, -0.18, -20, 0, 24, "Base", false, 2),
		p("ClumpBack", "Spike", 0.44, 0.68, 0.42, -0.22, 0.82, 0.5, 36, 0, 17, "Shade", false, 1),
		p("SideFlip", "Lock", 0.32, 0.6, 0.38, -0.72, 0.3, 0.02, 0, 0, 50, "Shade", false, 2),
		p("SideFlat", "Block", 0.24, 0.66, 0.72, 0.68, 0.16, 0.12, 0, 0, 0, "Shade", false, 1),
		p("Sideburn", "Lock", 0.2, 0.5, 0.32, 0.67, -0.02, -0.36, 6, 0, -6, "Deep", false, 2),
		p("NapeStrand", "Lock", 0.3, 0.54, 0.26, -0.3, 0.08, 0.62, 24, 0, 12, "Deep", false, 2),
		p("AhogeBase", "Spike", 0.14, 0.56, 0.14, 0.08, 1.1, -0.06, -18, 0, -24, "Tip", false, 3),
		p("AhogeTip", "Spike", 0.12, 0.44, 0.12, 0.35, 1.34, -0.16, -52, 0, -58, "Tip", false, 3),
		p("BackStrand", "Lock", 0.34, 0.72, 0.3, 0.36, 0.3, 0.6, 28, 0, -14, "Shade", true, 2),
		p("SideStrandL", "Lock", 0.26, 0.62, 0.34, -0.7, 0.02, -0.3, 10, 0, 18, "Deep", false, 2),
		p("CrownTip", "Spike", 0.26, 0.46, 0.26, -0.58, 1.18, -0.18, -22, 0, 36, "Tip", false, 3),
		p("ShineA", "Block", 0.32, 0.07, 0.06, -0.3, 0.72, -0.52, 24, 0, 24, "Highlight", false, 2),
	},

	-- PONYTAIL (sporty/archer): swept fringe strands, tail = two strand
	-- columns twisting down the back, Accent tie visible above cap.
	ponytail = {
		p("Cap", "Cap", 1.34, 0.68, 1.38, 0, 0.52, 0.04, 5, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.04, 0.15, 0.06, -0.04, 0.32, -0.61, 0, 0, 4, "Deep", false, 2),
		p("FringeSweepA", "Lock", 0.36, 0.56, 0.28, -0.38, 0.47, -0.58, 6, 0, 18, "Base", false, 1),
		p("FringeSweepB", "Lock", 0.34, 0.5, 0.28, -0.04, 0.49, -0.6, 5, 0, 10, "Base", false, 1),
		p("FringeSweepC", "Lock", 0.32, 0.44, 0.28, 0.3, 0.5, -0.57, 3, 0, 0, "Base", false, 2),
		p("FringeSide", "Lock", 0.3, 0.56, 0.28, 0.59, 0.42, -0.5, 0, 0, -24, "Shade", false, 2),
		p("SideLock", "Lock", 0.24, 0.74, 0.38, -0.68, -0.04, -0.3, 0, 0, 4, "Shade", false, 2),
		p("SideLockTip", "Lock", 0.24, 0.34, 0.36, -0.71, -0.56, -0.3, 0, 0, 4, "Tip", false, 3),
		p("CrownSweep", "Spike", 0.4, 0.7, 0.44, 0, 0.84, 0.34, 42, 0, 0, "Base", false, 1),
		p("Tie", "Ball", 0.38, 0.38, 0.38, 0, 0.78, 0.66, 0, 0, 0, "Accent", false, 1),
		p("TailTop", "Lock", 0.48, 0.84, 0.48, -0.06, 0.4, 0.94, 16, 0, 6, "Base", false, 1),
		p("TailTopStrand", "Lock", 0.3, 0.76, 0.3, 0.16, 0.34, 0.86, 16, 0, -8, "Highlight", false, 2),
		p("TailMid", "Lock", 0.42, 0.86, 0.42, 0.04, -0.3, 1.08, 16, 0, -5, "Base", false, 1),
		p("TailMidStrand", "Lock", 0.27, 0.74, 0.27, -0.16, -0.32, 1, 16, 0, 7, "Shade", false, 2),
		p("TailLow", "Lock", 0.36, 0.8, 0.36, -0.03, -0.98, 1.03, 6, 0, 4, "Shade", false, 1),
		p("TailTip", "Lock", 0.27, 0.56, 0.27, 0.02, -1.56, 0.95, -4, 0, -6, "Tip", false, 2),
		p("CrownStrand", "Spike", 0.32, 0.64, 0.38, 0.3, 0.8, 0.22, 36, 0, -20, "Shade", true, 2),
		p("NapeStrand", "Lock", 0.28, 0.52, 0.24, 0.34, 0.06, 0.6, 22, 0, -10, "Deep", true, 2),
		p("SideburnR", "Lock", 0.2, 0.48, 0.32, 0.67, 0, -0.34, 6, 0, -8, "Deep", false, 2),
		p("ShineA", "Block", 0.38, 0.07, 0.06, -0.18, 0.74, -0.5, 24, 0, 18, "Highlight", false, 2),
		p("ShineB", "Block", 0.22, 0.06, 0.06, 0.34, 0.68, -0.52, 24, 0, -14, "Highlight", false, 3),
	},

	-- BOB / HIME (stoic/shrine/academy): blunt is the style, but grooves
	-- between fringe strands + layered side sheets + segmented hem band
	-- keep it hair, not helmet. Bottom edge dead level at y=-0.50.
	bob = {
		p("Cap", "Cap", 1.38, 0.66, 1.38, 0, 0.52, 0.07, 0, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.1, 0.14, 0.06, 0, 0.27, -0.64, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Block", 0.3, 0.48, 0.22, 0, 0.42, -0.64, 0, 0, 0, "Base", false, 1),
		p("FringeInner", "Block", 0.28, 0.48, 0.22, 0.32, 0.42, -0.63, 0, 0, 0, "Base", true, 1),
		p("FringeOuter", "Block", 0.26, 0.46, 0.22, 0.6, 0.43, -0.58, 0, 14, 0, "Shade", true, 2),
		p("FringeGroove", "Block", 0.05, 0.4, 0.05, 0.17, 0.42, -0.66, 0, 0, 0, "Deep", true, 3),
		p("SideSheet", "Lock", 0.26, 1.06, 1.34, 0.69, -0.04, 0.02, 0, 0, 0, "Base", true, 1),
		p("SideSheetInner", "Block", 0.18, 0.92, 0.5, 0.62, -0.06, -0.4, 0, 0, 0, "Shade", true, 2),
		p("BackLock", "Lock", 0.74, 1.06, 0.26, 0.37, -0.04, 0.69, 0, 0, 0, "Shade", true, 1),
		p("BackStrand", "Lock", 0.38, 0.98, 0.2, 0.4, -0.06, 0.6, 0, 0, 0, "Base", true, 2),
		p("SideGroove", "Block", 0.06, 0.88, 0.06, 0.83, -0.06, -0.3, 0, 0, 0, "Deep", true, 2),
		p("HemStrand", "Lock", 0.3, 0.34, 0.2, 0.38, -0.34, 0.62, 0, 0, 0, "Base", true, 2),
		p("ShineA", "Block", 0.42, 0.08, 0.06, -0.22, 0.7, -0.6, 10, 0, 8, "Highlight", false, 2),
		p("ShineB", "Block", 0.28, 0.07, 0.06, 0.36, 0.64, -0.62, 10, 0, -10, "Highlight", false, 3),
	},

	-- DRILL CURLS (ojou/noble caster): tapered ball stacks with Deep
	-- groove rings between segments so the spiral reads at TD distance.
	drill_curls = {
		p("Cap", "Cap", 1.34, 0.68, 1.34, 0, 0.52, 0.07, 0, 0, 0, "Base", false, 1),
		p("FringeShadow", "Block", 1.06, 0.15, 0.06, 0, 0.32, -0.61, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Lock", 0.32, 0.6, 0.28, 0, 0.47, -0.6, 6, 0, 0, "Base", false, 1),
		p("FringeInner", "Lock", 0.3, 0.54, 0.28, 0.33, 0.48, -0.58, 3, 0, -13, "Base", true, 1),
		p("FringeOuter", "Lock", 0.28, 0.48, 0.26, 0.58, 0.44, -0.5, 0, 0, -27, "Shade", true, 2),
		p("FringeGroove", "Block", 0.05, 0.48, 0.05, 0.17, 0.45, -0.71, 18, 0, -7, "Deep", true, 2),
		p("SideLock", "Lock", 0.24, 0.82, 0.4, 0.68, -0.12, -0.3, 0, 0, 4, "Shade", true, 2),
		p("DrillTop", "Ball", 0.6, 0.58, 0.6, 0.79, 0.36, 0.08, 0, 0, 0, "Base", true, 1),
		p("DrillGrooveA", "Ball", 0.52, 0.2, 0.52, 0.82, 0.1, 0.09, 0, 0, 0, "Deep", true, 2),
		p("DrillMid", "Ball", 0.52, 0.52, 0.52, 0.85, -0.16, 0.1, 0, 0, 0, "Base", true, 1),
		p("DrillGrooveB", "Ball", 0.44, 0.18, 0.44, 0.86, -0.4, 0.11, 0, 0, 0, "Deep", true, 2),
		p("DrillLow", "Ball", 0.43, 0.46, 0.43, 0.87, -0.64, 0.12, 0, 0, 0, "Shade", true, 1),
		p("DrillTip", "Lock", 0.3, 0.54, 0.3, 0.85, -1.12, 0.14, 0, 0, 0, "Tip", true, 1),
		p("Bow", "Wedge", 0.4, 0.24, 0.16, 0.62, 0.76, -0.34, 0, 24, -18, "Accent", true, 2),
		p("BowKnot", "Ball", 0.18, 0.18, 0.18, 0.56, 0.74, -0.4, 0, 0, 0, "Accent", true, 3),
		p("ShineA", "Block", 0.36, 0.07, 0.06, -0.2, 0.74, -0.52, 22, 0, 15, "Highlight", false, 2),
		p("ShineB", "Block", 0.22, 0.06, 0.06, 0.32, 0.68, -0.54, 22, 0, -18, "Highlight", false, 3),
	},

	-- SIDE BRAID (gentle support/gardener): segmented braid over one
	-- shoulder, alternating x = the weave, Highlight strand on top.
	side_braid = {
		p("Cap", "Cap", 1.34, 0.68, 1.36, -0.05, 0.52, 0.07, 0, 0, 3, "Base", false, 1),
		p("FringeShadow", "Block", 1.04, 0.15, 0.06, -0.04, 0.31, -0.61, 0, 0, 4, "Deep", false, 2),
		p("FringeSweepA", "Lock", 0.36, 0.58, 0.28, -0.38, 0.46, -0.58, 7, 0, 16, "Base", false, 1),
		p("FringeSweepB", "Lock", 0.34, 0.52, 0.28, -0.03, 0.48, -0.6, 5, 0, 8, "Base", false, 1),
		p("FringeSweepC", "Lock", 0.32, 0.46, 0.28, 0.31, 0.49, -0.57, 3, 0, -2, "Base", false, 2),
		p("SideLockR", "Lock", 0.26, 0.98, 0.44, 0.68, -0.18, -0.26, 0, 0, -4, "Shade", false, 1),
		p("SideLockTipR", "Lock", 0.26, 0.38, 0.4, 0.72, -0.82, -0.26, 180, 0, -4, "Tip", false, 2),
		p("BackUnder", "Block", 1.26, 1.16, 0.26, 0, -0.24, 0.66, 3, 0, 0, "Deep", false, 1),
		p("BackStrand", "Lock", 0.38, 1.04, 0.22, 0.38, -0.2, 0.56, 3, 0, -2, "Shade", true, 2),
		p("BraidA", "Ball", 0.47, 0.5, 0.47, -0.72, 0.16, -0.28, 0, 0, 0, "Base", false, 1),
		p("BraidB", "Ball", 0.43, 0.46, 0.43, -0.8, -0.3, -0.34, 0, 0, 0, "Shade", false, 1),
		p("BraidC", "Ball", 0.39, 0.42, 0.39, -0.72, -0.74, -0.38, 0, 0, 0, "Base", false, 1),
		p("BraidD", "Ball", 0.34, 0.38, 0.34, -0.8, -1.14, -0.4, 0, 0, 0, "Shade", false, 1),
		p("BraidWeave", "Ball", 0.26, 0.2, 0.26, -0.76, -0.52, -0.52, 0, 0, 0, "Highlight", false, 3),
		p("BraidTie", "Ball", 0.31, 0.25, 0.31, -0.77, -1.44, -0.42, 0, 0, 0, "Accent", false, 1),
		p("BraidTip", "Lock", 0.26, 0.44, 0.26, -0.77, -1.7, -0.42, 0, 0, 0, "Tip", false, 2),
		p("BackCenter", "Lock", 0.4, 1, 0.22, 0, -0.22, 0.54, 3, 0, 0, "Base", false, 2),
		p("SideburnL", "Lock", 0.2, 0.52, 0.32, -0.66, -0.02, -0.38, 8, 0, 8, "Deep", false, 2),
		p("BraidWeaveB", "Ball", 0.24, 0.18, 0.24, -0.76, -0.94, -0.56, 0, 0, 0, "Highlight", false, 2),
		p("ShineA", "Block", 0.36, 0.07, 0.06, -0.24, 0.73, -0.52, 22, 0, 18, "Highlight", false, 2),
	},

	-- WILD MANE (enemy grunt/brute, feral units): jagged strands all
	-- around the head, Deep-heavy, no shine — enemies must not out-groom
	-- the roster. Reads as threat from every angle (backs included).
	wild_mane = {
		p("Cap", "Cap", 1.36, 0.68, 1.36, 0, 0.52, 0.07, 0, 0, 0, "Shade", false, 1),
		p("FringeShadow", "Block", 1.08, 0.18, 0.06, 0, 0.28, -0.62, 0, 0, 0, "Deep", false, 2),
		p("FringeCenter", "Lock", 0.34, 0.76, 0.3, 0, 0.54, -0.6, 14, 0, 0, "Shade", false, 1),
		p("FringeInner", "Lock", 0.32, 0.68, 0.28, 0.35, 0.55, -0.57, 10, 0, -18, "Shade", true, 1),
		p("FringeOuter", "Lock", 0.3, 0.62, 0.28, 0.62, 0.44, -0.48, 4, 0, -36, "Deep", true, 2),
		p("ManeSide", "Lock", 0.34, 1.05, 0.52, 0.74, -0.18, 0.1, 8, 0, -14, "Shade", true, 1),
		p("ManeSideStrand", "Lock", 0.26, 0.92, 0.38, 0.66, -0.22, -0.3, 12, 0, -8, "Deep", true, 2),
		p("ManeBack", "Lock", 0.42, 1.15, 0.34, 0.42, -0.2, 0.66, 16, 0, -10, "Shade", true, 1),
		p("ManeBackCenter", "Lock", 0.46, 1.28, 0.34, 0, -0.26, 0.7, 16, 0, 0, "Deep", false, 1),
		p("CrownJag", "Spike", 0.4, 0.82, 0.4, 0.36, 0.92, 0.16, 16, 0, -30, "Shade", true, 1),
		p("CrownJagCenter", "Spike", 0.42, 0.88, 0.42, 0, 0.96, 0.28, 30, 0, 6, "Shade", false, 1),
		p("ManeTip", "Lock", 0.26, 0.52, 0.4, 0.8, -0.86, 0.12, 0, 0, -12, "Tip", true, 2),
		p("BackTip", "Lock", 0.34, 0.56, 0.3, 0.44, -0.96, 0.74, 16, 0, -8, "Tip", true, 2),
		p("ShineA", "Block", 0.3, 0.06, 0.06, -0.26, 0.7, -0.54, 26, 0, 22, "Highlight", false, 2),
	},

	-- HOODED (enemy stalker/acolyte, secret units): hood shell frames
	-- the face with a Deep inner rim so eyes glow out of shadow; point
	-- at the back. Cloth, not hair — Accent = trim cord.
	hooded = {
		p("HoodCore", "Block", 1.5, 0.62, 1.5, 0, 0.42, 0.1, 4, 0, 0, "Deep", false, 1),
		p("HoodCap", "Cap", 1.46, 0.78, 1.48, 0, 0.56, 0.06, 4, 0, 0, "Base", false, 1),
		p("HoodBrow", "Wedge", 1.3, 0.42, 0.34, 0, 0.48, -0.62, 26, 0, 0, "Base", false, 1),
		p("HoodBrowShadow", "Block", 1.12, 0.2, 0.06, 0, 0.3, -0.65, 0, 0, 0, "Deep", false, 2),
		p("HoodSide", "Block", 0.28, 1.3, 1.1, 0.72, -0.22, 0.08, 0, 0, 2, "Base", true, 1),
		p("HoodSideInner", "Block", 0.16, 1.1, 0.44, 0.63, -0.24, -0.34, 0, 0, 2, "Deep", true, 2),
		p("HoodSideFold", "Lock", 0.2, 1.02, 0.6, 0.78, -0.3, 0.34, 10, 0, -6, "Shade", true, 2),
		p("HoodBack", "Block", 1.44, 1.42, 0.3, 0, -0.28, 0.72, 4, 0, 0, "Shade", false, 1),
		p("HoodPoint", "Spike", 0.52, 0.86, 0.4, 0, 0.72, 0.78, 58, 0, 0, "Base", false, 1),
		p("HoodHem", "Block", 1.46, 0.12, 0.32, 0, -0.94, 0.74, 4, 0, 0, "Accent", false, 2),
		p("HoodCord", "Ball", 0.16, 0.16, 0.16, 0.44, -0.52, -0.52, 0, 0, 0, "Accent", true, 3),
		p("HoodCordTail", "Lock", 0.12, 0.42, 0.12, 0.46, -0.82, -0.52, 180, 0, -6, "Accent", true, 3),
		p("HoodBrowStrand", "Lock", 0.34, 0.4, 0.26, 0.38, 0.44, -0.66, 30, 0, -14, "Deep", true, 2),
		p("HoodShoulder", "Block", 0.34, 0.62, 0.9, 0.76, -0.82, 0.1, 0, 0, 4, "Base", true, 2),
		p("HoodFoldFront", "Lock", 0.18, 0.92, 0.3, 0.7, -0.36, -0.42, 6, 0, -4, "Shade", true, 2),
		p("ShineA", "Block", 0.4, 0.07, 0.06, -0.24, 0.84, -0.42, 28, 0, 12, "Highlight", false, 2),
		p("ShineB", "Block", 0.24, 0.06, 0.06, 0.34, 0.8, -0.46, 28, 0, -16, "Highlight", false, 3),
	},

	-- WOLF CUT (rogue/bard, modern shag): heavy layered crown volume,
	-- curtain fringe parted at centre (no centre strand — the part IS
	-- the silhouette), jaw-length side locks, long jagged nape strands
	-- in Tip so the back reads two-tone. Layers step down in length
	-- crown -> sides -> nape; no flat bottom edge anywhere.
	wolf_cut = {
		p("Cap", "Cap", 1.4, 0.72, 1.42, 0, 0.54, 0.06, 0, 0, 0, "Base", false, 1),
		p("CrownLayer", "Cap", 1.24, 0.5, 1.26, 0, 0.72, 0.02, -6, 0, 0, "Base", false, 2),
		p("FringeShadow", "Block", 1.08, 0.15, 0.06, 0, 0.3, -0.62, 0, 0, 0, "Deep", false, 2),
		p("FringeCurtainInner", "Lock", 0.34, 0.62, 0.28, 0.3, 0.5, -0.6, 8, 0, -22, "Base", true, 1),
		p("FringeCurtainOuter", "Lock", 0.32, 0.56, 0.28, 0.58, 0.46, -0.52, 4, 0, -34, "Shade", true, 1),
		p("FringeCurtainWisp", "Lock", 0.2, 0.44, 0.22, 0.12, 0.52, -0.62, 10, 0, -10, "Base", true, 2),
		p("SideLock", "Lock", 0.3, 0.92, 0.44, 0.7, -0.08, -0.24, 6, 0, -8, "Base", true, 1),
		p("SideLockInner", "Lock", 0.22, 0.74, 0.34, 0.64, -0.12, -0.42, 8, 0, -5, "Shade", true, 2),
		p("SideTip", "Lock", 0.24, 0.4, 0.36, 0.74, -0.66, -0.18, 6, 0, -10, "Tip", true, 2),
		p("CrownJag", "Spike", 0.36, 0.62, 0.38, 0.34, 0.88, 0.14, 14, 0, -26, "Base", true, 2),
		p("CrownJagCenter", "Spike", 0.38, 0.58, 0.4, 0, 0.92, 0.24, 24, 0, 4, "Shade", false, 2),
		p("BackLayer", "Lock", 0.44, 1.02, 0.3, 0.4, -0.14, 0.64, 12, 0, -8, "Shade", true, 1),
		p("BackCenter", "Lock", 0.48, 1.12, 0.3, 0, -0.2, 0.68, 12, 0, 0, "Base", false, 1),
		p("NapeStrand", "Lock", 0.3, 0.66, 0.26, 0.38, -0.78, 0.72, 16, 0, -12, "Tip", true, 2),
		p("NapeCenter", "Lock", 0.34, 0.72, 0.26, 0, -0.86, 0.76, 16, 0, 3, "Tip", false, 2),
		p("Sideburn", "Lock", 0.18, 0.48, 0.3, 0.67, -0.04, -0.38, 6, 0, -6, "Deep", true, 2),
		p("ShineA", "Block", 0.36, 0.07, 0.06, -0.28, 0.76, -0.54, 24, 0, 20, "Highlight", false, 2),
		p("ShineB", "Block", 0.24, 0.06, 0.06, 0.36, 0.68, -0.52, 22, 0, -18, "Highlight", false, 3),
	},
}

local QUALITY_LAYER = { low = 1, td = 2, hero = 3 }

-- v3 primitives (the v2 failure: a WedgePart front is a RECTANGLE, so
-- pitched fringe wedges still read as chopped slabs from the front,
-- and a Block cap is a flat helmet). Lock/Spike/Cap expand to
-- CornerWedgeParts (apex at local +X/+Y/-Z, full rect opposite), the
-- only primitive with a true point in BOTH front and side silhouette:
--   Lock  = hanging lock, apex flipped DOWN-INWARD (point at bottom
--           toward centreline; centre locks split into two halves
--           whose points meet). Rotation field = lean only.
--   Spike = apex UP-OUTWARD. Rotation field = lean only.
--   Cap   = two corner wedges, apexes meeting at top centre = faceted
--           hip-roof dome with a built-in Base/Shade cel split, never
--           a flat slab. render_r6_proof.py mirrors this expansion
--           exactly; check_r6_recipes.py gates fringe taper <= 0.35.
type Piece = { Size: Vector3, Offset: Vector3, Flip: CFrame, Role: string }

local function piecesOf(spec: PartSpec, sign: number): { Piece }
	local sx, sy, sz = spec.Size.X, spec.Size.Y, spec.Size.Z
	local ox, oy, oz = spec.Offset.X * sign, spec.Offset.Y, spec.Offset.Z
	local function piece(w: number, dx: number, flip: CFrame, role: string): Piece
		return {
			Size = Vector3.new(w, sy, sz),
			Offset = Vector3.new(ox + dx, oy, oz),
			Flip = flip,
			Role = role,
		}
	end
	if spec.Shape == "Cap" then
		local other = if spec.Role == "Base" then "Shade" else "Deep"
		return {
			piece(sx / 2, -sx / 4, CFrame.new(), spec.Role),
			piece(sx / 2, sx / 4, CFrame.Angles(0, math.pi, 0), other),
		}
	elseif spec.Shape == "Lock" then
		if math.abs(ox) < 0.05 and not spec.Mirror and string.sub(spec.Name, 1, 6) == "Fringe" then
			return {
				piece(sx / 2, -sx / 4, CFrame.Angles(math.pi, 0, 0), spec.Role),
				piece(sx / 2, sx / 4, CFrame.Angles(0, 0, math.pi), spec.Role),
			}
		end
		local flip = if ox > 0
			then CFrame.Angles(0, 0, math.pi) -- apex bottom-left (inward)
			else CFrame.Angles(math.pi, 0, 0) -- apex bottom-right (inward)
		return { piece(sx, 0, flip, spec.Role) }
	elseif spec.Shape == "Spike" then
		local flip = if ox < 0 then CFrame.Angles(0, math.pi, 0) else CFrame.new()
		return { piece(sx, 0, flip, spec.Role) }
	end
	return { piece(sx, 0, CFrame.new(), spec.Role) }
end

local function expandedCount(recipe: { PartSpec }, maxLayer: number): number
	local n = 0
	for _, spec in recipe do
		if spec.Layer <= maxLayer then
			n += #piecesOf(spec, 1) * (if spec.Mirror then 2 else 1)
		end
	end
	return n
end

local function makePart(spec: PartSpec, piece: Piece, name: string, color: Color3): BasePart
	local part: BasePart
	if spec.Shape == "Wedge" then
		part = Instance.new("WedgePart")
	elseif spec.Shape == "Lock" or spec.Shape == "Spike" or spec.Shape == "Cap" then
		part = Instance.new("CornerWedgePart")
	else
		local block = Instance.new("Part")
		if spec.Shape == "Ball" then
			block.Shape = Enum.PartType.Ball
		elseif spec.Shape == "Cylinder" then
			block.Shape = Enum.PartType.Cylinder
		end
		part = block
	end
	part.Name = name
	part.Size = piece.Size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Massless = true
	-- Only the core silhouette casts: strand shadows are noise at TD
	-- distance and shadow-map cost scales with casters.
	part.CastShadow = spec.Layer == 1
	return part
end

-- Seeded variation: same style, per-unit identity. Deterministic hash
-- of (seed, part name); layer 1 (silhouette) never moves, fringe only
-- ever lifts (+y) so a seed can never push hair over the eyes.
local SEED_OFFSET = 0.015 -- studs, x/y jitter bound (layer >= 2)
local SEED_ROLL = 2.5 -- degrees, roll jitter bound (layer >= 2)
local function seedUnit(seed: number, name: string, salt: number): number
	local h = (seed * 2654435761 + salt * 40503) % 4294967296
	for i = 1, #name do
		h = (h * 33 + string.byte(name, i)) % 4294967296
	end
	return h / 4294967296 -- [0, 1)
end

local Hair = {}
Hair.celPalette = celPalette

function Hair.styles(): { string }
	local names = {}
	for name in RECIPES do
		table.insert(names, name)
	end
	table.sort(names)
	return names
end

function Hair.partCount(style: string, quality: string?): number
	local recipe = RECIPES[style]
	assert(recipe, "unknown hair style: " .. style)
	local maxLayer = QUALITY_LAYER[quality or "td"]
	assert(maxLayer, "unknown quality: " .. tostring(quality) .. " (low|td|hero)")
	return expandedCount(recipe, maxLayer)
end

-- Build layered hair welded to the Head (hair rides the Neck Motor6D
-- through the Head; never Motor6D hair itself). Offsets are authored
-- for a 1.2-stud R6 Head and scaled by (if head.Size.X/head.Size.Y>1.7 then head.Size.Y else head.Size.X / 1.2), so scaled
-- rigs keep attachment instead of sinking/floating. quality: "low"
-- (mass enemies), "td" (placed units, default), "hero" (bosses).
-- seed: optional per-unit variation (see seedUnit bounds above).
function Hair.build(
	head: BasePart,
	style: string,
	colors: HairColors,
	quality: string?,
	seed: number?
): Model
	local recipe = RECIPES[style]
	assert(recipe, "unknown hair style: " .. style ..
		" (have: " .. table.concat(Hair.styles(), ", ") .. ")")
	local maxLayer = QUALITY_LAYER[quality or "td"]
	assert(maxLayer, "unknown quality: " .. tostring(quality) .. " (low|td|hero)")
	local palette = celPalette(colors.Base, colors.Accent)
	local roleColors: { [string]: Color3 } = {
		Base = colors.Base,
		Shade = colors.Shade or palette.Shade,
		Deep = colors.Deep or palette.Deep,
		Highlight = colors.Highlight or palette.Highlight,
		Tip = colors.Tip or palette.Tip,
		Accent = colors.Accent or colors.Base,
	}
	local s = (if head.Size.X/head.Size.Y>1.7 then head.Size.Y else head.Size.X / 1.2)
	local model = Instance.new("Model")
	model.Name = "Hair_" .. style
	for _, spec in recipe do
		if spec.Layer > maxLayer then
			continue
		end
		for _, mirrored in (if spec.Mirror then { false, true } else { false }) do
			local sign = if mirrored then -1 else 1
			local rot = spec.Rotation
			local lean = CFrame.Angles(
				math.rad(rot.X), math.rad(rot.Y * sign), math.rad(rot.Z * sign))
			for i, piece in piecesOf(spec, sign) do
				local suffix = if mirrored then "_L" elseif spec.Mirror then "_R" else ""
				if #piecesOf(spec, sign) > 1 then
					suffix ..= "_" .. i
				end
				local part = makePart(spec, piece, spec.Name .. suffix, roleColors[piece.Role])
				part.Size = piece.Size * s
				local offset = piece.Offset * s
				local jitter = CFrame.new()
				if seed and spec.Layer >= 2 then
					local jx = (seedUnit(seed, spec.Name, 1) - 0.5) * 2 * SEED_OFFSET
					local jy = if string.sub(spec.Name, 1, 6) == "Fringe"
						then seedUnit(seed, spec.Name, 2) * SEED_OFFSET * 1.33
						else (seedUnit(seed, spec.Name, 2) - 0.5) * 2 * SEED_OFFSET
					local jr = (seedUnit(seed, spec.Name, 3) - 0.5) * 2 * SEED_ROLL
					offset += Vector3.new(jx * sign, jy, 0) * s
					jitter = CFrame.Angles(0, 0, math.rad(jr * sign))
				end
				part.CFrame = head.CFrame * CFrame.new(offset) * lean * jitter * piece.Flip
				part.Parent = model
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = head
				weld.Part1 = part
				weld.Parent = part
			end
		end
	end
	return model
end

-- v1.11: CLUMP-MESH hair. One MeshPart per cel role (Base/Shade/Deep/
-- Highlight/Tip/Accent), built from the OBJs hair_clumps.py writes
-- (upload them in Studio/Creator Hub, then pass the asset ids).
-- meshIds = { Base = "rbxassetid://...", Shade = ..., ... } (roles
-- you omit are skipped). Welded to the Head, scaled by head.Size.X/1.2.
-- Falls back to the part-based Hair.build when meshIds is nil/empty or
-- a mesh fails to load, so a missing upload never leaves a bald unit.
-- NOT Studio-tested in v1.11.0 (CreateMeshPartAsync yields).
function Hair.buildMesh(
	head: BasePart,
	style: string,
	colors: HairColors,
	meshIds: { [string]: string }?,
	quality: string?,
	seed: number?
): Model
	if not meshIds or next(meshIds) == nil then
		return Hair.build(head, style, colors, quality, seed)
	end
	local AssetService = game:GetService("AssetService")
	local palette = celPalette(colors.Base, colors.Accent)
	local roleColors: { [string]: Color3 } = {
		Base = colors.Base,
		Shade = colors.Shade or palette.Shade,
		Deep = colors.Deep or palette.Deep,
		Highlight = colors.Highlight or palette.Highlight,
		Tip = colors.Tip or palette.Tip,
		Accent = colors.Accent or colors.Base,
	}
	local model = Instance.new("Model")
	model.Name = "HairMesh_" .. style
	local s = (if head.Size.X/head.Size.Y>1.7 then head.Size.Y else head.Size.X / 1.2)
	for role, id in meshIds do
		local ok, part = pcall(function()
			return AssetService:CreateMeshPartAsync(id)
		end)
		if not ok or not part then
			model:Destroy()
			return Hair.build(head, style, colors, quality, seed)
		end
		part.Name = "Hair_" .. role
		part.Size = part.Size * s
		part.Color = roleColors[role] or colors.Base
		part.Material = Enum.Material.SmoothPlastic
		part.CanCollide = false
		part.CanQuery = false
		part.Massless = true
		part.CFrame = head.CFrame
		part.Parent = model
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = head
		weld.Part1 = part
		weld.Parent = part
	end
	return model
end

return Hair
