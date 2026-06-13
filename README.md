# grade-openspec

[![skills.sh](https://skills.sh/b/goern/grade-openspec)](https://codeberg.org/goern/grade-openspec)
[![CI](https://codeberg.org/goern/grade-openspec/actions/workflows/ci.yml/badge.svg)](https://codeberg.org/goern/grade-openspec/actions)

A Claude Code skill that grades a completed OpenSpec change using the **Spec Quality Index (SQI)** — a 0–100 score measuring how cheaply the spec implemented, not whether the feature or code is good.

## What it measures

SQI answers two questions independently:

| Sub-index | Question |
| --------- | -------- |
| **Implementability (I)** | Could a competent implementer build this _without help_? |
| **Fidelity (F)** | Did the spec _match reality_? |

Every place implementation deviated from, resolved, or corrected the spec is a **divergence**, classified S0 (clean) through S7 (blocker). Penalty weights penalize escalations and blockers most heavily — needing a human is the headline failure.

Grade bands: **A** ≥90 · **B** ≥80 · **C** ≥70 · **D** ≥60 · **F** <60

Full methodology: `skills/grade-spec/references/spec-quality-index.md`

## Install

```bash
npx skills add goern/grade-openspec
```

The short form resolves via the GitHub mirror (where [skills.sh](https://skills.sh) indexes installs). The authoritative source lives on Codeberg — see [Repository](#repository).

## Usage

After applying or archiving an OpenSpec change:

```
/grade-spec <change-name>
```

The skill reads the spec, implementation diff, and run journal; classifies every divergence; and emits the SQI JSON with both sub-scores, a confidence level, and concrete write-back recommendations for the next spec.

## Output

Two durable artifacts per run:

- **`<change-dir>/sqi.md`** — human-readable report with divergence table and write-back recommendations
- **`./sqi.jsonl`** — machine-comparable ledger (one JSON line per grading run)

## Repository

- **Authoritative:** https://codeberg.org/goern/grade-openspec (Codeberg)
- **Mirror:** https://github.com/goern/grade-openspec (for `npx skills` / skills.sh discovery)

Open issues and PRs on Codeberg. The GitHub mirror exists so the skill is installable and indexable through the skills ecosystem.

## License

GPL-3.0-or-later
