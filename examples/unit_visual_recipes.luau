--!strict
--[[
	unit_visual_recipes.luau — buildable visual spec per roster unit.

	Data companion to examples/unit-visual-recipes.md (the human build
	guide) and examples/unit_roster.luau (stats + one-line visual).
	Every unit is assembled on the exact R6 rig (Head 1.2^3, Torso
	2x2x1, Arms/Legs 1x2x1 — see r6-unit-assembly.luau) from:
	classic Shirt/Pants textures (585x559, painted from the palette),
	a face decal, primitive hair (hair_recipes.luau style key), a
	primitive weapon welded to the Right Arm, welded accessories, and
	an aura (Epic+ only; Common/Rare auraColor = nil, enforced by
	check_td_balance.py along with palette/hair matching the roster
	and the part budget: 6 R6 + hair(td tier) + weapon + accessories
<= 52 — raised from 45 in v1.9 because layered-strand hair (the
user's #1 quality complaint) costs ~10 more static welded parts;
only layer-1 hair casts shadows and distant units drop to the
"low" hair tier, so the increase is draw calls, not shadow cost).

	Weapon dimensions are in studs, built from primitives at origin
	then welded with the given offset from the Right Arm centre.
	Original characters only — no franchise costumes/emblems/weapons.
]]

export type VisualRecipe = {
	id: string, -- unit_roster.luau id
	skinColor: string, -- hex
	hairStyle: string, -- hair_recipes.luau key
	hairColor: string, -- hex
	hairParts: number, -- primitive count of that hair recipe
	palette: string, -- "base / secondary / trim" hex, 60-30-10, = roster
	shirtSpec: string, -- what to paint on the 585x559 shirt template
	pantsSpec: string,
	faceSpec: string, -- decal expression + the one roster-unique marker
	weaponName: string,
	weaponSpec: string, -- primitive construction with stud dimensions
	weaponParts: number,
	weaponWeld: string, -- offset/rotation from Right Arm centre
	accessorySpec: string,
	accessoryParts: number,
	auraColor: string?, -- nil for Common/Rare (rarity discipline)
	auraSpec: string,
	iconShape: string, -- rarity icon SHAPE (never colour alone): circle/triangle/diamond/star/hexagon/crescent
	bboxW: number, -- silhouette bounding box width, studs (hair+weapon+accessories)
	bboxH: number, -- silhouette bounding box height, studs (feet to top line)
	tier5ExtraParts: number, -- parts tier-5 delta adds (budget includes them)
	evolutionExtraParts: number, -- parts evolution delta adds
	tier3Delta: string, -- visual change at tier 3 (upgrade must show)
	tier5Delta: string,
	evolutionDelta: string, -- or prestige/sideways note
}

local Recipes: { VisualRecipe } = {
	{
		id = "toma_spear_trainee", skinColor = "#F5C99B",
		hairStyle = "messy", hairColor = "#5B3A29", hairParts = 22,
		palette = "#3E5C76 / #D9C7A7 / #C8553D",
		shirtSpec = "Slate-blue academy jacket, cream wrap front diagonal, rust wrap belt band at waist anchor, plain cuffs. No gold, no trim lines (Common).",
		pantsSpec = "Cream trousers, slate leg wraps painted on lower third, brown cloth shoes.",
		faceSpec = "Determined brows, small open grin; bandage strip decal on left cheek (his one marker).",
		weaponName = "Training spear",
		weaponSpec = "Shaft cylinder 4.6 long r0.09 wood brown; tip wedge 0.7 steel grey (wooden tip tiers 1-2, steel from tier 3); rust wrap torus r0.13 at grip.",
		weaponParts = 3, weaponWeld = "Grip at Right Arm centre, shaft vertical at idle (tall thin silhouette), thrust rotates to horizontal.",
		accessorySpec = "None. Common = clothing + hair + weapon only.",
		accessoryParts = 0,
		auraColor = nil, auraSpec = "No aura (Common). Drill Form shows as a faint ground ring only while buffed.",
		iconShape = "circle", bboxW = 1.6, bboxH = 6.2, tier5ExtraParts = 2, evolutionExtraParts = 3,
		tier3Delta = "Steel spear tip + jacket gains a cream shoulder stripe.",
		tier5Delta = "Rust headband tails (2 small wedges) + spear wrap becomes double band.",
		evolutionDelta = "Gate Captain: captain headband knot, jacket captain stripe, one shoulder guard (silhouette widens).",
	},
	{
		id = "beni_crane_archer", skinColor = "#F7D7B5",
		hairStyle = "twin_tails", hairColor = "#B23A48", hairParts = 28,
		palette = "#F2E8CF / #B23A48 / #2E6E6A",
		shirtSpec = "Cream shrine-archer top, red wrap skirt pleats painted on shirt hem, teal sash diagonal, red collar band.",
		pantsSpec = "Bare-leg skin tone with red ankle wraps and brown sandals painted at hem.",
		faceSpec = "Cheerful determined brows set high, open smile; single teal hairpin (marker).",
		weaponName = "Crane longbow",
		weaponSpec = "Two curved limbs (3 wedges each side, total span 4.8) dark wood; grip wrap teal; string thin box 4.4; arrow shaft 2.6 with paper-crane fletching (2 white wedges).",
		weaponParts = 11, weaponWeld = "Grip in Left Arm, bow vertical; Right Arm draws. Widest horizontal silhouette in roster.",
		accessorySpec = "Crane charm: small white wedge bird on red cord at sash (swings in idle).",
		accessoryParts = 2,
		auraColor = nil, auraSpec = "No aura (Rare). Crane Volley shows paper cranes, not a standing aura.",
		iconShape = "triangle", bboxW = 4.8, bboxH = 5.6, tier5ExtraParts = 2, evolutionExtraParts = 4,
		tier3Delta = "Bow limbs gain teal wrap bands; sash gains a second crane charm.",
		tier5Delta = "Twin-tail ties become crane ornaments; arrow fletching turns gold-tipped.",
		evolutionDelta = "Thousand-Crane Oath: tails lengthen with crane charms, bow becomes wing-span recurve (silhouette widens).",
	},
	{
		id = "noa_clockwork_alchemist", skinColor = "#C68863",
		hairStyle = "bob", hairColor = "#2E6E6A", hairParts = 21,
		palette = "#6B4F2E / #E8DCC3 / #D9A441",
		shirtSpec = "Brown work coat over cream shirt, flask-pocket trim bands at chest/waist anchors, tool belt with single gold buckle (Rare gold budget = buckle only).",
		pantsSpec = "Dark brown trousers, cream knee patches, sturdy boots.",
		faceSpec = "Curious raised brows, small o mouth; round goggles on forehead are an accessory, not face paint (marker).",
		weaponName = "Alchemy flasks",
		weaponSpec = "Round flask ball r0.32 amber glass (transparency 0.25) + neck cylinder + cork; thrown arc, amber splash decal on hit.",
		weaponParts = 3, weaponWeld = "Flask in Right Arm, swapped colour per tier effect (amber/gold).",
		accessorySpec = "Backpack flask rack: box frame 1.6x1.8x0.7 on back + 4 mini flasks (balls r0.22, varied colours) + goggles (2 torus + strap) on forehead.",
		accessoryParts = 8,
		auraColor = nil, auraSpec = "No aura (Rare). Economy tick shows a coin sparkle above the rack each wave.",
		iconShape = "triangle", bboxW = 2.4, bboxH = 5.4, tier5ExtraParts = 2, evolutionExtraParts = 2,
		tier3Delta = "Rack flasks gain gold liquid; coat pockets gain flask silhouettes.",
		tier5Delta = "Goggles get brass rims; a small clockwork key (2 boxes) on the rack side, rotating in idle.",
		evolutionDelta = "Sideways only (economy): new flask colours/effects, no power silhouette growth.",
	},
	{
		id = "luma_frost_lantern", skinColor = "#F2D5C4",
		hairStyle = "long_straight", hairColor = "#DCE9F2", hairParts = 27,
		palette = "#274156 / #DCE9F2 / #7FC8BC",
		shirtSpec = "Deep-blue keeper coat, pale fur-trim collar band, pleated skirt on shirt hem, teal clasp at chest anchor.",
		pantsSpec = "Dark leggings, pale fur boot cuffs painted at hem.",
		faceSpec = "Sleepy half-lids idle, wide eyes on ability; pale blue iris (marker).",
		weaponName = "Frost lantern pole",
		weaponSpec = "Pole cylinder 5.2 dark wood; lantern frame 4 corner posts + top/bottom caps 0.9 cube; inner flame ball r0.34 teal neon + PointLight range 12 (one per unit, pooled).",
		weaponParts = 8, weaponWeld = "Pole grip Right Arm, lantern above head height — only weapon breaking the top line.",
		accessorySpec = "Moth hairpin (2 pale wedges) from tier 3; none at tier 1.",
		accessoryParts = 2,
		auraColor = "#7FC8BC", auraSpec = "Epic: faint frost motes (ParticleEmitter rate 6, slow fall) + light pool decal under lantern swing.",
		iconShape = "diamond", bboxW = 2.0, bboxH = 7.4, tier5ExtraParts = 1, evolutionExtraParts = 3,
		tier3Delta = "Moth hairpin appears; lantern frame gains teal trim.",
		tier5Delta = "Inner flame doubles, fur collar thickens (painted band widens), frost motes rate 10.",
		evolutionDelta = "Keeper of the Long Night: white hair streaks, lantern doubles with visible inner flame (silhouette grows up).",
	},
	{
		id = "vesper_storm_kite", skinColor = "#E8B48C",
		hairStyle = "ponytail", hairColor = "#3B2E5A", hairParts = 23,
		palette = "#3B2E5A / #E8DCC3 / #F2C14E",
		shirtSpec = "Violet engineer jacket, cream scarf painted + wedge at neck, gold zipper line, copper cuff bands.",
		pantsSpec = "Cropped violet trousers, cream leg wraps, copper-buckle boots.",
		faceSpec = "Sharp grin, one brow raised; lightning-bolt hairclip, plain original bolt (marker).",
		weaponName = "Storm kite + wrist coil",
		weaponSpec = "Diamond kite 2.6 wide x 3.2 tall (2 wedges) violet/gold, tail 3 small pennants, hovering behind/above on a string line to the wrist coil (torus r0.28 copper, neon core). Arcs jump kite -> target.",
		weaponParts = 7, weaponWeld = "Coil on Right Arm; kite is a separate welded model offset (0, 2.2, 1.8) behind head, bobbing in idle.",
		accessorySpec = "Cream scarf wedge at neck + copper goggles strap (no lenses) in hair.",
		accessoryParts = 2,
		auraColor = "#F2C14E", auraSpec = "Epic: static sparks on coil (rate 8, tiny, gold); no ground ring.",
		iconShape = "diamond", bboxW = 3.4, bboxH = 7.8, tier5ExtraParts = 3, evolutionExtraParts = 4,
		tier3Delta = "Kite gains gold edge trim; coil gains second ring.",
		tier5Delta = "Kite tail pennants double; sparks rate 14, scarf wedge lengthens.",
		evolutionDelta = "Tempest Cartwright: copper coil rings in ponytail, kite grows second tail + storm pennants (silhouette grows back).",
	},
	{
		id = "kaen_ember_ronin", skinColor = "#D9A066",
		hairStyle = "spiky", hairColor = "#1F1B24", hairParts = 29,
		palette = "#2B2118 / #8C3B2E / #E8873A",
		shirtSpec = "Charcoal wrap coat (ember_ronin generator outfit), rust sash, ember trim only on coat edge line, wrapped forearms painted on sleeves.",
		pantsSpec = "Dark trousers, rust leg wraps, worn sandals.",
		faceSpec = "Narrow determined eyes, flat mouth; thin scar line through left brow (marker).",
		weaponName = "Ember katana",
		weaponSpec = "Blade box 3.4x0.08x0.22 steel with ember edge strip (neon, tier 3+); guard disc r0.26; handle cylinder 0.9 dark wrap; scabbard box 3.2 at left hip.",
		weaponParts = 5, weaponWeld = "Handle in Right Arm, rested on shoulder at idle; cone swing arc with ember trail VFX.",
		accessorySpec = "Coat flare: 2 wedges at back waist (cloth silhouette), rust cord belt knot.",
		accessoryParts = 3,
		auraColor = "#E8873A", auraSpec = "Legendary: ember motes rising (rate 10) + heat ring decal on ability only, not standing.",
		iconShape = "star", bboxW = 3.6, bboxH = 6.1, tier5ExtraParts = 1, evolutionExtraParts = 5,
		tier3Delta = "Blade ember edge ignites; coat trim line brightens.",
		tier5Delta = "Shoulder guard (single plate) + scabbard gains ember cord.",
		evolutionDelta = "Ember Shogun: topknot + longer back spikes, armored shoulder plates, back banner (silhouette up and back).",
	},
	{
		id = "hina_solar_guardian", skinColor = "#F7D7B5",
		hairStyle = "long_straight", hairColor = "#E8B34B", hairParts = 27,
		palette = "#F5EFE0 / #C8553D / #D9A441",
		shirtSpec = "Cream shrine robes, vermilion wrap bands at collar/waist anchors, gold trim lines (Legendary may spend gold), long skirt on shirt hem.",
		pantsSpec = "Cream hakama-style trousers painted wide, vermilion hem band, sandals.",
		faceSpec = "Gentle determined eyes, soft smile; small gold dot under left eye (marker).",
		weaponName = "Sun-disc staff",
		weaponSpec = "Staff cylinder 5.0 pale wood; sun disc cylinder r0.85 gold neon rim at top; 4 short rays (wedges) around disc; vermilion cord wraps below disc.",
		weaponParts = 7, weaponWeld = "Staff planted vertical Right Arm; disc above head = vertical line + circle silhouette.",
		accessorySpec = "Wide sleeve wedges on both arms (2) + gold hair ornament disc r0.3.",
		accessoryParts = 3,
		auraColor = "#D9A441", auraSpec = "Legendary: slow-pulsing gold aura ring on ground showing aura radius honestly (range made visible).",
		iconShape = "star", bboxW = 2.6, bboxH = 7.0, tier5ExtraParts = 2, evolutionExtraParts = 4,
		tier3Delta = "Staff rays lengthen; robe gold trim doubles.",
		tier5Delta = "Sun disc gains inner ring; sleeve wedges widen, aura ring brightens.",
		evolutionDelta = "Voice of the First Dawn: sun-disc hair ornament, gold-tipped hair ends, layered sleeve wedges (silhouette widens at arms).",
	},
	{
		id = "zev_void_cartographer", skinColor = "#E8C39E",
		hairStyle = "messy", hairColor = "#241E33", hairParts = 22,
		palette = "#241E33 / #4A3B78 / #B8A9E8",
		shirtSpec = "Ink-violet long coat, thin pale map-line trim (route lines + dots, original cartography motif), high collar band.",
		pantsSpec = "Dark trousers, violet boot cuffs, pale route-line down one leg.",
		faceSpec = "Unimpressed half-lids; heterochromia left violet / right pale grey (Mythic-only marker).",
		weaponName = "Void quill-lance",
		weaponSpec = "Shaft cylinder 4.2 ink-black; quill blade wedge 1.4 pale violet neon edge; ink vial ball r0.24 at grip; pierce shot leaves an ink line 0.4s.",
		weaponParts = 4, weaponWeld = "Grip Right Arm, held like a pen at idle over a floating scroll.",
		accessorySpec = "Floating scroll tubes: 3 cylinders r0.28 length 1.8 behind shoulders + 1 open scroll plane; hood wedge behind head.",
		accessoryParts = 5,
		auraColor = "#B8A9E8", auraSpec = "Mythic: violet aura ring + drifting ink dots (rate 6); ring radius = mark range tell.",
		iconShape = "hexagon", bboxW = 3.0, bboxH = 5.8, tier5ExtraParts = 1, evolutionExtraParts = 3,
		tier3Delta = "Scroll tubes gain pale route-line decals; quill edge brightens.",
		tier5Delta = "Fourth scroll tube; coat map-lines gain a gold destination dot.",
		evolutionDelta = "Author of Unwritten Roads: ink-black hair violet tips, floating map-scroll rig behind shoulders (silhouette back, Mythic ring).",
	},
	{
		id = "ninth_bellkeeper", skinColor = "#D9C7B5",
		hairStyle = "bob", hairColor = "#E8E4DA", hairParts = 21,
		palette = "#17171C / #3A3A44 / #C9B458",
		shirtSpec = "Black keeper robes, dull-gold bell trim only at collar/hem anchors, rope belt painted; no bright colour anywhere (Secret = restraint + scale).",
		pantsSpec = "Black trousers, grey wraps, plain dark shoes.",
		faceSpec = "Face shadowed by hood, pale eyes only in idle (marker); eyes flare on toll.",
		weaponName = "Back-bell + mallet",
		weaponSpec = "Bell: cylinder r1.15 h1.7 dull gold on back frame (2 posts + crossbar), clapper ball; mallet handle 1.6 + padded head ball r0.42. Toll = expanding ring VFX.",
		weaponParts = 7, weaponWeld = "Bell frame welded to Torso back (widest/tallest silhouette in game); mallet in Right Arm.",
		accessorySpec = "Hood: wedge + side panels framing face (3 parts), rope belt torus.",
		accessoryParts = 4,
		auraColor = "#C9B458", auraSpec = "Secret: no standing particles; a single faint ring pulse synced to the bell sway every 4s. Stillness is the effect.",
		iconShape = "crescent", bboxW = 3.4, bboxH = 6.6, tier5ExtraParts = 3, evolutionExtraParts = 2,
		tier3Delta = "Bell trim ring appears; hood gains dull-gold edge.",
		tier5Delta = "Second smaller bell beside the first; toll ring gains a second echo ring.",
		evolutionDelta = "Cosmetic prestige only (Secret): bell engraving + longer hood, no power change.",
	},
	{
		id = "mina_paper_dart_scout", skinColor = "#E8B48C",
		hairStyle = "ponytail", hairColor = "#243B4A", hairParts = 23,
		palette = "#2E6E6A / #F2E8CF / #E8873A",
		shirtSpec = "Teal scout jacket, cream shirt front V, orange sash diagonal, dart bandolier painted across chest. No gold (Common).",
		pantsSpec = "Cream cropped trousers, teal leg wraps, orange runner shoes.",
		faceSpec = "Bright grin, brows up; orange freckle dots across nose bridge (marker).",
		weaponName = "Paper darts",
		weaponSpec = "Dart: cone wedge 0.9 long cream with orange fins (2 small wedges); bandolier row of 4 mini darts on chest strap; thrown dart leaves a thin paper trail.",
		weaponParts = 7, weaponWeld = "One dart palmed in Right Arm, bandolier welded to Torso front; scarf tail wedge streams sideways from neck (wind tell).",
		accessorySpec = "Scout cap: flattened cylinder brim disc r0.85 + crown, teal with orange band; scarf tail 2 wedges.",
		accessoryParts = 4,
		auraColor = nil, auraSpec = "No aura (Common). Tailwind shows as scarf flutter + paper trail only.",
		iconShape = "circle", bboxW = 3.6, bboxH = 5.3, tier5ExtraParts = 2, evolutionExtraParts = 4,
		tier3Delta = "Cap band gains a cream stripe; darts gain orange fin tips.",
		tier5Delta = "Scarf tail lengthens (extra wedge) + bandolier gains a second row.",
		evolutionDelta = "Gale Postmaster: mail satchel box at hip, longer scarf, darts become paper planes (silhouette grows back).",
	},
	{
		id = "rin_tidepool_gardener", skinColor = "#F5C99B",
		hairStyle = "bob", hairColor = "#1B2A4A", hairParts = 21,
		palette = "#1F4E79 / #A8D8EA / #F2C14E",
		shirtSpec = "Deep-blue gardener coat, pale tidepool apron panel on front, yellow trim only on apron edge + one shell clasp (Rare budget).",
		pantsSpec = "Dark blue trousers, yellow rain boots painted on lower third with pale sole line.",
		faceSpec = "Calm half-smile, relaxed brows; single pale shell earring right side (marker).",
		weaponName = "Tidepool bucket",
		weaponSpec = "Bucket cylinder r0.55 h0.8 wood-brown with 2 band rings; water disc on top pale blue transparency 0.2; throw = arc splash + foam ring decal radius = splash radius.",
		weaponParts = 4, weaponWeld = "Bucket handle in Right Arm at hip height; left arm steadies the rim in idle.",
		accessorySpec = "Wide-brim hat: disc r1.6 pale straw-blue + crown cylinder + shell band (3 shells); apron pocket wedge.",
		accessoryParts = 6,
		auraColor = nil, auraSpec = "No aura (Rare). Drench shows as foam ring + drip particles on soaked enemies, not a standing aura.",
		iconShape = "triangle", bboxW = 4.2, bboxH = 5.6, tier5ExtraParts = 2, evolutionExtraParts = 4,
		tier3Delta = "Hat band shells turn pale gold; bucket water disc gains foam edge.",
		tier5Delta = "Second smaller bucket on the back strap + apron gains tidepool starfish patch.",
		evolutionDelta = "Keeper of the Returning Tide: shell crown on hat, bucket becomes tidepool barrel with tiny crab (silhouette widens at hat).",
	},
	{
		id = "sylva_rootbound_oracle", skinColor = "#D9C7B5",
		hairStyle = "long_straight", hairColor = "#3E6B35", hairParts = 27,
		palette = "#2F5233 / #E8DCC3 / #A8C686",
		shirtSpec = "Moss-green oracle robes, cream wrap front, pale root-line trim (branching lines + dots, original motif), leaf hem bands.",
		pantsSpec = "Dark green trousers under root skirt wedges, cream root wraps, bare feet painted.",
		faceSpec = "Serene half-lids; leaf-shaped mark under right eye (marker — heterochromia stays Zev's).",
		weaponName = "Root staff",
		weaponSpec = "Staff cylinder 4.8 gnarled brown (2 segments, slight bend); living bud ball r0.3 leaf-green neon at tip; root lash spawns from ground at target, not from staff.",
		weaponParts = 4, weaponWeld = "Staff planted vertical in Right Arm; bud above head height but below antler tips.",
		accessorySpec = "Branch antlers: 2 main branches + 4 tine wedges on head; root skirt 3 wedges at waist; moss pads on shoulders.",
		accessoryParts = 9,
		auraColor = "#A8C686", auraSpec = "Mythic: slow leaf-mote ring on ground (rate 5) showing root range honestly; no bright particles.",
		iconShape = "hexagon", bboxW = 3.6, bboxH = 7.2, tier5ExtraParts = 3, evolutionExtraParts = 5,
		tier3Delta = "Antler tines gain moss pads; bud opens one petal wedge.",
		tier5Delta = "Root skirt gains second layer + firefly motes in aura ring.",
		evolutionDelta = "Voice of the Old Grove: moss + fireflies hang from antlers, root skirt second layer (silhouette up and out).",
	},

}

local byId: { [string]: VisualRecipe } = {}
for _, recipe in Recipes do
	byId[recipe.id] = recipe
end

-- Total welded part count for the perf budget (40 placed units max).
-- Tier-5/evolution totals add tier5ExtraParts/evolutionExtraParts;
-- audit_td_fairness.py gates all three against the 52-part budget,
-- plus palette contrast vs every map theme, icon-shape rarity
-- coding, and silhouette bounding-box distinctness.
local function partBudget(recipe: VisualRecipe): number
	return 6 + recipe.hairParts + recipe.weaponParts + recipe.accessoryParts
end

return {
	Recipes = Recipes,
	byId = byId,
	partBudget = partBudget,
}
