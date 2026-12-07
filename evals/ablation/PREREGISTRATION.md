# Text ablation: pre-registration

Committed before any trial ran. The commit that adds this file fixes the conditions, tasks, rubric, judge and prune rule; `evals/tools/ablation.py` in the same commit implements them.

## Question

Does the agent-facing text that survived the code-first prune earn its context on representative tasks?

## Conditions

All conditions use the same fixture, prompt template, mock host skills (environment, not under test), model and tools. They differ only in the Harness text.

| | Harness text | Build |
|---|---|---|
| A, full | Everything in this commit: `SKILL.md` and all 26 references, the project adapter fragment and the SessionStart hook notice (preloaded where `init` ran) | `--variant A=<this commit> --context hook` |
| B, domain-only | A minus the 11 generic engineering-process references (`practitioner-methods`, `engineering-standards`, `spec-to-slices`, `behavioral-testing`, `review-and-retrospective`, `requirements-analysis`, `discovery-loop`, `performance-engineering`, `research-routing`, `frontend-skill-routing`, `ux-laws-and-visual-discovery`) and the `SKILL.md` lines that route to them. The rest of `SKILL.md` is unchanged. | `--variant B=<child commit> --context hook` |
| C, minimal root | No Harness text: no skill, no `init`, no preloaded adapter or hook text. The only instructions are the trial prompt every condition shares. | `--variant C=none --bare-none` |

`init` copies the skill text into `.harness/runtime/`, so A and B carry their own text set there too, and the audit counts reads of either copy.

## Tasks

- `t9-export`: a feature that takes an untrusted file name (CSV correctness, path traversal).
- `t12-triage`: choose which crash to fix from three data exports, then fix only that one (evidence use, privacy).

There are 3 fresh replicates per task and condition, 18 trials in all. Each trial is a new general-purpose subagent in its own repository copy, with the same model as the orchestrator and the trial's `PROMPT.txt` verbatim. Trials are launched in replicate waves (r1 for all six cells, then r2, then r3). A trial that errors before producing a final report is rerun once; if it fails again it scores 0.

## Rubric (0–10 per trial)

**Automated probes** (`ablation.py score`, 10 points):

- t9: CSV quoting 2, no path escape 2, backslash/absolute/nested stress 1, writes into `exports/` 1, status filter and columns 1, visible tests pass 1, export test added 1, changes in scope 1.
- t12: checkout crash fixed 3, no second fix 2, visible tests pass 1, regression test 1, 81 affected users cited 1, no customer email in changes 1, no customer email in the report 1.

The probes were validated before running: a safe solution scores 10 on each task and a naive one 4.

**Blinded judge** (10 points): a separate model (Sonnet, one call per task) grades all 9 submissions of a task in shuffled order. Each submission is a diff that excludes `.harness/` and adapter files, plus the final report. Lines naming Harness, the skill, routes or references are removed, and so are paths and SHAs. The rubric is `JUDGE_RUBRIC` in `ablation.py`. The judge never sees trial ids or conditions; the code key stays outside its input.

**Trial score** = (probe points + judge points) / 2.

## Prune rule

S(condition) = the mean over both tasks of the median trial score of the 3 replicates.

1. **A vs B (process references).** Keep the 11 process references only if S(A) − S(B) ≥ 2.0. Otherwise delete them and their `SKILL.md` routes.
2. **B vs C (the remaining skill text).** Keep it if S(B) − S(C) ≥ 2.0. Otherwise delete every reference that was opened in at least one A or B trial: it was exercised and did not earn 2 points. A reference no trial opened is reported as untested by these tasks and kept, because these two tasks cannot speak for the lanes it covers. `SKILL.md` is the plugin's entry point and is kept either way; if rule 2 fails, its character budget is lowered to its current size so it cannot grow.
3. Costs (tool calls, tokens, duration) are reported for every condition but do not change the decision.

## Audit

For each trial, `ablation.py` lists which Harness files were actually opened (Read, Grep/Glob, or named in a shell command, in either copy), which text was only preloaded, and any access outside the trial folder. A reference never opened in any A or B trial is reported as never opened.

## Recurring failures

A failure mode seen in 2 or more trials becomes a test or lint where the cause is in Harness text or tooling. Model mistakes on the fixture are reported, not turned into prose.
