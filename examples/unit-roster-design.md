# Unit Roster Design — Worked Example (12 original units)

Companion to `unit_roster.luau` (the data) and `check_td_balance.py`
(the proof). Every character here is invented for this roster: genre
archetypes, original names/costumes/abilities. Use it as the template
for designing a roster as a *system*, not twelve unrelated units.

## Roster matrix — coverage first, characters second

| Unit | Rarity | Role | Element | Place | Limit | Answers | Weak to |
|---|---|---|---|---|---|---|---|
| Toma, Spear Trainee | Common | DPS | — | Ground | 8 | early waves, hidden (T4) | air, armor |
| Beni, Crane Archer | Rare | Sniper | Wind | Hill | 5 | air, hidden (T3), armor | swarms, close leaks |
| Noa, Clockwork Alchemist | Rare | Economy | — | Ground | 3 | economy, splash, spa buff | everything (protect her) |
| Luma, Frost Lantern Keeper | Epic | Slow | Ice | Ground | 4 | runners, swarms, air (T3) | shielded (slow-immune) |
| Vesper, Storm Kite Engineer | Epic | Chain | Lightning | Both | 4 | air packs, hidden (T3) | single tanks |
| Kaen, Ember Ronin | Legendary | AoE cone | Fire | Ground | 3 | swarms, splitters, armor (burn) | air |
| Hina, Solar Guardian | Legendary | Support | Light | Ground | 2 | aura, base shield, air | low solo DPS |
| Zev, Void Cartographer | Mythic | Pierce | Shadow | Both | 2 | lines, bosses (mark), leaks (fold) | spread formations |
| The Ninth Bellkeeper | Secret | Control | Shadow | Ground | 1 | everything, briefly | cost, cooldown; event-only |
| Mina, Paper-Dart Scout | Common | DPS | Wind | Both | 6 | air from T1 (ground!), hidden T4 | armor, swarms |
| Rin, Tidepool Gardener | Rare | AoE splash | Water | Ground | 4 | swarms, splitters, regen (drench) | single tanks, shielded |
| Sylva, Rootbound Oracle | Mythic | Control | Nature | Ground | 2 | packs (root), air+hidden T3 | bosses (root resist), cost |

Coverage rules this roster satisfies (audit any roster against them):

- **Every enemy type has ≥2 answers at different rarities** before the
  wave it debuts. Air (wave 6): Beni (Rare, tier 1), Vesper/Luma/Hina.
  Hidden (wave 12): Beni T3 (1,750 total invested) or Toma T4 (1,800) —
  both affordable from cumulative income by wave 11 (~9k), and neither
  is Legendary+, so a new player is never hard-walled.
- **No role is rarity-locked.** Cheap DPS (Toma), cheap anti-air
  (Beni), cheap economy (Noa) exist at Common/Rare; rarity buys
  ceiling and mechanics, not permission to play.
- **One primary role each.** Hybrids (Hina damages *and* buffs) pay in
  their band: her max-tier DPS/100 is 1.38 vs Kaen's 2.76.
- **Silhouettes are unique in black-fill.** Spear line, bow arc,
  backpack hump, lantern pole, kite diamond, spiky triangle, sun disc,
  hooded scrolls, back-bell. If two units read the same at TD distance,
  one gets redesigned — palette alone never separates roster-mates.
- **Elements are mechanics, not colours.** Fire = burn DoT (ignores
  armor), Ice = slow/freeze, Lightning = chain, Light = aura/shield,
  Shadow = mark/control, Water = drench DoT + splash (regen off),
  Nature = root (periodic AoE stun), Wind = anti-air speed/crit.
  A new element must bring a verb.
- **Every banner rarity has ≥2 obtainable units** (Common 2, Rare 3,
  Epic 2, Legendary 2, Mythic 2; Secret event-only). A one-unit pool
  is a dupe trap: every pull of that rarity after the first is tokens.
  `audit_td_fairness.py` checks pools against the roster.
- **Normal clears without Legendary+ luck.** The simulator's
  restricted-roster runs (Common/Rare/Epic only, Mina/Rin filling the
  Legendary slots) clear single at base 48 and dual at base 90 in the round-5 full simulation. Gacha buys
  ceiling and variety, never permission to finish.
- **Actives/evolutions are executable, not prose.** Structured rows in
  `td_combat_data.luau` drive `Engine:requestActive`, evolved deltas,
  the simulator mirror and VFX events. Ten units have actives; Toma and
  Mina intentionally have none. Noa and Bellkeeper have sideways/
  prestige evolutions with no mechanic delta. Evolution damage applies
  70% of the roster stat jump; the mechanic carries the rest.
- **Competent active timing is part of balance.** Damage/CC actives are
  held for bosses, packs or late-path leaks in simulation; firing every
  active on cooldown measured worse because of self-stun/channel costs
  and enemies bunching inside healer range.

## Per-unit cards (stats in unit_roster.luau; this is the design intent)

### Toma — Common DPS
Fantasy: the eager trainee who is *everywhere*. Drill Form rewards
placing Tomas together, teaching synergy with the cheapest unit.
Visual: messy brown hair, academy jacket, bandage cheek marker,
vertical spear. Anim: eager bounce idle, 0.55s thrust (contact 0.21s).
Evolution → Gate Captain: headband knot + shoulder guard; aura for
Commons. The evolution teaches that even Commons grow up.

### Beni — Rare Sniper (hill)
Fantasy: cheerful shrine archer, paper cranes. Only hill unit at Rare:
teaches placement types early. Twin-tails + bow arc silhouette.
Anim: slow 0.8s draw (contact 0.45s) — SPA you can *see*. Crane
Volley is the first active most players own. Evolution widens the bow.

### Noa — Rare Economy
Fantasy: alchemist who funds the team. Income 50→240/wave, hard cap 3
placed, income never multiplies itself. Bob hair + goggles + flask
backpack. No power evolution (economy evolves sideways: new flask
effects), so she never becomes mandatory at Mythic scale.

### Luma — Epic Slow
Fantasy: sleepy lantern keeper; the light itself is the AoE. Long
straight pale hair, lantern pole breaks the top silhouette line.
Deep Winter freeze is the panic button; bosses resist, never immune.
Evolution adds the shatter mark — slow becomes a damage setup.

### Vesper — Epic Chain
Fantasy: kite engineer who weaponised weather. Ponytail, diamond
kite, chain lightning that loves air packs. Static Charge every 4th
attack rewards watching her. Evolution removes chain falloff vs air.

### Kaen — Legendary AoE cone
Fantasy: bored ember ronin, coat flare, katana on shoulder. Cone +
burn; Inferno Domain turns him 360° then exhausts him (actives have
costs). Spiky hair, scar brow marker. Evolution → Ember Shogun:
topknot, shoulder plates, back banner, burning ground.

### Hina — Legendary Support
Fantasy: dawn shrine guardian; the aura ring on the ground *is* the
UI. Long gold hair, sun-disc staff, gold spent freely (Legendary).
Second Sunrise shields the base — the only base-HP recovery, capped.
Evolution grants hidden detection inside the aura (support as answer).

### Zev — Mythic Pierce
Fantasy: void cartographer who folds the map itself. Line pierce +
mark stacks make him the boss unit; Fold the Map is the leak rescue.
Heterochromia (Mythic-only face marker), ink coat with route-line
trim. Evolution → Author of Unwritten Roads, floating scroll rig.

### The Ninth Bellkeeper — Secret Control (event-only)
Fantasy: stillness, then one toll. Widest silhouette in the game,
black robes, dull gold, face in hood shadow. Global stun with a
5-second sleep cost. Prestige, never required: normal content must
clear without her, or the Secret becomes a paywall with a bell.

### Mina — Common DPS (ground anti-air)
Fantasy: the scout who is already looking up. Paper darts, cap, scarf
streaming sideways. She exists so wave-6 flyers never gate on pulling
Beni: a Common-only opening answers air from tier 1, hidden at T4.
Tailwind +20% vs flying. Evolution → Gale Postmaster (satchel, paper
planes). Anim: 0.5s throw, contact 0.2s.

### Rin — Rare AoE (Water)
Fantasy: calm gardener, bucket of tidepool. Splash + drench DoT
(12%/s, 3s, armor-ignoring, regen-off) makes her the Rare answer to
splitters/regenerators; wide-brim hat is the silhouette. High Tide
active has a refill cost. Evolution → Keeper of the Returning Tide
(puddles that drench).

### Sylva — Mythic Control (Nature)
Fantasy: oracle the forest speaks through; antlers, root skirt,
stillness. Every 5th (later 4th) attack roots everything in range —
pack control that is not a second Bellkeeper (no global, no sleep,
ground-bound, boss root capped 0.4s). Evolution roots also mark
+15% damage taken. Second Mythic so the Mythic pool is a choice.

## Synergy / counter web (design these, don't discover them)

- Luma slow + Kaen cone: slowed packs stay in the cone; burn ticks
  longer. Luma evolved shatter + Beni crit = tank deletion.
- Hina aura + Vesper chain: aura % on chain jumps multiplies targets.
- Noa Golden Draught (+spa) + Zev: more marks, faster fold charge.
- Counters: armored knights laugh at Toma/Vesper small hits (bring
  Beni/Zev/burn); shielded revenants ignore Luma until shield breaks;
  healers demand Last targeting or Beni focus; splitters punish
  Beni-only teams; flyers punish Kaen/Toma-only teams (Mina is the
  Common fix); regenerators melt under Rin drench or Kaen burn;
  herald packs hate Sylva root + Luma slow (speed aura cancelled).

## Evolution form rules (all units)

1. Silhouette changes (grows up, out, or back) — never a recolour.
2. One mechanic delta that changes placement decisions, +1.4–2.0×
   effective power (checker-enforced), materials from dupes/events.
3. Hair and clothing both change: hair gains an ornament/length,
   clothing gains a structural layer (plates, banner, sleeves).
4. Economy/Secret units evolve sideways or cosmetically, not upward,
   so they never become mandatory power.
