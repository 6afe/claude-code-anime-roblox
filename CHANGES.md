# anime-roblox · 1.11.0 → 1.12.0

Recovered missing examples from the local anime project, then added and extended the PhoenixSuite rig checker. Work took place in an isolated copy. No publishing or installation was performed.

## Test this first

In Studio place hair_recipes beside r6-unit-assembly. Build one neutral unit with a real outfit and HairStyle spiky. Call RigCheck.inspect before scaling and inspect eye clearance, the six joints and a real attack clip. Compare against the Blender study only for artistic direction.

## Implementation

Aligned physical head geometry with the neutral rig and corrected scaling for the visible stylized shell. Replaced the zero-ID placeholder hair block with the procedural hair builder, added hair style and seed inputs and moved mesh IDs onto SpecialMesh. Added a joint parent, rest position and angular bind audit. Rebuilt the spiky clumps with staggered overlapping locks, raised a fringe vertex detected in the eye zone and tightened the determined face. The Blender demonstration is restricted to a background process.

The updated skill, commands and agent require an evidence table. Run python scripts/evidence_gate.py --self-test to verify that missing, blank, rejected and altered evidence fails. A digest protects against stale files. It cannot authenticate a person's visual judgment.

## Results and limits

Lune accepted a neutral rig and rejected 3/3 size, pivot and missing-joint mutations. Seven clump styles at three detail levels passed the triangle, fit and eye tests. The TD simulation passed its roster, map, difficulty and guarantee checks. Four Cycles angles were rendered from hero_spiky geometry, outfit and face. The Blender look and the separate Luau fallback have different construction paths. No Studio likeness or animation compatibility score is available.

Claude Code accepted the manifest locally. Listing warnings about icons, licenses or private metadata do not prove installation or privacy. Keep this project local. Validation transcripts are in evidence. Earlier measurements quoted in inherited notes are historical.

## Changed paths

The list compares this build with the restored working baseline. Generated evidence is tracked separately in the archive digest list.

- .claude-plugin/marketplace.json
- .claude-plugin/plugin.json
- agents/character-designer.md
- CHANGELOG.md
- commands/character.md
- commands/from-image.md
- commands/outfit.md
- commands/unit.md
- examples/generate_faces.py
- examples/hair_clumps.py
- examples/hair_recipes.luau
- examples/output/clothing_preview.png
- examples/output/ember_ronin_pants.png
- examples/output/ember_ronin_shirt.png
- examples/output/face_angry.png
- examples/output/face_determined.png
- examples/output/face_happy.png
- examples/output/face_hurt.png
- examples/output/face_menacing.png
- examples/output/face_neutral.png
- examples/output/face_sleepy.png
- examples/output/face_smirk.png
- examples/output/face_surprised.png
- examples/output/faces_preview.png
- examples/output/frost_academy_pants.png
- examples/output/frost_academy_shirt.png
- examples/output/hair_metrics.json
- examples/output/hair_proof.png
- examples/output/hollow_grunt_pants.png
- examples/output/hollow_grunt_shirt.png
- examples/output/ironbound_brute_pants.png
- examples/output/ironbound_brute_shirt.png
- examples/output/solar_guardian_pants.png
- examples/output/solar_guardian_shirt.png
- examples/output/tidepool_gardener_pants.png
- examples/output/tidepool_gardener_shirt.png
- examples/r6-unit-assembly.luau
- examples/render_hair_blender.py
- examples/rig_check_test.luau
- examples/RigCheck.luau
- README.md
- scripts/evidence_gate.py
- skills/phoenix-suite-r6/SKILL.md
- skills/r6-hair-and-faces/SKILL.md
- skills/roblox-character-modeling/SKILL.md
- skills/roblox-clothing/SKILL.md
- skills/tower-defense-units/SKILL.md
