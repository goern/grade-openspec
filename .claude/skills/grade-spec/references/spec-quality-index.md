# Spec Quality Index (SQI)

**A KPI that measures how good an OpenSpec change was — by how cheaply it implemented.**

Status: methodology v0.1 (draft — weights need calibration over more runs)
Owner: #B4mad
Intended consumer: a future `grade-spec` skill that reads a completed
spec→impl pair and emits an SQI score.

---

## 1. Purpose

When we write an OpenSpec change and then implement it, the implementation is
a _measurement instrument_ pointed back at the spec. A good spec implements
**straight through**: no stakeholder has to be re-consulted, the implementer
doesn't hit contradictions, few facts have to be discovered and written back,
and the verifier passes without rounds of rework.

SQI turns that experience into a single number (0–100 + letter grade) plus two
diagnostic sub-scores, so we can:

- compare spec authors / spec styles objectively,
- spot which specs are "looks complete but isn't" before they cost a team,
- feed a grading skill that runs automatically after every `apply`.

SQI is **not** a measure of whether the feature is good, or whether the code is
good. It measures **the spec's fitness as an implementation contract**.

---

## 2. What it measures — two questions, two sub-indices

A spec can fail in two independent ways. SQI scores them separately, then
blends them.

| Sub-index                | Question it answers                                      | Driven by                                          |
| ------------------------ | -------------------------------------------------------- | -------------------------------------------------- |
| **Implementability (I)** | Could a competent implementer build this _without help_? | escalations, rework rounds, blockers               |
| **Fidelity (F)**         | Did the spec _match reality_?                            | corrections, gaps, write-backs, resolved deferrals |

A spec can be highly implementable but low-fidelity (it built fine, but only
because the implementer quietly papered over things the spec got wrong) and
vice-versa. Reporting both prevents a single blended number from hiding the
diagnosis.

---

## 3. Inputs (what the grader must be given)

The grading skill needs three artifacts. Missing artifacts reduce _confidence_
(§9), not the score directly.

1. **The spec change** — `openspec/changes/<name>/{proposal,design,specs/**}.md`
   and `tasks.md`. Used to count requirements and to know what the spec
   _claimed_.
2. **The implementation diff** — `git diff` of the apply (new/changed source,
   config, tasks.md tick state). Used to see what was _actually_ built.
3. **The implementation run log** — the dev-loop transcript / journal:
   checkpoints, verifier PASS/FAIL rounds, any stakeholder questions, any
   "I had to decide X myself" notes. Used to score Implementability. If absent,
   the I sub-index is marked `unobserved` (§9).

---

## 4. Divergence taxonomy

Every place where implementation deviated from, resolved, or corrected the spec
is a **divergence**. The grader classifies each into exactly one class. Each
class carries a penalty weight (higher = worse spec).

| Class  | Name           | Definition                                                                                                                                                                                             | Default weight `w` |
| ------ | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ |
| **S0** | Clean          | Requirement implemented as written; no divergence.                                                                                                                                                     | 0                  |
| **S1** | Resolved-defer | Spec _explicitly_ deferred this (open question / TBD / "confirm at apply"); impl resolved it via introspection, no human. **Spec did its job by naming the unknown.**                                  | 0.5                |
| **S2** | Write-back     | Impl learned a concrete fact the spec should now record; non-blocking, no human. (Often the _same_ divergence as an S1 — do not double-count; classify the divergence once at its highest-cost class.) | 0.5                |
| **S3** | Gap            | Spec was _silent_ on something impl needed (tooling flag, env detail, teardown, an unstated infra assumption). Impl decided alone.                                                                     | 1                  |
| **S4** | Correction     | Spec _asserted_ something impl found wrong or oversimplified. Fixed without a human.                                                                                                                   | 2                  |
| **S5** | Rework         | Ambiguity/under-specification caused a verifier FAIL→fix cycle. Count **per extra round** beyond the first.                                                                                            | 3 each             |
| **S6** | Escalation     | Impl had to ask a stakeholder / spec author a question to proceed. **This is the cost the KPI most wants to penalize.**                                                                                | 6 each             |
| **S7** | Blocker        | A spec defect _halted_ impl until the spec itself was changed.                                                                                                                                         | 10 each            |

### Classification decision rules (reduce grader variance)

- **Did impl have to ask a human?** → S6 (or S7 if it also halted).
- **Did the verifier fail and force a fix loop?** → S5 per extra round.
- **Did the spec say something that turned out wrong?** → S4.
- **Was the spec simply silent, and impl filled it in?** → S3.
- **Did the spec explicitly flag this as TBD, and impl resolved it?** → S1.
- **None of the above (built as written)?** → S0.

When two classes seem to fit one divergence, assign the **higher-cost** class
and count it once.

---

## 5. The algorithm

```
INPUTS:
  requirements R      # count of `### Requirement:` headers across specs/**.md
  divergences D[]     # each classified S0..S7 per §4

CONSTANTS (tunable, see §8):
  w = { S0:0, S1:0.5, S2:0.5, S3:1, S4:2, S5:3, S6:6, S7:10 }
  k = 4               # penalty-density at which a sub-index floors to 0
  blend = 0.5         # weight of Implementability vs Fidelity in SQI

# Split divergences by which sub-index they inform
IMPL_CLASSES = { S5, S6, S7 }            # cost-to-build signals
FID_CLASSES  = { S1, S2, S3, S4 }        # spec-matches-reality signals

penalty(set) = Σ over d in D where class(d) in set of w[class(d)] × count(d)

# Normalise each penalty by spec size, invert to a 0..100 score
score(set) = 100 × ( 1 − min(1, penalty(set) / (k × R)) )

I = score(IMPL_CLASSES)     # Implementability
F = score(FID_CLASSES)      # Fidelity

SQI = round( blend × I + (1 − blend) × F )

grade(SQI):
  >=90 A    # exemplary spec — implement-through, near-zero divergence
  >=80 B    # good — minor self-resolved gaps
  >=70 C    # usable — real gaps/corrections, still no human needed
  >=60 D    # weak — escalation or multiple corrections
  < 60 F    # the spec was not an adequate contract
```

Notes:

- `k × R` is the **penalty budget**: at `k=4`, a spec earns 0 once its average
  divergence cost reaches 4 penalty-points per requirement. Tune `k` down to be
  stricter.
- Normalising by `R` makes the score comparable across small and large specs:
  a 30-requirement spec is _allowed_ more absolute divergence than a
  3-requirement one.
- A single **S6 escalation** on a 10-requirement spec costs
  `6 / (4×10) = 15` points off Implementability. A single **S7 blocker** costs 25. This is deliberate — needing a human is the headline failure.

---

## 6. Grade bands (interpretation)

| Grade | SQI    | Meaning for the spec author                                            |
| ----- | ------ | ---------------------------------------------------------------------- |
| A     | 90–100 | Ship this style as the template.                                       |
| B     | 80–89  | Solid. Back-port the write-backs and you're at A next time.            |
| C     | 70–79  | It built, but reality bit back. Tighten the asserted facts.            |
| D     | 60–69  | Someone got interrupted. The spec under-specified a load-bearing area. |
| F     | <60    | Re-propose. The spec was not a usable contract.                        |

---

## 7. Worked example — `add-dolt-data-source` (2026-05-30)

Real numbers from this repo's first measured pipeline.

**Requirements** `R = 10`
(dolt-data-source: Connection config, Server-only, Pooling, Branch selection,
Enforced read-only, Graceful errors = 6; issue-data-access: List, Fetch-single,
Dependency-edges, Read-only = 4.)

**Divergences:**

| #   | Divergence                                                                            | Class | Penalty |
| --- | ------------------------------------------------------------------------------------- | ----- | ------- |
| 1   | Schema column names — spec deferred, impl introspected                                | S1    | 0.5     |
| 2   | Edge table `dependencies` — spec guessed, impl confirmed                              | S1    | 0.5     |
| 3   | Branch identity (`main`, single branch) — spec defaulted "until confirmed", confirmed | S1    | 0.5     |
| 4   | Port 3307 not 3306 — spec silent on real deployment port                              | S3    | 1       |
| 5   | `tsconfig allowImportingTsExtensions` — needed for node-run modules, unspecified      | S3    | 1       |
| 6   | node lingers on open pool — no teardown in spec                                       | S3    | 1       |
| 7   | `ETIMEDOUT` is not cleanly separable connect-vs-query — D5/C4 oversimplified          | S4    | 2       |

**Penalties:**

- Fidelity classes (S1×3, S3×3, S4×1): `1.5 + 3 + 2 = 6.5`
- Implementability classes (S5/S6/S7): `0` — zero rework, zero escalation, zero blockers, first-try verifier PASS.

**Scores** (`k=4`, `R=10`, budget `= 40`):

- `I = 100 × (1 − 0/40) = 100`
- `F = 100 × (1 − 6.5/40) = 100 × 0.8375 = 83.75 ≈ 84`
- `SQI = round(0.5×100 + 0.5×84) = 92` → **A**

**Reading:** perfect implementability (nobody had to be asked, nothing failed),
very good fidelity (a handful of minor self-resolved gaps + one oversimplified
error-mapping claim). The adversarial review _before_ impl is the likely reason
the one true blocker risk (C1 branch invisibility) showed up as a non-event at
apply rather than as an S7. **The review paid for itself in SQI terms.**

---

## 8. Calibration & tuning

These defaults are a starting hypothesis from a single run. Before trusting SQI
as a cross-author metric:

- **Gather ≥10 measured pipelines** spanning easy and hard changes.
- Fit `k` so the score distribution spreads across bands (avoid everything
  clustering at A or at F).
- Revisit `w[S3]` vs `w[S4]`: is a silent gap really half the cost of a wrong
  assertion? Adjust to match how much each actually hurt teams.
- Consider a **separate, larger `k` for Fidelity than Implementability** if you
  decide build-cost should dominate the headline.
- `blend` expresses policy: raise it toward 1.0 if "could it be built without
  help" matters more to you than "was the spec factually complete".

Record weight changes here with the run set that motivated them.

---

## 9. Confidence & missing inputs

The grader emits a `confidence` alongside the score:

- **Full** — all three inputs present (spec, diff, run log).
- **Partial** — run log missing → Implementability is `unobserved`; report SQI as
  Fidelity-only and say so. Do **not** silently treat unobserved as perfect.
- **Low** — only the spec present (pre-implementation). SQI cannot be computed;
  the skill may instead run a _predictive_ lint (see §11) and label it clearly
  as a prediction, not a measurement.

---

## 10. Output schema (for the grading skill)

The future `grade-spec` skill should emit this JSON so results are machine-comparable:

```json
{
	"change": "add-dolt-data-source",
	"graded_at": "2026-05-30",
	"requirements": 10,
	"divergences": [
		{
			"id": 1,
			"class": "S1",
			"summary": "schema columns deferred then introspected",
			"evidence": "src/lib/server/dolt/README.md"
		},
		{
			"id": 7,
			"class": "S4",
			"summary": "ETIMEDOUT not cleanly separable",
			"evidence": "src/lib/server/dolt/pool.ts:93-99"
		}
	],
	"penalty": { "implementability": 0, "fidelity": 6.5 },
	"scores": { "I": 100, "F": 84, "SQI": 92, "grade": "A" },
	"confidence": "full",
	"writeback_recommendations": [
		"Record confirmed schema (issues + dependencies tables) in design.md",
		"Correct D5/C4: ETIMEDOUT shares a code across connect/query timeouts; document the heuristic",
		"Note deployment port (3307) is environment-specific; fallback is convention only"
	]
}
```

`writeback_recommendations` is a first-class output: every S1/S2/S4 divergence
should produce a concrete edit the author can apply to raise the _next_ spec's
score. The KPI is only useful if it closes the loop.

---

## 11. Anti-gaming & pitfalls

- **Don't reward silence.** A spec that says nothing has no S4 corrections — but
  it racks up S3 gaps and (if the implementer guesses wrong) S5/S6. Vagueness
  is penalised, not rewarded.
- **Don't let the implementer's skill inflate the spec's grade.** A strong impl
  that silently absorbs ambiguity hides S3/S4. Mitigation: the run log + diff
  review must surface "I decided X myself" moments; the grader actively looks
  for undocumented decisions in the diff.
- **Resolved-defer is cheap, not free.** `w[S1]=0.5` keeps an honest "TBD" from
  scoring identically to a fact the spec actually nailed (S0=0). A spec that
  defers _everything_ still accrues penalty.
- **One divergence, one class.** Never count the same fact as both S1 and S2.
- **Predictive ≠ measured.** A pre-impl lint (§9 Low) estimates SQI from spec
  shape alone (counts of TBDs, unstated deps, untestable requirements). Always
  label it a prediction; the real SQI requires an implementation to measure
  against.
