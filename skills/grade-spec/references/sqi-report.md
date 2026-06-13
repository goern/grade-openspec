# SQI report structure (`<change-dir>/sqi.md`)

The markdown report every `grade-spec` run writes, colocated with the change.
Keep it scannable: a header table, a plain-language reading, the divergence table,
the write-back recommendations, and any grading-time caveats. Fill the bracketed
slots from the scorer output and your classification.

Reference the methodology and ledger as **repo-root-relative path text** (not
clickable relative links) — active vs archived changes sit at different depths.

```markdown
# SQI — <change-name>

> Spec Quality Index measures the **spec's fitness as an implementation contract** —
> how cheaply it implemented — not whether the feature or the code is good.
> Methodology: `docs/kpi/spec-quality-index.md`. Machine ledger: `sqi.jsonl` (repo root).

| Field | Value |
| ----- | ----- |
| Change | `<change-name>` |
| Graded | <YYYY-MM-DD> [(retrospective) if graded after archive] |
| Requirements (`R`) | <R> |
| Implementability (`I`) | **<I or "unobserved (no apply journal)">** |
| Fidelity (`F`) | **<F>** |
| SQI (blended) | **<SQI; "(Fidelity-only)" if partial>** |
| Grade | **<A–F; "withheld — partial" if no run log>** |
| Confidence | **<full / partial (Fidelity-only) / low (prediction)>** |

## Reading

<2–5 sentences in plain language: what the score means, which divergences cost the
most, and — if partial/low confidence — exactly what was NOT measured and why.>

## Divergences

| Class | `w` | Ref | What |
| ----- | --- | --- | ---- |
| **S?** | <w> | <spec/task/file ref> | <one line: what diverged and how it was resolved> |
| ...   |     |     |      |

<Optional: show the penalty arithmetic, e.g.
"Fidelity penalty = 4×0.5 + 2×1 + 2 = 6.5 over k·R = 4×10 = 40 → F = 84.">

## Write-back recommendations

One concrete spec edit per S1/S2/S4 divergence — how the *next* spec scores higher.

1. **<spec/design/task ref>** — <the concrete edit>.
2. ...

## Caveats (state at grading time)

- <Inputs present/absent; whether graded pre- or post-verification; any unchecked
  tasks that are NOT divergences; any prior self-claimed score being corrected.>
```
