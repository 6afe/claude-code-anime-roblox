---
name: phoenix-suite-r6
description: Astra PhoenixSuite R6 guide (2026-12-18) — lock the neutral R6 rig before styling (measured Part sizes/rest centers, visible-head guide), TD silhouette readability, hair as grouped Bézier locks with ten recipes and fringe audit, face drawing coordinates, clothing atlas crops, evolution ladder and gates, plus RigCheck.luau rig inspection/attach. Use for every R6 character/unit build alongside r6-hair-and-faces.
---

## Execution contract · 1.13.0

1. Use a clean neutral R6. Specify physical Head 2×1×1 centered at y=1.5 from torso, Torso and HumanoidRootPart 2×2×1, arms and legs 1×2×1. A 1.2 cube in older art sections means the visible stylized shell only. Use a neutral Studio rig for uploaded animation axis compatibility.
2. Put hair_recipes beside r6-unit-assembly. Choose a new silhouette and fork rhythm from the brief. For no mesh ID use HairStyle and HairSeed. Start with 3 large masses, 6 staggered fringe blades, 2 side locks and 3 value planes. At least two visible eye corners. Make one 585×559 shirt and pants pair and align seams on the assembled character. Keep front decals separate.
3. Run python examples/generate_clothing.py, generate_faces.py and render_r6_proof.py from examples as appropriate. Run python examples/check_r6_recipes.py. Use python examples/prep_body_tex.py RUN/_tex hero_spiky then blender -b --factory-startup --python-exit-code 1 -P examples/render_hair_blender.py -- RUN hero_spiky hero. The OBJ clump path and the Luau recipe path require separate proof.
4. Run RigCheck.inspect(model,.025) before scaling. Expect an empty issue list. Then check 12, 40 and 60 studs, 20 simultaneous units, one attack, one evolution and one sell. Eliminate eye overlap, detached locks, floating limbs and unannounced damage.

Before handoff run `python scripts/evidence_gate.py --init run/evidence.json` in a fresh run directory. Replace the blanks with measured results, relative artifact filenames and SHA-256 digests. Set accepted only after the corresponding test and visual or listening review pass. Run `python scripts/evidence_gate.py run/evidence.json`. A missing row, pending value, changed file or failed review blocks release. This verifies evidence integrity only.

### Required evidence

| Check | Required result | Measured result | Artifact and run |
|---|---|---|---|
| Neutral rig | 6 correct parents and bind errors ≤.025 studs | pending | pending |
| Hair and clothing | counts, fringe metrics, front/side/back captures | pending | pending |
| TD play | 20 units, readable tiers and one sell | pending | pending |
| lune run examples/rig_check_test.luau | three defective rigs rejected | pending | pending |

Replace every pending cell. Blank, guessed, stale or unavailable evidence = STOP. Report the last measured failure and next repair. Keep predecessor runs. No release on a weighted average.


# PhoenixSuite R6 (Astra)

Source: Astra's PhoenixSuite bundle handed over 2026-12-18,
integrated at anime-roblox 1.11.0. This skill is the routing
layer; the substance is in the files below — read them, do not
paraphrase from memory.

## Files (read before building)

- `R6.md` (this folder) — the guide: §1 lock the rig (nominal
  Part.Size/rest centers table, origin at Torso center, facing −Z;
  measure the VISIBLE head, never assume a=1 from Part.Size;
  preserve Studio Rig Generator joints, do not rebuild from
  Motor6Ds), §2 silhouette/TD readability (80px silhouettes, cue
  survival, tri/texture budgets, idle/attack timing), §3 hair as
  grouped masses (cap parameterization, Bézier lock contract,
  ten recipes with stud measurements, fringe audit ≤.20 iris
  coverage), §4 face drawing (1024² master, 512² working
  coordinates), §5 clothing atlas crops (585×559) + accessories +
  cel finish, §6 evolution ladder and gates.
- `examples/RigCheck.luau` — ModuleScript: `inspect(model, tol)`
  returns issue strings for rig type / missing parts / variant
  size / variant rest position against the neutral R6 table
  (default tol 0.025 studs, positions relative to Torso);
  `attach(limb, template, offset, name)` clones a cosmetic,
  disables collision/touch/query, WeldConstraints it to ONE limb
  and refuses duplicate names. Pass an unscaled neutral R6
  mannequin; it makes no joint edits.
- Blender-side hair lock builder: blender-dev plugin
  `examples/phoenix_suite/hair.py` (same Astra bundle).

## How it fits the existing system

- `r6-hair-and-faces` stays the in-Studio primitive recipe system
  (CornerWedge locks, cel palette, measured proof gates, STOP
  rules). PhoenixSuite adds the rig-lock measurements, the
  grouped-mass/Bézier-lock construction contract and the fringe
  audit; when they conflict on proportions, the measured rig
  (RigCheck + visible-head guide) wins over assumed sizes.
- Run `RigCheck.inspect` on the neutral mannequin BEFORE styling;
  any issue = STOP, fix the rig first, do not style over a
  variant rig. Attach cosmetics through `RigCheck.attach`
  semantics (one rigid part, never weld across two animation
  chains, split or clear anything crossing the shoulder seam).
- TD read gates from R6.md §2/§6 (64/96/256px grayscale+color,
  ten idle/attack cycles, no iris/weapon-grip clipping) sit on
  top of the existing hair/face STOP gates, not instead of them.

## Execution contract (medium-effort proof) — mandatory, read first

Effort changes how deep each step goes, never which steps exist.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | unscaled neutral R6, Torso-center origin, facing −Z; RigCheck tol 0.025 |
| Visible head | measured a/b/c (starter .60/.57/.60), never Part.Size |
| Hair | grouped Bézier locks, iris coverage ≤.20, cap under locks |
| TD read | 64/96/256px grayscale+color, ten idle/attack cycles |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] RigCheck.inspect the neutral mannequin; fix rig before styling
2. [ ] Measure visible-head guide; state silhouette cues (80px test)
3. [ ] Build hair masses per R6.md §3 recipe; run fringe audit
4. [ ] Face per §4 coordinates; clothing per §5 atlas crops
5. [ ] Attach via RigCheck.attach semantics (one limb, no seam welds)
6. [ ] Evolution/TD gates §6; report what Studio still must verify

### Anti-skip rules

- No styling over a variant rig; no assumed head size; no delivery
  claim without the §6 read checks. GATE: RigCheck issues, fringe
  audit > .20, or failed 64px read = STOP, fix before proceeding.

## Honest status

Integrated and locally checked only (guide + Luau copied with
path adaptation; Luau not executed). NOT Studio-tested in this
integration — verify rig measurements, attachments and hair fit
on the target installation in Roblox Studio. Confirm
redistribution terms before publishing Astra-derived files as-is.
