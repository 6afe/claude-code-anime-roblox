# Contributing

Thanks for helping improve anime-roblox.

## Ground rules

- **Original designs only.** No copyrighted anime characters, costumes,
  emblems, or logos in skills, examples, or docs. Genre archetypes are
  fine; specific IP is not.
- Skills must stay concrete: dimensions, budgets, timing tables, code
  that runs, pitfalls that actually bite. No vague "make it look good".
- Luau examples: `--!strict`, server-authoritative for anything that
  affects gameplay/economy.
- bpy examples must `py_compile` cleanly and print a self-check.

## Before submitting

```
node scripts/validate.mjs
python3 -m py_compile examples/anime_blockout.py
```

Keep frontmatter `name`/`description` accurate — descriptions drive
skill activation, so include a clear "Use when..." clause.
