---
description: Design a tower-defense map — path layout (single/dual/loop/maze/crossing) with length/coverage maths, placement zones and hills, theme visual recipe, difficulty modifiers, and Luau builder data.
argument-hint: "<map description, e.g. 'volcano dual-path map for intermediate players'>"
---

# /map — Tower-Defense Map Design

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Layout | single serpentine |
| Theme | village |
| Difficulty | beginner |
| Board | 160x160, path width 8 |
| Speeds | grunt 6 / runner 11 / boss 2.4 |
| Hills | >=4, 6-26 studs from path, >=16 apart |
| God-spot caps | <=30% coverage @range15, <=42% @range26 |
| Spot quality | >=20 good melee spots (>=30 studs @range15), >=3 quadrants, no dead lane |
| Dual fairness | >=2 branch-own hills per branch (merge hills count for neither) |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Lock layout identity + roles favoured/taxed
2. [ ] Publish waypoint list (axis-aligned, segments >=12) with path lengths + traverse times
3. [ ] Prove coverage caps and good melee spots with numbers
4. [ ] Place hills/blocked rects/chokes under the TdPlaceable contract
5. [ ] Specify theme recipe (hexes, materials, clockTime/fog, prop budget) + readability check
6. [ ] Set difficulty modifiers in band with geometry reasons
7. [ ] Emit Luau builder data and run check_td_maps.py, reporting its table
8. [ ] Spot-quality distribution + dead-lane + dual hill fairness numbers (checker table)

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Dual-branch equality only for dual layouts; blocked rects only where the layout uses them. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Failing checker, god spot over cap, boss traverse <100s, or hills under 4 = FAIL: fix geometry or argue the band explicitly, never ship silent numbers; checker not run = INCOMPLETE
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Design a complete, buildable TD map from this description:

**$ARGUMENTS**

Defaults if unspecified: single serpentine layout, village theme,
beginner difficulty, 160×160 board, path width 8. State assumptions
up front and proceed. Follow the `td-map-design` skill; worked
example is `examples/td_map_builder.luau` + `examples/check_td_maps.py`.

## Staged workflow

### Stage 1 — Layout identity
- Archetype: single / dual / loop / maze, and the one-sentence
  difficulty identity (what decision this map tests that others don't).
- Which roster roles it favours and which it taxes, honestly.

### Stage 2 — Path geometry (numbers, not vibes)
- Waypoint list as `{ x, z }` pairs on the 160×160 board,
  axis-aligned, segments ≥12 studs.
- Path length per branch, grunt/runner/boss traverse times
  (speeds 6/11/2.4), checked against the skill's bands.
- Best-spot coverage at range 15 and 26; prove no god spot
  (≤30% / ≤42% of path) and that good melee spots exist.

### Stage 3 — Placement zones
- Hills: ≥4, coordinates, 6–26 studs from path, ≥16 apart;
  hill-only units playable, ground pockets for AoE/support/economy.
- Blocked rects (walls/water/pads) with reasons; choke points named.
- Attribute contract: `TdPlaceable = "Ground" | "Hill"` surfaces
  only; path/props/portal/base carry none.

### Stage 4 — Theme visual recipe
- Palette hexes (ground/path/edge/hill/accent), materials,
  clockTime/fog, prop set from primitives with part budget.
- Readability check: path value gap, roster vs theme (who vanishes?),
  accent discipline, props off-path with footprint pads.

### Stage 5 — Difficulty modifiers + builder data
- `enemyHpScale` / `rewardScale` / `bossSpeedScale` in band, with
  the geometry reason for each; map-select card text.
- Luau layout/theme table entry in `td_map_builder.luau` format,
  then run `python3 examples/check_td_maps.py` and report its table,
  plus `simulate_td_match.py` for this layout (Normal clear, base
  HP, boss TTK — geometry is balance, modifiers price it).
  A failing check is a design question: fix the layout or argue the
  band, say which.

Original designs only — no copied maps, names, or emblems from
existing games/anime.
