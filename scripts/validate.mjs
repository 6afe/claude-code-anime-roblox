#!/usr/bin/env node
/**
 * Validates the anime-roblox plugin structure:
 * - plugin.json / marketplace.json parse and carry required fields
 * - every skill has SKILL.md with name + description frontmatter
 * - every command/agent has description (and name for agents) frontmatter
 * - marketplace lists the plugin with source "./"
 * Exits non-zero and prints every problem found.
 */
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const problems = [];

function readJson(rel) {
  const path = join(root, rel);
  if (!existsSync(path)) {
    problems.push(`missing ${rel}`);
    return null;
  }
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch (err) {
    problems.push(`${rel} is not valid JSON: ${err.message}`);
    return null;
  }
}

function frontmatter(rel) {
  const path = join(root, rel);
  if (!existsSync(path)) {
    problems.push(`missing ${rel}`);
    return null;
  }
  const text = readFileSync(path, "utf8");
  const match = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!match) {
    problems.push(`${rel} has no YAML frontmatter block`);
    return null;
  }
  const fields = {};
  for (const line of match[1].split("\n")) {
    const kv = line.match(/^([\w-]+):\s*(.*)$/);
    if (kv) fields[kv[1]] = kv[2].trim();
  }
  return fields;
}

function requireFields(rel, fields, required) {
  if (!fields) return;
  for (const field of required) {
    if (!fields[field]) problems.push(`${rel} frontmatter is missing "${field}"`);
  }
}

// --- Manifests -------------------------------------------------------------
const plugin = readJson(".claude-plugin/plugin.json");
if (plugin) {
  for (const field of ["name", "version", "description", "license"]) {
    if (!plugin[field]) problems.push(`plugin.json is missing "${field}"`);
  }
  if (plugin.name !== "anime-roblox") {
    problems.push(`plugin.json name must be "anime-roblox", got "${plugin.name}"`);
  }
  if (!plugin.author?.name) problems.push("plugin.json is missing author.name");
}

const marketplace = readJson(".claude-plugin/marketplace.json");
if (marketplace) {
  if (!marketplace.name) problems.push("marketplace.json is missing name");
  if (!marketplace.owner?.name) problems.push("marketplace.json is missing owner.name");
  const entry = (marketplace.plugins ?? []).find((p) => p.name === "anime-roblox");
  if (!entry) {
    problems.push('marketplace.json does not list plugin "anime-roblox"');
  } else if (entry.source !== "./") {
    problems.push(`marketplace plugin source must be "./", got "${entry.source}"`);
  }
}

// Version must agree across plugin.json, marketplace.json, README, CHANGELOG.
if (plugin && marketplace) {
  const entry = (marketplace.plugins ?? []).find((p) => p.name === "anime-roblox");
  for (const [label, v] of [
    ["marketplace metadata.version", marketplace.metadata?.version],
    ["marketplace plugin version", entry?.version],
  ]) {
    if (v !== plugin.version) {
      problems.push(`${label} "${v}" != plugin.json version "${plugin.version}"`);
    }
  }
  for (const rel of ["README.md", "CHANGELOG.md"]) {
    const path = join(root, rel);
    if (existsSync(path) && !readFileSync(path, "utf8").includes(plugin.version)) {
      problems.push(`${rel} does not mention current version ${plugin.version}`);
    }
  }
}

// --- Skills ----------------------------------------------------------------
const expectedSkills = [
  "first-principles-generation",
  "character-design-systems",
  "anime-character-design",
  "roblox-character-modeling",
  "roblox-clothing",
  "tower-defense-units",
  "anime-animation-style",
  "image-to-roblox-character",
  "r6-hair-and-faces",
  "td-map-design",
  "phoenix-suite-r6",
  "anime-td-unit-style",
];
for (const skill of expectedSkills) {
  const rel = `skills/${skill}/SKILL.md`;
  const fields = frontmatter(rel);
  requireFields(rel, fields, ["name", "description"]);
  if (fields && fields.name !== skill) {
    problems.push(`${rel} frontmatter name "${fields.name}" != folder "${skill}"`);
  }
}

// No skill folder may exist that the validator doesn't know about.
for (const dir of readdirSync(join(root, "skills"))) {
  if (!expectedSkills.includes(dir)) {
    problems.push(`skills/${dir} is not in validator expectedSkills`);
  }
}

// --- Commands --------------------------------------------------------------
for (const file of readdirSync(join(root, "commands"))) {
  if (!file.endsWith(".md")) continue;
  const rel = `commands/${file}`;
  requireFields(rel, frontmatter(rel), ["description", "argument-hint"]);
}

// --- Agents ----------------------------------------------------------------
for (const file of readdirSync(join(root, "agents"))) {
  if (!file.endsWith(".md")) continue;
  const rel = `agents/${file}`;
  const fields = frontmatter(rel);
  requireFields(rel, fields, ["name", "description"]);
  if (fields && fields.name !== file.replace(/\.md$/, "")) {
    problems.push(`${rel} frontmatter name "${fields.name}" != filename`);
  }
}

// --- Required docs ---------------------------------------------------------
for (const rel of [
  "README.md",
  "LICENSE",
  "CHANGELOG.md",
  "CONTRIBUTING.md",
  "examples/unit-config.luau",
  "examples/anime_blockout.py",
  "examples/r6-unit-assembly.luau",
  "examples/generate_clothing.py",
  "examples/generate_faces.py",
  "examples/hair_recipes.luau",
  "examples/td_animation_controller.luau",
  "examples/generate_palette.py",
  "examples/clothing-template-guide.md",
  "examples/unit_roster.luau",
  "examples/unit-roster-design.md",
  "examples/td_placement_system.luau",
  "examples/td_enemy_waves.luau",
  "examples/td_gacha_banner.luau",
  "examples/check_td_balance.py",
  "examples/td_map_builder.luau",
  "examples/check_td_maps.py",
  "examples/enemy-roster-design.md",
  "examples/unit_visual_recipes.luau",
  "examples/unit-visual-recipes.md",
  "examples/td_combat_data.luau",
  "examples/td_match_engine.luau",
  "examples/simulate_td_match.py",
  "examples/audit_td_fairness.py",
  "examples/td_vfx_bridge.luau",
  "examples/check_r6_recipes.py",
  "examples/RigCheck.luau",
  "skills/phoenix-suite-r6/SKILL.md",
  "skills/phoenix-suite-r6/R6.md",
  "skills/anime-td-unit-style/SKILL.md",
  "examples/td_unit_forge.py",
  "examples/td_unit_forge.luau",
]) {
  if (!existsSync(join(root, rel))) problems.push(`missing ${rel}`);
}

// --- Generated image outputs (dimensions are the upload contract) ----------
function pngSize(rel) {
  const path = join(root, rel);
  if (!existsSync(path)) {
    problems.push(`missing ${rel} (run the example generators)`);
    return null;
  }
  const buf = readFileSync(path);
  const signature = "89504e470d0a1a0a";
  if (buf.length < 24 || buf.subarray(0, 8).toString("hex") !== signature) {
    problems.push(`${rel} is not a PNG`);
    return null;
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}
for (const outfit of ["ember_ronin", "frost_academy", "solar_guardian", "tidepool_gardener", "hollow_grunt", "ironbound_brute"]) {
  for (const kind of ["shirt", "pants"]) {
    const rel = `examples/output/${outfit}_${kind}.png`;
    const size = pngSize(rel);
    if (size && (size.width !== 585 || size.height !== 559)) {
      problems.push(`${rel} is ${size.width}x${size.height}, must be 585x559`);
    }
  }
}
for (const face of ["neutral", "happy", "angry", "determined", "hurt", "surprised", "smirk", "sleepy", "menacing"]) {
  const rel = `examples/output/face_${face}.png`;
  const size = pngSize(rel);
  if (size && (size.width !== 512 || size.height !== 512)) {
    problems.push(`${rel} is ${size.width}x${size.height}, must be 512x512`);
  }
}
pngSize("examples/output/clothing_preview.png");
pngSize("examples/output/faces_preview.png");
pngSize("examples/output/hair_proof.png");
pngSize("examples/output/td_units_proof.png");
pngSize("examples/output/td_unit_hero.png");

// Roster must contain a full rarity spread of original units.
{
  const rosterPath = join(root, "examples/unit_roster.luau");
  if (existsSync(rosterPath)) {
    const roster = readFileSync(rosterPath, "utf8");
    const unitCount = (roster.match(/placementLimit = \d+/g) ?? []).length;
    if (unitCount < 12) problems.push(`unit_roster.luau has ${unitCount} units, expected >= 12 (round-4 pool depth)`);
    for (const rarity of ["Common", "Rare", "Epic", "Legendary", "Mythic"]) {
      if (!roster.includes(`rarity = "${rarity}"`)) {
        problems.push(`unit_roster.luau missing ${rarity} unit`);
      }
    }
  }
}

// Medium-effort robustness: every entry point must carry the execution
// contract (defaults + numbered checklist + anti-skip + gate), README
// must carry effort guidance, CHANGELOG must name the current version.
{
  const markers = [
    "Execution contract (medium-effort proof)",
    "Default parameters",
    "Numbered checklist",
    "Anti-skip rules",
    "GATE:",
  ];
  const entryPoints = [
    ...readdirSync(join(root, "commands")).filter((f) => f.endsWith(".md")).map((f) => `commands/${f}`),
    ...readdirSync(join(root, "agents")).filter((f) => f.endsWith(".md")).map((f) => `agents/${f}`),
    ...readdirSync(join(root, "skills")).map((d) => `skills/${d}/SKILL.md`),
  ];
  for (const rel of entryPoints) {
    if (!existsSync(join(root, rel))) { problems.push(`missing ${rel}`); continue; }
    const text = readFileSync(join(root, rel), "utf8");
    for (const marker of markers) {
      if (!text.includes(marker)) problems.push(`${rel} missing execution-contract marker "${marker}"`);
    }
  }
  const readmeText = readFileSync(join(root, "README.md"), "utf8");
  for (const marker of ["Effort guidance", "Medium", "High", "Max"]) {
    if (!readmeText.includes(marker)) problems.push(`README.md missing effort-guidance marker "${marker}"`);
  }
  if (plugin && !readFileSync(join(root, "CHANGELOG.md"), "utf8").includes(plugin.version)) {
    problems.push(`CHANGELOG.md does not mention current version ${plugin.version}`);
  }
}

// Round 3: complete TD systems must stay wired — engine states,
// combat data for every roster unit, simulator gates, hardening.
{
  const engine = readFileSync(join(root, "examples/td_match_engine.luau"), "utf8");
  for (const marker of ["Countdown", "Intermission", "Victory", "Defeat",
    "requestEarlyCall", "requestSpeed", "bossTelegraph", "snapshot"]) {
    if (!engine.includes(marker)) problems.push(`td_match_engine.luau missing "${marker}"`);
  }
  const combat = readFileSync(join(root, "examples/td_combat_data.luau"), "utf8");
  const roster = readFileSync(join(root, "examples/unit_roster.luau"), "utf8");
  for (const m of roster.matchAll(/\tid = "([a-z_]+)",/g)) {
    if (!combat.includes(`${m[1]} = {`)) {
      problems.push(`td_combat_data.luau missing combat rows for ${m[1]}`);
    }
  }
  const sim = readFileSync(join(root, "examples/simulate_td_match.py"), "utf8");
  for (const marker of ["allow_economy=False", "allow_air=False",
    "gacha_invariants", "adversarial"]) {
    if (!sim.includes(marker)) problems.push(`simulate_td_match.py missing gate "${marker}"`);
  }
  const placement = readFileSync(join(root, "examples/td_placement_system.luau"), "utf8");
  if (!placement.includes("NaN/inf guard")) problems.push("placement NaN guard missing");
  const gacha = readFileSync(join(root, "examples/td_gacha_banner.luau"), "utf8");
  for (const marker of ["validateBanner", "sanitizePity", "pullMany"]) {
    if (!gacha.includes(marker)) problems.push(`td_gacha_banner.luau missing "${marker}"`);
  }
}

// Round 4: gacha fairness (spark-bounded featured worst case, audited
// pools), visual readability fields, restricted-roster sim gate,
// map spot-quality distribution must stay wired.
{
  const gacha = readFileSync(join(root, "examples/td_gacha_banner.luau"), "utf8");
  for (const marker of ["SPARK_PULLS", "sinceFeatured", "carryOverPity",
    "worstCaseFeaturedPulls", "DefaultBanner", "isDupe", "dupeTokens"]) {
    if (!gacha.includes(marker)) problems.push(`td_gacha_banner.luau missing round-4 marker "${marker}"`);
  }
  const audit = readFileSync(join(root, "examples/audit_td_fairness.py"), "utf8");
  for (const marker of ["spark", "contrast", "iconShape", "DefaultBanner"]) {
    if (!audit.includes(marker)) problems.push(`audit_td_fairness.py missing "${marker}"`);
  }
  const recipes = readFileSync(join(root, "examples/unit_visual_recipes.luau"), "utf8");
  for (const marker of ["iconShape", "bboxW", "tier5ExtraParts", "evolutionExtraParts"]) {
    if (!recipes.includes(marker)) problems.push(`unit_visual_recipes.luau missing "${marker}"`);
  }
  const sim = readFileSync(join(root, "examples/simulate_td_match.py"), "utf8");
  for (const marker of ["allowed_rarities", "Nightmare", "Mythic flood"]) {
    if (!sim.includes(marker)) problems.push(`simulate_td_match.py missing round-4 gate "${marker}"`);
  }
  const maps = readFileSync(join(root, "examples/check_td_maps.py"), "utf8");
  for (const marker of ["good_spots", "dead lane", "branch-own"]) {
    if (!maps.includes(marker)) problems.push(`check_td_maps.py missing round-4 check "${marker}"`);
  }
  const roster = readFileSync(join(root, "examples/unit_roster.luau"), "utf8");
  for (const uid of ["mina_paper_dart_scout", "rin_tidepool_gardener", "sylva_rootbound_oracle"]) {
    if (!roster.includes(`id = "${uid}"`)) problems.push(`unit_roster.luau missing round-4 unit ${uid}`);
    if (!recipes.includes(`id = "${uid}"`)) problems.push(`unit_visual_recipes.luau missing ${uid}`);
  }
}


// Round 5: executable actives/evolutions, phase/boss completions,
// crossing/sakura, multiplayer economy, VFX bridge, R6 recipes and
// gacha odds transparency must stay wired.
{
  const read = (rel) => readFileSync(join(root, rel), "utf8");
  const checks = [
    ["examples/td_match_engine.luau", ["requestActive", "activeKind", "removePlayer",
      "pendingSpawns", "bossSplit", "_isPhased", "stats()", "version = 2"]],
    ["examples/td_combat_data.luau", ["local Actives", "local Evolutions",
      "volley", "deepWinter", "lastToll", "grove"]],
    ["examples/td_enemy_waves.luau", ["phase_wraith",
      "MULTIPLAYER_HP_PER_EXTRA_PLAYER = 0.5"]],
    ["examples/td_map_builder.luau", ["crossing", "sakura"]],
    ["examples/hair_recipes.luau", ["drill_curls", "side_braid"]],
    ["examples/generate_clothing.py", ['"robe"', '"apron"',
      "solar_guardian", "tidepool_gardener"]],
    ["examples/td_animation_controller.luau", ["AttackSeconds",
      "ARCHETYPE_DELTAS", "setDistance", "ReducedMotion", "buildClips"]],
    ["examples/td_vfx_bridge.luau", ["Recipes", "bossTelegraph",
      "MAX_POOL", "allocated", "activeKind", "BudgetGovernor",
      "hitFlash", "AuraSystem", "reducedMotion"]],
    ["examples/td_gacha_banner.luau", ["oddsBreakdown", "nextPullOdds",
      "pityStateText"]],
    ["examples/simulate_td_match.py", ["allow_actives", "evolved",
      "players=", "crossing", "--quick", "selfStunSec"]],
    ["examples/check_r6_recipes.py", ["PEAK_CAPS", "fringe",
      "585", "active kind"]],
    ["examples/td_placement_system.luau", ["isEvolved",
      "sellRefundScale", "TdEvolved"]],
  ];
  for (const [rel, markers] of checks) {
    const text = read(rel);
    for (const marker of markers) {
      if (!text.includes(marker)) {
        problems.push(`${rel} missing round-5 marker "${marker}"`);
      }
    }
  }
}

// Round 6: layered-strand hair, cel roles, proof renderer, enemy
// heads/outfits, 9-expression faces must stay wired.
{
  const read = (rel) => readFileSync(join(root, rel), "utf8");
  const checks = [
    ["examples/hair_recipes.luau", ["celPalette", "QUALITY_LAYER",
      "wild_mane", "hooded", "wolf_cut", "FringeGroove", "FringeShadow",
      "CornerWedgePart", "piecesOf", "seedUnit"]],
    ["examples/render_r6_proof.py", ["hair_metrics.json", "SHOWCASE",
      "TD dist"]],
    ["examples/check_r6_recipes.py", ["hair_metrics", "skin-blend",
      "enemy heads", "menacing"]],
    ["examples/generate_faces.py", ["menacing", "smirk", "sleepy"]],
    ["examples/generate_clothing.py", ['"torn"', '"armor"',
      "hollow_grunt", "ironbound_brute"]],
    ["examples/td_enemy_waves.luau", ["hairStyle", "hairQuality"]],
    ["skills/r6-hair-and-faces/SKILL.md", ["Layered-Strand",
      "render_r6_proof", "STOP", "CornerWedge"]],
    ["commands/character.md", ["STOP", "fringe taper"]],
  ];
  for (const [rel, markers] of checks) {
    const text = read(rel);
    for (const marker of markers) {
      if (!text.includes(marker)) {
        problems.push(`${rel} missing round-6 marker "${marker}"`);
      }
    }
  }
  if (!existsSync(join(root, "examples/output/hair_metrics.json"))) {
    problems.push("missing examples/output/hair_metrics.json (run render_r6_proof.py)");
  }
}


// v1.11.0 PhoenixSuite R6: guide + RigCheck must not be quietly removed.
{
  const checks = [
    ["skills/phoenix-suite-r6/SKILL.md", ["R6.md", "RigCheck.luau",
      "inspect", "STOP", "NOT Studio-tested"]],
    ["skills/phoenix-suite-r6/R6.md",
  "skills/anime-td-unit-style/SKILL.md",
  "examples/td_unit_forge.py",
  "examples/td_unit_forge.luau", ["Lock the rig", "Fringe audit",
      "RigCheck.luau"]],
    ["examples/RigCheck.luau", ["HumanoidRigType.R6", "WeldConstraint",
      "inspect", "attach", "NOT Studio-tested"]],
    ["skills/r6-hair-and-faces/SKILL.md", ["phoenix-suite-r6",
      "RigCheck.luau", "STOP"]],
  ];
  for (const [rel, markers] of checks) {
    const text = readFileSync(join(root, rel), "utf8");
    for (const marker of markers) {
      if (!text.includes(marker)) {
        problems.push(`${rel} missing v1.11.0 marker "${marker}"`);
      }
    }
  }
}

// --- Report ----------------------------------------------------------------
if (problems.length > 0) {
  console.error(`✗ ${problems.length} problem(s):`);
  for (const problem of problems) console.error(`  - ${problem}`);
  process.exit(1);
}
console.log(
  `✓ anime-roblox plugin valid: manifests OK, ${expectedSkills.length} skills, ` +
    `${readdirSync(join(root, "commands")).filter((f) => f.endsWith(".md")).length} commands, ` +
    `${readdirSync(join(root, "agents")).filter((f) => f.endsWith(".md")).length} agents, frontmatter complete.`,
);
