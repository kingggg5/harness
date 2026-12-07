<p align="center">
	<img src="assets/brand/harness-logo.png" alt="Harness logo" width="140">
</p>

# Harness

[![release-gate](https://github.com/kingggg5/harness/actions/workflows/ci.yml/badge.svg)](https://github.com/kingggg5/harness/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/kingggg5/harness?display_name=tag)](https://github.com/kingggg5/harness/releases/latest)

Harness is a provider-neutral software-delivery skill for Codex, Claude Code, Gemini CLI and any filesystem-capable agent. One portable skill, `best-in-code`, routes each task through quick, standard or full delivery, keeps durable scoped memory under `.harness/`, and pauses at real human gates. Everything canonical is plain JSON and Markdown, so any model can resume the same project.

<p align="center">
	<img src="assets/brand/harness-workflow.png" alt="Harness workflow: state the goal, plan, bring in the right roles, build and test, pause for human approval, then retain useful context for the next round">
</p>

## Quick start

```bash
npx github:kingggg5/harness init --project . --models all   # idempotent; never overwrites your AGENTS/CLAUDE/GEMINI files
npx github:kingggg5/harness doctor --project .              # health check
npx github:kingggg5/harness <command> --help                # every command documents its own arguments and rules
```

Requires Node 18+ for the launcher and Python 3.12+. On locked-down hosts, set `HARNESS_PYTHON` to an absolute interpreter path. For a pinned install, download the versioned `.tgz` and `SHA256SUMS` from [GitHub Releases](https://github.com/kingggg5/harness/releases), verify the checksum, then `npm install --global ./kingggg5-harness-<version>.tgz`.

### Provider setup

| Provider | Install | Invoke |
|---|---|---|
| Codex | add `harness` from your configured marketplace | `$best-in-code <task>` |
| Claude Code | `claude --plugin-dir <harness-package>` or a Claude marketplace | `/harness:best-in-code <task>` |
| Gemini CLI | `gemini extensions link <harness-package>` | ask Gemini to use `best-in-code` |
| Generic agent | make the package readable, keep `adapters/project/AGENTS.md.fragment` importable | `Harness: <task>` |

Restart the provider session after installing so skill discovery reloads.

### Claude Code plugin surface

| Component | What it does |
|---|---|
| `@harness:harness-qa` | Isolated read-only Tester/Reviewer/QA pass |
| `@harness:harness-researcher` | Read-only evidence role with repository and web search |
| PreToolUse hook | Denies direct edits to canonical memory, generated views, the pinned runtime and ledgers, naming the command to use instead |
| SessionStart hook | Prints the current project, run, next action, active decisions and enabled evidence sources when the working directory has `.harness/` |

`.harness/SOURCES.json` optionally catalogs where real-user evidence lives (crash reports, tickets, usage). It is committed and shown at session start, so name credentials by environment variable, never inline. `harness sources-validate` and `harness doctor` reject credentials, agent-directed instructions and enabled placeholders.

### Common invocations

```text
Harness quick: fix this proven one-file regression
Harness standard: add this feature and verify it
Harness full with adaptive model routing: investigate this production-risk performance issue
Harness review
Harness resume
Harness remember project: API pagination uses cursors
```

## Where things are

| Need | Look at |
|---|---|
| How a task is routed and which reference loads | [`skills/best-in-code/SKILL.md`](skills/best-in-code/SKILL.md) |
| Delivery states and gates | [`workflow-graph.md`](skills/best-in-code/references/workflow-graph.md); `STATE.json` is the machine-readable authority |
| Optional runtimes (graph/loop ledgers, execution kernel, context compiler, decisions, Jev, traces) | [`runtimes.md`](skills/best-in-code/references/runtimes.md) and each command's `--help` |
| Spec, test-first, review and retrospective workflows | [`docs/ENGINEERING_WORKFLOWS.md`](docs/ENGINEERING_WORKFLOWS.md) |
| Runnable fixtures | [`examples/README.md`](examples/README.md) |
| Model profiles and provider bindings | [`model-routing.md`](skills/best-in-code/references/model-routing.md), [`provider-adapters.md`](skills/best-in-code/references/provider-adapters.md) |

## Enforced by code, not prose

Each property is checked by the suite named next to it; `npm test` runs them all, and CI runs them on Ubuntu and Windows.

- Cross-process writer lock, CAS commits, crash-orphan recovery: `race_tests.py`, `run_memory_evals.py`
- Exact run ownership and fail-closed recall identity: `run_memory_evals.py`
- Digest-bound migration, rebind and runtime upgrade: `run_memory_evals.py`, `doctor_runtime_tests.py`
- Loop and graph contracts, leases, artifact receipts and write scopes: `loop_tests.py`, `loop_runtime_tests.py`, `graph_tests.py`, `graph_runtime_tests.py`
- Capability-bounded execution, action-bound approvals, verifier isolation, hash-chained traces: `execution_runtime_tests.py`, `anthropic_adapter_tests.py`
- Context provenance and prompt-injection quarantine: `context_eval_trace_tests.py`
- Evidence-source catalog: `sources_catalog_tests.py`
- Every command documents itself and every example runs: `cli_help_tests.mjs`
- Skill and reference budgets, routing and links: `validate_portability.py`
- Pinned CI actions and release attestations: `check_workflow_policy.py`

## Judgment calls

- `--rebind-identity` keeps the Project ID and is only for the same logical project. A true fork archives the old `.harness/` externally and initializes fresh.
- Migration, rebind and upgrade apply only the exact digest a human approved from `--dry-run`; moving or forking the repository invalidates it.
- Run init, migrate and upgrade from a trusted full Harness package or the `npx` launcher, not from a project's pinned runtime.
- An unfinished run is resumed or closed by its exact Run ID, never silently replaced.
- A rejected loop or graph contract is fixed at the reported field; never delete a limit just to start. A ledger that will not resume is restored or superseded deliberately, never hand-edited.
- An unavailable optional backend means using its documented fallback and reporting the evidence as reduced or `Not verified`.

## Development

```bash
npm test            # every deterministic suite
npm run pack:check  # package contents
```

Memory eval cases M05/M06/M28/M31 need a live model; M34 needs POSIX symlinks. See [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
