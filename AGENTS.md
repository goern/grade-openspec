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

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:ccf33ec3 -->
## Beads Issue Tracker

This project uses **bd (beads)** for issue tracking. Run `bd prime` to see full workflow context and commands.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work
bd close <id>         # Complete work
```

### Rules

- Use `bd` for ALL task tracking — do NOT use TodoWrite, TaskCreate, or markdown TODO lists
- Run `bd prime` for detailed command reference and session close protocol
- Use `bd remember` for persistent knowledge — do NOT use MEMORY.md files

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/SYNC_CONCEPTS.md for details and anti-patterns.

## Session Completion

**When ending a work session**, you MUST complete ALL steps below. Work is NOT complete until `git push` succeeds.

**MANDATORY WORKFLOW:**

1. **File issues for remaining work** - Create issues for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **PUSH TO REMOTE** - This is MANDATORY:
   ```bash
   git pull --rebase
   bd dolt push
   git push
   git status  # MUST show "up to date with origin"
   ```
5. **Clean up** - Clear stashes, prune remote branches
6. **Verify** - All changes committed AND pushed
7. **Hand off** - Provide context for next session

**CRITICAL RULES:**
- Work is NOT complete until `git push` succeeds
- NEVER stop before pushing - that leaves work stranded locally
- NEVER say "ready to push when you are" - YOU must push
- If push fails, resolve and retry until it succeeds
<!-- END BEADS INTEGRATION -->
