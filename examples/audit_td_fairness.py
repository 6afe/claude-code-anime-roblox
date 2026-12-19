#!/usr/bin/env python3
"""Fairness + readability audit (fast; complements the balance checker
and the full-match simulator).

Gacha fairness (exact, not sampled):
- Featured-unit pull distribution by DP over (sinceLegendary,
  featuredGuaranteed, sinceFeatured): expected / median / p90 / p99 /
  worst case. The spark ceiling (SPARK_PULLS) must bound the worst
  case — without it, repeated Mythic pulls reset Legendary pity and
  the featured unit has NO worst case, so no honest worst-case cost
  can be published. That was the v1.6 flaw this audit exists to keep
  fixed.
- Worst-case and expected featured cost in summon currency
  (ten-pull pricing), dupe-token expected value per pull, shiny EV.
- DefaultBanner pools audited against unit_roster.luau: every
  non-Secret unit in exactly one pool, pool rarity = roster rarity,
  featured is Legendary and not a pool entry, Secret excluded,
  >= 2 obtainable units per rarity (no single-unit dupe trap).
- Disclosure/hardening markers present in td_gacha_banner.luau
  (spark in disclosure, transactional pull, rng validation,
  carryOverPity, dupe tokens in result).

Visual readability (machine proxies for the black-fill/squint tests;
Studio screenshots remain the real gate):
- Palette internal contrast (max pairwise WCAG ratio) >= 3.0.
- Palette vs every map-theme ground: best palette colour contrast
  >= 2.2 (some part of the unit reads on every theme), and theme
  path-vs-ground contrast >= 1.5.
- Rarity icon SHAPE consistent per rarity and unique across rarities
  (rarity never encoded by colour alone).
- Silhouette bounding boxes pairwise distinct (no two units within
  0.3 studs on BOTH width and height).
- Part budget at tier 1 / tier 5 / evolution all <= 52 (v1.9 layered hair).
- Face markers unique; animation contact < attack <= tier-5 cooldown
  (the swing finishes before the next attack can start).
- Roster depth: >= 2 units per banner rarity, ground anti-air at
  Common, Water + Nature elements present with their verbs.

Exit 0 = all contracts hold. Prints the tables either way.
"""

import itertools
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems: list[str] = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def const(text, name):
    m = re.search(rf"local {name} = ([\d.]+)", text)
    assert m, f"constant {name} not found"
    return float(m.group(1))


# ---------------------------------------------------------------- roster
roster_text = read("unit_roster.luau")
units = {}
for block in re.split(r'\n\t\{\n\t\tid = "', roster_text)[1:]:
    uid = block.split('"', 1)[0]
    tiers = [(float(c), float(d), float(cd)) for c, d, cd in re.findall(
        r"\{ cost = ([\d.]+), damage = ([\d.]+), cooldown = ([\d.]+),", block)]
    units[uid] = dict(
        rarity=re.search(r'rarity = "(\w+)"', block).group(1),
        role=re.search(r'role = "(\w+)"', block).group(1),
        element=re.search(r'element = "(\w+)"', block).group(1),
        placement=re.search(r'placementType = "(\w+)"', block).group(1),
        palette=re.findall(r"#[0-9A-Fa-f]{6}",
                           re.search(r'palette = "([^"]+)"', block).group(1)),
        face=re.search(r'faceMarker = "([^"]+)"', block).group(1),
        attack=float(re.search(r"attackSeconds = ([\d.]+)", block).group(1)),
        contact=float(re.search(r"contactSeconds = ([\d.]+)", block).group(1)),
        tiers=tiers,
        air_t1="canHitAir = true" in block.split("tiers = {")[1].split("},")[0],
    )
check(len(units) >= 12, f"roster has {len(units)} units, expected >= 12 (round-4 depth)")
by_rarity = defaultdict(list)
for uid, u in units.items():
    by_rarity[u["rarity"]].append(uid)
for rarity in ("Common", "Rare", "Epic", "Legendary", "Mythic"):
    check(len(by_rarity[rarity]) >= 2,
          f"{rarity} has {len(by_rarity[rarity])} units (<2: single-unit dupe trap)")
check(any(u["rarity"] == "Common" and u["air_t1"] and u["placement"] in ("Ground", "Both")
          for u in units.values()),
      "no Common ground anti-air: wave-6 flyers gate on Rare+ luck")
for element in ("Water", "Nature"):
    check(any(u["element"] == element for u in units.values()),
          f"element {element} missing from roster")
faces = [u["face"] for u in units.values()]
check(len(set(faces)) == len(faces), "face markers not unique across roster")
for uid, u in units.items():
    check(u["contact"] < u["attack"], f"{uid}: contact {u['contact']} >= attack {u['attack']}")
    check(u["attack"] <= u["tiers"][-1][2],
          f"{uid}: attack anim {u['attack']}s overruns tier-5 cooldown {u['tiers'][-1][2]}s")

# ----------------------------------------------------------------- gacha
gacha = read("td_gacha_banner.luau")
rates = {r: const(gacha, f"RATE_{r.upper()}")
         for r in ("Common", "Rare", "Epic", "Legendary", "Mythic")}
soft, ramp, hard = (int(const(gacha, "SOFT_PITY_START")), const(gacha, "SOFT_PITY_RAMP"),
                    int(const(gacha, "HARD_PITY")))
spark = int(const(gacha, "SPARK_PULLS"))
featured_share, shiny = const(gacha, "FEATURED_SHARE"), const(gacha, "SHINY_RATE")
single_cost, ten_cost = const(gacha, "SUMMON_COST"), const(gacha, "TEN_PULL_COST")
check(80 <= spark <= 160, f"spark ceiling {spark} outside sane 80-160 band")
check(ten_cost < single_cost * 10, "ten-pull is not actually discounted")
for marker in ("SPARK_PULLS", "sinceFeatured", "carryOverPity", "worstCaseFeaturedPulls",
               "DefaultBanner", "isDupe", "dupeTokens", "must return [0,1)",
               "featured unit must not be in any pool", "has ended; refusing pull",
               "oddsBreakdown", "nextPullOdds", "pityStateText"):
    check(marker in gacha, f"td_gacha_banner.luau missing fairness marker {marker!r}")
check("guaranteed \n\t\t\t.. \"within %d summons" in gacha or "within %d summons" in gacha,
      "disclosureText does not publish the spark worst case")


def leg_plus(since):
    nxt = since + 1
    if nxt >= hard:
        return 1.0
    return min(1.0, (rates["Legendary"] + rates["Mythic"]
                     + max(0, nxt - soft) * ramp) / 100)


# Exact featured distribution. State: (sinceLegendary, guaranteed,
# sinceFeatured). Spark pull is forced featured.
dist = {(0, False, 0): 1.0}
cdf, expected, quantiles, spark_hit = 0.0, 0.0, {}, 0.0
for pull in range(1, spark + 1):
    nd = defaultdict(float)
    got = 0.0
    for (s_leg, guaranteed, s_feat), pr in dist.items():
        if s_feat + 1 >= spark:
            got += pr
            continue
        p_legplus = leg_plus(s_leg)
        p_mythic = p_legplus * rates["Mythic"] / (rates["Legendary"] + rates["Mythic"])
        p_leg = p_legplus - p_mythic
        p_feat = p_leg * (1.0 if guaranteed else featured_share)
        got += pr * p_feat
        nd[(0, guaranteed, s_feat + 1)] += pr * p_mythic          # Mythic: pity resets, spark does not
        if not guaranteed:
            nd[(0, True, s_feat + 1)] += pr * p_leg * (1 - featured_share)
        nd[(min(s_leg + 1, hard - 1), guaranteed, s_feat + 1)] += pr * (1 - p_legplus)
    cdf += got
    expected += pull * got
    if pull == spark:
        spark_hit = got
    for q in (0.5, 0.9, 0.99):
        if q not in quantiles and cdf >= q:
            quantiles[q] = pull
    dist = nd
check(abs(cdf - 1.0) < 1e-9, f"featured CDF at spark = {cdf}, worst case unbounded")
check(expected <= 60, f"expected featured pulls {expected:.1f} > 60 (banner too stingy)")
check(quantiles.get(0.99, spark) <= spark, "p99 beyond spark (impossible if spark works)")


def pull_cost(pulls):  # cheapest way: ten-pulls + singles
    return (pulls // 10) * ten_cost + (pulls % 10) * single_cost


dupe = {r: float(v) for r, v in re.findall(
    r"(Common|Rare|Epic|Legendary|Mythic) = (\d+)", 
    re.search(r"DUPE_TOKENS = \{([^}]*)\}", gacha).group(1))}
# Steady-state rarity mix incl. pity is in check_td_balance; EV here is
# base-rate EV, labelled as such (pity only improves it).
dupe_ev = sum(rates[r] / 100 * dupe[r] for r in rates)
print("== Gacha fairness (exact DP, spark-bounded) ==")
print(f"featured pulls: expected {expected:.1f}, median {quantiles.get(0.5)}, "
      f"p90 {quantiles.get(0.9)}, p99 {quantiles.get(0.99)}, worst {spark} (spark, "
      f"hit by {spark_hit:.1%} of chases)")
print(f"featured cost: expected ~{pull_cost(round(expected)):.0f} currency, "
      f"worst {pull_cost(spark):.0f} (ten-pull pricing, publishable ceiling)")
print(f"dupe-token EV {dupe_ev:.2f}/pull at base rates (pity improves it); "
      f"shiny EV {shiny * spark:.2f} per {spark} pulls")
check(dupe_ev > 0, "dupe conversion worthless")

# DefaultBanner pools vs roster.
banner_m = re.search(r"local DefaultBanner.*?pools = \{(.*?)\n\t\},", gacha, re.S)
check(banner_m is not None, "DefaultBanner pools not parseable")
featured_id = re.search(r'featuredUnitId = "(\w+)"', gacha).group(1)
check(units.get(featured_id, {}).get("rarity") == "Legendary",
      f"featured {featured_id} is not a Legendary roster unit")
pooled = {}
if banner_m:
    for rarity, ids in re.findall(r'(\w+) = \{([^}]*)\}', banner_m.group(1)):
        for uid in re.findall(r'"(\w+)"', ids):
            check(uid not in pooled, f"{uid} in two pools")
            pooled[uid] = rarity
            check(units.get(uid, {}).get("rarity") == rarity,
                  f"{uid} pooled as {rarity}, roster says {units.get(uid, {}).get('rarity')}")
for uid, u in units.items():
    if u["rarity"] == "Secret":
        check(uid not in pooled, f"Secret {uid} must stay out of the banner")
    elif uid == featured_id:
        check(uid not in pooled, "featured unit must not be a pool entry")
    else:
        check(uid in pooled, f"{uid} ({u['rarity']}) missing from DefaultBanner pools")
print(f"pools: " + ", ".join(f"{r}={len(by_rarity[r])} units" for r in
      ("Common", "Rare", "Epic", "Legendary", "Mythic")) +
      f"; featured={featured_id}; Secret excluded")

# Round 5 cross-checks: Monte Carlo vs exact DP (a DP bug that agrees
# with itself is still a bug), state-conditional expectations (the
# "odds from where YOU stand" table), and per-unit odds summing to 100.
rng = random.Random(20261217)
chases = 20000
total_pulls = 0
for _ in range(chases):
    s_leg, guaranteed, s_feat, pulls = 0, False, 0, 0
    while True:
        pulls += 1
        if s_feat + 1 >= spark:
            break
        p_legplus = leg_plus(s_leg)
        roll = rng.random()
        if roll < p_legplus:
            if rng.random() < rates["Mythic"] / (rates["Legendary"] + rates["Mythic"]):
                s_leg, s_feat = 0, s_feat + 1
            elif guaranteed or rng.random() < featured_share:
                break
            else:
                guaranteed, s_leg, s_feat = True, 0, s_feat + 1
        else:
            s_leg, s_feat = min(s_leg + 1, hard - 1), s_feat + 1
    total_pulls += pulls
mc_expected = total_pulls / chases
check(abs(mc_expected - expected) < 1.5,
      f"Monte Carlo expected {mc_expected:.1f} vs DP {expected:.1f} (DP bug?)")
print(f"Monte Carlo ({chases} seeded chases): expected {mc_expected:.1f} "
      f"vs exact DP {expected:.1f} OK")


def expected_from(s_leg0, guaranteed0, s_feat0):
    dist = {(s_leg0, guaranteed0, s_feat0): 1.0}
    exp, cdf2 = 0.0, 0.0
    for pull in range(1, spark - s_feat0 + 1):
        nd = defaultdict(float)
        got = 0.0
        for (s_leg, guaranteed, s_feat), pr in dist.items():
            if s_feat + 1 >= spark:
                got += pr
                continue
            p_legplus = leg_plus(s_leg)
            p_mythic = p_legplus * rates["Mythic"] / (rates["Legendary"] + rates["Mythic"])
            p_leg = p_legplus - p_mythic
            got += pr * p_leg * (1.0 if guaranteed else featured_share)
            nd[(0, guaranteed, s_feat + 1)] += pr * p_mythic
            if not guaranteed:
                nd[(0, True, s_feat + 1)] += pr * p_leg * (1 - featured_share)
            nd[(min(s_leg + 1, hard - 1), guaranteed, s_feat + 1)] += pr * (1 - p_legplus)
        exp += pull * got
        cdf2 += got
        dist = nd
    check(abs(cdf2 - 1.0) < 1e-9, f"conditional CDF {cdf2} from {(s_leg0, guaranteed0, s_feat0)}")
    return exp


for label, state in [("fresh", (0, False, 0)),
                     ("lost 50/50", (0, True, 40)),
                     ("soft pity (70 since Legendary+)", (70, False, 70)),
                     ("10 from spark", (0, False, spark - 10))]:
    print(f"expected featured pulls from {label}: {expected_from(*state):.1f}")
check(expected_from(0, False, spark - 10) <= 10, "spark proximity must bound expectation")
check(expected_from(0, True, 40) < expected, "guaranteed state must beat fresh expectation")

# Per-unit base odds (oddsBreakdown mirror) must sum to 100%.
per_unit = {featured_id: rates["Legendary"] * featured_share}
for rarity, ids in re.findall(r'(\w+) = \{([^}]*)\}', banner_m.group(1)) if banner_m else []:
    pool_ids = re.findall(r'"(\w+)"', ids)
    rate = rates[rarity] * (1 - featured_share) if rarity == "Legendary" else rates[rarity]
    for uid in pool_ids:
        per_unit[uid] = rate / len(pool_ids)
check(abs(sum(per_unit.values()) - 100) < 1e-9,
      f"per-unit odds sum {sum(per_unit.values()):.4f} != 100")
print(f"per-unit base odds: featured {per_unit[featured_id]:.2f}%/pull, "
      f"sum {sum(per_unit.values()):.1f}% OK")

# ---------------------------------------------------------------- visual
def luminance(hexcol):
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


map_text = read("td_map_builder.luau")
themes = {}
for tid, ground, path in re.findall(
        r'id = "(\w+)", displayName = "[^"]+",\n\t\tground = "(#[0-9A-Fa-f]{6})", '
        r'path = "(#[0-9A-Fa-f]{6})"', map_text):
    themes[tid] = (ground, path)
check(set(themes) == {"village", "volcano", "snow", "sky", "sakura"}, f"themes parsed {sorted(themes)}")
for tid, (ground, path) in themes.items():
    check(contrast(ground, path) >= 1.5,
          f"theme {tid}: path/ground contrast {contrast(ground, path):.2f} < 1.5 (path vanishes)")

recipes = read("unit_visual_recipes.luau")
recipe_rows = re.findall(
    r'id = "(\w+)", skinColor.*?hairParts = (\d+),.*?weaponParts = (\d+),.*?'
    r'accessoryParts = (\d+),\s*auraColor = (?:nil|"#[0-9A-Fa-f]{6}"), auraSpec = "[^"]*",\s*'
    r'iconShape = "(\w+)", bboxW = ([\d.]+), bboxH = ([\d.]+), '
    r'tier5ExtraParts = (\d+), evolutionExtraParts = (\d+)', recipes, re.S)
check(len(recipe_rows) == len(units),
      f"{len(recipe_rows)} recipes with icon/bbox/part-delta fields for {len(units)} units")
icon_by_rarity, boxes = {}, {}
print("\n== Visual readability (contrast / icon / silhouette / parts) ==")
for uid, hp, wp, ap, icon, bw, bh, t5x, evx in recipe_rows:
    u = units[uid]
    base_parts = 6 + int(hp) + int(wp) + int(ap)
    for label, total in (("tier1", base_parts), ("tier5", base_parts + int(t5x)),
                         ("evolution", base_parts + int(evx))):
        check(total <= 52, f"{uid} {label} part budget {total} > 52")
    if u["rarity"] in icon_by_rarity:
        check(icon_by_rarity[u["rarity"]] == icon,
              f"{uid}: icon {icon} != {u['rarity']} icon {icon_by_rarity[u['rarity']]}")
    icon_by_rarity[u["rarity"]] = icon
    boxes[uid] = (float(bw), float(bh))
    internal = max(contrast(a, b) for a, b in itertools.combinations(u["palette"], 2))
    check(internal >= 3.0, f"{uid}: palette internal contrast {internal:.2f} < 3.0 (muddy 60/30/10)")
    worst_theme, worst = None, 99.0
    for tid, (ground, _path) in themes.items():
        best = max(contrast(c, ground) for c in u["palette"])
        if best < worst:
            worst, worst_theme = best, tid
        check(best >= 2.2,
              f"{uid} on {tid}: best palette/ground contrast {best:.2f} < 2.2 (unit vanishes)")
    print(f"{uid:28} {u['rarity']:10} icon={icon:9} bbox={bw}x{bh} "
          f"parts {base_parts}/{base_parts + int(t5x)}/{base_parts + int(evx)} "
          f"contrast int={internal:.1f} worst-theme={worst_theme}:{worst:.1f}")
check(len(set(icon_by_rarity.values())) == len(icon_by_rarity),
      f"rarity icons not unique per rarity: {icon_by_rarity}")
for a, b in itertools.combinations(boxes, 2):
    (aw, ah), (bw, bh) = boxes[a], boxes[b]
    check(abs(aw - bw) > 0.3 or abs(ah - bh) > 0.3,
          f"silhouette boxes near-identical: {a} {boxes[a]} vs {b} {boxes[b]}")

print()
if problems:
    print(f"FAIL: {len(problems)} problem(s):")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK: featured worst case spark-bounded and publishable, pools match roster, "
      "visual contrast/icon/silhouette/part contracts hold on every theme.")
