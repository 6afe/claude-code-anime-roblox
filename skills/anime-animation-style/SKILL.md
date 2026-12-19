---
name: anime-animation-style
description: Use when animating anime-style characters on the classic Roblox R6 rig — exaggerated poses, anticipation, smear/stretch, impact frames, idle attitude, walk/run, sword/casting/bow/punch attacks with 60fps timing, Animation Editor and Moon Animator workflow, easing, AnimationTrack blending, procedural Luau animation (auras, floating weapons, hair sway), publishing/ownership, and performance for many tower-defense units.
---

# Anime Animation Style on Roblox

## Execution contract (medium-effort proof) — mandatory, read first

This workflow is built to survive **medium effort**: effort changes how
deep each step goes, never which steps exist. A shorter answer that
skips a step is a failed answer, not an efficient one.

### Default parameters (fill before starting; user values override)

| Parameter | Default |
|---|---|
| Rig | R6 unless user explicitly demands R15 |
| Timing | 60fps frame counts stated per beat |
| Contact | attack contact frame named, anticipation/recovery budgeted |
| Idle | archetype attitude, never neutral T-pose drift |

### Numbered checklist (execute in order; do not reorder or merge)

1. [ ] Confirm rig + proportions
2. [ ] Apply anime timing language (holds, smears, impact frames)
3. [ ] Pose keyframes by silhouette
4. [ ] Build idle per archetype
5. [ ] Build walk/run cycle
6. [ ] Build attacks with timing tables
7. [ ] Choose easing per beat
8. [ ] Follow tool workflow + export checks

### Anti-skip rules

1. State the filled defaults and every assumption up front; ask a
   question only when a required input has no safe default and guessing
   could lose data, spend currency, or copy protected design.
2. Check a box only with evidence: `file:line`, a computed number, a
   command/test output, or the produced artifact itself. "Done" with no
   evidence counts as unchecked.
3. `N/A` is allowed only for: Walk/run only for provably static placed units (idle/attack still mandatory). Every other unchecked box makes
   the result **INCOMPLETE** — say so in the first line.
4. **GATE:** Animation without frame counts/contact frame, or idle with no archetype read = INCOMPLETE; clipping through hair/coat in extreme poses = FAIL until retested
5. End with a checklist status table (`Step | PASS/FAIL/N-A | Evidence`)
   plus an `Unverified:` line naming what never ran. If the gate fails,
   lead with FAIL/INCOMPLETE/BLOCKED and the next concrete fix; never
   call the work done, ready, or proven beyond the evidence.
6. Never substitute a summary for the artifact: code, tables, numbers,
   and file paths the checklist asks for must actually appear.


Anime animation is not realistic animation sped up. It is graphic:
strong silhouettes, held poses, violent contrasts between stillness
and motion, and cheating scale, timing, and anatomy for readability.
On Roblox the rig is blocky and low-joint-count, which is an advantage:
every pose reads at distance if you push it far enough. This skill is
for tower-defense (TD) units and hero characters viewed from 20–80
studs away, often dozens on screen at once.

## 1. Rig Choice: R6 vs R15

| Aspect | R6 | R15 |
|---|---|---|
| Joints | Torso, Head, 2 Arms, 2 Legs (6 parts) | + Upper/Lower limbs, Hands, Feet, Upper/Lower Torso (15) |
| Anime readability | Excellent — chunky, graphic, classic TD look | Better for elbows/knees, hair, layered clothing |
| Sword arcs | Whole-arm swing, very readable | Wrist flicks possible, can get muddy |
| Clothing | Classic shirts/pants only | Layered clothing, dynamic heads |
| TD units on screen | Cheaper, fewer Motor6Ds | Heavier; budget carefully |
| Community assets | Huge legacy animation pool | Modern standard |

Rules of thumb:

- Pick **one rig for the whole game** before animating anything.
  Retargeting R6↔R15 always loses pose intent.
- Anime TD with many units: R6, always (this plugin's default rig;
  keep waist/neck). Custom rigs need a custom Animator setup — test
  `Humanoid:LoadAnimation` early.
- R15 waist + neck joints are gold for anime: torso twist sells a
  slash, head tilt sells attitude. On R6 fake it with whole-Torso
  rotation and Head counter-rotation.
- Scale: anime proportions on Roblox = slightly larger Head
  (1.1–1.25×), longer legs or chibi-short legs — commit to one.
  Mixed proportions in one roster look like a bug, not variety.

## 2. Core Anime Animation Language

### 2.1 Exaggerated poses over smooth motion
- Pose-to-pose, not straight-ahead. Key poses first, breakdowns
  second, in-betweens last — and fewer in-betweens than you think.
- Push every key pose 20–30% past "correct". If it looks right in
  the editor at rest, it reads as nothing in game.
- Hold the money pose. A slash that holds its end pose for 6–10
  frames reads stronger than one that eases back immediately.

### 2.2 Anticipation (the wind-up)
- Every big action starts opposite: sword pulls back before it
  swings, knees bend before a jump, fist cocks behind the shoulder.
- Anticipation is where personality lives: a cocky unit winds up
  slowly and smirks (head tilt); a feral unit barely winds up at all.
- Scale anticipation with power: basic attack 4–8 frames, ultimate
  20–40 frames with aura/VFX building during the hold.

### 2.3 Smear frames and stretched limbs
Roblox has no motion blur, so fake smears:
- **Scale cheat:** briefly scale the swinging arm/weapon part
  1.4–2.0× along its length for 1–3 frames at peak speed, then snap
  back. On R15 scale UpperArm+LowerArm via a helper; on R6 scale Arm.
  Restore exact original size — drift accumulates if you multiply.
- **Ghost trail:** clone the weapon MeshPart with a transparent
  material, fade over 0.1–0.2s. 3–5 ghosts max, pooled (see §11).
- **Arc mesh:** a crescent slash mesh (transparent, additive-feeling
  color) shown for 3–6 frames beats any limb smear for swords.
- Never smear the Head or Torso — it reads as a glitch, not speed.

### 2.4 Impact frames
- On hit: 1–3 frame freeze (timescale dip or hold the contact pose),
  a scale "pop" on the target (1.15× for 2 frames), flash material
  or Highlight, and a camera-shake impulse scaled by rarity.
- Impact frame palette: briefly swap key parts to white/black
  (classic anime impact frame) for ultimates only. Overuse kills it.
- Sync VFX burst, sound, and the contact keyframe to the **same
  frame**. One frame of drift is felt, even if not seen.

### 2.5 Stillness vs explosion
- Idle = slow, small, looped with attitude. Attack = fast, huge,
  held. The contrast is the style. If idle is busy, attacks vanish.
- Use stepped/held timing on ultimates: pose, hold, teleport to next
  pose (1-frame transition), hold. Easing everything = western.

## 3. Keyframe Posing Principles

- **Line of action:** one imaginary curve through head–spine–hips–
  legs. C-curves = relaxed/cute, S-curves = elegant/dangerous,
  straight diagonal = lunging/attacking. If the line is a vertical
  stick, the pose is dead.
- **Contrapposto:** hips tilt one way, shoulders tilt the other,
  weight on one leg. Instant "attitude" for idles. Mirror it per
  personality: cocky = exaggerated, shy = knees in, shoulders up.
- **Silhouette test:** imagine the character pure black. Can you tell
  what they're doing and who they are? Hair shape, weapon angle, and
  limb separation from torso do the work. Arms glued to torso = blob.
- **Asymmetry:** one arm up / one down, head tilt, one knee bent.
  Symmetrical poses only for casting rituals and final-boss energy.
- **Negative space:** triangle gaps between arm and torso, between
  legs in a stance. Gaps read at TD camera distance; overlaps don't.
- **Hands and weapon lead:** the weapon tip is the focal point.
  Pose so the tip traces the biggest arc in the scene.
- **Head last:** animate body, then head with 2–4 frame delay
  (follow-through). Head locked to torso = robot.

## 4. Idle Poses With Attitude (per archetype)

Idle loop: 2–4 seconds, subtle breathing (Torso scale/position
±0.02 studs or UpperTorso pitch ±2°), blink if face supports it.

| Archetype | Stance | Arms / Weapon | Head | Extra |
|---|---|---|---|---|
| Cocky swordsman | Contrapposto, weight back leg | Sword resting on shoulder, free hand on hip | Chin up, slight tilt | Slow smirk bob |
| Shy mage | Feet together, knees in | Staff hugged to chest, both hands | Down, glances up | Shoulders rise/fall |
| Hot-blooded brawler | Wide stance, bouncing on toes | Fists up, guard bouncing | Forward, jaw set | Fast 0.8s bounce loop |
| Elegant archer | One leg crossed, tall spine | Bow lowered, arrow loosely held | Level, slow scan | Hair sway prominent |
| Mysterious assassin | Low crouch-lean, weight forward | Dagger reverse-grip, hidden at side | Down, eyes up | Near-still; 4s loop |
| Cheerful support | Bounce, heels up | Wand up, waving sway | Tilt side to side | Big S-curve sway |
| Royal / final boss | Feet apart, perfectly still | Weapon planted point-down | Chin high | No breathing loop; cape/aura moves instead |
| Sleepy / lazy | Slouch, one knee bent | Weapon dragging / used as cane | Nodding, droops then snaps up | Yawn stretch every 2 loops |

- Idle must loop seamlessly: first and last keyframe identical,
  easing in/out matched, no pop in hair/cape procedural layers.
- Rare+ units get a **second idle**: a flourish (sword spin, hair
  flip, pose strike) every 6–10s. This is cheap rarity signaling.
- Units on a TD grid idle facing the path; design the silhouette
  from front 3/4, not profile.

## 5. Walk / Run, Anime Style

- **Walk:** 12–16 frames/cycle at 60fps (0.2–0.27s per step pair is
  too fast — target 0.6–0.8s full cycle). Arms swing opposite legs,
  slight torso counter-rotation, head bob minimal, hair/cape lag.
- Anime walk exaggerations: high knee lift for energetic, gliding
  low steps for elegant (legs barely lift, torso still, like a
  shrine maiden), stomping for brutes.
- **Run:** 8–12 frames/cycle, forward lean 15–30°, arms pump or
  trail behind (Naruto-run arms-back only for comedy/speedster —
  it reads instantly but use sparingly), legs cycle big, torso
  pitch bounce, speed lines / dust VFX sell it more than limbs.
- TD units mostly stand still; walk/run matters for enemies and
  placement previews. Enemies: readable cycle at small scale beats
  detail — big arm swing, clear leg separation.
- Match cycle speed to `Humanoid.WalkSpeed`:
  `track:AdjustSpeed(walkSpeed / authoredSpeed)` or feet slide.

## 6. Attack Animations + Timing Tables (60fps)

Author at 60fps thinking; Roblox plays in seconds — frames ÷ 60.
Contact frame = when damage/VFX/sound fire. Always mark it.

### 6.1 Sword slash (basic attack, ~0.55s total)
| Phase | Frames | Time | Notes |
|---|---|---|---|
| Anticipation | 0–7 | 0–0.12s | Sword pulls back/up, torso coils opposite, knees bend |
| Swing (smear) | 8–11 | 0.13–0.18s | 4 frames only; arc mesh + arm scale 1.6× |
| Contact | 12 | 0.20s | Damage, slash VFX, sound, impact pop |
| Follow-through hold | 13–20 | 0.22–0.33s | End pose held, hair/cape settle |
| Recover to idle | 21–33 | 0.35–0.55s | Ease back, blend to idle |

Variants: horizontal (torso twist sells it), overhead chop (big
anticipation, ground crack VFX), upward launcher (crouch → rise),
spin slash (360° torso, 2 contacts), iaido draw (long stillness,
1-frame slash, slow resheath — ultimate energy).

### 6.2 Casting (magic, ~0.8s)
| Phase | Frames | Notes |
|---|---|---|
| Gather | 0–18 | Hands circle inward, orb VFX grows, slight crouch |
| Charge hold | 19–26 | Tremble (tiny random offsets), aura flares |
| Release thrust | 27–31 | Both arms thrust, torso lunges, orb launches |
| Contact/launch | 31 | Projectile spawns exactly here |
| Recover | 32–48 | Arms float down, robe/hair settle |

One-hand cast = casual/powerful; two-hand overhead = ultimate.
Chanting loop variant: hands in prayer/seal pose, head bowed,
runes rotate — for channel abilities.

### 6.3 Bow shot (~0.7s)
| Phase | Frames | Notes |
|---|---|---|
| Raise + nock | 0–10 | Bow arm extends toward target, other hand draws |
| Draw | 11–22 | String hand to cheek, torso opens, aim hold begins |
| Aim hold | 23–28 | Micro sway; arrow glow charges |
| Release | 29 | String hand flicks back, bow arm kicks up slightly |
| Follow-through | 30–42 | Hold pose, hair settles, lower bow |

The aim hold is the anticipation — snipers hold longer (skill
identity), rapid archers skip it (0.35s cycle, no hold).

### 6.4 Punch combo (3 hits, ~0.35s each)
| Hit | Frames | Shape |
|---|---|---|
| Jab | 0–20 | Short wind-up (3f), snap out (3f), retract |
| Cross | 21–44 | Torso rotates hard, back heel lifts, bigger arc |
| Finisher uppercut/straight | 45–75 | Deep crouch anticipation (10f), rise through punch, long hold (12f), impact frame + shockwave |

Combos chain: start next anticipation during previous recover
(blend, §9). Each hit bigger than the last; finisher gets the
impact frame, basics don't.

### 6.5 Ultimate template (~1.5–2.5s)
Long anticipation with aura charge → cut/pose strike (held 15–30f,
camera focus) → explosive action (smears, impact frames) → heroic
end pose held → slow recover. Lock unit input during it; TD units
pause attacking — that's the cost that balances the power.

## 7. Easing Choices

Roblox Animation Editor easing styles per keyframe segment:

| Easing | Use for |
|---|---|
| Linear | Mechanical, constant spin, tremble, smear frames |
| Constant (stepped) | Impact frames, pose-strike cuts, teleport poses |
| Cubic / Quart Out | Snappy attacks: fast start, settle into hold |
| Cubic In | Wind-ups accelerating into a swing |
| Back Out | Overshoot pops: landing, summoning, cute bounces |
| Bounce / Elastic | Comedy, chibi, slime enemies — never serious units |
| Sine InOut | Breathing, idle sway, floating, hair |

- Default attack recipe: In on anticipation→swing, Out on
  swing→hold, Sine on recover. One easing for whole clip = mush.
- Direction matters more than style: ease-out = energy arriving,
  ease-in = energy leaving. Wrong direction feels drunk.

## 8. Tool Workflow

### 8.1 Roblox Animation Editor (built-in)
1. Rig in Workspace (dummy from Toolbox or `StarterCharacter`),
   select it, open Animation Editor, create animation.
2. Pose keyframes on the timeline; use IK (drag hands/feet) for
   blocking, FK rotation for polish. Enable "Show Mesh" ghosting
   via onion-skin style duplicate poses if needed.
3. Set loop on/off, priority (see §9) in the editor before export.
4. Export → publish to Roblox (user or group, §10) → get asset ID.
5. Test in a real place with the real camera distance, not editor
   close-up. TD readability is judged at 40 studs.
- Editor quirks: keyframes are per-joint; select-all + keyframe
  (K) at poses to avoid interpolation surprises; name animations
  `UnitName_Action_v1` before publishing.

### 8.2 Moon Animator (plugin)
- Preferred by many anime animators: better curve editor, easier
  easing control, copy/mirror poses, animate non-character models
  (weapons, props, camera) in the same timeline.
- Mirror pose = instant left/right slash variants. Curve editor =
  fix one joint's timing without re-posing everything.
- Export still goes through Roblox publishing; Moon files are
  local — back them up in the repo (`animations/` folder) or lose
  the source when a place file corrupts.
- Whichever tool: keep **source files** (place with rigs / Moon
  data) versioned. Published IDs are outputs, not sources.

### 8.3 Workflow order that works
Block key poses (silhouette check) → timing pass (holds vs moves)
→ breakdowns → easing → secondary (hair/cape/weapon lag 2–4f) →
VFX/sound sync markers → in-game test at distance → polish.
Never polish easing before timing is right.

## 9. AnimationTrack Priority, Weight, Blending

Priorities (low→high): `Idle < Movement < Action < Action2 <
Action3 < Action4 < Core`. Set priority on the Animation instance
or via `track.Priority` before playing.

- Idle: Idle priority, looped, weight 1.
- Walk/run: Movement, looped, speed-adjusted.
- Attacks: Action2/Action3, non-looped, fadeTime 0.05–0.12s in,
  0.15–0.3s out (fast in = snappy, slow out = graceful).
- Hit-react/flinch: Action4, very short fade, low weight (0.6) so
  it layers over attacks instead of replacing them.
- Weight blends same-priority tracks: crossfade combo hits by
  `AdjustWeight` rather than stop/start (no pose pop).
- `track:GetMarkerReachedSignal("Contact")` — place markers in the
  editor at contact frames; drive damage/VFX from markers, never
  from `task.wait` guesses. Markers survive retiming.
- Stop tracks you start: leaked tracks on pooled TD units stack
  weights and freeze poses. Track per-unit track tables, clean on
  despawn.

## 10. Procedural Animation in Luau

Use procedural for what keyframes can't: continuous, reactive,
per-unit-varied motion. Run on `RunService.Heartbeat` (server for
gameplay-visible, client for cosmetic-only). Always delta-time
based, always clean up connections.

Good procedural candidates:
- **Floating weapons / orbs:** sine bob + slow orbit around unit.
- **Auras:** rotating rune rings, pulsing scale, rising particles.
- **Hair/cape sway:** spring toward rest pose with lag (simple
  damped spring on a Motor6D CFrame offset).
- **Aim tracking:** head/torso yaw toward current TD target,
  clamped ±60°, smoothed — huge life win for stationary units.
- **Breathing / hover:** whole-model bob for floating units.
- **Recoil/shake:** decaying random offset on cast/impact.

CFrame math essentials:
- Compose: `part.CFrame = baseCFrame * CFrame.Angles(...) *
  CFrame.new(offset)` — order matters, rotations are local.
- Smooth: `current = current:Lerp(target, 1 - math.exp(-dt * k))`
  (frame-rate independent; k ≈ 6–12 for snappy, 2–4 for floaty).
- Face target: `CFrame.lookAt(pos, targetPos)` then extract yaw
  only for torso so units don't pitch into the ground.
- Motor6D procedural: write `motor.Transform` (composes with
  animation) instead of `C0` (fights the Animator). Transform is
  the correct layer for aim/sway overlays.
- Springs: velocity + stiffness/damping per joint; clamp offsets
  so lag never flips a joint inside out at low FPS.

## 11. Exporting, Publishing, Ownership

- Publish animations under the **group that owns the game** if the
  game is a group game. Animations owned by a user only load in
  that user's experiences; group animations load in group games.
  Wrong owner = animation silently fails to load in production
  while working in Studio under your account. This is the #1
  "works on my machine" animation bug.
- Animation IDs: `rbxassetid://<id>` in `Animation.AnimationId`.
  Keep a central registry module (`AnimationIds.luau`) mapping
  unit/action → ID; never scatter raw IDs through code.
- Versioning: republishing creates a **new ID**. Update the
  registry, keep old IDs commented with dates for rollback.
- Permissions: private animations only work for the owner/group.
  Don't use animations ripped from other games — moderation and
  broken-load risk; author or commission your own.
- Preload with `ContentProvider:PreloadAsync` on unit unlock/place
  so first attack doesn't hitch or T-pose.

## 12. Performance With Many TD Units

- Dozens of units × idle+attack tracks: each playing track costs
  joint evaluation every frame. Budget: only animate what's visible.
- **Shared animations:** all units of a type share Animation
  instances/IDs; tracks are per-Humanoid but assets load once.
- **Stop offscreen:** distance/visibility check every 0.25s
  (staggered); beyond ~120 studs or off-camera, `track:Stop()`
  idle and skip procedural updates; resume on return. Enemies far
  down the path get walk-only, no secondary motion.
- **Client vs server:** replicate gameplay (damage timing) from
  server; play cosmetic animation on clients. Server-animated
  crowds replicate joint data and cost bandwidth.
- **Procedural throttling:** update auras/floaters at 30Hz with
  interpolation, or stagger units across frames (unit index % 3).
  Pool ghost-trail parts and VFX; never `Instance.new` per swing
  in a hot loop without pooling.
- **Rig cost:** R6 or trimmed R15 for common units; full R15 +
  layered clothing reserved for heroes/rare units near camera.
- Profile with MicroProfiler in a stress place: 100 units attacking
  at once is the test, not 5 units in an empty baseplate.

## 13. Luau Snippets

### 13.1 Play/blend attack over idle, marker-driven contact
```lua
--!strict
local AnimationIds = require(game.ReplicatedStorage.AnimationIds)

local function loadTrack(humanoid: Humanoid, id: string, priority: Enum.AnimationPriority, looped: boolean): AnimationTrack
	local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator", humanoid)
	local anim = Instance.new("Animation")
	anim.AnimationId = id
	local track = animator:LoadAnimation(anim)
	track.Priority = priority
	track.Looped = looped
	return track
end

local idle = loadTrack(humanoid, AnimationIds.Swordsman.Idle, Enum.AnimationPriority.Idle, true)
idle:Play(0.2)

local slash = loadTrack(humanoid, AnimationIds.Swordsman.Slash, Enum.AnimationPriority.Action3, false)
slash:GetMarkerReachedSignal("Contact"):Connect(function()
	-- damage, slash VFX, sound: all fire on the contact frame
	dealDamage(target)
	spawnSlashArc(unit)
end)

local function attack()
	if slash.IsPlaying then return end
	slash:Play(0.06, 1, 1) -- fadeTime, weight, speed: fast in = snappy
	-- idle keeps playing underneath at Idle priority; no stop needed
end
```

Combo chaining with weight crossfade:
```lua
local combo = { slash1, slash2, slash3 }
local index = 0
local function nextHit()
	index = index % #combo + 1
	local track = combo[index]
	track:Play(0.05)
	-- previous hit fades via its own fade-out; start next anticipation
	-- during previous recover by calling nextHit from a "Chain" marker
end
```

### 13.2 Procedural floating weapon + aura ring
```lua
--!strict
local RunService = game:GetService("RunService")

local function startFloat(unit: Model, weapon: BasePart, ring: BasePart)
	local root = unit:WaitForChild("HumanoidRootPart") :: BasePart
	local t = math.random() * math.pi * 2 -- desync units
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		if not unit.Parent then conn:Disconnect() return end
		t += dt
		local bob = math.sin(t * 2.2) * 0.35
		local orbit = CFrame.Angles(0, t * 0.9, 0) * CFrame.new(2.2, 1.6 + bob, 0)
		weapon.CFrame = root.CFrame * orbit * CFrame.Angles(0, 0, math.rad(15))
		ring.CFrame = root.CFrame * CFrame.new(0, -2.6, 0) * CFrame.Angles(0, t * 0.6, 0)
		local pulse = 1 + math.sin(t * 3) * 0.05
		ring.Size = Vector3.new(5, 0.1, 5) * pulse
	end)
	return conn -- caller disconnects on despawn / offscreen
end
```

### 13.3 Aim tracking overlay via Motor6D.Transform
```lua
local waist = torso:WaitForChild("Waist") :: Motor6D -- R15
local currentYaw = 0
RunService.Heartbeat:Connect(function(dt)
	local toTarget = target.Position - root.Position
	local desired = math.clamp(math.atan2(-toTarget.X, -toTarget.Z) - rootYaw, -1, 1)
	currentYaw += (desired - currentYaw) * (1 - math.exp(-dt * 8))
	waist.Transform = CFrame.Angles(0, currentYaw, 0) -- composes with animation
end)
```

## 14. TD Unit Animation Spec (Idle / Attack / Ability / Death)

The four clips every placed unit needs, specified tightly enough to
author in Moon Animator OR run procedurally from
`examples/td_animation_controller.luau` (Motor6D.Transform keyframes,
no uploaded assets — units animate before moderation clears anything).
Author at 60fps thinking; contact = when damage/VFX/sound/face-swap fire.

### 14.1 Timing tables

**Idle — 2.4s loop, Sine easing.** Two poses (A/B) differing by ~6°
torso twist, weapon arm drifting 18°→24° pitch, head counter-yaw.
Never fully still, never busy: idle motion must not compete with
attack readability. Desync phase per unit (random start offset) or
30 units breathe in unison like a choir.

**Attack — 0.55s (33f).** The default basic-attack contract:

| Phase | Frames | Time | Pose / easing |
|---|---|---|---|
| Anticipation | 0–8 | 0–0.14s | Coil: torso yaw −26°, weapon shoulder pitch +64° (pulled back/up), Ease In |
| Strike | 9–13 | 0.14–0.21s | Chop to shoulder pitch −128°, torso yaw +24°, lunge pitch −16°, Ease Out |
| **Contact** | **13** | **0.21s** | **Damage + VFX + sound fire here, never at clip start** |
| Hold | 14–20 | 0.21–0.34s | Strike pose held; hair/cape settle |
| Recover | 21–33 | 0.34–0.55s | Ease Sine back to idle A |

**Ability — 1.6s (96f).** Charge 0–42f (0.70s, both arms overhead
pitch −168°, crouch, aura grows, Ease In) → release 43–51f (0.15s
slam to pitch −96°, deep lunge) → **contact 51f / 0.85s** → hold to
72f → recover to 96f. Ability interrupts attack; attack never
interrupts ability. The long charge is the balance cost — TD units
pause attacking, and players can read the wind-up.

**Death — 1.1s (66f).** Flinch 0–7f (0.12s, torso pitch +14°, arms
flung wide, face → hurt) → fall 8–34f (RootJoint pitch to +86°,
BackOut so it lands with a settle, not a slide) → hold/sink 35–66f,
then destroy/pool. Raise the HumanoidRootPart slightly during the
fall or the torso clips the pad; fade via Transparency only after
the fall, never during (ghost-falling reads as a bug).

Attack-speed scaling: shrink anticipation first, then recover; the
strike segment never goes below 0.04s — below that it reads as a
teleport. At 2× attack speed the clip is ~0.32s, not 0.275s.

### 14.2 R6 Motor6D joint-angle guidance

Degrees, `Motor6D.Transform` local space (procedural) or equivalent
keyframe rotations (authored). TD poses are BIG: at 60-stud camera
distance a 15° move is invisible.

| Joint | Convention | Useful range |
|---|---|---|
| RootJoint | pitch + lean back / − lunge forward; yaw = torso twist | pitch −22..+14 (death +86), yaw ±26 |
| Neck | pitch + look up / − look down; yaw counter-twists vs torso | pitch −12..+16, yaw ∓22 |
| Right Shoulder (weapon) | pitch + pulled back, − raised forward/up; roll − out to side | wind-up +64, strike −128, overhead −168 |
| Left Shoulder | mirrors for balance: opposite pitch to weapon arm | −38..+42, roll +10..+42 |
| Right/Left Hip | pitch − leg forward (lunge), + leg back | −20..+10; stance stagger ≥ 12° apart |

Rules: anticipation↔strike differ by ≥ 60° on the weapon arm and
≥ 20° torso twist or the attack doesn't read; neck yaw opposes torso
yaw (head stays on target while body coils); feet stagger in every
pose (contrapposto) — parallel legs = mannequin. Hair/weapon clipping
is checked at the anticipation and strike extremes, not in idle.

### 14.3 Controller contract

`examples/td_animation_controller.luau` implements exactly this spec:
`playAttack()`/`playAbility()` return false when busy (combat loop
retries next tick, no state tracking), `OnStrike`/`OnAbilityRelease`
fire at the contact frame, `OnFace` drives expression swaps
(attack/ability → determined, death → hurt, idle → neutral; see
`r6-hair-and-faces` §5), Heartbeat-bound with `destroy()` cleanup.
Hero units may replace poses with authored AnimationTracks later —
keep the timing/contact contract so combat code never changes.

## 15. Pitfalls

- **Easing everything:** smooth = western/cartoon. Anime holds
  poses and cuts between them. Add Constant segments.
- **No anticipation:** attacks feel weightless and players can't
  read enemy wind-ups (also a gameplay fairness issue).
- **Contact drift:** damage on a timer instead of a marker; retime
  the clip and everything desyncs silently.
- **Wrong publish owner:** works in Studio, T-poses in the live
  group game. Check ownership before debugging code.
- **Idle too busy:** constant big motion hides attack readability
  and costs performance across 50 units.
- **Symmetrical blob poses:** arms at sides, feet together, head
  straight — fails silhouette test at any distance.
- **Smearing head/torso or scaling without restore:** glitch look,
  accumulated size drift.
- **Leaked tracks/connections:** pooled units freeze or jitter;
  every Play and Heartbeat needs an owner and a cleanup path.
- **Animating for close-up:** detail invisible at TD distance;
  judge every clip zoomed out, in a crowd, at game speed.
- **Copying signature poses/animations from existing anime:**
  original choreography only — inspired-by timing, not traced moves
  tied to a franchise character.

## 16. Per-Unit Timing, Archetypes, LOD (Round 5)

The procedural controller takes roster timing
(AttackSeconds/ContactSeconds/AbilitySeconds) — one shared clip for
every unit silently breaks contact-frame sync for slow units.
Archetype pose deltas (melee/archer/caster/support/control) layer on
the base poses; assign by role, not by rarity. Distance LOD:
`setDistance` drops idle sampling to 10Hz past 90 studs and freezes
past 160, while attack/ability/death always run full rate (contact
callbacks are gameplay sync, not cosmetics). ReducedMotion scales
pose angles to 45%. Destroy leaves the rig neutral.

## 15. Checklist

- [ ] R6 rig game-wide; proportions consistent (fixed R6 slabs)
- [ ] Key poses pass silhouette test at 40 studs, in a crowd
- [ ] Line of action + contrapposto in every idle; archetype clear
- [ ] Anticipation scaled to power; contact frame marked
- [ ] Timing table followed (frames @60fps); holds are held
- [ ] Smear/arc/impact used sparingly; scale cheats restored
- [ ] Easing per segment (In wind-up, Out strike, Sine recover)
- [ ] Idle loops seamlessly; rare units have flourish idle
- [ ] Priorities/weights set; combo chains via markers + crossfade
- [ ] Procedural layers (float/aura/sway/aim) use Transform, dt-based
- [ ] Published under correct owner (group vs user); IDs in registry
- [ ] Preloaded; offscreen tracks stopped; stress-tested 100 units
- [ ] Source files (rigs/Moon data) saved in repo, not just IDs
