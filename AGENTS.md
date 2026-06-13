# AGENTS.md

Guidance for AI agents working in this repository.

## What this is

A single-skill distribution repo. It ships one agent skill — **`grade-spec`** —
that grades a completed OpenSpec change with the Spec Quality Index (SQI). This is
*content*, not tooling: there is no build step, no package to compile.

## Layout

```text
skills/grade-spec/
  SKILL.md                          # entry point — YAML frontmatter + instructions
  references/spec-quality-index.md  # full SQI methodology
  references/sqi-report.md          # report template
  scripts/sqi.py                    # score computation
.claude-plugin/
  plugin.json                       # plugin manifest (points skills → grade-spec dir)
  marketplace.json                  # Claude Code marketplace entry
.forgejo/workflows/ci.yml           # CI (Codeberg / Forgejo Actions)
scripts/validate-skill.sh           # local + CI validation gate
```

## Conventions

- The skill lives at `skills/grade-spec/`. `plugin.json`'s `skills` field
  must point there. Keep `plugin.json`, `marketplace.json`, and `SKILL.md`
  descriptions consistent — they describe the *same* skill (OpenSpec grading, SQI).
- `SKILL.md` requires YAML frontmatter with `name` and `description`.
- `scripts/sqi.py` must stay executable (`chmod 755`) and parse under Python 3.

## Validate before committing

```bash
./scripts/validate-skill.sh
```

This is what CI runs. Wire it as a pre-commit hook if you like.

## Repository homes

- **Authoritative:** <https://codeberg.org/goern/grade-openspec> — push and open issues here.
- **Mirror:** <https://github.com/goern/grade-openspec> — a read-only push mirror.
  Codeberg pushes commits to it automatically; it exists only for `npx skills` /
  skills.sh discovery. Never push to or develop against the mirror — changes there
  would be overwritten by the next Codeberg sync.

## Gotcha

Do **not** run `npx skills add`/`remove` against this working tree — it overwrites
`skills/grade-spec/` with symlinks into `.agents/` and a `remove` deletes
the source. Test installs in a throwaway directory.
