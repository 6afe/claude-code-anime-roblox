---
name: first-principles-generation
description: Use when generating an original anime Roblox R6 character from a description or reference image instead of using premade/free-model assets — decompose the description into design primitives and tweakable parameters (silhouette shapes, R6 proportion ratios, palette, hair mass, outfit layers, accessories), generate clothing textures and faces programmatically, vary designs with seeds, translate vague feedback ("more anime", "cuter", "scarier villain", "more legendary") into concrete parameter changes, and refine in a blockout → screenshot → adjust loop. The mindset skill behind every other skill in this plugin.
---

# First-Principles Character Generation

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| IP | original only, guardrail first |
| Seed | explicit, variants reproducible |
| Parameters | every dial named/ranged/defaulted |
| Iteration | one slot changed per round, scored against spec |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Run IP guardrail
2. [ ] Decompose description into design primitives
3. [ ] Generate from parameters, never fetch premade assets
4. [ ] Produce seeded variant family
5. [ ] Translate feedback into parameter deltas
6. [ ] Run refinement loop with scores
7. [ ] Sweep pitfalls
8. [ ] Complete checklist

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Reference-image row only when no image was provided. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Premade/free-model dependency, copied design, or unseeded output = FAIL; refinement without scoring = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Core philosophy: **do not reach for ready-made libraries, free models,
or copied assets. Know how to generate and build the character from
first principles, following the user's description.** A description —
"sleepy star mage, oversized hat, legendary" — is a specification.
Your job is to compile it into shapes, numbers, and code, then refine
until the render matches the intent.

Why this beats asset-hunting:

- **Originality is automatic.** A character assembled from your own
  primitives cannot accidentally be someone else's IP, a stolen free
  model, or a backdoored script (free models are the #1 malware vector
  in Roblox games).
- **Everything is tweakable.** "Hair 20% bigger, palette colder" is a
  parameter edit, not a new search through the Toolbox.
- **Consistency.** A roster generated from one parameter system shares
  a visual language; a roster of random free models looks like a
  yard sale.
- **Reproducibility.** Seed + parameters = the exact character, forever,
  on any machine. Assets get deleted, moderated, or paywalled.

## IP guardrail — retained, non-negotiable

Generating from primitives does not license copying a design. If the
user's description or reference image is a copyrighted anime/game
character, generate an **original inspired-by** character: keep generic
genre elements (element, archetype, mood), change the distinctive
combination (signature hair shape + outfit + palette + emblem + weapon).
The user's own original characters (OCs) can be replicated closely.
Never trace official art into a clothing texture or face decal, and
never reproduce logos/emblems. Roblox moderation removes infringing
assets and repeat offenses risk the account.

## 1. Decompose: description → design primitives

Never jump from words to modeling. First compile the description into
a parameter sheet. Every character, however described, decomposes into
the same primitive slots:

| Slot | Primitives to decide | Example parameters |
|---|---|---|
| Silhouette | 2–3 identifying shapes, negative space, asymmetry | hat cone height 1.4 studs, coat flare angle 25°, one oversized pauldron |
| Proportions (on R6) | hair volume vs head, accessory scale, skirt/coat length | hair mass 1.35× head width, hat brim 2.2 studs |
| Palette | dominant / support / accent hues, value plan | base hue 258°, accent hue 45°, 60-30-10 |
| Hair mass | base cap shape, spike count/length/direction, tails | 14 spikes, length 0.5–0.9, upward bias 0.7 |
| Face | eye shape/size/spacing, brow angle, mouth, blush | eye height 0.28 face, brow tilt −12° |
| Outfit layers | base garment, overlay, trim, emblem, footwear | robe + open jacket + gold trim + star emblem |
| Accessories | hat, ears, horns, wings, tail, jewelry | crescent hairpin, floating orbs ×3 |
| Weapon / prop | silhouette shape, scale vs body, element cue | staff 4.5 studs, orb radius 0.35 |
| Rarity signals | material, glow, particle budget, extra geometry | emissive trim, aura, floating shards |
| Personality read | shape language, posture, expression | circles + droopy lids = sleepy-cute |

Rules of decomposition:

1. **Every adjective must land in a slot.** "Sleepy" → droopy eyelids,
   soft circles, muted palette, slumped idle. If an adjective has no
   parameter, you haven't understood it yet.
2. **Numbers, not vibes, in the sheet.** "Big hat" is not a parameter;
   "cone height 1.4, brim Ø 2.2, tilt 8°" is. Numbers are what make
   iteration and seeded variation possible.
3. **State defaults explicitly.** Missing slot? Fill it with a strong
   default, mark it `(default)`, keep moving. The user corrects
   parameters far faster than they answer questionnaires.
4. **One signature.** Pick the single element a player recognizes at
   40 studs (hat, twin-tails, giant sword). Budget detail there;
   simplify everything else.

### Parameter sheet format

Keep it as data (JSON/Lua table/Python dict) so generators consume it
directly — this is the contract between design and code:

```json
{
  "name": "sleepy_star_mage",
  "seed": 42,
  "rarity": "legendary",
  "shape_language": { "circle": 0.7, "triangle": 0.2, "square": 0.1 },
  "palette": { "base_hue": 258, "harmony": "split-complementary",
               "saturation": 0.55, "value_contrast": 0.65 },
  "hair": { "style": "long_straight", "volume": 1.3, "spikes": 6,
            "length": 1.6, "color_hue": 270 },
  "face": { "eye_height": 0.30, "eye_spacing": 0.34, "brow_tilt": -6,
            "lid_droop": 0.45, "mouth": "small_o", "blush": 0.6 },
  "outfit": { "layers": ["robe", "open_jacket", "belt", "boots"],
              "trim": "gold", "emblem": "crescent" },
  "accessories": ["oversized_wizard_hat", "floating_orbs_x3"],
  "weapon": { "type": "staff", "length_studs": 4.5, "orb": true }
}
```

## 2. Generate, don't fetch

For each slot, prefer the most procedural construction that reaches
the quality bar:

| Element | Generate it by | Not by |
|---|---|---|
| Clothing texture | Drawing the 585×559 template with code (PIL) from palette + layer spec — see `roblox-clothing`, `examples/generate_clothing.py` | Downloading someone's shirt, tracing official art |
| Face decal | Drawing eyes/brows/mouth from primitives (ellipses, arcs, gradients) on a transparent canvas | Copying a face ID from the catalog |
| Hair | Placing spike/tail primitives by math (seeded) in Blender, or welded MeshParts | Free-model hair with unknown origin |
| Palette | Hue-harmony math + value plan (see `character-design-systems`, `examples/generate_palette.py`) | Eyeballing random hex codes |
| Accessories | Lathe/extrude/primitive composition (hat = cone + torus brim; orb = sphere + emissive) | Toolbox accessories |
| Weapon | Primitive composition: blade = flattened, tapered box; guard = box/cylinder | Free-model swords |
| Aura / VFX | ParticleEmitter parameters derived from element + rarity | Copied VFX packs |

Hand-drawing/generating vs tools — choose deliberately:

- **Code-drawn (PIL)**: clothing templates, faces, emblems, gradients,
  cel shading bands. Perfectly seam-aligned, infinitely re-runnable,
  palette swaps are free. This is the default for anything flat.
- **Blender (bpy)**: hair masses, hats, weapons, coat flares — anything
  with real 3D silhouette. Script the blockout from parameters
  (`examples/anime_blockout.py`), sculpt only the signature piece.
- **Roblox templates/Studio**: assembly, welds, Motor6D checks,
  screenshot iteration. Studio is the test bench, not the drawing tool.
- **Hand-painting**: only for final polish on a locked design (texture
  detail a generator can't express). If you're hand-painting something
  you'll need 30 variants of, you should have generated it.

## 3. Seeded variation: one design, a family

A seed turns one parameter sheet into a family — roster filler, shiny
variants, evolution stages, NPC crowds:

```python
import random

def vary(spec: dict, seed: int, amount: float = 0.15) -> dict:
    """Jitter numeric parameters ±amount around the locked design.
    Same seed -> same character, always. Identity slots (emblem,
    signature accessory, rarity) are never jittered."""
    rng = random.Random(seed)
    out = {**spec}
    for key in ("hair_volume", "spike_length", "hat_tilt"):
        out[key] = spec[key] * rng.uniform(1 - amount, 1 + amount)
    out["palette_hue"] = (spec["palette_hue"] + rng.uniform(-12, 12)) % 360
    return out
```

Variation rules:

- **Lock identity, jitter execution.** Signature shape, emblem, and
  rarity signals stay fixed; sizes, angles, and hues move a little.
- **Record the seed in the unit config.** A bug report "unit looks
  wrong" is only actionable if the exact variant is reproducible.
- **Evolution = directed variation, not random.** Each stage moves
  specific parameters one way (hair longer, trim brighter, +1 floating
  shard) so the family reads as growth, not noise.
- **Shiny = palette transform.** Rotate hue by a fixed offset
  (e.g. +140°) or invert value plan; keep geometry identical so
  players recognize the unit instantly.

## 4. Translating vague feedback into parameter changes

Users describe feelings; you edit numbers. Translate, apply, show:

| User says | Parameter changes (apply several, state them) |
|---|---|
| "More anime" | Eye height +30%, iris gradient + highlight, hair volume +25%, sharper spike tips, cel-shading contrast up, palette saturation +0.15, blush on |
| "Cuter" | Shape language → circles, hair volume up, eye spacing wider, lid droop up, mouth smaller, palette lighter/softer (value up, saturation down), accessories rounder/oversized |
| "Scarier villain" | Shape language → triangles, brow tilt steep negative, eyes narrower + glowing iris, palette darker/desaturated with one hot accent, sharper/longer spikes, asymmetry, taller silhouette (hat/horns), tattered layer edges |
| "More legendary" | Add rarity signals: emissive trim, floating elements, aura particles, gold/white value pop, +1 signature accessory, weapon scale +15%, idle pose more regal |
| "Too plain / boring" | Add asymmetry, one oversized element, accent color pop, emblem, layered outfit (add an overlay garment) |
| "Too busy / muddy" | Cut accent count to one, raise value contrast between hair/outfit/skin, simplify emblem, remove smallest accessories |
| "Doesn't read at distance" | Silhouette first: bigger hair mass or hat, stronger value separation, fewer mid-tone details, weapon angle diagonal |
| "More like a mage / knight / idol" | Swap outfit layer grammar + weapon silhouette + shape language (see `character-design-systems` outfit grammar) |

Always report the translation back: "Made her cuter: eyes +25% and
wider-set, hair volume 1.3→1.55, palette softened, added blush."
The user learns the parameter language and feedback gets precise.

## 5. Iterative refinement loop

Generation is a loop, not a one-shot:

1. **Blockout.** Build the parameter sheet into crude geometry/textures
   fast — colored boxes, cone hair, flat palette. Ugly is fine; wrong
   proportions are not. (`examples/anime_blockout.py` is this step.)
2. **Screenshot vs intent.** Render/screenshot at TD camera distance
   *and* close-up. Compare against the one-sentence concept and the
   signature element — not against "does it look good" in abstract.
3. **Diagnose by slot.** Name which parameter is off ("hat reads, hair
   mass too small, palette muddy against grass") before touching
   anything. Exactly one slot per iteration — multi-slot changes make the
   score delta unattributable and void the round.
4. **Adjust parameters, re-generate.** Never hand-nudge the output
   file; edit the spec and re-run the generator, or the next variant
   loses the fix.
5. **Lock, then polish.** When silhouette + palette + face read at
   distance, freeze the spec (commit it with the unit config) and only
   then spend on detail: texture painting, sculpt refinement, VFX.

Stop conditions: reads at 40 studs in a crowd, signature identifiable
in silhouette-only (black fill), palette separates from map colors,
and the user recognizes their description in it. Perfection beyond
that is budget stolen from the next unit.

## 6. Reference images through the same lens

A reference image is just a description in pixels (full pipeline:
`image-to-roblox-character`). Extract the same parameter sheet —
silhouette shapes, palette hues, hair mass, layer list — then generate
from the sheet. Never trace the image into textures. If the reference
is copyrighted, the sheet itself must be transformed (different
signature combination) before generation, per the IP guardrail above.

## Pitfalls

- **Asset-first thinking**: searching the Toolbox before decomposing
  the description. Decompose first; you'll usually find you need
  nothing external.
- **Vibe parameters**: "cool hair" in a spec. If it isn't a number or
  a named primitive, it can't be generated, varied, or fixed.
- **Editing outputs instead of specs**: hand-fixing a generated PNG
  breaks regeneration. Fix the generator or the parameters.
- **Random without seed**: unseeded variation can't be reproduced,
  debugged, or shipped consistently.
- **Over-generating**: procedural everything, including the one
  signature piece that deserved sculpting. Generate the system,
  hand-craft the signature.
- **Copying via parameters**: recreating a copyrighted character's
  exact signature combination "from primitives" is still copying.
  Originality lives in the design, not the construction method.
- **Skipping the distance check**: a generated character judged only
  in close-up will fail in an actual TD camera.

## Checklist

- [ ] Description decomposed into a parameter sheet (all slots filled,
      defaults marked)
- [ ] One signature element chosen and budgeted
- [ ] Palette generated from harmony math, hex codes recorded
- [ ] Clothing/face drawn programmatically from the spec
- [ ] Hair/accessories/weapon built from primitives at R6 scale
- [ ] Seed recorded; variation locks identity slots
- [ ] Blockout screenshotted at TD distance vs one-sentence concept
- [ ] Feedback translated to named parameter changes, reported back
- [ ] Spec committed alongside the unit config; no external assets,
      no copied IP
