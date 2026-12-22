---
description: Design a full anime tower-defense unit — character concept, rarity, stats/upgrades table, abilities, evolution, animation/VFX hooks, Luau config code, and a balancing sanity check.
argument-hint: "<unit description, e.g. 'legendary frost archer, slows enemies, evolves into blizzard queen'>"
---

Read skills/phoenix-suite-r6/SKILL.md from this plugin first. Its 1.13.0 contract governs when older examples conflict. 

Neutral rig must be established before implementation. Finish with the evidence table and actual file paths. Run lune run examples/rig_check_test.luau. STOP on missing results.

Use the live assembled unit for Studio proof. Never transfer the art shell dimensions to the physical head.

# /unit — Full Tower-Defense Unit Design

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rarity | Epic |
| Rig | R6 |
| Placement | ground, single-target DPS + one utility effect |
| Upgrades | 5 levels (base + upgrades in one table) |
| Evolution | only Legendary+ unless user demands |
| Sell value | 70% of total invested unless game economy says otherwise |
| Visual recipe | icon shape by rarity, bbox W×H, palette contrast internal ≥3.0 / vs themes ≥2.2, parts ≤45 at T1/T5/evolution |
| Fairness | pool ≥2 per rarity after adding; Normal clearable without this unit if Legendary+ |
| Active/evolution | structured Actives/Evolutions row + engine handler + sim mirror; VFX recipe peak within rarity cap; animation archetype + roster timing |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Lock concept (name, role, element, accent hex, placement + limit)
2. [ ] Define combat identity (targeting, attack shape in studs, status numbers + stacking)
3. [ ] Set rarity economy (placement + total investment vs tier band)
4. [ ] Fill stats/upgrades table with honest DPS per row
5. [ ] Specify passive/active abilities with costs
6. [ ] Specify evolution or none + reason
7. [ ] Add animation/VFX/sound hooks + performance note
8. [ ] Emit --!strict Luau config with exported type
9. [ ] Run balancing sanity math and give verdict + first number to change
10. [ ] Visual recipe fields (icon shape, bbox, contrast, T5/evolution parts) + pool/fairness check
11. [ ] Visual built with skills/anime-td-unit-style (chibi shell, hair ≥2.1 wide, oversized weapon, aura tier = rarity) and proof rendered from the exact part table
12. [ ] Active kind handled in engine + sim auto-fire policy; VFX bridge recipe; `check_r6_recipes.py` passes
13. [ ] Finish checklist + IP note

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Evolution only below Legendary; active ability only below Legendary (passive still mandatory). Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Upgrade under +25% power with no new effect, AoE DPS/$ beating single-target, permanent-stun uptime, or balance verdict without the math = FAIL; missing stats table = sketch, label INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Design a complete, implementable tower-defense unit from this
description:

**$ARGUMENTS**

Defaults if unspecified: Epic rarity, R6 rig, ground placement, single-
target DPS with one utility effect, 5 upgrade levels, no evolution
unless Legendary+. State assumptions up front and proceed.

## Original-design IP rule

Original character and abilities only — no existing anime/game
character, signature weapon, named technique, or emblem. Genre
archetypes (frost archer, flame swordsman) are fine; a specific
franchise character with renamed stats is not. If $ARGUMENTS asks for
one, redesign to an original unit and say what changed.

## Staged workflow

### Stage 1 — Character concept
- Name (original), title/epithet, one-sentence fantasy.
- Archetype + class/role: DPS / AoE / Sniper / Support / Slow /
  Economy / Summoner / Hybrid. One primary role; hybrids pay for it
  in stats.
- Element/theme and accent color (drives palette, VFX, UI).
- Visual summary: silhouette hook, hair, outfit direction, weapon —
  brief here; full design is `/character` + `/outfit` territory.
- Rarity tier and what it buys visually and mechanically (see
  Stage 3). Placement type: ground / hill / both; placement limit
  (e.g. max 4 placed, Mythic often 1–2).

### Stage 2 — Core combat identity
- Targeting: First / Last / Strongest / Weakest / Closest; default.
- Attack shape: single-target, pierce line, cone, circle AoE,
  chain, projectile vs hitscan vs melee arc. Radius/length in studs.
- Damage type and interactions: physical/magic, vs flying, vs
  armored/shielded, status effects (slow %, burn DoT, stun, bleed)
  with durations and stacking rules (refresh vs stack, caps).
- The one thing this unit does that no other unit does — if nothing,
  redesign until there is. Roster overlap check if roster is known:
  role coverage, counter availability, black-fill silhouette vs
  roster-mates (tower-defense-units §16, examples/unit-roster-design.md).

### Stage 3 — Rarity & economy
- Rarity: Common / Rare / Epic / Legendary / Mythic / Secret.
- Placement cost and total investment target for the tier
  (e.g. Common ~$300 total, Epic ~$6k, Legendary ~$25k,
  Mythic ~$60k+ — adjust to the game's economy if known, else
  state the assumed economy).
- Obtain method if relevant: summon banner, shop, evolution-only,
  event. Trade/evolve restrictions if the game has them.

### Stage 4 — Stats & upgrades table
Table with one row per level (base + each upgrade, typically 4–6
upgrades). Columns:
Level | Cost | Damage | SPA (sec/attack) | Range (studs) |
DPS | Special (effect values at this level)
- DPS computed honestly (Damage ÷ SPA; AoE noted as per-target).
- Each upgrade must feel like something: new effect, visible range
  jump, or ≥25% power gain. No +5% filler upgrades.
- Max level = identity complete: final effect unlock or transform.
- Sell value rule (e.g. 70% of total invested) if the game uses it.

### Stage 5 — Abilities
- Passive (always on, one line, exact numbers).
- Active ability if Legendary+: name, cooldown, duration, effect,
  targeting (self-buff / AoE nuke / global), animation/VFX moment.
  Actives must have a cost: cooldown, unit pauses attacking, or
  charge-up. Free power is bad design.
- On-place / on-upgrade / on-sell effects if any.
- Synergies and counters: which units it pairs with, which enemy
  types counter it (flying, stun-immune, speedsters).

### Stage 6 — Evolution (if applicable)
- Evolved form: new name/title, visual changes (hair, outfit,
  aura, weapon — silhouette must change, not just recolor).
- Requirements: materials/currency, prerequisite level, quest kills.
- Stat/ability deltas vs base form (table or clear list) and the
  new identity unlocked. Evolution = new unit feel, not +20%.

### Stage 7 — Animation & VFX hooks
- Idle attitude (archetype pose), attack animation type + contact
  timing, flourish idle if rare+, ability/ultimate animation beat.
- VFX: projectile/arc look, impact effect, aura, status-effect
  visual on enemies — all in accent palette. Sound hooks: attack,
  ability, placement voice line (original line, no franchise quotes).
- Performance note: particle counts, pooled effects, offscreen
  behavior for many placed copies.

### Stage 8 — Luau config code
Provide a `--!strict` Luau module returning the unit config table:
id, name, rarity, element, placement, costs, per-level stats array,
abilities, evolution reference, animation/VFX asset ID placeholders.
Config as data only — no behavior code mixed in. Types exported
(`export type UnitConfig = ...`) so the TD framework can type-check
every unit against one schema. Placeholder IDs marked
`rbxassetid://0 -- TODO publish under group`.

### Stage 9 — Balancing sanity check
Do the math, don't hand-wave:
- DPS per $1,000 total investment at base, mid, and max level;
  compare against tier expectations stated in Stage 3.
- Time-to-kill vs a reference enemy (state assumed enemy HP at the
  wave this unit is affordable).
- Range coverage: path length covered vs comparable units; sniper
  range must be paid for in SPA or damage.
- Status value: slow % × duration uptime; stun uptime cap check
  (permanent stun chains = broken; add immunity/diminishing rule).
- AoE multiplier: expected targets hit; AoE DPS must trail
  single-target DPS per dollar.
- Placement limit × max DPS = total board power contribution.
- Max-tier DPS/100 inside the role band (§16); efficiency falls from
  tier 1 to max. If the unit joins the example roster, add it to
  `examples/unit_roster.luau` + a structured row in
  `examples/td_combat_data.luau`, then run `check_td_balance.py`
  AND `simulate_td_match.py` (bands alone lie about uptime; the
  sim plays 30 waves on 4 maps — report base HP + boss TTK).
- Verdict: balanced / overtuned / undertuned, with the exact number
  you'd change first if playtesting disagrees.

### Stage 10 — Checklist
Checkboxes: concept locked → stats table → abilities → evolution →
character/outfit handoff → animations (contact markers) → VFX →
config code in repo → in-game test (solo, full board, late waves)
→ balance pass with real enemy HP curve.

## Output format

Reply with exactly these sections, in order:

1. **Assumptions** (only if defaults were chosen; else omit)
2. **Concept** — name, title, fantasy, archetype, role, element,
   accent hex, rarity, placement + limit
3. **Combat identity** — targeting, attack shape, damage type,
   status effects, unique hook
4. **Stats & upgrades** — full table incl. DPS column + sell rule
5. **Abilities** — passive, active (if any), synergies/counters
6. **Evolution** — or "none" + reason
7. **Animation & VFX hooks** — idle, attack, ability, aura, sounds
8. **Luau config** — strict-typed config module code block
9. **Balancing sanity check** — the math + verdict
10. **Checklist** — checkboxes
11. **IP note** — one line confirming original design

Numbers everywhere: costs, DPS, studs, seconds, percentages.
A unit design without a stats table and balance math is a sketch,
not a design.

## Quality proof (v1.9, mandatory)

Hair is layered strands, never slabs: use `hair_recipes.luau` quality
tiers (low/td/hero) and cel roles. Before calling a character/unit
done, run `python3 examples/render_r6_proof.py`, LOOK at
`output/hair_proof.png` (front/side/back + TD-distance thumb), and
pass `python3 examples/check_r6_recipes.py`. Clothing: judge the
preview sheet's TD-distance strip and the measured skin-blend gate.
No render look = unverified, say so.
