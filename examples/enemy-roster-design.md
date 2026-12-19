# Enemy Roster Design — Roles, Counters, Scaling, Bosses

Worked data: `td_enemy_waves.luau` (13 types + 3 bosses). Every
number here is derived from its constants and re-checked by
`check_td_balance.py` (counter availability, wave HP, boss TTK).
All enemies are original designs; silhouettes are R6-based variants
(scale + welded primitives), dark/desaturated so saturated units read
against them on every map theme.

## Design rule

Each enemy **tests one roster slot** and names its answers in data
(`role`, `counteredBy`, `weakTo`). A type that tests nothing is a
reskin. Counters must exist at ≥2 rarities and be affordable before
the debut wave — the checker asserts the ids/rarities, the debut
spacing below is the affordability argument.

## Roster matrix

| Enemy | Role tested | Debut | HP× | Speed | Leak | Counters (unit, rarity) | Weak to |
|---|---|---|---|---|---|---|---|
| Hollow Grunt | Fodder | 1 | 45 | — | — | — | — | 18 |
| Skitter Runner | Rusher | 3 | 0.55 | 11 | 1 | 45 | — | — | — | — | 18 |
| Ironbound Brute | Brute | 5 | 6.0 | 3.5 | 5 | Beni (Rare), Zev (Mythic) | big hits, mark, Strongest |
| Paper Kite Wraith | Flyer | 6 | 0.8 | 8 | 2 | Beni (Rare), Vesper (Epic) | anti-air only |
| Bellplate Knight | Armored | 8 | 2.2 | 4.5 | 3 | Beni (Rare), Kaen (Legendary) | slow big hits, burn/DoT ignores armor 8 |
| Mire Acolyte | Support | 11 | 1.4 | 5 | 2 | Beni (Rare), Zev (Mythic) | focus fire, pierce through pack |
| Veiled Stalker | Stealth | 12 | 1.1 | 7.5 | 2 | Toma T4 (Common), Beni T3 (Rare) | hidden detection |
| Cracked Idol | Splitter | 15 | 2.8 | 4 | 3 | Noa (Rare), Kaen (Legendary) | AoE/cone for the 3 runners inside |
| Aegis Revenant | Shielded | 18 | 3.2 | 4 | 4 | Beni (Rare), Zev (Mythic) | burst shield (40% HP), then CC works |
| Ash Banner Herald | Buffer | 21 | 2.6 | 4.5 | 3 | Luma (Epic), Bellkeeper (Secret) | slow cancels +20% speed aura; stun drops it |
| Mossback Penitent | Regenerator | 23 | 4.5 | 3.8 | 5 | Beni (Rare), Kaen (Legendary), Zev (Mythic) | burn/mark stops 1.5%/s regen for 3s, then burst |
| Dusk Moth | StealthFlyer | 24 | 1.3 | 8.5 | 3 | Beni T3 (Rare), Vesper T3 (Epic), Luma T4 (Epic) | anti-air **and** detection on one unit |
| Phase Wraith | Phaser | 26 | 1.9 | 7 | 4 | Rin (Rare), Kaen (Legendary), Vesper (Epic), Luma (Epic) | phased 1s in every 3s: cannot be selected; splash/cone/chain/pierce secondary hits and existing DoT still land |

Introduction order is a curriculum: speed → HP → air → armor →
healing → stealth → splitting → shield → buffing → regeneration →
combined flags → phasing (target-selection denial answered by area
coverage, not a bigger sniper). One new question at a time, answer already owned.
The combined-flag moth debuts at 24 because the cheapest air+hidden
path (Beni T3, 1,750 total invested) must be *boring* by then, not
a scramble — checker-verified.

## Scaling

```
gruntHp(wave)  = 45 × 1.115^(wave-1)  (sim-tuned v1.6)
enemyHp        = gruntHp × hpMultiplier × (1 + 0.5×(players-1)) × difficulty
                 difficulty: Normal 1.0 / Hard 1.35 / Nightmare 1.9 (HP only, sim-tuned v1.6)
reward         = floor(18 × 1.05^(wave-1) × rewardMultiplier)
```

Rewards grow slower than HP (×1.05 vs ×1.115): late waves are won by
upgrades/evolutions, not more tier-1 placements. Multiplayer adds
+50% HP per extra player. Round-5 simulation retuned this from +60%:
income must scale with HP (wave bonus paid in full to each owner,
starting currency and placement limits per player); at +60% the
uncoordinated 4-player auto-player walled at the final boss, while
+50% cleared with base 16. Coordinated humans splitting lanes should
do better, so do not raise it without rerunning the multiplayer gate.

| Wave | Grunt HP | Tank HP | Shielded HP | Herald HP | Regen. HP | Grunt reward |
|---|---|---|---|---|---|---|
| 1 | 45 | — | — | — | — | 18 |
| 10 | 120 | 719 | — | — | — | 27 |
| 20 | 356 | 2,136 | 1,139 | — | — | 45 |
| 25 | 613 | 3,678 | 1,962 | 1,594 | 2,759 | 57 |
| 30 | 1,057 | 6,344 | 3,383 | 2,749 | 4,758 | 74 |

Exposure check (single map, 424-stud path): grunt crosses in 71s,
runner 39s, tank 121s. Solo-kill DPS needed at debut on that path
(`dpsToKillBeforeBase` in the Luau): grunt 0.8, tank 4.9, shielded
15.6, herald 20.8, regenerator 39.2, dusk moth 28.8 — compare with
roster DPS (Toma T1 12.5, Beni T1 17.5, Kaen T5 356): no debut
enemy needs a unit the player cannot have yet, and late types need
a *team*, not a hero. On dual (204/branch) halve the times; the
map's `enemyHpScale 0.95` / `bossSpeedScale 0.7` compensates.

Armor is flat per hit (min 1 through): armor 8 turns Toma T5
(60 dmg/0.7s) into 52 effective but a hypothetical 10-dmg/0.1s
unit into 20 DPS from 100. That asymmetry is the point — it prices
hit size, not just DPS. DoT ignores armor and never crits.

## Status rules (one set, server-side)

Strongest slow wins, cap 60% before resistance. Stun diminishing
returns: halving within 10s, floor 0.1s. DoT refreshes, stacks
across sources to 3, ignores armor. Marks additive, cap +50%.
Boss CC resistance 50–80%, never immunity: a stun at 40% effect
feels like a boss, a stun at 0% feels broken. While an enemy shield
is up, new slow/stun/freeze/burn/mark applications are blocked;
existing DoT still ticks into the shield. A phased Phase Wraith
cannot be chosen as a primary target, but secondary area hits and
existing DoT can still land.

## Boss mechanics

Bosses are authored encounters, not scaled grunts: 3 phases
(100/70/40% HP), one new behaviour per phase, **2s telegraphs**,
enrage timer, boss wave = boss + light escort only. Each boss in
data carries `counterplay` (what the player does) and `weakWindow`
(when burst is worth it) — if you cannot write those two strings,
the mechanic is not designed yet.

| Boss | Wave | HP | TTK vs reference team | Mechanic arc | Counterplay |
|---|---|---|---|---|---|
| The Gate Warden | 10 | 120 | 719 | — | — | — | 27 |
| Mire Matriarch | 20 | 356 | 2,136 | 1,139 | — | — | 45 |
| Wraith of the Ninth Bell | 30 | 1,057 | 6,344 | 3,383 | 2,749 | 4,758 | 74 |

TTK target 35–120s (checker-enforced against the reference DPS
curve). Enrage 150s (180s final): stall-forever must fail, but
enrage must trigger *after* a reasonable team has had its TTK
window, and boss traverse time on the shortest map branch must
exceed 100s (see `check_td_maps.py`) so enrage is pressure, not an
instant leak. Summoned adds count against a budget: escort HP stays
small next to boss HP or the boss wave becomes a normal wave with a
hat. Phase transitions clear soft CC (slow) but not DoT/mark —
wiping the player's whole setup feels like theft; keeping burn
ticking rewards the counter they brought. Round-5 boss completions:
Gate Warden phase 2 periodically raises a 15%-max-HP gate shield for
8s every 25s (status-immune while up); Mire Matriarch phase 3 splits
at 40% HP into two 20%-max-HP bodies, preserving total remaining HP.
The split copy never re-splits or summons healers, and its leak and
reward scale by its HP fraction. Boss entry alternates branches on
dual/crossing layouts.

## Visual recipes (enemies)

R6 base × `visual.scale` (0.85–1.45), dark desaturated palette,
one silhouette hook each (banner, bell helm, kite wings, tower
shield, moth eye-spots). State must be visible: shield cracks at
50%/25%, splitter cracks glow wider as HP falls, regenerator moss
pulses while regenerating, herald banner droops while stunned,
healer flask glows before each heal tick, hidden/moth shimmer so
leaks feel fair. If a mechanic has no visual state, players cannot
learn it — that is a design bug, not a skill issue.
