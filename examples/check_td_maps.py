#!/usr/bin/env python3
"""Machine-check the TD map layouts in td_map_builder.luau.

Parses (does not import) the layout tables — branches/hills/blocked as
plain { x, z } pairs, modifiers as plain numbers — and asserts the
design contracts documented in skills/td-map-design:

- Geometry: waypoints inside the 160x160 board, segments >= 12 studs
  (no hairpins a unit cannot track), path length per branch in band,
  dual branches equal length (neither side is the free side).
- Exposure: grunt (6 st/s) / runner (11) / boss (2.4, after the
  layout's bossSpeedScale) traverse times in band; a boss must take
  >= 100s to reach the base or enrage (150s) is an instant leak.
- Coverage: no single placement spot covers too much path at melee
  (range 15) or sniper (range 26) range — no god spot — while good
  spots exist (>= 30 studs of path inside range 15 somewhere).
- Placement zones: enough candidate spots (4-stud grid, >= 6 studs
  from the path centreline, outside blocked rects) for the 40-unit
  per-player cap with room to choose; hills are off-path, within
  sniper range of the path, pairwise separated, and every layout has
  >= 4 hills so hill-only units (Beni) are playable on every map.
- Modifiers: enemyHpScale / rewardScale / bossSpeedScale inside the
  documented compensation bands; harder geometry pays more.
- Spot-quality distribution (round 4): not just the best spot — at
  least 20 good melee spots (>= 30 studs of path inside range 15)
  spread over >= 3 board quadrants, so placement is a choice among
  good spots, not one solved tile; and every path sample is within
  range 15 of some legal spot (no dead lane melee can never touch).
- Dual fairness: each branch has >= 2 hills within sniper range of
  that branch alone (merge-lane hills do not count for either), so
  neither side is the hill-starved side.

Exit code 0 = all contracts hold. Prints the table either way.
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        problems.append(msg)


text = (HERE / "td_map_builder.luau").read_text(encoding="utf-8")

# Layout blocks: `single = { ... notes = "...", },` at one tab indent.
layouts = {}
for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)",(.*?)\n\t\},', text, re.S):
    key, lid, body = m.group(1), m.group(2), m.group(3)
    if key != lid or "branches" not in body:
        continue
    branch_text = re.search(r"branches = \{(.*?)\n\t\t\},", body, re.S).group(1)
    branches = [
        [(float(x), float(z)) for x, z in re.findall(r"\{ (-?[\d.]+), (-?[\d.]+) \}", line)]
        for line in branch_text.strip().splitlines()
        if "{ {" in line
    ]
    hills_text = re.search(r"hills = \{ (.*) \},", body).group(1)
    hills = [(float(x), float(z)) for x, z in re.findall(r"\{ (-?[\d.]+), (-?[\d.]+) \}", hills_text)]
    blocked = []
    blocked_m = re.search(r"blocked = \{(.*?)\n\t\t\},", body, re.S)
    if blocked_m:
        blocked = [
            tuple(float(v) for v in rect)
            for rect in re.findall(
                r"\{ (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}", blocked_m.group(1))
        ]
    layouts[lid] = {
        "branches": branches,
        "hills": hills,
        "blocked": blocked,
        "hp_scale": float(re.search(r"enemyHpScale = ([\d.]+)", body).group(1)),
        "reward_scale": float(re.search(r"rewardScale = ([\d.]+)", body).group(1)),
        "boss_speed_scale": float(re.search(r"bossSpeedScale = ([\d.]+)", body).group(1)),
    }

check(set(layouts) == {"single", "dual", "loop", "maze", "crossing"},
      f"layouts parsed: {sorted(layouts)}, expected single/dual/loop/maze/crossing")
themes = re.findall(r'\n\t\tid = "(\w+)", displayName', text)
check(set(themes) == {"village", "volcano", "snow", "sky", "sakura"},
      f"themes parsed: {themes}, expected village/volcano/snow/sky")


def seg_len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def path_len(branch):
    return sum(seg_len(a, b) for a, b in zip(branch, branch[1:]))


def dist_to_path(x, z, branches):
    best = math.inf
    for branch in branches:
        for a, b in zip(branch, branch[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - (a[0] + t * dx), z - (a[1] + t * dz)))
    return best


def samples(branches, step=2.0):
    pts = []
    for branch in branches:
        for a, b in zip(branch, branch[1:]):
            n = max(1, int(seg_len(a, b) / step))
            for i in range(n):
                t = i / n
                pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return pts


def in_blocked(x, z, blocked, pad=0.0):
    return any(r[0] - pad <= x <= r[2] + pad and r[1] - pad <= z <= r[3] + pad
               for r in blocked)


# Path-length bands per layout: dual branches are short because the
# team is split; loop/maze are long because placement is constrained.
LENGTH_BAND = {"single": (380, 480), "dual": (180, 260),
               "loop": (500, 620), "maze": (460, 580), "crossing": (260, 320)}

print("== Maps ==")
print(f"{'layout':8} {'path':>12} {'grunt':>6} {'runner':>6} {'boss':>6} "
      f"{'spots':>6} {'best15':>10} {'best26':>10} {'hills':>5}")
for lid, lay in layouts.items():
    branches, hills, blocked = lay["branches"], lay["hills"], lay["blocked"]
    lengths = [path_len(b) for b in branches]
    lo, hi = LENGTH_BAND[lid]
    for branch, length in zip(branches, lengths):
        check(lo <= length <= hi, f"{lid}: branch length {length:.0f} outside {lo}-{hi}")
        for x, z in branch:
            check(abs(x) <= 80 and abs(z) <= 80, f"{lid}: waypoint ({x},{z}) off board")
        for a, b in zip(branch, branch[1:]):
            check(seg_len(a, b) >= 12, f"{lid}: segment {a}->{b} under 12 studs (hairpin)")
            check(a[0] == b[0] or a[1] == b[1],
                  f"{lid}: segment {a}->{b} not axis-aligned (builder assumes grid lanes)")
    if len(lengths) > 1:
        check(abs(lengths[0] - lengths[1]) <= 4,
              f"{lid}: branches {lengths} unequal — one side is the free side")
        check(branches[0][-1] == branches[1][-1], f"{lid}: branches do not merge at the base")

    shortest = min(lengths)
    grunt_t, runner_t = shortest / 6, shortest / 11
    boss_t = shortest / (2.4 * lay["boss_speed_scale"])
    check(grunt_t >= 30, f"{lid}: grunt crosses in {grunt_t:.0f}s (<30: no time to react)")
    check(boss_t >= 100, f"{lid}: boss reaches base in {boss_t:.0f}s (<100: enrage = leak)")

    # Candidate placement spots + coverage, on a 4-stud grid.
    pts = samples(branches)
    total_path = sum(lengths)
    spots = 0
    best = {15: 0.0, 26: 0.0}
    good_spots = []  # >= 30 studs of path inside range 15 (pts step 2)
    covered_pts = [False] * len(pts)
    for gx in range(-76, 77, 4):
        for gz in range(-76, 77, 4):
            if dist_to_path(gx, gz, branches) < 6 or in_blocked(gx, gz, blocked, pad=2):
                continue
            spots += 1
            for r in (15, 26):
                inside = sum(1 for px, pz in pts if math.hypot(px - gx, pz - gz) <= r)
                best[r] = max(best[r], inside / len(pts))
                if r == 15:
                    if inside * 2 >= 30:
                        good_spots.append((gx, gz))
                    for i, (px, pz) in enumerate(pts):
                        if math.hypot(px - gx, pz - gz) <= 15:
                            covered_pts[i] = True
    check(spots >= 200, f"{lid}: only {spots} candidate spots (40-unit cap needs choice)")
    # No god spot: even a sniper sees at most ~40% of total path.
    check(best[26] <= 0.42, f"{lid}: best range-26 spot covers {best[26]:.0%} of path (god spot)")
    check(best[15] <= 0.30, f"{lid}: best range-15 spot covers {best[15]:.0%} of path (god spot)")
    # But good melee spots must exist: >= 30 studs of path in range 15.
    check(best[15] * total_path >= 30,
          f"{lid}: best melee spot sees only {best[15] * total_path:.0f} studs of path")
    # Spot-quality distribution: choice among good spots, spread out.
    quadrants = {(gx > 0, gz > 0) for gx, gz in good_spots}
    check(len(good_spots) >= 20,
          f"{lid}: only {len(good_spots)} good melee spots (<20: placement is solved, not chosen)")
    check(len(quadrants) >= 3,
          f"{lid}: good melee spots in {len(quadrants)} quadrants (<3: one corner owns the map)")
    dead = covered_pts.count(False)
    check(dead == 0,
          f"{lid}: {dead} path samples unreachable at range 15 from any legal spot (dead lane)")
    if len(branches) > 1:
        for bi, branch in enumerate(branches):
            own_hills = [h for h in hills
                         if dist_to_path(h[0], h[1], [branch]) <= 26
                         and dist_to_path(h[0], h[1], [branches[1 - bi]]) > 26]
            check(len(own_hills) >= 2,
                  f"{lid} branch {bi}: only {len(own_hills)} branch-own hills "
                  "(merge hills do not count; one side is hill-starved)")

    check(len(hills) >= 4, f"{lid}: {len(hills)} hills (<4: hill units unplayable)")
    for hx, hz in hills:
        d = dist_to_path(hx, hz, branches)
        check(6 <= d <= 26, f"{lid}: hill ({hx},{hz}) is {d:.0f} studs from path (want 6-26)")
        check(not in_blocked(hx, hz, blocked, pad=6), f"{lid}: hill ({hx},{hz}) inside blocked rect")
        check(abs(hx) <= 74 and abs(hz) <= 74, f"{lid}: hill ({hx},{hz}) hangs off board edge")
    for i, a in enumerate(hills):
        for b in hills[i + 1:]:
            check(seg_len(a, b) >= 16, f"{lid}: hills {a} and {b} too close (one sniper nest)")

    check(0.85 <= lay["hp_scale"] <= 1.2, f"{lid}: enemyHpScale {lay['hp_scale']} out of band")
    check(1.0 <= lay["reward_scale"] <= 1.3, f"{lid}: rewardScale {lay['reward_scale']} out of band")
    check(0.6 <= lay["boss_speed_scale"] <= 1.0,
          f"{lid}: bossSpeedScale {lay['boss_speed_scale']} out of band")

    print(f"{lid:8} {'/'.join(f'{l:.0f}' for l in lengths):>12} {grunt_t:5.0f}s {runner_t:5.0f}s "
          f"{boss_t:5.0f}s {spots:6} {best[15]:9.0%} {best[26]:9.0%} {len(hills):5} "
          f"good={len(good_spots)} quad={len(quadrants)}")

# Harder geometry must pay: dual/maze rewardScale above single's.
if layouts:
    check(layouts["dual"]["reward_scale"] > layouts["single"]["reward_scale"],
          "dual pays no more than single despite split attention")
    check(layouts["maze"]["reward_scale"] >= layouts["dual"]["reward_scale"],
          "maze (hardest placement) should pay at least dual's reward scale")
    check(layouts["crossing"]["reward_scale"] > layouts["dual"]["reward_scale"],
          "crossing (braided dual) should pay more than plain dual")

print()
if problems:
    print(f"FAIL: {len(problems)} problem(s)")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK: map geometry, exposure, coverage caps, spot-quality distribution, "
      "dead lanes, dual hill fairness, hills and modifiers all hold.")
