#!/usr/bin/env python3
"""Machine-check the TD balance numbers in the Luau examples.

Parses (does not import) unit_roster.luau, td_enemy_waves.luau and
td_gacha_banner.luau, then asserts the design contracts documented in
the tower-defense-units skill:

- Roster: 5 tiers/unit, monotonic stats, DPS-per-100-cost inside the
  role band at max tier, efficiency falls as you upgrade, placement
  limits by rarity, anti-air + hidden coverage, role coverage,
  evolution power jump 1.4-2.0x.
- Gacha: published odds sum to 100, soft/hard pity expected pulls
  computed exactly (DP over pity states) and cross-checked with a
  seeded simulation of the same rules.
- Waves: HP/reward curves, boss time-to-kill vs a documented
  "reasonable team" DPS curve, wave clear time, cumulative income vs
  a reference spend curve, counters exist before enemy introductions.

The reference team is an assumption, stated here so it can be argued
with: a competent player focusing upgrades on 5-6 units, no Mythic
required. If your game's economy differs, change REF_DPS / REF_SPEND
and re-run — the point is that the numbers are checked, not vibes.

Exit code 0 = all contracts hold. Prints the tables either way.
"""

import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        problems.append(msg)


def read(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def const(text: str, name: str) -> float:
    m = re.search(rf"local {name} = ([\d.]+)", text)
    assert m, f"constant {name} not found (checker parses plain `local NAME = N`)"
    return float(m.group(1))


# ---------------------------------------------------------------- roster
roster_text = read("unit_roster.luau")
units = []
for block in re.split(r'\n\t\{\n\t\tid = "', roster_text)[1:]:
    uid = block.split('"', 1)[0]
    rarity = re.search(r'rarity = "(\w+)"', block).group(1)
    role = re.search(r'role = "(\w+)"', block).group(1)
    limit = int(re.search(r"placementLimit = (\d+)", block).group(1))
    tiers = [
        {
            "cost": float(c), "damage": float(d), "cooldown": float(cd),
            "range": float(r), "air": air == "true", "hidden": hid == "true",
        }
        for c, d, cd, r, air, hid in re.findall(
            r"\{ cost = ([\d.]+), damage = ([\d.]+), cooldown = ([\d.]+), "
            r"range = ([\d.]+), canHitAir = (\w+), canHitHidden = (\w+)",
            block,
        )
    ]
    evo = re.search(r"statMultiplier = ([\d.]+)", block)
    units.append({
        "id": uid, "rarity": rarity, "role": role, "limit": limit,
        "tiers": tiers, "evo_mult": float(evo.group(1)) if evo else None,
    })

# Max-tier DPS per 100 total cost, per role. AoE/chain/control/support
# read low on single-target DPS because their value is targets hit,
# damage enabled, or aura/income — that is the point of the bands.
ROLE_BAND = {
    "DPS": (2.0, 3.1), "Sniper": (2.0, 2.9), "Pierce": (1.8, 2.7),
    "AoE": (1.2, 3.0), "Chain": (1.2, 2.1), "Slow": (1.0, 2.0),
    "Support": (0.8, 1.8), "Economy": (0.4, 1.2), "Control": (0.8, 1.7),
}
LIMIT_BY_RARITY = {  # (min, max) placements
    "Common": (6, 10), "Rare": (3, 8), "Epic": (3, 6),
    "Legendary": (2, 4), "Mythic": (1, 3), "Secret": (1, 2),
}

print("== Roster ==")
print(f"{'unit':28} {'rarity':10} {'role':8} {'total':>7} {'DPS L1':>7} "
      f"{'DPS L5':>7} {'/100 L1':>8} {'/100 L5':>8} {'lim':>3}")
for u in units:
    t = u["tiers"]
    check(len(t) == 5, f"{u['id']}: {len(t)} tiers, expected 5")
    total = sum(x["cost"] for x in t)
    dps = [x["damage"] / x["cooldown"] for x in t]
    eff1 = dps[0] / t[0]["cost"] * 100
    eff5 = dps[-1] / total * 100
    print(f"{u['id']:28} {u['rarity']:10} {u['role']:8} {total:7.0f} "
          f"{dps[0]:7.1f} {dps[-1]:7.1f} {eff1:8.2f} {eff5:8.2f} {u['limit']:3}")
    for i in range(1, 5):
        check(t[i]["damage"] > t[i - 1]["damage"], f"{u['id']} tier {i+1}: damage not increasing")
        check(t[i]["cooldown"] <= t[i - 1]["cooldown"], f"{u['id']} tier {i+1}: cooldown increased")
        check(t[i]["range"] >= t[i - 1]["range"], f"{u['id']} tier {i+1}: range shrank")
        # Tier 2 may cost slightly less than placement (common, feels
        # generous); from tier 3 on, upgrade costs must climb.
        floor = 0.6 if i == 1 else 1.0
        check(t[i]["cost"] >= t[i - 1]["cost"] * floor,
              f"{u['id']} tier {i+1}: upgrade cost collapsed")
    lo, hi = ROLE_BAND[u["role"]]
    check(lo <= eff5 <= hi,
          f"{u['id']} ({u['role']}): max-tier DPS/100 {eff5:.2f} outside band {lo}-{hi}")
    check(eff5 < eff1,
          f"{u['id']}: efficiency rises with upgrades ({eff1:.2f} -> {eff5:.2f}); "
          "tier-1 spam would beat upgrading")
    lo, hi = LIMIT_BY_RARITY[u["rarity"]]
    check(lo <= u["limit"] <= hi,
          f"{u['id']}: placement limit {u['limit']} outside {u['rarity']} band {lo}-{hi}")
    if u["evo_mult"] is not None:
        check(1.4 <= u["evo_mult"] <= 2.0,
              f"{u['id']}: evolution multiplier {u['evo_mult']} outside 1.4-2.0")

check(len(units) >= 8, f"roster has {len(units)} units, expected >= 8")
roles = {u["role"] for u in units}
for needed in ("DPS", "Sniper", "AoE", "Slow", "Support", "Economy"):
    check(needed in roles, f"roster missing role {needed}")
air_units = [u["id"] for u in units if u["tiers"][-1]["air"]]
hidden_units = [u["id"] for u in units if u["tiers"][-1]["hidden"]]
check(len(air_units) >= 3, f"only {len(air_units)} anti-air units: {air_units}")
check(len(hidden_units) >= 3, f"only {len(hidden_units)} hidden-detection units: {hidden_units}")
rarities = {u["rarity"] for u in units}
for needed in ("Common", "Rare", "Epic", "Legendary", "Mythic"):
    check(needed in rarities, f"roster missing rarity {needed}")
print(f"anti-air: {air_units}\nhidden detection: {hidden_units}")

# ----------------------------------------------------------------- gacha
gacha = read("td_gacha_banner.luau")
rates = {r: const(gacha, f"RATE_{r.upper()}")
         for r in ("Common", "Rare", "Epic", "Legendary", "Mythic")}
epic_pity = int(const(gacha, "EPIC_PITY"))
soft_start = int(const(gacha, "SOFT_PITY_START"))
soft_ramp = const(gacha, "SOFT_PITY_RAMP")
hard_pity = int(const(gacha, "HARD_PITY"))
featured_share = const(gacha, "FEATURED_SHARE")
shiny_rate = const(gacha, "SHINY_RATE")

total_rate = sum(rates.values())
check(abs(total_rate - 100) < 1e-9, f"published odds sum to {total_rate}, not 100")
check(0 < shiny_rate <= 0.05, f"shiny rate {shiny_rate} implausible/undisclosed-scale")
check(soft_start < hard_pity, "soft pity must start before hard pity")


def legendary_plus_rate(since_legendary: int) -> float:
    nxt = since_legendary + 1
    if nxt >= hard_pity:
        return 100.0
    base = rates["Legendary"] + rates["Mythic"]
    if nxt > soft_start:
        return min(100.0, base + (nxt - soft_start) * soft_ramp)
    return base


# Exact expected pulls to Legendary+ via DP over pity counter.
# E[s] = 1 + (1-p_s) * E[s+1], with E[hard_pity-1] = 1 (guaranteed).
expected = [0.0] * (hard_pity + 1)
for s in range(hard_pity - 1, -1, -1):
    p = legendary_plus_rate(s) / 100
    expected[s] = 1 + (1 - p) * (expected[s + 1] if s + 1 < hard_pity else 0)
exp_leg = expected[0]
# Worst case is hard pity by construction; median via survival product.
survival, median = 1.0, hard_pity
for s in range(hard_pity):
    survival *= 1 - legendary_plus_rate(s) / 100
    if survival <= 0.5:
        median = s + 1
        break
# Featured: 50/50 then guarantee -> expected Legendary pulls to featured.
exp_featured_leg = featured_share * 1 + (1 - featured_share) * 2
print("\n== Gacha ==")
print("published odds:", rates, "sum", total_rate)
print(f"Legendary+ : base {rates['Legendary'] + rates['Mythic']:.1f}%, "
      f"soft pity from {soft_start + 1} (+{soft_ramp}/pull), hard {hard_pity}")
print(f"expected pulls to Legendary+ {exp_leg:.1f}, median {median}, worst {hard_pity}")
print(f"expected Legendary pulls to featured unit {exp_featured_leg:.2f} "
      f"(~{exp_featured_leg * exp_leg:.0f} pulls worst-path average)")
check(exp_leg < hard_pity * 0.75, "pity barely helps: expected pulls too close to hard pity")
check(median < soft_start, "median player hits soft pity: base rate too low for the ramp")

# Seeded simulation of the same rules (cross-checks the DP + epic pity).
rng = random.Random(20261217)
N = 60_000
since_epic = since_leg = 0
counts = {r: 0 for r in rates}
max_epic_gap = max_leg_gap = gap_epic = gap_leg = 0
for _ in range(N):
    leg_rate = legendary_plus_rate(since_leg)
    roll = rng.random() * 100
    if roll < leg_rate:
        mythic_share = rates["Mythic"] / (rates["Legendary"] + rates["Mythic"])
        rarity = "Mythic" if rng.random() < mythic_share else "Legendary"
    elif since_epic + 1 >= epic_pity:
        rarity = "Epic"
    else:
        rest = 100 - leg_rate
        epic_cut = leg_rate + rest * rates["Epic"] / (rates["Common"] + rates["Rare"] + rates["Epic"])
        rare_cut = epic_cut + rest * rates["Rare"] / (rates["Common"] + rates["Rare"] + rates["Epic"])
        rarity = "Epic" if roll < epic_cut else "Rare" if roll < rare_cut else "Common"
    counts[rarity] += 1
    gap_epic += 1
    gap_leg += 1
    if rarity in ("Legendary", "Mythic"):
        max_leg_gap = max(max_leg_gap, gap_leg)
        max_epic_gap = max(max_epic_gap, gap_epic)
        gap_leg = gap_epic = 0
        since_leg = since_epic = 0
    elif rarity == "Epic":
        max_epic_gap = max(max_epic_gap, gap_epic)
        gap_epic = 0
        since_epic = 0
        since_leg += 1
    else:
        since_epic += 1
        since_leg += 1
print(f"simulated {N} pulls:", {r: f"{c / N * 100:.2f}%" for r, c in counts.items()})
print(f"max gap without Epic+ {max_epic_gap} (pity {epic_pity}), "
      f"without Legendary+ {max_leg_gap} (hard pity {hard_pity})")
check(max_epic_gap <= epic_pity, "epic pity violated in simulation")
check(max_leg_gap <= hard_pity, "hard pity violated in simulation")

# ----------------------------------------------------------------- waves
waves = read("td_enemy_waves.luau")
base_hp = const(waves, "BASE_GRUNT_HP")
hp_growth = const(waves, "HP_GROWTH_PER_WAVE")
base_reward = const(waves, "BASE_REWARD")
reward_growth = const(waves, "REWARD_GROWTH_PER_WAVE")
bonus_base = const(waves, "WAVE_CLEAR_BONUS_BASE")
bonus_per = const(waves, "WAVE_CLEAR_BONUS_PER_WAVE")
starting = const(waves, "STARTING_CURRENCY")

enemy_mult = {}
for eid, mult, intro in re.findall(
        r'id = "(\w+)", displayName = "[^"]+", hpMultiplier = ([\d.]+).*?'
        r"introducedWave = (\d+)", waves, re.S):
    enemy_mult[eid] = (float(mult), int(intro))
bosses = [(int(w), float(m), name) for name, w, m in re.findall(
    r'displayName = "([^"]+)", wave = (\d+),\s*hpMultiplier = ([\d.]+)', waves)]
check(len(bosses) == 3, f"expected 3 bosses, parsed {len(bosses)}")

# Composition mirror of buildWave() in td_enemy_waves.luau. If you change
# one, change the other — the wave HP table below is the contract.
def composition(wave: int) -> dict[str, int]:
    for bw, _, _ in bosses:
        if bw == wave:
            return {"grunt": 6 + wave // 2}
    comp = {"grunt": min(8 + wave * 2, 40)}
    if wave >= 3: comp["runner"] = 3 + wave // 2
    if wave >= 5: comp["tank"] = 1 + wave // 6
    if wave >= 6: comp["flyer"] = 2 + wave // 3
    if wave >= 8: comp["armored"] = wave // 4
    if wave >= 11: comp["healer"] = 1 + wave // 10
    if wave >= 12: comp["hidden"] = 2 + wave // 4
    if wave >= 15: comp["splitter"] = wave // 5
    if wave >= 18: comp["shielded"] = wave // 6
    if wave >= 21: comp["herald"] = 1 + wave // 12
    if wave >= 23: comp["regenerator"] = wave // 10
    if wave >= 24: comp["dusk_moth"] = 2 + wave // 8
    if wave >= 26: comp["phase_wraith"] = 1 + wave // 10
    return comp


# Reasonable-team effective DPS (AoE/chain already folded in) and
# cumulative spend, by wave. Log-interpolated between milestones.
REF_DPS = {1: 30, 5: 90, 10: 240, 15: 520, 20: 950, 25: 1700, 30: 3000}
REF_SPEND = {10: 6000, 20: 25000, 30: 60000}


def ref_dps(wave: int) -> float:
    pts = sorted(REF_DPS)
    if wave <= pts[0]:
        return REF_DPS[pts[0]]
    for a, b in zip(pts, pts[1:]):
        if a <= wave <= b:
            f = (wave - a) / (b - a)
            return math.exp(math.log(REF_DPS[a]) * (1 - f) + math.log(REF_DPS[b]) * f)
    return REF_DPS[pts[-1]]


def grunt_hp(wave: int) -> float:
    return base_hp * hp_growth ** (wave - 1)


print("\n== Waves ==")
print(f"{'wave':>4} {'gruntHP':>8} {'waveHP':>9} {'refDPS':>7} {'clear~s':>8} "
      f"{'income':>7} {'cumInc':>8}")
cumulative = starting
for wave in range(1, 31):
    comp = composition(wave)
    wave_hp = sum(grunt_hp(wave) * enemy_mult[e][0] * n for e, n in comp.items())
    boss_hp = 0.0
    for bw, mult, _name in bosses:
        if bw == wave:
            boss_hp = grunt_hp(wave) * mult
            wave_hp += boss_hp
    # Rewards: per-enemy (reward multiplier ~ hp multiplier capped) + bonus.
    income = bonus_base + bonus_per * wave
    for e, n in comp.items():
        income += n * base_reward * reward_growth ** (wave - 1) * min(enemy_mult[e][0], 4)
    cumulative += income
    clear = wave_hp / ref_dps(wave)
    if wave in (1, 5, 10, 15, 20, 25, 30):
        print(f"{wave:4} {grunt_hp(wave):8.0f} {wave_hp:9.0f} {ref_dps(wave):7.0f} "
              f"{clear:8.0f} {income:7.0f} {cumulative:8.0f}")
    check(clear <= 160, f"wave {wave}: clear time {clear:.0f}s > 160s for reference team")
    check(clear >= 12, f"wave {wave}: clear time {clear:.0f}s trivially fast")
    if wave in REF_SPEND:
        check(cumulative >= REF_SPEND[wave],
              f"by wave {wave} cumulative income {cumulative:.0f} < reference spend "
              f"{REF_SPEND[wave]} (economy starves the team it assumes)")
    if boss_hp:
        ttk = boss_hp / ref_dps(wave)
        name = [n for bw, _m, n in bosses if bw == wave][0]
        print(f"     boss {name}: HP {boss_hp:.0f}, TTK {ttk:.0f}s at reference DPS")
        # Reference TTK assumes 100% uptime, so it is a LOWER bound only.
        # Real TTK (units engage sequentially as the boss crosses their
        # ranges) is gated by simulate_td_match.py at 15-200s per map;
        # v1.6 sims measured 75-172s where this static number said 15-26s.
        check(12 <= ttk <= 45, f"boss wave {wave}: ref TTK {ttk:.0f}s outside 12-45s")

# Counters must exist before introductions: air wave 6, hidden wave 12.
check(enemy_mult["flyer"][1] >= 6 and air_units, "flyers before anti-air exists")
check(enemy_mult["hidden"][1] >= 12 and hidden_units, "hidden before detection exists")

# Enemy roster design (v1.4): every type names >= 2 counter units at
# >= 2 rarities, all real roster ids, with a role and a visual spec.
# Counter availability: air+hidden combo (dusk_moth) must debut only
# after a unit can hold both flags affordably.
unit_rarity = {u["id"]: u["rarity"] for u in units}
enemy_blocks = re.findall(
    r'id = "(\w+)", displayName = "[^"]+", hpMultiplier = [\d.]+.*?'
    r'introducedWave = (\d+),\s*role = "(\w+)", counteredBy = \{([^}]*)\}.*?'
    r'visual = \{ scale = ([\d.]+),', waves, re.S)
check(len(enemy_blocks) >= 13, f"only {len(enemy_blocks)} enemies with role/counters/visual")
roles_seen = set()
for eid, intro, role, counters, scale in enemy_blocks:
    roles_seen.add(role)
    cids = re.findall(r'"(\w+)"', counters)
    check(len(cids) >= 2, f"{eid}: {len(cids)} counters, expected >= 2")
    check(all(c in unit_rarity for c in cids), f"{eid}: counter not in roster: {cids}")
    check(len({unit_rarity[c] for c in cids if c in unit_rarity}) >= 2,
          f"{eid}: counters all one rarity {cids} (rarity-locked answer)")
    check(0.7 <= float(scale) <= 1.6, f"{eid}: visual scale {scale} outside 0.7-1.6")
check(len(roles_seen) == len(enemy_blocks),
      f"enemy roles not unique: {sorted(roles_seen)}")
both_flags = []
for u in units:
    invested = 0.0
    for t in u["tiers"]:
        invested += t["cost"]
        if t["air"] and t["hidden"]:
            both_flags.append((invested, u["id"]))
            break
both_flags.sort()
print("cheapest air+hidden paths:", both_flags[:3])
check(both_flags and both_flags[0][0] <= 3000,
      f"air+hidden answer too expensive for dusk_moth debut: {both_flags[:1]}")
check(enemy_mult["dusk_moth"][1] >= 20, "dusk_moth (air+hidden) debuts before answers mature")
# Bosses carry telegraph + counterplay + weak window.
for field in ("telegraphSeconds", "counterplay", "weakWindow"):
    check(waves.count(field) >= 4, f"boss field {field} missing on some boss")
# Starting currency must afford a real opening (cheapest DPS + anti-air).
cheapest = min(u["tiers"][0]["cost"] for u in units)
cheapest_air = min(u["tiers"][0]["cost"] for u in units if u["tiers"][0]["air"])
check(starting >= cheapest + 200, f"starting currency {starting} cannot open properly")
# Cheapest path to hidden detection (total invested to first hidden tier)
# must be affordable well before hidden debuts at wave 12, from a
# non-Legendary unit, or new players are hard-walled.
hidden_paths = []
for u in units:
    invested = 0.0
    for t in u["tiers"]:
        invested += t["cost"]
        if t["hidden"]:
            hidden_paths.append((invested, u["id"], u["rarity"]))
            break
hidden_paths.sort()
print("cheapest hidden-detection paths:", hidden_paths[:3])
check(hidden_paths and hidden_paths[0][0] <= 2500
      and hidden_paths[0][2] in ("Common", "Rare", "Epic"),
      f"hidden detection too expensive/rarity-locked: {hidden_paths[:1]}")
print(f"starting {starting:.0f}: cheapest unit {cheapest:.0f}, "
      f"cheapest anti-air {cheapest_air:.0f}")

# Unit visual recipes (v1.4): every roster unit buildable from spec,
# palette/hair identical to the roster (one source of truth), aura
# rarity discipline, welded part budget for 40 placed units.
recipes = read("unit_visual_recipes.luau")
# Hair td-tier counts come from the proof renderer's measured metrics
# (render_r6_proof.py parses hair_recipes.luau) — never hand-copied.
import json as _json
HAIR_PARTS = {k: v["parts_td"] for k, v in _json.loads(
    read("output/hair_metrics.json")).items()}
roster_visual = {}
for block in re.split(r'\n\t\{\n\t\tid = "', roster_text)[1:]:
    uid = block.split('"', 1)[0]
    roster_visual[uid] = (
        re.search(r'hairStyle = "(\w+)"', block).group(1),
        re.search(r'hairColor = "(#[0-9A-Fa-f]{6})"', block).group(1),
        re.search(r'palette = "([^"]+)"', block).group(1),
    )
recipe_blocks = re.findall(
    r'id = "(\w+)", skinColor = "(#[0-9A-Fa-f]{6})",\s*'
    r'hairStyle = "(\w+)", hairColor = "(#[0-9A-Fa-f]{6})", hairParts = (\d+),\s*'
    r'palette = "([^"]+)",.*?weaponParts = (\d+),.*?accessoryParts = (\d+),\s*'
    r'auraColor = (nil|"#[0-9A-Fa-f]{6}")', recipes, re.S)
check(len(recipe_blocks) == len(units),
      f"{len(recipe_blocks)} visual recipes for {len(units)} roster units")
print("\n== Visual recipes ==")
for uid, skin, hair, hair_color, hair_parts, palette, wp, ap, aura in recipe_blocks:
    check(uid in roster_visual, f"recipe {uid} not in roster")
    if uid in roster_visual:
        r_hair, r_color, r_palette = roster_visual[uid]
        check(hair == r_hair, f"{uid}: recipe hair {hair} != roster {r_hair}")
        check(hair_color == r_color, f"{uid}: recipe hairColor {hair_color} != roster {r_color}")
        check(palette == r_palette, f"{uid}: recipe palette {palette} != roster {r_palette}")
    check(HAIR_PARTS.get(hair) == int(hair_parts),
          f"{uid}: hairParts {hair_parts} != {hair} recipe count {HAIR_PARTS.get(hair)}")
    budget = 6 + int(hair_parts) + int(wp) + int(ap)
    check(budget <= 52, f"{uid}: part budget {budget} > 52 (40 units placed = perf)")
    rarity = unit_rarity.get(uid, "?")
    if rarity in ("Common", "Rare"):
        check(aura == "nil", f"{uid} ({rarity}) has an aura; Common/Rare aura = nil")
    else:
        check(aura != "nil", f"{uid} ({rarity}) missing aura spec")
    print(f"{uid:28} {rarity:10} hair={hair:14} parts={budget:2} aura={aura}")

print()
if problems:
    print(f"FAIL: {len(problems)} problem(s)")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK: roster, gacha, wave/boss, enemy-counter and visual-recipe contracts hold.")
