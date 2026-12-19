---
name: td-map-design
description: Design anime tower-defense maps for Roblox — path layouts (single serpentine, dual merge, spiral loop, walled maze) with path-length/exposure/coverage maths, placement zones (Ground/Hill attribute contract, hills, blocked rects, choke points, god-spot checks), map themes (village, volcano, snow, sky) with palette/material/lighting/prop recipes that keep the path readable, difficulty modifiers, and a data-driven Luau map builder generated from primitives. Use when creating or reskinning a TD map, laying out enemy paths, placing hills, balancing map difficulty, or writing map-builder code.
---

# TD Map Design — Layouts, Zones, Themes

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Board | 160x160, path width 8 |
| Speeds | 6/11/2.4 grunt/runner/boss, boss traverse >=100s |
| Coverage caps | <=30% @15, <=42% @26 |
| Hills | >=4, 6-26 from path, >=16 apart |
| Contract | TdPlaceable Ground/Hill surfaces only |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Compute the three defining numbers (length, traverse, coverage)
2. [ ] Choose layout archetype + identity
3. [ ] Place zones/hills/blocked rects under contract
4. [ ] Specify theme with readability first
5. [ ] Set difficulty modifiers in band
6. [ ] Emit builder Luau
7. [ ] Run checker and report table
8. [ ] Sweep pitfalls + checklist

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Branch-equality only for dual layouts. Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** God spot over cap, boss <100s, <4 hills, or checker failing/not run = FAIL/INCOMPLETE respectively; theme that hides path or units = FAIL
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


A map is a balance object, not scenery. Path length decides how long
enemies are under fire; placement zones decide which roster roles
shine; theme decides whether players can read any of it at TD camera
distance. Worked example: `examples/td_map_builder.luau` (5 layouts ×
5 themes from primitives) + `examples/check_td_maps.py` (parses the
layout tables and asserts every number below). Run the checker after
any layout edit — a moved waypoint is a balance change.

Board contract used throughout: **160×160 studs, path width 8, ground
top y=0**, axis-aligned lanes, unit ranges 12–15 (melee), 18–26
(mid), 26–38 (sniper). Enemy speeds from `td_enemy_waves.luau`:
grunt 6, runner 11, boss 2.4 studs/s.

## 1. The three numbers that define a layout

1. **Path length** (studs, per branch). Traverse time = length /
   speed. Bands that work with the roster/wave maths:
   single 380–480, dual 180–260 *per branch*, loop 500–620,
   maze 460–580. Grunt traverse must be ≥30s (reaction time) and
   boss traverse ≥100s, or the 150s enrage becomes an instant leak
   instead of pressure.
2. **Coverage** of a spot = studs of path inside a unit's range.
   Time-in-range = coverage / enemy speed; hits landed ≈
   time-in-range / SPA. A melee spot (range 15) is *good* at ≥30
   studs of path (≈5s of grunt fire, ~6 Toma hits), great at ≥45.
   **God-spot rule:** no single spot may cover >30% of total path at
   range 15 or >42% at range 26 — past that, one unit + buffs solves
   the map and placement stops being a decision. Inside corners
   (seeing two lanes) are the intended best spots; that is enough.
3. **Candidate spots**: points on a 4-stud grid ≥6 studs from the
   path centreline and outside blocked rects. Want ≥200 so the
   40-unit cap is a choice, not a Tetris puzzle. Maze walls cut this
   number on purpose; below ~150 the map plays cramped.

## 2. Layout archetypes

### Single serpentine (beginner) — 424 studs, 6 turns

```
spawn ──────────────┐
                    │
  ┌─────────────────┘
  │
  └─────────────────┐
                    │
                    └──── base
```

Lanes 32 studs apart: a range-15 unit between lanes touches both
lanes' edges but only *covers* one well; a range-26 unit between
lanes covers both — that is the mid-game power fantasy, priced by
the unit, not given by the map. Hills between lanes (4) make the
hill sniper the tutorial lesson. Difficulty modifiers all 1.0:
this is the map wave balance is tuned on.

### Dual merge (intermediate) — 2 × 204 studs

Two spawns, branches merge ~60 studs before the base. Branches must
be **equal length (±4 studs)** or one side is the free side and
everyone stacks the other. Waves split evenly; boss + escort take
one branch, alternating, so neither side can be abandoned. The
merge lane is the shared choke — good for AoE/chain, but a team that
only builds there leaks both entries early. Hills: ≥2 per branch +
merge cover (6 total), or hill-only units are half-playable.
Compensate split attention: `rewardScale 1.15`, `enemyHpScale 0.95`,
`bossSpeedScale 0.7` (204 studs at boss speed is only 85s).

### Spiral loop (intermediate) — 554 studs, base near centre

Path rings inward; inner-ring spots see the path pass twice (early
outer pass + late inner pass), outer spots once. That gradient *is*
the map: premium centre, cheap rim. Put one hill in the centre
pocket and accept it is the best spot — coverage maths keeps it
under the god-spot cap because the outer ring is far away. Long path
⇒ `enemyHpScale 1.05`, `rewardScale 1.1`. "Defend the shrine"
framing: base crystal in the middle reads instantly.

### Walled maze (advanced) — 504 studs, column lanes

Vertical lanes 30 studs apart with **blocked rects** (walls) between
them, gaps only at the turns. Walls remove open-field spots, so
placement pockets at lane ends — where a unit sees the turn *and*
both lane mouths — become the puzzle. Hills pushed to the rim:
hill snipers are deliberately weaker here, ground AoE/chain
stronger; a map that favours different roster slots is content, a
map that favours the same slot is a reskin. `enemyHpScale 1.1`,
`rewardScale 1.2` — hardest geometry pays most.

### Layout rules (all archetypes)

- Segments ≥12 studs; hairpins shorter than that make First/Last
  targeting flicker and melee units whiff turns.
- Turns are value: each turn creates inside-corner spots. 4–8 turns
  per branch is the sweet spot; 0 turns = a corridor (only snipers
  matter), 14+ = coverage everywhere (placement stops mattering).
- Spawn and base on opposite edges (loop excepted). Portal/base
  visuals must not sit on placeable ground.
- Never cross the path over itself without a bridge + per-segment
  enemy height; a flat crossing reads as a junction and players
  expect enemies to turn there.
- One layout = one difficulty identity. Reskins (themes) never move
  geometry, so balance data survives them.

## 3. Placement zones

Contract with `td_placement_system.luau`: surfaces carry attribute
`TdPlaceable = "Ground" | "Hill"`; everything else (path, walls,
props, portal, base) carries **no attribute** and the placement
raycast rejects it. Build zones so the attribute map and the visual
map agree exactly:

- **Ground**: one slab, top y=0. Path boxes sit 0.24 studs proud, so
  clicking the path hits the path (rejected) and clicking beside it
  places on ground. Unit centres ~5 studs from the centreline is
  intended — melee range 12 must reach the lane.
- **Hills**: 12×12 platforms, top y=4, attribute `"Hill"`. ≥4 per
  map, 6–26 studs from the path (closer = melee could stand there;
  farther = sniper range wasted), pairwise ≥16 studs apart (two
  adjacent hills are one nest, not two decisions). Hill height is
  visual/identity; do **not** add a hidden range bonus — if hills
  buff range, put it in unit config where players can read it.
  Every map must keep hill-only units playable, and ground-only
  units must never be forced onto a map with no good ground pockets.
- **Blocked rects**: walls, water, lava, building pads. No attribute,
  footprint pad slightly larger than the visual so units never clip
  props. Decoration that *looks* solid but accepts placement (or
  vice versa) is a bug players will report as unfair.
- **Chokes**: where lanes pass within one AoE diameter (≤16 studs)
  or merge. Design 2–4 per map; count them in the layout notes.
  Slow/control value is choke value — a map with no choke silently
  nerfs Luma/Bellkeeper.
- **Economy/support pockets**: safe spots far from the path still
  need to exist (Noa, Hina aura range 20–26). If every good spot is
  a damage spot, support placement becomes a sacrifice instead of a
  choice.

## 4. Themes — readability first, then beauty

Theme = palette + materials + lighting + props. **Never geometry.**
Rules that keep a theme playable:

- **Path value gap**: path vs ground must differ strongly in value
  (light path on mid ground, or dark path on pale ground). Squint
  test at 100 studs: the path route must be traceable in one glance.
- **Enemy/unit separation**: enemies are dark/desaturated, units
  saturated with rarity trim. Neither may match the path colour.
  Check the *roster* against each theme (white hair on snow, ember
  coat on volcano) — a unit that vanishes on one map is a theme bug.
- **Accent discipline**: one accent colour (portal, base crystal,
  hill trim, lanterns). Accents mark *interactive* things; if
  decoration glows everywhere, nothing does.
- **Props from primitives**, seeded, ≥11 studs from the path
  centreline, off hills/blocked rects, ≤~56 per map, each on a
  footprint pad. Cap PointLights (lanterns) — 10 lights max, the
  rest emissive-only. Props never overhang the path (enemy
  silhouettes must stay clean).

| Theme | Ground / path (hex) | Materials | Light | Props | Watch out |
|---|---|---|---|---|---|
| village | `#7FA653` / `#D9C7A7` | Grass / Sand | 14.5, fog 600 | tree, house, lantern, fence | red accents vs Kaen/Hina trim |
| volcano | `#3A3230` / `#8C7A6B`, ember edge `#E8873A` | Slate / Cobblestone | 17.8, fog 380 | rock, crystal, dead tree, lantern | lava only on blocked pads, never under placeable ground |
| snow | `#DCE9F2` / `#7A8CA3` (inverted) | Snow / Slate | 10.5, fog 450 | pine, rock, lantern, snowman | pale units (Luma, Bellkeeper) need dark clothing to read |
| sky | `#8FCB9B` / `#F2E8CF`, gold edge | Grass / Sand | 12.0, fog 800 | cloud, tree, crystal, lantern | board edge is void — bounds and visuals must agree |

Visual recipe per theme (all primitives, in the builder): ground
slab + path boxes with edge lines + corner overlap; portal = 2
pillars + lintel + translucent neon veil; base = platform + floating
accent crystal; hills = rock platform + accent trim ring; sky adds
an inverted-wedge island underside and clouds below board level;
volcano/snow swap prop sets and fog, not shapes. Lighting values
live in the theme table; the caller applies them (one active map),
the builder never mutates global `Lighting`.

## 5. Difficulty modifiers

Geometry difficulty is compensated in data, not by retuning waves:
`enemyHpScale` 0.85–1.2, `rewardScale` 1.0–1.3, `bossSpeedScale`
0.6–1.0. Longer path ⇒ HP scale up (more time under fire); split or
constrained placement ⇒ reward scale up; short branch ⇒ boss speed
down. Publish modifiers on the map-select card — hidden difficulty
multipliers feel like cheating when discovered. Map-select also
shows: layout name, path length, hills count, recommended roles
(e.g. maze: "AoE/chain favoured, hill snipers weaker").

## 6. Builder pattern (Luau)

`examples/td_map_builder.luau`: layouts/themes as data tables
(waypoints as `{ x, z }` pairs so the Python checker can parse
them), `build(layoutId, themeId, origin, seed)` returns the model +
world-space branch waypoints for the enemy system + path lengths.
Seeded `Random` props: same seed = same map, so bug reports
reproduce. `coverageAt(layout, x, z, range)` samples the path for
spot rating in tools/UI. Everything anchored, `CanCollide=false`,
`CanQuery=true` except pure VFX (edge lines, veil, trim) — the
placement raycast is the only physics the map needs.

Part budget: ground 1 + path ~2/segment + hills 2 each + props
≤56×~5 ≈ **under 400 parts** per map. If a theme needs more, merge
static decoration or cut props; never cut path/zone clarity.

## 7. Pitfalls

- Designing the pretty map first and discovering the god spot in
  playtest. Run coverage maths before building props.
- Hills as decoration: a hill 40 studs from the path is a statue.
  Check 6–26 studs, every map, in the checker.
- Dual branches of unequal length, or a boss branch players can
  predict and abandon.
- Theme reskin that moves a wall "for looks" and silently changes
  balance. Geometry is frozen per layout; themes are paint.
- Props overhanging lanes, glowing decoration competing with the
  portal/base accents, lava/water under placeable ground.
- Placement attribute on a visual trim piece (clicks land on trim,
  get rejected, players call it a bug). VFX parts: `CanQuery=false`.
- Fog/clockTime that hides the far spawn. If players cannot see the
  next wave enter, the map is unfair at any difficulty.

## 9. Engine Integration (Maps Are Data the Match Consumes)

`td_match_engine.luau` takes one Layout table directly: branches are
the movement paths (dual splits spawns evenly per branch, boss +
escort included), `enemyHpScale`/`rewardScale` multiply HP/rewards,
`bossSpeedScale` multiplies boss speed (dual 0.7 compensates the
short branch). Placement spots come from the built map's
`TdPlaceable` attributes, hills included — if the builder and the
layout table disagree, placement breaks, so geometry changes go
through the layout table + `check_td_maps.py` + a full
`simulate_td_match.py` run on that map (Normal must still clear with
base ≥40; loop/maze boss TTK runs long because DPS is spread —
that is geometry, priced into the modifiers).

## 10. Spot-Quality Distribution (Round 4)

Best-spot coverage caps stop god spots; they say nothing about
whether placement is a *choice*. The checker now also asserts, per
layout: ≥20 good melee spots (≥30 studs of path inside range 15;
actual: single 24, dual 75, loop 105, maze 36) spread over ≥3 board
quadrants (actual: 4 everywhere), zero dead-lane path samples (every
path point within range 15 of some legal spot), and on dual, ≥2
branch-own hills per branch (hills within sniper range of that
branch only — merge-lane hills count for neither side, so neither
branch is hill-starved). A map with one solved tile and 200 useless
spots passes the old caps and fails these — that is the point.
Theme readability is likewise machine-checked in
`audit_td_fairness.py`: path-vs-ground contrast ≥1.5 per theme and
every roster palette reads (≥2.2) on every theme ground.

## 11. Braided Dual + Sakura (Round 5)

`crossing` (Hourglass Crossing, 2×284) braids branches through the
centre: centre units see both branches, entry defence cannot be
shared, boss branch alternates by wave. Braided layouts still owe
equal branch lengths, merge at base, ≥2 branch-own hills per branch,
and a reward premium over plain dual (checker-enforced). Fifth theme
`sakura`: dusk violet ground, pale path, pink accent/edge only —
never path fill, or pink-haired units vanish on it. Every theme owes
path/ground contrast ≥1.5 and roster readability ≥2.2 (audit).

## 8. Checklist

- [ ] Layout archetype + difficulty identity stated; path length in band
- [ ] Grunt traverse ≥30s, boss traverse ≥100s (after bossSpeedScale)
- [ ] No god spot: best coverage ≤30% @range15, ≤42% @range26
- [ ] Good melee spots exist (≥30 studs of path in range 15)
- [ ] ≥200 candidate spots; ≥4 hills, 6–26 studs from path, ≥16 apart
- [ ] Dual branches equal length and merge at base (if dual)
- [ ] Ground/Hill attributes exactly match visuals; path/props none
- [ ] Theme: path value gap passes squint test; roster readable on it
- [ ] Props seeded, off-path, footprint pads, ≤10 PointLights
- [ ] Modifiers in band, published on map-select card
- [ ] `python3 examples/check_td_maps.py` passes
- [ ] `simulate_td_match.py` clears this map on Normal (base ≥40)
- [ ] Spot quality: ≥20 good melee spots, ≥3 quadrants, no dead
      lane; dual: ≥2 branch-own hills per branch (checker-enforced)
