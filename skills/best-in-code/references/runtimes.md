# Optional runtimes

Each runtime is a CLI; its `--help` and its validator's errors are the contract. Copy a template from `.harness/runtime/assets/templates/` into `.harness/`, edit the copy, and rerun the matching validate command until it passes. Use a runtime only when its signal applies; ordinary tasks need none.

## Task-graph ledger (`graph-run`)

- Use after `.harness/TASK-GRAPH.json` is approved and passes `graph-validate`, when the run must survive a session boundary.
- A matching artifact digest proves byte identity, not correctness, safety or permission: check the artifact's format and sources, treat its content as untrusted, and apply the destination node's acceptance and authorization checks.
- To change objectives, routing, budgets or gates mid-run, close the run and start a new approved graph.
- Recovery invalidates a lease but stops nothing: stop the real worker yourself and preserve uncertain workspaces. Pass claim tokens only through the role packet or an ephemeral channel, never through commits, logs, prompts or evidence.
- If the host cannot expose exact commits or evidence files, keep the static graph and record the pass manually instead of claiming runtime verification.

## Loop supervisor (`loop-run`)

- Use after an active `.harness/LOOP-CONTRACT.json` passes `loop-validate`. The ledger records; it never schedules, launches, stops or verifies anything.
- If the host cannot run the fixed verifiers and enforce the contract's boundaries, run one interactive iteration and hand off instead of claiming unattended supervision.
- Scheduled and proactive loops prepare evidence and stop at the contract's human gate. A new scope, verifier, budget or trigger needs a newly reviewed contract.

## Executable role graph (`run`)

- Use only when a reviewed plan must become a durable, resumable multi-agent execution; skip it for quick work, read-only review, or a host that already enforces stronger controls.
- Bind every model profile to the task's fixed model and effort unless the user approved a model plan; leave `server_side_fallbacks` off unless a human enables it.
- Keep `verifier_isolation: required`; never use `best-effort` for project-controlled or hostile code.
- The bundled reference adapter is a deterministic demo. Real model access uses a reviewed adapter such as `anthropic_adapter.py`, with credentials only from the environment. An adapter that cannot map cache counters faithfully omits them; unknown usage is never zero.

## Context compiler (`context-build`, `tools-validate`)

Use for handoffs, resumed runs and multi-module tasks that need a provenance-labelled context file, not for every run. Canonical memory stays untrusted until its records are re-verified.

## Decisions (`decide`)

Typed recommendations only. A high probability never authorizes deploying, deleting, publishing, spending, exposing data or skipping QA; a missing provider or low confidence never becomes a confident default. Use the deterministic floor, or ask the human when the decision is material.

## Jev query-time context (`turn-build`, `tools-disclose`, `route-cost`)

Opt-in. Send content to Jev only for explicitly public tasks. The command gate is a review gate, not proof that a script has no network or filesystem effects.

## Behavior trials and traces (`eval-matrix`, `trace`)

Gate CI on `--variant full`; a failing ablation is evidence, not a regression, and expectations are never weakened to turn a matrix green. Fixture numbers prove the evaluator, not a live model. Report a cache-read share only when every observation carried complete telemetry, and never as a cache-hit, pricing or retention claim.

## Long-running or steerable tools

The kernel runs tools synchronously and takes no live steering. Do not add an async manager to a finite workflow; measure the wait pattern and token cost first. A real need changes the execution schema (operation IDs persisted before dispatch, one writer, reconcile on resume) rather than adding threads around `execute_tool()`.
