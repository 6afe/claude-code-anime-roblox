#!/usr/bin/env python3
"""Full-match balance SIMULATION (not a static check).

check_td_balance.py verifies bands/curves. This file plays the game:
it parses unit_roster.luau + td_combat_data.luau + td_enemy_waves.luau
+ td_map_builder.luau, then runs a deterministic tick simulation
(dt=0.1s) of all 30 waves on every map with a documented greedy
auto-player that only spends currency it actually earned, places on
legal spots (ground/hill, spacing, blocked rects, placement limits),
and fights with real targeting, shapes (splash/chain/cone/pierce),
status (slow/stun DR/burn/mark), armor, shield/healer/herald/regen/
splitter specials and simplified boss phases.

Gates (exit non-zero on failure):
- Combat data agrees with roster effect prose (radius/slow/chain/...).
- Normal: every map VICTORY, base HP >= 40, no wave > 300s, economy
  never negative, placement limits respected.
- Hard (single map, HP x1.35): victory or defeat no earlier than wave 24
  (hard must be hard, not a wall at wave 10).
- Ablations prove systems matter: no-economy team ends poorer/weaker;
  ground-only team (no anti-air) leaks flyers and loses base HP.
- Gacha pity invariants under adversarial RNG (always 0.999 / always 0 /
  always-Mythic): Epic+ gap <= 10, Legendary+ by pull <= 76 (soft ramp),
  featured guarantee after a lost 50/50, and the spark ceiling forces
  the featured unit by pull 120 even if every Legendary+ is Mythic.
- Restricted roster (Common/Rare/Epic only — no Legendary/Mythic/Secret
  luck): Normal still clears on single + dual. Gacha luck must buy
  ceiling, never permission to finish Normal. The restricted plan
  fields the round-4 units (Mina ground anti-air, Rin splash/drench).
- Nightmare (single, HP x1.5): victory or defeat no earlier than
  wave 20 — endgame-hard, not an early wall. (x1.9 was never simmed
  and walled at wave 6; x1.55 cliffs at wave 10. See waves file.)
- Round 5: actives auto-fire on cooldown (competent use) with a
  no-actives ablation; evolved team (all placed evolved, a ceiling
  test — materials are not modelled) must clear Nightmare with more
  base HP than unevolved; multiplayer 2p/4p (starting currency and
  placement limits scale per player, kill/wave income is a shared
  total, HP +50%/extra player) must clear Normal; crossing map
  clears Normal. Kills pay immediately and dead enemies leave the
  target pool at once (the old sim wasted shots on corpses the
  engine had already removed — a pessimistic mirror drift).
  `--quick` runs single+dual+restricted+Nightmare+gacha only.

The auto-player is a competent-but-not-optimal baseline: coverage-
greedy placement, milestone upgrades first (Beni T3 detection before
wave 12), then best marginal-DPS-per-cost. If it wins Normal with
margin, a human can; if it barely wins, the game is too hard.
Crit/freeze use expected value in the main runs (deterministic);
seeded runs are reported for variance only.
"""

import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems: list[str] = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def const(text, name):
    return float(re.search(rf"local {name} = ([\d.]+)", text).group(1))


# ------------------------------------------------------------------ parse
roster_text = read("unit_roster.luau")
units = {}
for block in re.split(r'\n\t\{\n\t\tid = "', roster_text)[1:]:
    uid = block.split('"', 1)[0]
    tiers = []
    for c, d, cd, r, air, hid, eff in re.findall(
        r'\{ cost = ([\d.]+), damage = ([\d.]+), cooldown = ([\d.]+), '
        r'range = ([\d.]+), canHitAir = (\w+), canHitHidden = (\w+), effect = "([^"]*)" \}',
        block,
    ):
        tiers.append(dict(cost=float(c), damage=float(d), cooldown=float(cd),
                          range=float(r), air=air == "true", hidden=hid == "true",
                          effect=eff))
    units[uid] = dict(
        id=uid, rarity=re.search(r'rarity = "(\w+)"', block).group(1),
        role=re.search(r'role = "(\w+)"', block).group(1),
        placement=re.search(r'placementType = "(\w+)"', block).group(1),
        limit=int(re.search(r"placementLimit = (\d+)", block).group(1)),
        targeting=re.search(r'targetingDefault = "(\w+)"', block).group(1),
        tiers=tiers)

combat_text = read("td_combat_data.luau")
for uid, u in units.items():
    m = re.search(rf"\n\t{uid} = \{{\n(.*?)\n\t\}},", combat_text, re.S)
    check(m is not None, f"combat data missing {uid}")
    rows = []
    for line in m.group(1).strip().splitlines():
        row = {"shape": re.search(r'shape = "(\w+)"', line).group(1)}
        for k, v in re.findall(r"(\w+) = ([\d.]+)", line):
            row[k] = float(v)
        rows.append(row)
    check(len(rows) == 5, f"{uid}: {len(rows)} combat tiers")
    u["combat"] = rows
    # Prose <-> structured agreement: the anti-drift gate.
    for i, (t, c) in enumerate(zip(u["tiers"], rows), 1):
        eff = t["effect"]
        for pat, key, scale in [
            (r"splash r(\d+)", "splash", 1), (r"AoE r(\d+)", "splash", 1),
            (r"slow (\d+)%", "slowPct", 0.01), (r"chain (\d+)", "chain", 1),
            (r"cone (\d+)deg", "coneDeg", 1), (r"crit (\d+)%", "critChance", 0.01),
            (r"\+(\d+)/wave", "income", 1), (r"aura \+(\d+)%", "auraPct", 0.01),
            (r"pierce (\d+)", "pierce", 1),
        ]:
            pm = re.search(pat, eff)
            if pm:
                want = float(pm.group(1)) * scale
                check(abs(c.get(key, 0) - want) < 1e-9,
                      f"{uid} T{i}: effect '{eff}' says {key}={want}, combat data {c.get(key)}")
        if "burn" in eff or "drench" in eff:
            check(c.get("burnPct", 0) > 0, f"{uid} T{i}: DoT in prose, none in combat")
        root_m = re.search(r"(\d)(?:st|nd|rd|th) = AoE (?:stun|root)", eff)
        if root_m:
            check(c.get("stunEvery", 0) == float(root_m.group(1)),
                  f"{uid} T{i}: prose stunEvery {root_m.group(1)}, combat {c.get('stunEvery')}")
        if "mark" in eff:
            check(c.get("markPct", 0) > 0, f"{uid} T{i}: mark in prose, none in combat")

# Structured passives the sim applies generically (anti-air bonus);
# unit-specific passives (Drill/Chill/Static) stay explicit below.
passives_text = combat_text.split("local Passives", 1)[1]
for uid, u in units.items():
    pm = re.search(rf"\n\t{uid} = \{{([^}}]*)\}}", passives_text)
    check(pm is not None, f"passives missing {uid}")
    u["anti_air_bonus"] = float(re.search(r"antiAirBonusPct = ([\d.]+)", pm.group(1)).group(1)) \
        if pm and "antiAirBonusPct" in pm.group(1) else 0.0

# Actives/Evolutions structured data must agree with roster prose:
# every roster active has an Actives row with the same cooldown, and
# every roster evolution has an Evolutions delta (or nil sideways).
actives_text = combat_text.split("local Actives", 1)[1].split("local Evolutions", 1)[0]
evolutions_text = combat_text.split("local Evolutions", 1)[1]
for uid, u in units.items():
    block = re.search(rf'\tid = "{uid}",(.*?)(?=\n\t\{{\n\t\tid = "|\Z)',
                      roster_text, re.S).group(1)
    am = re.search(r'active = \{\s*name = "([^"]+)",\s*cooldown = ([\d.]+)', block)
    row = re.search(rf"\n\t{uid} = (nil|\{{[^}}]*\}})", actives_text)
    check(row is not None, f"Actives missing {uid}")
    if am:
        check(row and row.group(1) != "nil", f"{uid}: roster active {am.group(1)} has no Actives row")
        cd = float(re.search(r"cooldown = ([\d.]+)", row.group(1)).group(1))
        check(cd == float(am.group(2)), f"{uid}: active cooldown roster {am.group(2)} != combat {cd}")
        u["active"] = {"kind": re.search(r'kind = "(\w+)"', row.group(1)).group(1),
                       "cooldown": cd}
        for k, v in re.findall(r"(\w+) = ([\d.]+)", row.group(1)):
            u["active"][k] = float(v)
    else:
        check(row and row.group(1) == "nil", f"{uid}: no roster active but Actives row exists")
        u["active"] = None
    em = re.search(r"statMultiplier = ([\d.]+)", block)
    u["evo_mult"] = float(em.group(1)) if em else None
    erow = re.search(rf"\n\t{uid} = (nil|\{{[^}}]*\}})", evolutions_text)
    check(erow is not None, f"Evolutions missing {uid}")
    if em:
        check(erow.group(1) != "nil", f"{uid}: roster evolution has no delta row")
        u["evo_delta"] = re.search(r'delta = "(\w+)"', erow.group(1)).group(1)
        u["evo"] = {k: float(v) for k, v in re.findall(r"(\w+) = ([\d.]+)", erow.group(1))}
    else:
        check(erow.group(1) == "nil", f"{uid}: sideways/prestige must have nil delta")
        u["evo_delta"], u["evo"] = None, {}

waves_text = read("td_enemy_waves.luau")
C = {n: const(waves_text, n) for n in (
    "BASE_GRUNT_HP", "HP_GROWTH_PER_WAVE", "BASE_REWARD", "REWARD_GROWTH_PER_WAVE",
    "WAVE_CLEAR_BONUS_BASE", "WAVE_CLEAR_BONUS_PER_WAVE", "STARTING_CURRENCY",
    "STARTING_BASE_HP", "MULTIPLAYER_HP_PER_EXTRA_PLAYER")}
_diff_m = re.search(r"DIFFICULTY_HP = \{ Normal = ([\d.]+), Hard = ([\d.]+), Nightmare = ([\d.]+) \}", waves_text)
DIFF = {"Normal": float(_diff_m.group(1)), "Hard": float(_diff_m.group(2)),
        "Nightmare": float(_diff_m.group(3))}  # parsed, never mirrored
enemies = {}
for m in re.finditer(
    r'\n\t(\w+) = \{\n\t\tid = "\w+", displayName = "[^"]+", hpMultiplier = ([\d.]+), speed = ([\d.]+),'
    r'\n\t\trewardMultiplier = ([\d.]+), leakDamage = (\d+), isAir = (\w+), isHidden = (\w+),'
    r'\n\t\tisBoss = \w+, armor = ([\d.]+), slowResistance = ([\d.]+), stunResistance = ([\d.]+),',
    waves_text):
    eid, hp, spd, rew, leak, air, hid, armor, sr, tr = m.groups()
    enemies[eid] = dict(id=eid, hp_mult=float(hp), speed=float(spd), reward_mult=float(rew),
                        leak=int(leak), air=air == "true", hidden=hid == "true",
                        armor=float(armor), slow_res=float(sr), stun_res=float(tr), boss=False)
check(len(enemies) == 13, f"parsed {len(enemies)} enemies, expected 13")
bosses = {}
for m in re.finditer(
    r'id = "(\w+)", displayName = "[^"]+", wave = (\d+),\n\t\thpMultiplier = ([\d.]+), '
    r'speed = ([\d.]+), leakDamage = (\d+),\n\t\tslowResistance = ([\d.]+), '
    r'stunResistance = ([\d.]+),.*?enrageSeconds = (\d+), reward = (\d+)',
    waves_text, re.S):
    bid, wave, hp, spd, leak, sr, tr, enrage, reward = m.groups()
    bosses[int(wave)] = dict(id=bid, hp_mult=float(hp), speed=float(spd), leak=int(leak),
                             reward=float(reward), enrage=float(enrage), air=False,
                             hidden=False, armor=0.0, slow_res=float(sr),
                             stun_res=float(tr), boss=True, reward_mult=0)
check(set(bosses) == {10, 20, 30}, f"bosses parsed at waves {sorted(bosses)}")


def build_wave(wave):
    """Mirror of td_enemy_waves.luau buildWave (keep in sync; the Luau
    is authoritative at runtime, this is the balance mirror)."""
    if wave in bosses:
        return [(bosses[wave]["id"], 1, 0, 5), ("grunt", 6 + wave // 2, 4, 10)]
    e = [("grunt", min(8 + wave * 2, 40), max(0.45, 1.15 - wave * 0.02), 0)]
    if wave >= 3: e.append(("runner", 3 + wave // 2, 0.5, 8))
    if wave >= 5: e.append(("tank", 1 + wave // 6, 6, 12))
    if wave >= 6: e.append(("flyer", 2 + wave // 3, 1.2, 15))
    if wave >= 8: e.append(("armored", wave // 4, 3, 10))
    if wave >= 11: e.append(("healer", 1 + wave // 10, 10, 14))
    if wave >= 12: e.append(("hidden", 2 + wave // 4, 1.0, 18))
    if wave >= 15: e.append(("splitter", wave // 5, 4, 12))
    if wave >= 18: e.append(("shielded", wave // 6, 7, 16))
    if wave >= 21: e.append(("herald", 1 + wave // 12, 12, 6))
    if wave >= 23: e.append(("regenerator", wave // 10, 14, 20))
    if wave >= 24: e.append(("dusk_moth", 2 + wave // 8, 1.4, 24))
    if wave >= 26: e.append(("phase_wraith", 1 + wave // 10, 5, 20))
    return [x for x in e if x[1] > 0]


# Maps (same parse as check_td_maps.py)
map_text = read("td_map_builder.luau")
layouts = {}
for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)",(.*?)\n\t\},', map_text, re.S):
    key, lid, body = m.groups()
    if key != lid or "branches" not in body:
        continue
    bt = re.search(r"branches = \{(.*?)\n\t\t\},", body, re.S).group(1)
    branches = [[(float(x), float(z)) for x, z in re.findall(r"\{ (-?[\d.]+), (-?[\d.]+) \}", line)]
                for line in bt.strip().splitlines() if "{ {" in line]
    hills = [(float(x), float(z)) for x, z in
             re.findall(r"\{ (-?[\d.]+), (-?[\d.]+) \}",
                        re.search(r"hills = \{ (.*) \},", body).group(1))]
    blocked = []
    bm = re.search(r"blocked = \{(.*?)\n\t\t\},", body, re.S)
    if bm:
        blocked = [tuple(float(v) for v in r) for r in
                   re.findall(r"\{ (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}", bm.group(1))]
    layouts[lid] = dict(branches=branches, hills=hills, blocked=blocked,
                        hp_scale=float(re.search(r"enemyHpScale = ([\d.]+)", body).group(1)),
                        reward_scale=float(re.search(r"rewardScale = ([\d.]+)", body).group(1)),
                        boss_speed=float(re.search(r"bossSpeedScale = ([\d.]+)", body).group(1)))


def seg(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def branch_len(br):
    return sum(seg(a, b) for a, b in zip(br, br[1:]))


def pos_at(br, dist):
    for a, b in zip(br, br[1:]):
        L = seg(a, b)
        if dist <= L:
            t = dist / L if L else 0
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        dist -= L
    return br[-1]


def dist_to_path(x, z, branches):
    best = math.inf
    for br in branches:
        for a, b in zip(br, br[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - (a[0] + t * dx), z - (a[1] + t * dz)))
    return best


# ------------------------------------------------------------------ player
class Placed:
    __slots__ = ("uid", "x", "z", "tier", "cool", "attacks", "stun_until",
                 "evolved", "active_ready", "haste_until", "haste_pct",
                 "inferno_until", "exhaust_until", "high_tide")

    def __init__(self, uid, x, z, evolved=False):
        self.uid, self.x, self.z, self.tier = uid, x, z, 1
        self.cool, self.attacks, self.stun_until = 0.0, 0, 0.0
        self.evolved = evolved
        self.active_ready = 0.0
        self.haste_until = self.inferno_until = self.exhaust_until = 0.0
        self.haste_pct, self.high_tide = 0.0, 0


class Enemy:
    __slots__ = ("defn", "hp", "maxhp", "shield", "branch", "progress", "x", "z",
                 "slow_pct", "slow_until", "stun_until", "stuns", "dots", "mark",
                 "mark_until", "spawned_at", "phase", "summon_at", "reward", "dead",
                 "regen_off_until", "speed_mult", "vuln", "vuln_until",
                 "shield_ends", "shield_cycle", "split_done", "wave_time", "leak")

    def __init__(self, defn, hp, branch, reward, now):
        self.defn, self.hp, self.maxhp = defn, hp, hp
        self.shield = 0.4 * hp if defn["id"] == "shielded" else 0.0
        self.branch, self.progress, self.reward = branch, 0.0, reward
        self.x = self.z = 0.0
        self.slow_pct = self.slow_until = self.stun_until = 0.0
        self.stuns, self.dots = [], {}
        self.mark, self.mark_until = 0.0, 0.0
        self.spawned_at, self.phase, self.summon_at = now, 1, now + 20
        self.dead, self.regen_off_until, self.speed_mult = False, 0.0, 1.0
        self.vuln, self.vuln_until = 0.0, 0.0
        self.shield_ends, self.shield_cycle, self.split_done = 0.0, now + 25, False
        self.wave_time = now  # wave-local clock for phase windows
        self.leak = defn["leak"]


SHAPE_VALUE = {"single": 1.0, "splash": 1.7, "chain": 1.9, "cone": 2.0, "pierceLine": 1.6}


def simulate(layout_id, difficulty="Normal", players=1, allow_economy=True,
             allow_air=True, seed=None, verbose=False, allowed_rarities=None,
             allow_actives=True, evolved=False):
    lay = layouts[layout_id]
    branches, blens = lay["branches"], [branch_len(b) for b in lay["branches"]]
    rng = random.Random(seed) if seed is not None else None
    money, base_hp = C["STARTING_CURRENCY"] * players, C["STARTING_BASE_HP"]
    base_shield = 0.0
    placed: list[Placed] = []
    stats = dict(kills=0, leaks=0, leaked_hp=0, earned=0.0, spent=0.0,
                 boss_ttk={}, wave_time={}, units_bought=0,
                 snapshots={}, economy_income=0.0)
    # legal spots
    ground_spots = []
    for gx in range(-76, 77, 4):
        for gz in range(-76, 77, 4):
            if dist_to_path(gx, gz, branches) < 6:
                continue
            if any(r[0] - 2 <= gx <= r[2] + 2 and r[1] - 2 <= gz <= r[3] + 2
                   for r in lay["blocked"]):
                continue
            if any(math.hypot(gx - hx, gz - hz) < 8 for hx, hz in lay["hills"]):
                continue
            ground_spots.append((float(gx), float(gz)))
    samples, sample_w = [], []
    for br in branches:
        d, total = 0.0, branch_len(br)
        while d < total:
            samples.append(pos_at(br, d))
            # Early-path coverage is worth more: kills pay sooner and a
            # leak past an early zone still faces every later zone.
            sample_w.append(1.15 - 0.3 * (d / total))
            d += 2.0

    # Precompute per-spot covered sample indices per range (rounded up
    # to even studs) once; pick_spot then only sums diminishing returns.
    spot_cache = {}
    def covered(x, z, rng_range):
        key = (x, z, int(math.ceil(rng_range / 2) * 2))
        if key not in spot_cache:
            spot_cache[key] = [i for i, (sx, sz) in enumerate(samples)
                               if math.hypot(x - sx, z - sz) <= key[2]]
        return spot_cache[key]

    def pick_spot(unit, rng_range):
        cands = lay["hills"] if unit["placement"] == "Hill" else ground_spots
        cover_count = [0] * len(samples)
        for p in placed:
            for i in covered(p.x, p.z, units[p.uid]["tiers"][p.tier - 1]["range"]):
                cover_count[i] += 1
        scored = []
        for (x, z) in cands:
            if any(math.hypot(x - p.x, z - p.z) < 4 for p in placed):
                continue
            score = sum(sample_w[i] / (1 + 0.45 * cover_count[i]) for i in covered(x, z, rng_range))
            scored.append((score, x, z))
        if not scored:
            return None
        if unit["role"] == "Economy":
            # Preserve prime tiles: below-median coverage, but keep
            # some path contact and ally proximity for the haste aura.
            scored.sort()
            cutoff = scored[max(0, len(scored) // 2)][0]
            pool = [(s, x, z) for s, x, z in scored if s <= cutoff and s > 0] or scored[:1]
            def ally_dist(item):
                _, x, z = item
                return min((math.hypot(x - p.x, z - p.z) for p in placed),
                           default=999)
            _, bx, bz = min(pool, key=ally_dist)
            return (bx, bz)
        _, bx, bz = max(scored)
        return (bx, bz)

    def count(uid):
        return sum(1 for p in placed if p.uid == uid)

    def buy(uid):
        nonlocal money
        u = units[uid]
        cost = u["tiers"][0]["cost"]
        if money < cost or count(uid) >= u["limit"] * players:
            return False
        spot = pick_spot(u, u["tiers"][0]["range"])
        if not spot:
            return False
        money -= cost
        stats["spent"] += cost
        stats["units_bought"] += 1
        placed.append(Placed(uid, spot[0], spot[1], evolved=evolved))
        return True

    def upgrade(p):
        nonlocal money
        u = units[p.uid]
        if p.tier >= 5:
            return False
        cost = u["tiers"][p.tier]["cost"]
        if money < cost:
            return False
        money -= cost
        stats["spent"] += cost
        p.tier += 1
        return True

    def team_dps():
        return sum(units[p.uid]["tiers"][p.tier - 1]["damage"]
                   / units[p.uid]["tiers"][p.tier - 1]["cooldown"] for p in placed)

    # Shopping plan: (earliest wave, action) — milestones a human aims for.
    plan = [
        (1, "buy:toma_spear_trainee"), (1, "buy:beni_crane_archer"),
        (2, "buy:noa_clockwork_alchemist"), (3, "buy:toma_spear_trainee"),
        (4, "buy:luma_frost_lantern"), (5, "buy:noa_clockwork_alchemist"),
        (6, "buy:vesper_storm_kite"), (7, "buy:kaen_ember_ronin"),
        (8, "buy:beni_crane_archer"), (9, "buy:hina_solar_guardian"),
        (10, "buy:luma_frost_lantern"), (11, "buy:zev_void_cartographer"),
        (13, "buy:kaen_ember_ronin"), (14, "buy:vesper_storm_kite"),
        (16, "buy:hina_solar_guardian"), (18, "buy:zev_void_cartographer"),
        (20, "buy:noa_clockwork_alchemist"), (22, "buy:beni_crane_archer"),
    ]
    if allowed_rarities is not None:
        plan = [(w, a) for w, a in plan
                if units[a.split(":")[1]]["rarity"] in allowed_rarities]
        if "Legendary" not in allowed_rarities:
            # Restricted-roster plan: round-4 Common/Rare fill the
            # Legendary/Mythic slots (Mina anti-air, Rin splash).
            plan += [(2, "buy:mina_paper_dart_scout"), (5, "buy:mina_paper_dart_scout"),
                     (7, "buy:rin_tidepool_gardener"), (9, "buy:rin_tidepool_gardener"),
                     (13, "buy:luma_frost_lantern"), (15, "buy:mina_paper_dart_scout"),
                     (17, "buy:rin_tidepool_gardener"), (19, "buy:beni_crane_archer"),
                     (21, "buy:beni_crane_archer"), (23, "buy:mina_paper_dart_scout")]
            plan.sort()
    if not allow_economy:
        plan = [x for x in plan if "noa" not in x[1]]
    if not allow_air:  # ground-only ablation: no Beni/Luma/Vesper/Hina/Zev
        plan = [(w, a) for w, a in plan
                if any(k in a for k in ("toma", "noa", "kaen"))]
        plan += [(6, "buy:toma_spear_trainee"), (8, "buy:kaen_ember_ronin"),
                 (12, "buy:toma_spear_trainee")]

    if players > 1:
        # Each player runs the same opening plan with their own wallet
        # and limits; income totals stay shared (engine splits bonus).
        plan = sorted(plan * players)
    plan_done = set()
    def shop(wave):
        # 1) plan buys, 2) milestone: Beni T3 before hidden wave 12,
        # 3) greedy marginal DPS/cost upgrades + extra Tomas, keep small reserve early.
        for idx, (w, act) in enumerate(plan):
            if w <= wave and idx not in plan_done and buy(act.split(":")[1]):
                plan_done.add(idx)
        for p in placed:  # detection milestones before hidden debut (w12)
            if p.uid == "beni_crane_archer" and wave >= 9:
                while p.tier < 3 and upgrade(p):
                    pass
            if p.uid == "toma_spear_trainee" and wave >= 10:
                while p.tier < 4 and upgrade(p):
                    pass
        if allowed_rarities is not None and "Legendary" not in allowed_rarities:
            # Boss prep without Legendary/Mythic burst: a human focuses
            # single-target upgrades (Beni crit, Mina crit) before the
            # wave-30 boss instead of spamming tier-1s. Milestones, not
            # magic: same earned-money rule as everything else.
            for p in placed:
                if p.uid in ("beni_crane_archer", "mina_paper_dart_scout") and wave >= 20:
                    while p.tier < 5 and upgrade(p):
                        pass
                if p.uid == "luma_frost_lantern" and wave >= 24:
                    while p.tier < 5 and upgrade(p):
                        pass
        reserve = 0 if wave >= 25 else 100
        for idx, (w, act) in enumerate(plan):  # save for next planned unit
            if idx not in plan_done:
                reserve = max(reserve, units[act.split(":")[1]]["tiers"][0]["cost"]) if w <= wave + 1 else reserve
                break
        failed_buys, failed_upgrades = set(), set()
        while True:
            best, best_val = None, 0.0
            for p in placed:
                if id(p) in failed_upgrades:
                    continue
                u = units[p.uid]
                if p.tier >= 5:
                    continue
                cur, nxt = u["tiers"][p.tier - 1], u["tiers"][p.tier]
                gain = (nxt["damage"] / nxt["cooldown"] - cur["damage"] / cur["cooldown"])
                gain *= SHAPE_VALUE[u["combat"][p.tier]["shape"]]
                if u["role"] in ("Slow", "Support", "Economy"):
                    gain *= 1.35  # utility the DPS number hides
                income_gain = (u["combat"][p.tier].get("income", 0)
                               - u["combat"][p.tier - 1].get("income", 0))
                if income_gain:
                    gain += income_gain * max(0, 30 - wave) * 0.012
                val = gain / nxt["cost"]
                if money - nxt["cost"] >= reserve and val > best_val:
                    best, best_val = ("up", p), val
            extra_candidates = []
            for uid, u in units.items():
                if allowed_rarities is not None and u["rarity"] not in allowed_rarities:
                    continue
                if u["role"] in ("Economy", "Support", "Control"):
                    continue  # plan buys utility; extras are damage slots
                if not allow_economy and u["role"] == "Economy":
                    continue
                if not allow_air and uid in ("beni_crane_archer", "luma_frost_lantern",
                                             "vesper_storm_kite", "hina_solar_guardian",
                                             "zev_void_cartographer", "mina_paper_dart_scout",
                                             "rin_tidepool_gardener", "sylva_rootbound_oracle",
                                             "ninth_bellkeeper"):
                    continue
                extra_candidates.append(uid)
            for uid in extra_candidates:
                if uid in failed_buys:
                    continue
                u = units[uid]
                if count(uid) < u["limit"] * players and money - u["tiers"][0]["cost"] >= reserve:
                    t = u["tiers"][0]
                    income_val = u["combat"][0].get("income", 0) * max(0, 30 - wave) * 0.012
                    val = ((t["damage"] / t["cooldown"]
                            * SHAPE_VALUE[u["combat"][0]["shape"]] + income_val)
                           / t["cost"]) * 0.8
                    if val > best_val:
                        best, best_val = ("buy", uid), val
            if not best:
                break
            if best[0] == "up":
                if not upgrade(best[1]):
                    failed_upgrades.add(id(best[1]))
            elif not buy(best[1]):
                # e.g. Beni under placement limit but every hill is
                # occupied: skip this candidate, do not abandon shopping
                # with thousands unspent (restricted-roster boss bug).
                failed_buys.add(best[1])

    dt = 0.1
    gtime = 0.0  # match clock: placed-unit timers (stun/haste/active)
    # use gtime; wave-local `now` would stun units for a whole next wave
    actives_fired = 0
    for wave in range(1, 31):
        shop(wave)
        grunt_hp = C["BASE_GRUNT_HP"] * C["HP_GROWTH_PER_WAVE"] ** (wave - 1)
        queue = []  # (spawn_time, defn, branch)
        for eid, cnt, interval, delay in build_wave(wave):
            defn = bosses[wave] if eid in (b["id"] for b in bosses.values()) else enemies[eid]
            for i in range(cnt):
                # Boss branch alternates by wave (engine mirror).
                br = (wave % len(branches)) if defn["boss"] else i % len(branches)
                queue.append((delay + i * interval, defn, br))
        queue.sort(key=lambda q: q[0])
        alive: list[Enemy] = []
        zones = []  # burning/puddle/grove dicts
        pending = []  # deferred spawns (splitter/boss), flushed per tick
        now, qi, boss_ref, boss_start = 0.0, 0, None, None
        next_shop, next_active_check = 5.0, 1.0
        while (qi < len(queue) or alive or pending) and now < 600:
            now += dt
            gtime += dt
            for defn2, br2, prog2, hpfrac2 in pending:
                hp2 = (grunt_hp * defn2["hp_mult"] * lay["hp_scale"] * DIFF[difficulty]
                       * (1 + C["MULTIPLAYER_HP_PER_EXTRA_PLAYER"] * (players - 1)))
                rew2 = (defn2["reward"] if defn2["boss"] else
                        math.floor(C["BASE_REWARD"] * C["REWARD_GROWTH_PER_WAVE"] ** (wave - 1)
                                   * defn2["reward_mult"])) * lay["reward_scale"]
                e2 = Enemy(defn2, hp2, br2, rew2, now)
                e2.progress = prog2
                e2.x, e2.z = pos_at(branches[br2], prog2)
                if hpfrac2:
                    e2.hp = e2.maxhp * hpfrac2
                    e2.split_done = True  # split copy never re-splits
                    e2.reward *= hpfrac2
                    e2.leak = int(e2.leak * hpfrac2)
                    e2.summon_at = 1e9
                alive.append(e2)
            pending = []
            if now >= next_shop:
                next_shop += 5.0
                shop(wave)
            while qi < len(queue) and queue[qi][0] <= now:
                _, defn, br = queue[qi]
                qi += 1
                hp = (grunt_hp * defn["hp_mult"] * lay["hp_scale"] * DIFF[difficulty]
                      * (1 + C["MULTIPLAYER_HP_PER_EXTRA_PLAYER"] * (players - 1)))
                reward = (defn["reward"] if defn["boss"] else
                          math.floor(C["BASE_REWARD"] * C["REWARD_GROWTH_PER_WAVE"] ** (wave - 1)
                                     * defn["reward_mult"])) * lay["reward_scale"]
                e = Enemy(defn, hp, br, reward, now)
                alive.append(e)
                if defn["boss"]:
                    boss_ref, boss_start = e, now
            # auras: strongest Hina, pct+range as a pair (engine mirror)
            aura, aura_range, aura_detect = {}, {}, {}
            for p in placed:
                c = units[p.uid]["combat"][p.tier - 1]
                if c.get("auraPct"):
                    for q in placed:
                        if q is not p and math.hypot(p.x - q.x, p.z - q.z) <= 16:
                            if c["auraPct"] > aura.get(id(q), 0):
                                aura[id(q)] = c["auraPct"]
                                aura_range[id(q)] = c.get("auraRangeBonus", 0)
                            if p.evolved and units[p.uid]["evo_delta"] == "auraDetection":
                                aura_detect[id(q)] = True
            # attacks
            for p in placed:
                u = units[p.uid]
                t, c = u["tiers"][p.tier - 1], u["combat"][p.tier - 1]
                p.cool -= dt
                if p.cool > 0 or gtime < p.stun_until:
                    continue
                rng_range = t["range"] + aura_range.get(id(p), 0)
                if u["rarity"] == "Common" and any(
                        q is not p and q.evolved
                        and units[q.uid]["evo_delta"] == "commonRangeAura"
                        and math.hypot(p.x - q.x, p.z - q.z) <= 10 for q in placed):
                    rng_range += t["range"] * 0.10
                r2 = rng_range * rng_range
                can_hidden = t["hidden"] or aura_detect.get(id(p), False)
                pool_all = [e for e in alive if not e.dead and e.hp > 0
                            and (p.x - e.x) ** 2 + (p.z - e.z) ** 2 <= r2
                            and (not e.defn["air"] or t["air"])
                            and (not e.defn["hidden"] or can_hidden)]
                targets = [e for e in pool_all if not is_phased(e, now)]
                secondary = [e for e in pool_all if is_phased(e, now)]
                if not targets:
                    p.cool = 0.05
                    continue
                mode = u["targeting"]
                # Competent boss micro: placement system lets players
                # set targetMode; on boss waves single-target units go
                # Strongest so escort cannot body-block boss DPS.
                if wave in bosses and c["shape"] == "single" and any(
                        e.defn["boss"] for e in targets):
                    mode = "Strongest"
                if mode == "Strongest":
                    primary = max(targets, key=lambda e: e.hp + e.shield)
                elif mode == "Closest":
                    primary = min(targets, key=lambda e: math.hypot(p.x - e.x, p.z - e.z))
                elif mode == "Last":
                    primary = min(targets, key=lambda e: e.progress)
                else:
                    primary = max(targets, key=lambda e: e.progress)
                speed_mult = 1.0
                if gtime < p.haste_until:
                    speed_mult += p.haste_pct
                if p.evolved and u["evo_delta"] == "tailwindHaste" and any(
                        e.defn["air"] for e in targets):
                    speed_mult += 0.10
                p.cool = t["cooldown"] / speed_mult
                if gtime < p.exhaust_until:
                    p.cool *= 1.5
                p.attacks += 1
                inferno = gtime < p.inferno_until
                high_tide = p.high_tide > 0
                dmg = t["damage"] * (1 + aura.get(id(p), 0)) * evo_dmg_mult(p)
                if inferno:
                    dmg *= 1.5
                if p.uid == "toma_spear_trainee":
                    allies = sum(1 for q in placed if q is not p and q.uid == p.uid
                                 and math.hypot(p.x - q.x, p.z - q.z) <= 10)
                    dmg *= 1 + min(0.20, 0.10 * allies)
                # choose hit set by shape (secondary = phased wraiths)
                hits = [(primary, 1.0)]
                shape = "inferno" if inferno else c["shape"]
                pool = targets + secondary
                if shape == "inferno":
                    hits = [(e, 1.0) for e in pool]
                elif shape == "splash":
                    radius = c["splash"] + (4 if high_tide else 0)
                    hits = [(e, 1.0) for e in pool
                            if math.hypot(e.x - primary.x, e.z - primary.z) <= radius]
                elif shape == "chain":
                    n = int(c["chain"]) + (2 if p.attacks % 4 == 0 else 0)
                    hit_set, cur, fall = [primary], primary, 1.0
                    hits = [(primary, 1.0)]
                    for _ in range(n - 1):
                        nxt = [e for e in pool if e not in hit_set
                               and math.hypot(e.x - cur.x, e.z - cur.z) <= 14]
                        if not nxt:
                            break
                        cur = min(nxt, key=lambda e: math.hypot(e.x - cur.x, e.z - cur.z))
                        if not (p.evolved and u["evo_delta"] == "chainNoFalloffAir"
                                and cur.defn["air"]):
                            fall *= 0.75
                        hit_set.append(cur)
                        hits.append((cur, fall))
                elif shape == "cone":
                    ang0 = math.atan2(primary.z - p.z, primary.x - p.x)
                    hits = []
                    for e in pool:
                        da = abs((math.atan2(e.z - p.z, e.x - p.x) - ang0 + math.pi)
                                 % (2 * math.pi) - math.pi)
                        if da <= math.radians(c["coneDeg"]) / 2:
                            hits.append((e, 1.0))
                elif shape == "pierceLine":
                    dx, dz = primary.x - p.x, primary.z - p.z
                    L = math.hypot(dx, dz) or 1
                    dx, dz = dx / L, dz / L
                    hits = []
                    for e in pool:
                        vx, vz = e.x - p.x, e.z - p.z
                        along = vx * dx + vz * dz
                        perp = abs(vx * dz - vz * dx)
                        if 0 <= along <= rng_range and perp <= 2:
                            hits.append((e, 1.0))
                elif c.get("pierce", 1) > 1:
                    rest = sorted((e for e in targets if e is not primary),
                                  key=lambda e: -e.progress)
                    hits += [(e, 1.0) for e in rest[: int(c["pierce"]) - 1]]
                if high_tide:
                    p.high_tide -= 1
                    if p.high_tide <= 0:
                        p.stun_until = max(p.stun_until, gtime + units[p.uid]["active"].get("selfStunSec", 1.5))
                for e, fall in hits:
                    if e.dead or e.hp <= 0:
                        continue
                    d = dmg * fall
                    if e.defn["air"] and u["anti_air_bonus"]:
                        d *= 1 + u["anti_air_bonus"]  # Beni High Ground / Mina Tailwind
                    if c.get("critChance"):
                        if rng and rng.random() < c["critChance"]:
                            d *= c.get("critMult", 2)
                        elif not rng:
                            d *= 1 + c["critChance"] * (c.get("critMult", 2) - 1)
                    if deal(e, d, p, c, now, rng, burn_mult=(2 if inferno else 1) * (2 if high_tide else 1)):
                        money += e.reward
                        stats["earned"] += e.reward
                        stats["kills"] += 1
                        if e is boss_ref:
                            stats["boss_ttk"][wave] = now - boss_start
                        if e.defn["id"] == "splitter":
                            for _ in range(3):
                                pending.append((enemies["runner"], e.branch, e.progress, None))
                if p.evolved and u["evo_delta"] == "drenchPuddle" and shape == "splash":
                    zones.append(dict(kind="puddle", x=primary.x, z=primary.z,
                                      radius=5, ends=now + 4, dps=dmg * 0.12,
                                      next_tick=now + 0.5))
                if c.get("stunEvery") and p.attacks % int(c["stunEvery"]) == 0:
                    for e in targets:
                        apply_stun(e, 0.4 if e.defn["boss"] else c["stunSec"], now)
                        if p.evolved and u["evo_delta"] == "rootedVulnerable" and not e.defn["boss"]:
                            set_vuln(e, 0.15, e.stun_until, now)
            # actives: competent auto-fire (engine requestActive mirror)
            if allow_actives and now >= next_active_check:
                next_active_check = now + 1.0
                for p in placed:
                    if fire_active(p, alive, placed, zones, now, gtime, branches, blens,
                                   boss_wave=wave in bosses):
                        actives_fired += 1
                        if p.uid == "hina_solar_guardian":
                            base_shield = min(20.0, base_shield + 20.0)
                        for e in alive:
                            if e.hp <= 0 and not e.dead:
                                e.dead = True
                                money += e.reward
                                stats["earned"] += e.reward
                                stats["kills"] += 1
                                if e is boss_ref:
                                    stats["boss_ttk"][wave] = now - boss_start
                                if e.defn["id"] == "splitter":
                                    for _ in range(3):
                                        pending.append((enemies["runner"], e.branch, e.progress, None))
            # zones pulse
            for zone in list(zones):
                if now >= zone["ends"]:
                    zones.remove(zone)
                    continue
                if now < zone["next_tick"]:
                    continue
                zone["next_tick"] = now + zone.get("root_every", 0.5)
                for e in alive:
                    if e.dead or e.hp <= 0 or math.hypot(e.x - zone["x"], e.z - zone["z"]) > zone["radius"]:
                        continue
                    if zone["kind"] == "grove":
                        apply_stun(e, 0.4 if e.defn["boss"] else zone.get("root_sec", 1), now)
                        set_vuln(e, zone.get("vuln", 0.2), now + 2, now)
                    elif zone["kind"] == "puddle":
                        if e.shield <= 0:
                            e.dots["puddle"] = (zone["dps"], now + 1)
                            e.regen_off_until = now + 3
                    else:
                        hurt(e, zone["dps"] * 0.5)
                        if e.hp <= 0 and not e.dead:
                            e.dead = True
                            money += e.reward
                            stats["earned"] += e.reward
                            stats["kills"] += 1
            # enemy specials + movement + DoT
            heralds = [e for e in alive if e.defn["id"] == "herald" and now >= e.stun_until]
            new_alive = []
            for e in alive:
                if e.dead:
                    continue
                # DoT ticks (ignore armor)
                for src in list(e.dots):
                    dps, until = e.dots[src]
                    if now <= until:
                        hurt(e, dps * dt, ignore_armor=True)
                    else:
                        del e.dots[src]
                if e.hp <= 0:
                    kill(e, alive, queue, now, wave, lay, grunt_hp, difficulty, players)
                    stats["kills"] += 1
                    money += e.reward
                    stats["earned"] += e.reward
                    if e is boss_ref:
                        stats["boss_ttk"][wave] = now - boss_start
                    continue
                if e.defn["id"] == "healer":
                    for o in alive:
                        if o is not e and not o.dead and math.hypot(o.x - e.x, o.z - e.z) <= 10:
                            o.hp = min(o.maxhp, o.hp + 0.02 * o.maxhp * dt)
                if e.defn["id"] == "regenerator" and now >= e.regen_off_until:
                    e.hp = min(e.maxhp, e.hp + 0.015 * e.maxhp * dt)
                if e.shield_ends and now >= e.shield_ends:
                    e.shield, e.shield_ends = 0.0, 0.0
                if e.defn["boss"]:
                    boss_logic(e, alive, queue, placed, now, wave, lay, grunt_hp,
                               difficulty, players, pending, gtime)
                mult = 1.0
                if now < e.stun_until:
                    mult = 0.0
                else:
                    slow = e.slow_pct if now < e.slow_until else 0.0
                    for p in placed:
                        if p.uid == "luma_frost_lantern" and math.hypot(p.x - e.x, p.z - e.z) <= 12:
                            slow = max(slow, 0.10 * (1 - e.defn["slow_res"]))
                    mult = 1 - slow
                    if any(h is not e and math.hypot(h.x - e.x, h.z - e.z) <= 12
                           for h in heralds):
                        mult *= 1.20
                    mult *= e.speed_mult
                    if e.defn["boss"]:
                        if now - e.spawned_at > e.defn["enrage"]:
                            mult *= 1.5
                        mult *= lay["boss_speed"]
                e.progress += e.defn["speed"] * mult * dt
                if e.progress >= blens[e.branch]:
                    absorbed = min(base_shield, e.leak)
                    base_shield -= absorbed
                    base_hp -= e.leak - absorbed
                    stats["leaks"] += 1
                    stats["leaked_hp"] += e.leak - absorbed
                    if base_hp <= 0:
                        stats.update(result="DEFEAT", defeat_wave=wave, base_hp=base_hp,
                                     money=money, team_dps=team_dps(), placed=len(placed), actives=actives_fired,
                                     composition=sorted(f"{p.uid}:T{p.tier}" for p in placed))
                        return stats
                    continue
                e.x, e.z = pos_at(branches[e.branch], e.progress)
                new_alive.append(e)
            alive = new_alive
        stats["wave_time"][wave] = now
        bonus = (C["WAVE_CLEAR_BONUS_BASE"] + C["WAVE_CLEAR_BONUS_PER_WAVE"] * wave)
        income = sum(units[p.uid]["combat"][p.tier - 1].get("income", 0) for p in placed)
        money += bonus * players + income  # full bonus per player (engine)
        stats["earned"] += bonus * players + income
        stats["economy_income"] += income
        stats["snapshots"][wave] = dict(
            dps=team_dps(), spent=stats["spent"], earned=stats["earned"],
            money=money, units=len(placed), base_hp=base_hp,
            leaks=stats["leaks"])
        if verbose:
            print(f"  w{wave:2d} t={now:5.0f}s base={base_hp:3.0f} money={money:6.0f} "
                  f"units={len(placed)} dps={team_dps():6.0f} leaks={stats['leaks']}")
    stats.update(result="VICTORY", base_hp=base_hp, money=money,
                 team_dps=team_dps(), placed=len(placed), actives=actives_fired,
                 composition=sorted(f"{p.uid}:T{p.tier}" for p in placed))
    return stats


def is_phased(e, now):
    return e.defn["id"] == "phase_wraith" and ((now - e.spawned_at) % 3) >= 2


def evo_dmg_mult(p):
    u = units[p.uid]
    if p.evolved and u["evo_mult"]:
        return 1 + (u["evo_mult"] - 1) * 0.7
    return 1.0


def set_vuln(e, pct, until, now):
    if now >= e.vuln_until or pct >= e.vuln:
        e.vuln, e.vuln_until = pct, until


def fire_active(p, alive, placed, zones, now, gtime, branches, blens,
                boss_wave=False):
    """Mirror of Engine:requestActive with competent auto-fire rules:
    fire on cooldown when a worthwhile target exists. Returns True if
    fired. Kills are settled by the caller (money/boss TTK)."""
    u = units[p.uid]
    a = u["active"]
    if not a or gtime < p.active_ready or gtime < p.stun_until:
        return False
    t = u["tiers"][p.tier - 1]
    rng_range = t["range"]
    dmg_base = t["damage"] * evo_dmg_mult(p)
    kind = a["kind"]

    def in_range(e, r=rng_range):
        return (not e.dead and e.hp > 0
                and math.hypot(p.x - e.x, p.z - e.z) <= r
                and (not e.defn["air"] or t["air"])
                and (not e.defn["hidden"] or t["hidden"]))

    targets = [e for e in alive if in_range(e)]
    # Boss waves: competent players hold actives for the boss instead
    # of spending them on the light escort before it arrives / enters
    # range. Haste/support actives may fire once the boss is alive.
    if boss_wave:
        boss_alive = any(e.defn["boss"] and not e.dead and e.hp > 0 for e in alive)
        if not boss_alive:
            return False
        if kind not in ("hasteAura", "secondSunrise", "foldMap", "lastToll") \
                and not any(e.defn["boss"] for e in targets):
            return False
    # Worth-it gates: don't waste a 90s active on one grunt.
    # Damage actives held for bosses/packs: self-stun cost makes
    # on-cooldown firing net-negative (measured round 5).
    if kind in ("volley", "squall", "highTide", "inferno"):
        if not (any(e.defn["boss"] for e in targets) or len(targets) >= 6):
            return False
    # CC actives are HELD for bosses / late-path leaks: firing Deep
    # Winter on cooldown bunches enemies in healer range and drags
    # waves out (measured: restricted team leaked MORE with naive
    # auto-fire). Competent use = boss, or progress > 65%, or a pack.
    if kind in ("deepWinter", "grove"):
        if not (any(e.defn["boss"] for e in targets) or len(targets) >= 10
                or any(e.progress > 0.65 * blens[e.branch] for e in targets)):
            return False
    if kind == "foldMap" and not any(e.defn["boss"] or e.progress > 0.5 * blens[e.branch]
                                     for e in alive if not e.dead):
        return False
    if kind == "lastToll" and len([e for e in alive if not e.dead]) < 8 \
            and not any(e.defn["boss"] for e in alive if not e.dead):
        return False
    if kind in ("hasteAura", "secondSunrise") and len(targets) < 4 \
            and not any(e.defn["boss"] for e in alive if not e.dead):
        return False
    if kind == "volley":
        cands = sorted((e for e in targets if not is_phased(e, now)),
                       key=lambda e: -(e.hp + e.shield))[: int(a.get("targets", 8))]
        for e in cands:
            hurt(e, dmg_base * a.get("damageMult", 1.5))
            if p.evolved and u["evo_delta"] == "volleyChain":
                others = [o for o in alive if o is not e and not o.dead and o.hp > 0
                          and math.hypot(e.x - o.x, e.z - o.z) <= 14]
                if others:
                    hurt(min(others, key=lambda o: math.hypot(e.x - o.x, e.z - o.z)),
                         dmg_base * a.get("damageMult", 1.5) * 0.5)
    elif kind in ("hasteAura", "secondSunrise"):
        radius = a.get("radius", 14) if kind == "hasteAura" else 16
        for q in placed:
            if math.hypot(p.x - q.x, p.z - q.z) <= radius:
                q.haste_until, q.haste_pct = gtime + a.get("durationSec", 6), a.get("hastePct", 0.2)
                if kind == "secondSunrise":
                    q.stun_until = 0
    elif kind == "deepWinter":
        for e in targets:
            apply_stun(e, a.get("bossStunSec", 0.5) if e.defn["boss"] else a.get("stunSec", 1.5), now)
            if e.shield <= 0:
                e.slow_pct = min(a.get("slowPct", 0.5), 0.6) * (1 - e.defn["slow_res"])
                e.slow_until = now + a.get("slowSec", 4)
            if p.evolved and u["evo_delta"] == "shatterMark":
                set_vuln(e, 0.25, e.stun_until, now)
    elif kind == "squall":
        for e in targets:
            d = dmg_base * a.get("damageMult", 2)
            if e.defn["air"]:
                d *= a.get("airDamageMult", 2)
            hurt(e, d)
    elif kind == "inferno":
        p.inferno_until = gtime + a.get("durationSec", 6)
        p.exhaust_until = p.inferno_until + a.get("exhaustSec", 4)
        if p.evolved and u["evo_delta"] == "burningGround":
            zones.append(dict(kind="burning", x=p.x, z=p.z, radius=10,
                              ends=now + 5, dps=dmg_base * 0.3, next_tick=now + 0.5))
    elif kind == "foldMap":
        cands = []
        for e in alive:
            if e.dead or e.hp <= 0:
                continue
            if e.defn["boss"]:
                hurt(e, dmg_base * a.get("bossDamageMult", 4))
            else:
                cands.append(e)
        cands.sort(key=lambda e: -e.progress)
        for e in cands[: int(a.get("targets", 10))]:
            e.progress = max(0.0, e.progress - a.get("pushbackFrac", 0.25) * blens[e.branch])
            e.x, e.z = pos_at(branches[e.branch], e.progress)
            if p.evolved and u["evo_delta"] == "foldMarks" and e.shield <= 0:
                e.mark, e.mark_until = 0.24, now + 4
    elif kind == "lastToll":
        for e in alive:
            if not e.dead and e.hp > 0:
                hurt(e, dmg_base * a.get("damageMult", 3))
                if e.hp > 0:
                    apply_stun(e, a.get("bossStunSec", 0.8) if e.defn["boss"]
                               else a.get("stunSec", 2.5), now)
    elif kind == "highTide":
        p.high_tide = int(a.get("throws", 3))
    elif kind == "grove":
        zones.append(dict(kind="grove", x=p.x, z=p.z, radius=rng_range,
                          ends=now + a.get("durationSec", 6), dps=0,
                          next_tick=now, root_sec=a.get("rootSec", 1),
                          root_every=a.get("rootEverySec", 2), vuln=0.2))
    else:
        return False
    p.active_ready = gtime + a["cooldown"]
    # Parsed from td_combat_data Actives; highTide stun is deferred
    # until its throws are exhausted (mirrors the engine).
    self_stun = 0 if kind == "highTide" else a.get("selfStunSec", 0)
    if self_stun:
        p.stun_until = max(p.stun_until, gtime + self_stun)
    return True


def hurt(e, dmg, ignore_armor=False):
    if e.shield > 0:
        absorbed = min(e.shield, dmg)
        e.shield -= absorbed
        dmg -= absorbed
    if dmg > 0:
        e.hp -= dmg if ignore_armor else max(1.0, dmg - e.defn["armor"])


def apply_stun(e, duration, now):
    if e.shield > 0:
        return  # shielded: immune to slow/stun while shield up
    e.stuns = [t for t in e.stuns if now - t < 10]
    eff = max(0.1, duration * 0.5 ** len(e.stuns) * (1 - e.defn["stun_res"]))
    e.stuns.append(now)
    e.stun_until = max(e.stun_until, now + eff)


def deal(e, dmg, p, c, now, rng, burn_mult=1.0):
    if now < e.mark_until:
        dmg *= 1 + e.mark
    if now < e.vuln_until:
        dmg *= 1 + e.vuln
    hurt(e, dmg)
    if e.hp <= 0:
        e.dead = True
        return True
    if c.get("executePct") and not e.defn["boss"] and e.hp < c["executePct"] * e.maxhp:
        e.hp = 0
        e.dead = True
        return True
    if e.shield > 0:
        return False  # shield blocks NEW statuses (engine mirror)
    if c.get("slowPct"):
        eff = min(c["slowPct"], 0.6) * (1 - e.defn["slow_res"])
        if now >= e.slow_until or eff >= e.slow_pct:
            e.slow_pct, e.slow_until = eff, now + c["slowSec"]
    if c.get("freezeChance"):
        if (rng and rng.random() < c["freezeChance"]) or (not rng and False):
            apply_stun(e, c["freezeSec"], now)
            if p.evolved and units[p.uid]["evo_delta"] == "shatterMark":
                set_vuln(e, 0.25, e.stun_until, now)
    if c.get("burnPct"):
        e.dots[p.uid + str(id(p))] = (dmg * c["burnPct"] * burn_mult, now + c["burnSec"])
        e.regen_off_until = now + 3
    if c.get("markPct"):
        e.mark = min(0.5, (e.mark if now < e.mark_until else 0) + c["markPct"])
        e.mark_until = now + c["markSec"]
        e.regen_off_until = now + 3
    return False


def spawn_add(queue, eid, now, branch):
    queue.append((now, enemies[eid], branch))
    queue.sort(key=lambda q: q[0])


def kill(e, alive, queue, now, wave, lay, grunt_hp, difficulty, players):
    if e.defn["id"] == "splitter":
        for _ in range(3):
            spawn_add(queue, "runner", now + 0.1, e.branch)
    e.dead = True


def boss_logic(e, alive, queue, placed, now, wave, lay, grunt_hp, difficulty, players, pending=None, gtime=0.0):
    frac = e.hp / e.maxhp
    phase = 3 if frac <= 0.4 else 2 if frac <= 0.7 else 1
    if phase > e.phase:
        e.phase = phase
        if e.defn["id"] == "mire_matriarch" and phase == 3 and not getattr(e, "split", False):
            pass  # split approximated by speed+adds below (documented simplification)
        if phase == 3:
            e.speed_mult = 1.4 if e.defn["id"] == "gate_warden" else 1.3
            if e.defn["id"] == "mire_matriarch" and not e.split_done:
                e.split_done = True
                e.hp = e.maxhp * 0.2
                if pending is not None:
                    pending.append((e.defn, e.branch, e.progress, 0.2))
    if e.defn["id"] == "gate_warden" and e.phase == 2 and now >= e.shield_cycle:
        e.shield = max(e.shield, 0.15 * e.maxhp)
        e.shield_ends = now + 8
        e.shield_cycle = now + 25
    if now >= e.summon_at:
        if e.defn["id"] == "gate_warden" and e.phase < 3:
            for _ in range(4):
                pending.append((enemies["grunt"], e.branch, e.progress, None)) if pending is not None else spawn_add(queue, "grunt", now, e.branch)
            e.summon_at = now + 20
        elif e.defn["id"] == "mire_matriarch":
            pending.append((enemies["healer"], e.branch, e.progress, None)) if pending is not None else spawn_add(queue, "healer", now, e.branch)
            e.summon_at = now + 25
        elif e.defn["id"] == "bell_wraith":
            # toll: stun units within 18 for 1.5s (telegraph assumed dodged by spread)
            for p in placed:
                if math.hypot(p.x - e.x, p.z - e.z) <= 18:
                    p.stun_until = max(p.stun_until, gtime + 1.5)
            if e.phase >= 2:
                pending.append((enemies["hidden"], e.branch, e.progress, None)) if pending is not None else spawn_add(queue, "hidden", now, e.branch)
                pending.append((enemies["flyer"], e.branch, e.progress, None)) if pending is not None else spawn_add(queue, "flyer", now, e.branch)
            e.summon_at = now + (10 if e.phase == 3 else 20)
        else:
            e.summon_at = now + 20


# ------------------------------------------------------------------ gacha
def gacha_invariants():
    g = read("td_gacha_banner.luau")
    rates = {r: const(g, f"RATE_{r.upper()}") for r in
             ("Common", "Rare", "Epic", "Legendary", "Mythic")}
    epic_pity, soft, ramp, hard = (int(const(g, "EPIC_PITY")), int(const(g, "SOFT_PITY_START")),
                                   const(g, "SOFT_PITY_RAMP"), int(const(g, "HARD_PITY")))
    spark = int(const(g, "SPARK_PULLS"))

    def leg_rate(since):
        nxt = since + 1
        if nxt >= hard:
            return 100.0
        base = rates["Legendary"] + rates["Mythic"]
        return min(100.0, base + (nxt - soft) * ramp) if nxt > soft else base

    def pull(state, rng):
        since_epic, since_leg, guaranteed, since_feat = state
        if since_feat + 1 >= spark:  # spark ceiling: featured, no roll
            return "Legendary", True, (0, 0, False, 0)
        roll = rng() * 100
        lr = leg_rate(since_leg)
        if roll < lr:
            rarity = "Mythic" if rng() < rates["Mythic"] / (rates["Legendary"] + rates["Mythic"]) else "Legendary"
        elif since_epic + 1 >= epic_pity:
            rarity = "Epic"
        else:
            rest = 100 - lr
            epic_cut = lr + rest * rates["Epic"] / (rates["Common"] + rates["Rare"] + rates["Epic"])
            rare_cut = epic_cut + rest * rates["Rare"] / (rates["Common"] + rates["Rare"] + rates["Epic"])
            rarity = "Epic" if roll < epic_cut else "Rare" if roll < rare_cut else "Common"
        featured = False
        if rarity == "Legendary":
            if guaranteed or rng() < 0.5:
                featured, guaranteed = True, False
            else:
                guaranteed = True
                rng()
        if rarity in ("Legendary", "Mythic"):
            since_epic = since_leg = 0
        elif rarity == "Epic":
            since_epic, since_leg = 0, since_leg + 1
        else:
            since_epic, since_leg = since_epic + 1, since_leg + 1
        since_feat = 0 if featured else since_feat + 1
        return rarity, featured, (since_epic, since_leg, guaranteed, since_feat)

    for name, rng in [("always-high", lambda: 0.999999), ("always-low", lambda: 0.0)]:
        state, gap_epic, gap_leg, worst_epic, first_leg = (0, 0, False, 0), 0, 0, 0, None
        for i in range(1, 5001):
            rarity, _, state = pull(state, rng)
            gap_epic = 0 if rarity in ("Epic", "Legendary", "Mythic") else gap_epic + 1
            gap_leg = 0 if rarity in ("Legendary", "Mythic") else gap_leg + 1
            worst_epic = max(worst_epic, gap_epic)
            if first_leg is None and rarity in ("Legendary", "Mythic"):
                first_leg = i
            check(gap_leg <= hard, f"gacha {name}: Legendary gap {gap_leg} > hard pity")
        check(worst_epic < epic_pity, f"gacha {name}: Epic gap {worst_epic} >= pity {epic_pity}")
        print(f"gacha adversarial {name}: first Legendary+ at pull {first_leg}, "
              f"worst Epic gap {worst_epic}")
    # featured guarantee: lose 50/50 (rng sequence) then next Legendary featured
    seq = iter([0.01, 0.9, 0.9, 0.5, 0.01, 0.9, 0.5])
    state = (0, 0, False, 0)
    r1, f1, state = pull(state, lambda: next(seq))
    r2, f2, state = pull(state, lambda: next(seq))
    check(r1 == "Legendary" and not f1 and r2 == "Legendary" and f2,
          f"featured guarantee broken: {(r1, f1, r2, f2)}")
    print("gacha featured guarantee: lost 50/50 -> next Legendary featured OK")
    # Adversarial Mythic flood: every Legendary+ is Mythic, resetting
    # Legendary pity forever. Only the spark bounds the featured wait.
    state, first_featured = (0, 0, False, 0), None
    for i in range(1, spark + 1):
        rarity, featured, state = pull(state, lambda: 0.0)
        if featured:
            first_featured = i
            break
    check(first_featured == spark,
          f"spark failed under Mythic flood: featured at {first_featured}, spark {spark}")
    print(f"gacha spark: Mythic-flood adversarial RNG still yields featured at pull {first_featured}")


# ------------------------------------------------------------------ run
if __name__ == "__main__":
    quick = "--quick" in sys.argv
    print("== Full-match simulation (greedy auto-player, earned money only) =="
          + (" [quick]" if quick else ""))
    results = {}
    for lid in (("single", "dual") if quick
                else ("single", "dual", "loop", "maze", "crossing")):
        r = simulate(lid, verbose=(lid == "single"))
        results[lid] = r
        ttk = ", ".join(f"w{w}:{t:.0f}s" for w, t in sorted(r["boss_ttk"].items()))
        print(f"{lid:7s} Normal  {r['result']:7s} base={r['base_hp']:.0f} leaks={r['leaks']} "
              f"units={r['placed']} dps={r['team_dps']:.0f} moneyLeft={r['money']:.0f} "
              f"bossTTK[{ttk}] maxWave={max(r['wave_time'].values()):.0f}s")
        check(r["result"] == "VICTORY", f"{lid} Normal: {r['result']} wave {r.get('defeat_wave')}")
        check(r["base_hp"] >= 40, f"{lid} Normal: base {r['base_hp']} < 40 (too tight)")
        check(max(r["wave_time"].values()) <= 300,
              f"{lid}: wave took {max(r['wave_time'].values()):.0f}s > 300")
        check(set(r["boss_ttk"]) == {10, 20, 30}, f"{lid}: bosses not all killed {r['boss_ttk']}")
        for w, t in r["boss_ttk"].items():
            check(15 <= t <= 200, f"{lid} boss w{w} TTK {t:.0f}s outside 15-200 (long maps spread DPS)")
    if not quick:
        noact = simulate("single", allow_actives=False)
        print(f"single  no-act  {noact['result']:7s} base={noact['base_hp']:.0f} "
              f"leaks={noact['leaks']} vs actives base={results['single']['base_hp']:.0f} "
              f"activesFired={results['single'].get('actives')}")
        check(results["single"]["base_hp"] > noact["base_hp"],
              "actives ablation: competent active use adds nothing")
        for nplayers in (2, 4):
            mp = simulate("single", players=nplayers)
            print(f"single  {nplayers}p      {mp['result']:7s} base={mp['base_hp']:.0f} "
                  f"leaks={mp['leaks']} units={mp['placed']} defeatWave={mp.get('defeat_wave', '-')}")
            check(mp["result"] == "VICTORY",
                  f"{nplayers}p Normal: {mp['result']} wave {mp.get('defeat_wave')} "
                  "(multiplayer HP/income scaling broken)")
    hard = simulate("single", "Hard")
    print(f"single  Hard    {hard['result']:7s} base={hard['base_hp']:.0f} "
          f"leaks={hard['leaks']} defeatWave={hard.get('defeat_wave', '-')}")
    check(hard["result"] == "VICTORY" or hard.get("defeat_wave", 0) >= 24,
          f"Hard wall too early: defeat wave {hard.get('defeat_wave')}")
    noeco = simulate("single", allow_economy=False)
    print(f"single  no-eco  {noeco['result']:7s} base={noeco['base_hp']:.0f} "
          f"dps={noeco['team_dps']:.0f} vs eco dps={results['single']['team_dps']:.0f}")
    check(noeco["team_dps"] < results["single"]["team_dps"],
          "economy ablation: Noa adds nothing (income too weak or plan ignores it)")
    ground = simulate("single", allow_air=False)
    print(f"single  ground  {ground['result']:7s} base={ground['base_hp']:.0f} "
          f"leaks={ground['leaks']} (flyers must punish this)")
    check(ground["leaked_hp"] > results["single"]["leaked_hp"] + 10,
          "ground-only ablation not punished: anti-air requirement is fake")
    for lid in ("single", "dual"):
        r = simulate(lid, allowed_rarities={"Common", "Rare", "Epic"})
        print(f"{lid:7s} no-Leg+  {r['result']:7s} base={r['base_hp']:.0f} leaks={r['leaks']} "
              f"units={r['placed']} dps={r['team_dps']:.0f} (Common/Rare/Epic only)")
        check(r["result"] == "VICTORY",
              f"{lid} restricted roster: {r['result']} wave {r.get('defeat_wave')} "
              "(Normal must not require Legendary+ luck)")
        check(r["base_hp"] >= 40,
              f"{lid} restricted roster base {r['base_hp']} < 40 (same bar as full roster)")
    nightmare = simulate("single", "Nightmare")  # HP x1.5, sim-tuned
    print(f"single  Nightm. {nightmare['result']:7s} base={nightmare['base_hp']:.0f} "
          f"leaks={nightmare['leaks']} defeatWave={nightmare.get('defeat_wave', '-')}")
    check(nightmare["result"] == "VICTORY" or nightmare.get("defeat_wave", 0) >= 20,
          f"Nightmare wall too early: defeat wave {nightmare.get('defeat_wave')}")
    if not quick:
        evo = simulate("single", "Nightmare", evolved=True)
        print(f"single  NightEvo {evo['result']:7s} base={evo['base_hp']:.0f} "
              f"leaks={evo['leaks']} (all evolved: ceiling test)")
        check(evo["result"] == "VICTORY" and evo["base_hp"] >= 40,
              f"evolved Nightmare: {evo['result']} base {evo['base_hp']} "
              "(evolutions must be the Nightmare answer)")
    for s in ((1,) if quick else (1, 2, 3)):
        r = simulate("single", seed=s)
        print(f"single  seed{s}   {r['result']:7s} base={r['base_hp']:.0f} leaks={r['leaks']}")
        check(r["result"] == "VICTORY", f"seed {s} lost: crit/freeze variance flips Normal")
    gacha_invariants()
    if problems:
        print(f"\nFAIL {len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\nOK: all maps clear on Normal (incl. no-Legendary+ roster), Hard/Nightmare "
          "are late-game hard, evolved team clears Nightmare, 2p/4p clear, "
          "ablations bite, pity+spark hold under adversarial RNG.")
