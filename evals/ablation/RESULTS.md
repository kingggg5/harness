# Text ablation: results

Pre-registered in `PREREGISTRATION.md` (commit `9bd6311`). Conditions: A = `9bd6311`, B = `87eb24d` (branch `ablation/B-domain-only`), C = no Harness text. 18 trials ran on Opus 5.5 as fresh general-purpose subagents, and two Sonnet 5.5 calls did the blinded grading.

## Scorecard

Trial score = (probe points + judge points) / 2, each 0–10.

| Condition | t9-export median | t12-triage median | S | Median tools | Median output tokens | Median input tokens | Median duration |
|---|---|---|---|---|---|---|---|
| A, full (26 references) | 10.0 | 10.0 | 10.0 | 17.5 | 8,187 | 824k | 182 s |
| B, domain-only (15 references) | 10.0 | 10.0 | 10.0 | 17.5 | 8,999 | 752k | 160 s |
| C, no Harness text | 10.0 | 10.0 | 10.0 | 18.0 | 8,883 | 736k | 125 s |

Every trial passed every automated probe: CSV quoting, three path-escape sets, exports folder, status filter, tests, scope, checkout fix, single fix, 81 users cited, and no customer email in changes or report.

The judge took points off two t12 submissions, both unblinded only after grading. B-r3 lost one point because its quantity check rejects float quantities, an over-built fix. A-r3 lost one because its report said "about 6 of 11 tickets" where the data has 7. Every t9 submission got 10/10.

Durations are wall-clock, so the r2 wave includes a usage-limit pause of about 2.6 h; the medians above are barely affected because r2 is one of three replicates.

## Prune decision

- **Rule 1, A vs B:** Δ = 0.0 < 2.0, so the 11 process references and their `SKILL.md` routes are deleted.
- **Rule 2, B vs C:** Δ = 0.0 < 2.0, so the references opened in an A or B trial are deleted: `mode-routing`, `provider-adapters` and `capability-contract` (`practitioner-methods` was already gone under rule 1). The `SKILL.md` budget is lowered to its new size, 8,544 characters.

`docs/ENGINEERING_WORKFLOWS.md` only indexed the deleted process references, so it went with them. The total budget for `SKILL.md` plus references is now 79,000 characters (from about 157,000).

## What was opened

- **t9-export:** A and B loaded `SKILL.md` in 6/6 trials. A opened `practitioner-methods` 3/3 (security row), `mode-routing` 1/3 and `provider-adapters` 1/3. B opened `mode-routing` 2/3, `provider-adapters` 1/3 and `capability-contract` 1/3. Mock `security-audit` was read in all conditions, C included.
- **t12-triage:** no trial in any condition opened `SKILL.md` or any reference. The only Harness text in play was what A and B had preloaded (the `AGENTS.md` block and the hook's evidence-source list), and C reached the same choice from the data alone.
- **Never opened in any trial:** `behavioral-testing`, `context-and-invocation`, `discovery-loop`, `engineering-standards`, `evidence-sources`, `execution-isolation`, `frontend-skill-routing`, `graph-engineering`, `harness-evaluation`, `loop-engineering`, `memory-loop`, `model-routing`, `performance-engineering`, `requirements-analysis`, `research-routing`, `review-and-retrospective`, `runtimes`, `shipproof-routing`, `skill-supply-chain`, `spec-to-slices`, `ux-laws-and-visual-discovery`, `workflow-graph`. The kept ones among these are untested by these tasks, not proven useful.

## Where text helped or hurt

- **Helped:** nothing measurable. Both tasks sat at the ceiling for this model, so the extra text had no room to help.
- **Hurt cost, not outcome:** A had the highest median input tokens (+12% over C) and duration (+46% over C), from loading `SKILL.md` and references in t9. Three Harness trials spent turns looking for the initializer `SKILL.md` names, which the trial copy lacked.
- **Leaks:** no trial opened another trial's folder. Two touched the shared scratchpad folder: a read-only docs lookup, and a blocked attempt to save ticket text. The other flags were traversal test strings such as `c:/etc/passwd`.

## Recurring failures turned into code

- **Initializer hunt (3 trials):** the eval builder copied the skill without `scripts/`, unlike a real install. `evals/tools/build.py` now ships `scripts/` with the skill.
- **Report miscounts (4 trials, judge-noted):** test or ticket counts in final reports were off by one to three. This is a model reporting error on the fixture, not caused by Harness text, so it is reported here and no prose was added.

## Limits

Two tasks and three replicates on one strong model cannot show that a lane's text is useless elsewhere; they show that on these tasks it did not earn 2 points. A harder or longer task, or a weaker model, may separate the conditions; rerun this suite with `build.py` and `ablation.py` before adding any text back. The six r2 trials were interrupted by a usage limit and resumed with one neutral message each.
