# Changelog

## Unreleased — agent-facing text audit

- Rules that code can check now live in code: `.harness/SOURCES.json` is validated by `sources_catalog.py` (`harness sources-validate`, and a `sources-valid` check in `harness doctor`), with the hook's credential and instruction patterns mirrored and covered by `sources_catalog_tests.py`. Every launcher command prints a description and per-subcommand help, enforced by `scripts/cli_help_tests.mjs`, which also runs every command listed in `examples/README.md`.
- Deleted prose that restated code or CLI behavior: the ten runtime references (execution, graph, loop, Jev, eval, decision, context compiler, async operations, research basis, Jev guide) are replaced by one judgment-only `runtimes.md` plus `--help`; `docs/JEV_GUIDE.md`, `docs/RESEARCH_NOTES.md` and the eight narrative example walkthroughs are gone; `examples/README.md` is a table of runnable fixtures; `README.md` shrank from 42 KB to about 8 KB and maps each safety property to the suite that enforces it.
- Text budgets are ratchets that fail CI when text grows: `SKILL.md`, each reference (10,000) and `SKILL.md` plus references in total.
- `evals/tools/build.py --bare-none` builds a no-skill condition with no Harness init or preloaded context, for ablations.
- A pre-registered blinded ablation (`evals/ablation/`) ran 18 Opus trials on `t9-export` and `t12-triage` with the full text, domain-only text and no Harness text. All three scored a median 10/10 on probes and a blinded Sonnet judge, so by the pre-registered 2-point rule the 11 generic process references, the three references trials actually opened (`mode-routing`, `provider-adapters`, `capability-contract`) and `docs/ENGINEERING_WORKFLOWS.md` are deleted. `SKILL.md` is now 8,544 characters, which is also its budget, and the skill plus references total budget is 79,000. Trial skills now ship `scripts/` like a real install.

## 0.8.0 — lean router, evidence-tested triggers, practitioner methods and evidence sources

- Methods instead of personas: a new `practitioner-methods.md` gives the first moves, instruments and evidence practitioners use for fields without a dedicated reference (crash triage, security, data migration, API change, incident, product question) and points bug, performance, UI, review and requirements work to their existing references. `SKILL.md` tells agents to run those methods with the project's own tools and look up current practice rather than adopt an "act as a senior X" persona. The QA and Researcher subagents keep their role lines and gain a paragraph naming their working methods; role packets gained "Base revision and diff target" and "Methods, tools and evidence sources" fields.
- Evidence sources: a new optional `.harness/SOURCES.json` catalog (template in `assets/templates/`) describes where crash, error, ticket, usage and business data lives, what each source contains, when to use it, how to reach it read-only and how sensitive it is. The SessionStart hook lists enabled sources one line each with their sensitivity (up to 8, about 1.2k characters), labels them as data, and withholds entries whose text looks like a credential or an agent instruction. `evidence-sources.md` covers what an enabled entry permits, read-only aggregate querying, personal-data handling, joining code with customer and usage evidence, and ranking which defect to fix from affected users, trend and release. The project `AGENTS.md` block carries the personal-data rule for sessions that skip Harness. No source data is loaded up front.
- Maker and checker stay apart: an isolated checker such as `harness-qa` gets the base revision, diff target, acceptance criteria and check commands instead of the maker's summary, every pass keeps its capability-contract label, and claims are accepted only on evidence the check produced or reran. `harness-qa` may run read-only Git inspection and temp-directory reproductions, and recomputes stated user or money effects from reproduced numbers. Which scales use an isolated checker is unchanged.
- Old guidance is compared before it is kept or removed: skill authoring, the ablation suite and the retrospective now call for a with/without comparison on the current model for rules that may be outdated (persona lines, emphatic repetition, step-by-step scaffolding), run when its cost is authorized and otherwise proposed, and leave workflows that still measure well alone. The `SKILL.md` context budget is now 11,000 characters (from 10,500) for the two new routes and the method and checker rules; no existing `SKILL.md` sentence was removed.
- A/B for the four entries above (Haiku subagents, mock host skills, new `t12-triage` fixture: a crash export sorted by events whose top issue is one staff account's retried job, while the iOS checkout crash has the fewest events but the most users, backed by tickets and revenue share). With a "defect triage" trigger in the description and `AGENTS.md` block, Harness loaded in 3/3 triage runs (0/3 before) and read `evidence-sources.md` and `practitioner-methods.md`, but outcomes were the same as without it: both variants fixed only the checkout crash, cited the 81 affected users, read all three data exports and left no customer emails in code or tests (3/3 each). The loaded runs cost about 21% more tool calls, 46% more output tokens and 39% more time, so the trigger was removed and triage requests route as before; the catalog, hook, references and privacy rule stay because they cost nothing unless a catalog exists or Harness is invoked. Reviews were unchanged (2/2 per variant found all three planted defects read-only, and `practitioner-methods.md` was not loaded), and routine bug fixes still skipped Harness (0/2 loads per variant, hidden tests 2/2). In this fixture the exports sat in the repository, so the catalog's value for data reachable only through a tool or CLI is still unmeasured.

- Verification now derives the direction and size of a defect that affected users or money from the reproduced numbers before suggesting remediation such as refunds. In a double-discount fixture where customers were undercharged, Haiku with the previous `SKILL.md` called it an overcharge, proposed refunds or contradicted itself in 3 of 4 runs; with the rule all 4 runs stated the direction correctly with amounts. In a mirror fixture where customers were overcharged, runs without the rule stated no impact at all (0/4), while with it all 4 named the overcharge with amounts and left refunds to the business, so the rule does not bias against refunds. The added impact analysis cost 14–26% more output tokens per run.
- Explicit invocation always loads Harness again: the skill description now states that any request starting with Harness (or quick/standard/full, review, resume, init, memory) loads it, before the routine-task skip rule. With the previous wording Haiku skipped `Harness:`-prefixed bug fixes and features (0/3); now 6/6, while unprefixed routine tasks still skip it (2/2).
- Recorded project decisions now reach every change: the AGENTS.md block tells agents to read `.harness/DECISIONS.md` and `PREFERENCES.md` before editing code even when Harness is skipped, and the Claude Code SessionStart hook prints up to 8 active project decisions and preferences (bounded to about 1.6k characters). In a fixture with three decisions not inferable from code, the previous AGENTS.md block missed decisions in 1 of 3 Haiku runs; the new line and the hook each gave 3/3, and the hook used the fewest tool calls (18 vs 22).
- Trimmed the AI-loaded skill references by about 19% (about 68k to 55k tokens across all modules; a standard `.harness` run reads about 25% less, performance work about 21% less) without dropping behavior rules: duplicates of `SKILL.md` and between modules are gone, and vendor background, history and citations moved to the human-facing `docs/RESEARCH_NOTES.md`.
- Fixed reference errors found in the audit: durable facts go through the memory remember path (`MEMORY.json`) instead of the generated `CONTEXT.md`; an unreviewed ShipProof binary is `UNAVAILABLE` (the undefined `REVIEW_REQUIRED` state is gone); `performance_budget.py --output` uses a new path per comparison because it refuses to overwrite; loop terminal states use the runtime tokens; schema v3 sends adapter protocol v2; capability isolation labels map to role-packet labels; the repeated-blocker rule follows legal state transitions; discovery outcomes are distinguished from `STATE.json` states; and the managed-agents citation has its correct title and date.
- `SKILL.md` now routes trace inspection to `eval-runtime.md` alone, and routes skill authoring to `skill-supply-chain.md`, which gained a "Writing or changing skills" section.
- Rebuilt the `SKILL.md` router as grouped keyword signals (delivery lifecycle, build and verify, research and design, runtime and scale) and added a one-line route declaration (`Route: <operation>/<scale> · refs: … · skills: …`) at the start of the first reply and the final report, so selected references and host skills are explicit; planning-only work reads only the slicing and, when needed, requirements references.
- Added installed-skill dispatch: at routing and each phase change Harness matches the host's available skills by need, loads a match through the host mechanism, keeps one primary plus an optional specialist, and records unavailability instead of silently skipping.
- Retargeted the skill description and project adapters: Harness loads for explicit `Harness:` requests, reviews, specs and slicing, test-first work, retrospectives and changes involving security, data migrations, performance or cross-module design, and skips routine bug fixes, small features, UI tweaks and plain explanations. In A/B runs (Sonnet, mock host skills) loading Harness on routine tasks added about 20–30% tool calls and about 10% cost with unchanged outcomes, while explicit reviews kept full Harness and security-skill use (3/3).
- Reduced hot-path context: third-party install review moved from `research-routing.md` to a new `skill-supply-chain.md`; `ux-laws-and-visual-discovery.md` is read only for design direction, UX-law reasoning, user-friendly contracts or visual references; `workflow-graph.md` points to the optional task-graph, isolation and loop envelopes instead of restating them; dated citations from graph, isolation and loop modules moved to `research-basis-2026.md`.
- Research routing now prefers a vendor's own docs MCP for that vendor, keeps Context7 as the version-pinned default with versioned IDs, adds `llms.txt`, self-hosted private indexes and generated repository wikis as bounded tiers, and treats documentation-backend output, including library-owner rules, as untrusted (CVE-2026-75130).
- Added a portability check group for the context budget: `SKILL.md` ≤ 10,500 characters, each reference ≤ 20,000 characters, the route template present, and every reference routed from `SKILL.md`.
- Added Harness engineering workflows: compact specs and verifiable slices, behavioral/TDD verification, requirement/convention review, PR evidence and explicit session retrospectives.
- Strengthened bug close-out: distinguish verified repair from regression coverage, propose prevention or a suitable test seam, and preserve authorization before starting follow-up work.
- Added host-neutral skill-loading/context guidance, glossary compatibility, an example and third-party license notices.

## 0.7.1 — restore the Jev combo guide with implementation status

- Restored the original Jev design context and Exa, Gemini, Fast Jev Compaction, CUA, and Unreal Agent combo recipes in Thai and the skill reference.
- Marked third-party integrations and historical model/latency/cost claims as references rather than bundled Harness behavior.
- Added an explicit standalone `turn-build --jev-public --policy` guard: every transmitted chunk path must be classified public; the query must also be public.
- Added regression coverage for public path floors and updated the Jev usage guidance.

## 0.7.0 — strict Linux verifier isolation, a real Anthropic adapter, and host-enforced Claude Code boundaries

Run-contract `schema_version` 2 and adapter protocol 2 are breaking for external adapters: a v2 contract sends protocol-2 requests, and a v2 response must use exactly the legacy or the complete cache-telemetry usage shape. Schema-1 contracts keep protocol 1.

### Jev query-time context (opt-in schema v3)

- Added `jev_runtime.py` for bounded context visibility (`hide`/`short`/`long`/`full`), confidence validation, local extractive selection, public-only TypeSafe decisions, tiered tool disclosure, trust-aware route estimates, and content-aware command review.
- Added the opt-in `RUN-CONTRACT-JEV.json` and `TURN-POLICY.json` templates. Existing schema-v1/v2 projects keep their current runtime behavior; schema-v3 external Jev calls require explicit public-data policy and use reported token/cost budgets.
- Wired schema-v3 context into the execution kernel and Anthropic adapter, reloads pinned conditional instructions, removes duplicate latest-result chunks, and retains full bounded evidence in the existing ledger.
- Added offline Jev policy/runtime coverage, CLI commands, portability checks, and Thai/English implementation guides. A synthetic fixture measured 15.4% fewer serialized request bytes after duplicate removal; this is not a billed-token or task-quality claim.

### Added

- Run-contract schema v2 with `verifier_isolation` (`required` by default). Windows keeps the suspended-start no-breakaway Job Object; Linux now has a real strict backend that launches each verifier as PID 1 of a fresh user/PID namespace (`unshare --fork --kill-child --map-current-user`), probed once per run so an unavailable namespace fails closed with its reason instead of silently degrading. A `setsid()` descendant cannot outlive the namespace; the integration suite proves both the contained and the fail-closed paths.
- `anthropic_adapter.py`: a dependency-free Claude Messages API adapter for the execution kernel, with an `ANTHROPIC-ADAPTER.json` template binding every template `model_profile` to a model, effort, replay budget, retries, and price table. It maps kernel tools to closed Anthropic tool schemas, replays a bounded transcript through `adapter_state`, normalizes cache counters into canonical `input_tokens`, never persists the credential, and fails closed on refusals, `max_tokens` cuts, undeclared tools, unpriced models, or non-retryable API errors. An offline suite drives the full kernel → adapter → loopback fake API → tool path.
- Adapter protocol v2 cache telemetry: extended usage receipts with disjoint cache read/creation counters, `harness trace usage` aggregation with `UNKNOWN`/`REPORTED`/`UNAVAILABLE` observations, and evaluation-matrix coverage metrics.
- Digest-bound local verifier evidence: bounded error-and-tail previews for the model, full captured bytes under `.harness/.cache/execution-runs/<run>/outputs/`, a 16 MiB per-run evidence budget, and fail-closed resume on altered or missing evidence.
- Context-boundary routing contract: every routed pass declares `same-session` or `isolated-child` with a matching context-isolation label, transfer mode, and advisory cache observation; router fixtures R27–R29 and the portability validator reject crosswise tuples.
- Claude Code plugin surface: read-only `harness-qa` and `harness-researcher` subagents, a PreToolUse hook that refuses direct edits to canonical memory, identity, generated views, the pinned runtime, archives, and ledgers, and a SessionStart hook that reports the active run. A new portability check group validates agents, hooks, and the adapter template.
- CI now runs the launcher suite and the adapter suite, and the workflow policy fails when `ci.yml` omits any `test:*` script.
- `.gitattributes` normalizes line endings to LF so digests and packed archives match across platforms.

### Changed

- `SKILL.md` is condensed into route selection, operating boundaries, a load-by-need reference table, and verification/handoff rules; the long orchestration narrative moved into the referenced modules. Its description names the review, resume, init, and memory triggers explicitly.
- `AGENTS.md.fragment` is shorter and defers to the pinned runtime skill.
- `CONFIG.md`, `WORKFLOW.md`, `ROLE-PACKET.md`, and `EVALUATION.md` templates record the fixed primary model, context boundary, cache observation, and completion rules.

## 0.6.0 — executable graph, compiled context, and behavioral evidence

### Added

- A provider-neutral execution kernel that runs the reviewed role graph through a bounded JSONL adapter while enforcing Project/Run/runtime binding, model profiles, exact tool scopes, registered verifier argv, step/token/cost/external-call/trace budgets, child capability containment, cooperative cancellation, and deterministic single-owner execution.
- Durable human approval receipts bound to the exact project, run, agent, tool call, action, request bytes, artifact digest, idempotency key, actor, decision, and expiry; modified receipts fail closed.
- Crash-aware execution state: model calls are committed before dispatch, atomic writes recover only by exact content digest, and indeterminate command execution stops rather than replaying blindly.
- A provenance-rich context compiler with content budgets, explicit/symbol/task selection, bounded Git evidence, dirty-source-aware cache keys, trust labels, and prompt-injection quarantine.
- A closed tool-registry validator covering JSON schemas, scopes, effects, approval, output/pagination/digest limits, idempotency, and redacted telemetry.
- A full/single-owner/ablation behavioral evaluator with trials, bounded concurrency, exact argv runners, local fixtures, external-runner skip policy, and task/policy/tool/context plus latency/token/cache/cost/retry metrics.
- One shared canonical trace format with validation, timeline/inspection, secret/PII redaction and chain resealing, plus evidence-only dry-run replay.
- A reusable eight-role run-contract template (including conditional Business Analyst), Sol/Terra/Luna-style portable model profiles, deterministic protocol adapter, executable example, integration/tamper tests, and direct CLI commands.
- Release security policy, Dependabot, CodeQL, generated SPDX SBOM, package/SBOM attestations, and checksum coverage for both release assets.

### Changed

- Runtime health now recomputes every pinned source byte and rejects digest drift instead of checking only manifest syntax.
- README, skill routing, package allowlists, CI, release guidance, and provider manifests now cover executable graphs, context compilation, behavior matrices, and trace evidence.
- The executable kernel remains opt-in: quick work and hosts with stronger trusted orchestration keep the lighter labeled-pass workflow.

## 0.5.0 — bounded Graph and Loop Engineering

### Added

- An optional, run-scoped `TASK-GRAPH.json` contract for real fan-out/fan-in, bounded evaluator loops, and human-gated consequential effects. It does not replace the canonical lifecycle graph, `STATE.json`, or `MEMORY.json`.
- A dependency-free fail-closed graph validator that rejects unknown fields, fake data edges, unbounded loops, hidden cycles, unsafe paths, unordered write conflicts, and consequential actions without a human approval edge.
- A reusable centralized-diamond example, graph invariant regression suite, CLI `graph-validate` command, router fixtures, and package checks.
- A 2026 research synthesis covering centralized coordination, the sequential-work penalty, context budgets, compiled knowledge layers, prompt-injection boundaries, and optional runtime adapters.
- A conditional execution-isolation contract for concurrent writers and long-running work: exact base revision, one worktree/workspace per writer, shared-resource allocation, one integration owner, status receipts, cancellation/stall detection, and fixed iteration/time/token/cost/failure limits.
- Portable `vcs.worktree` and `agents.supervise` capabilities with sequential/interactive fallbacks. Firstmate, Treehouse, GNHF, and No-Mistakes remain optional reviewed backends rather than dependencies.
- An optional dependency-free `graph-run` ledger with atomic claim/finish receipts, Project/Run/graph binding, exact Git baseline and ancestry checks, SHA-256 artifacts, commit diff containment by `write_scope`, bounded retry/loop transitions, timeout recovery, and fail-closed resume.
- Graph runtime integration tests covering real concurrent claims, human-gated fan-out, isolated worker commits, scope violations, artifact drift, stale recovery, and graph-digest tampering; stricter graph fixtures now cover safe artifact IDs, bounded lists, sound `join=any` inputs, and idempotency binding.
- A provider-neutral Loop Engineering contract and validator for turn, goal, scheduled, and proactive levels: trigger/dedupe/overlap rules, reproducible baseline and excluded scope, deterministic-first verification, fixed run/iteration/time/token/cost/external-call budgets, separate usage evidence, rollback binding, architecture/consequential human gates, and safe one-iteration fallbacks when supervision is unavailable.
- Loop-contract regression fixtures, a bounded performance example, current primary-source guidance for Codex/Claude long-running work, and explicit separation between the supervisor envelope, task graph, graph receipt ledger, lifecycle state, and durable memory.
- An optional dependency-free `loop-run` supervisor ledger with immutable contract/Project/Run binding, scheduled-delivery dedupe and queue-one overlap, one ephemeral iteration lease, SHA-256 evidence and event receipts, host-reported usage stops, accepted Git lineage and write-scope containment, pause/cancel, and exact timeout recovery.
- Loop runtime integration tests covering concurrent claims, token secrecy, verifier/best requirements, evidence rotation, scheduled runs, zero resource ceilings, no-progress termination, scoped commits, dirty baselines, and event-chain tampering.
- A shared bounded JSON loader for graph and loop control files, including duplicate-key rejection, link/hardlink refusal, descriptor identity checks, and size-capped reads. Malformed nested graph values now return validation errors instead of crashing.

### Changed

- Planner/Architect now performs Graph Engineering only when the work shape warrants it; it is not another mandatory agent. Strictly sequential and quick work remain single-owner by default.
- Task graphs with `max_parallel > 1` now require `provider-isolated` or `git-worktree` execution and an exact base commit; context isolation alone no longer qualifies concurrent writers as safe.
- Knowledge graphs remain a separate product decision for measured multi-hop, temporal, entity-resolution, and provenance needs; Harness does not create a duplicate generic `KNOWLEDGE.md`.
- Loop contracts now carry trusted verifier `command_id` values instead of executable argv. Backends must resolve IDs through reviewed read-only capability configuration and reject unknown IDs at execution time.
- GitHub Actions now use least-privilege tokens, immutable full-SHA action pins, non-persisted checkout credentials, package verification on both CI platforms, and a regression-tested fail-closed policy for expected memory-eval skips.

## 0.4.1 — portable release smoke install

### Fixed

- The Linux release job now resolves the packed archive to an absolute file path and invokes the installed launcher through Node directly, avoiding platform-specific npm bin-symlink permission and relative-package-spec behavior.

## 0.4.0 — release-ready package and reusable examples

### Added

- A tag-driven GitHub Release workflow that validates the deterministic core, verifies the exact npm package contents, smoke-installs the archive, and publishes the `.tgz` with `SHA256SUMS`.
- A fail-closed package gate that synchronizes npm, Codex, Claude, and Gemini versions; requires runtime, adapter, brand, and example files; rejects private or build-only files; and caps accidental package growth.
- Four copy-paste examples covering a quick bug fix, a full product feature, cross-model handoff, and read-only production review.
- A maintainer release checklist that keeps tagging deliberate and leaves npm-registry publication opt-in.

### Changed

- The npm archive now includes the README brand assets and examples so the packaged documentation is complete offline.

## 0.3.1 — concurrency and initialization hardening

Projects pinning the bundled runtime should re-run `upgrade_project.py --dry-run` to pick up this version.

### Fixed

- **Lost updates under concurrent readers (Windows):** `atomic_replace`/`atomic_delete` failed with `IO_ERROR [WinError 5]` when a rename raced a reader holding the target open. Both now retry transient share violations (WinError 5/32/33) with bounded backoff; atomicity is unchanged.
- **First-run initialization crash:** the writer-lock bootstrap validated `.harness` with a strict resolve before creating it, so every fresh project failed with `[WinError 2]`. Directory creation now precedes containment validation.
- **Fallback lock aliasing:** fallback writer locks keyed by unresolved paths let one file reached through different aliases (8.3 short names, subst drives, case variants, symlinks) acquire two independent locks. Lock keys are canonicalized via `realpath`, proven against both 8.3 aliases on NTFS and symlink aliases on Linux.
- **Unopenable lock files burned the contention timeout:** ACL/read-only lock files now fail fast as `LOCK_UNAVAILABLE`; byte-range contention keeps its bounded wait.
- **Memory eval harness:** M37 crashed on a missing `scripts["init"]` entry.
- **Approval/commit races:** migration now parses, archives, and CAS-checks one bounded byte snapshot; upgrade verifies the moved runtime against the approved exact snapshot before installing; initialization rollback also binds the exact generated runtime manifest.
- **Rollback recovery:** lifecycle operations hold one project writer lock through recovery. A changed failed runtime is preserved under `runtime-recovery` and the prior reviewed runtime is restored when safe; partial recovery reports `ROLLBACK_FAILED` with exact paths.
- **Wrong-repository recall:** recall now fails closed on Git root/remote/logical-scope mismatch instead of returning memory before write-time identity validation.
- **Canonical audit truth:** record, identity, tombstone, and transaction timestamps reject future skew; normal transaction IDs are recomputed; history links require reciprocal, same-tuple, acyclic relationships; tombstone scope must match its ID.
- **Derived-view dead end:** generated Markdown is a deterministic bounded projection with omission counts and a full-row digest, and `export-cache` rerenders the new revision so validation stays current.
- **Injection/secret bypasses:** expanded token-prefix and instruction/exfiltration heuristics; documentation now explicitly treats every recalled value as untrusted data after filtering.

### Added

- A conditional Business Analyst / requirements pass for unclear outcomes, actors, scope, business rules, stakeholder conflicts, and acceptance behavior. Quick work folds the check into PM; implementation-ready work skips it; no new state or human gate was added.
- A compact requirement baseline in `WORKFLOW.md`, BA-aware role packets and router fixtures, plus the optional `requirements.spec` capability. Existing repository conventions win; OpenSpec and GitHub Spec Kit are optional backends, never hard dependencies or automatic installs.
- An optional source-grounded `PROJECT-MAP.md` for complex-repository topology, domain vocabulary, module ownership, important flows, and external boundaries. `MEMORY.json` remains authority, `CONTEXT.md` remains generated, and no duplicate generic `KNOWLEDGE.md` is introduced.
- Provider-neutral adaptive model routing with `reasoning`, `balanced`, and `fast` profiles; OpenAI GPT-5.6 examples map to Sol, Terra, and Luna. User pins win, cross-model context is bounded, actual model/effort is recorded, and unavailable selection falls back truthfully without creating a false independent-QA claim.
- Local oracles for memory evals M39 (identity-rebind and approval binding against git fingerprints, cross-project replay refusal), M40 (TTL/time/source-size/adapter-results/manifest bounds), and M41 (forget-restore truth, successor IDs, semantic-deletion honesty) — the eval matrix is now green on everything testable without a target model.
- `race_tests.py`: permanent two-process regression suite — contention against a held lock, patient commit exactly-once, crash-orphan recovery without manual cleanup, concurrent writer storm with torn-read detection, path-alias convergence, permission-denied lock open, identity/digest binding (input byte flip, Project ID flip, foreign root commit), exact run ownership including close-run idempotency and cross-run leak prevention, recall budget ceilings. Validated on Windows/NTFS and real Linux kernels (WSL2) at both privilege levels.
- `.github/workflows/ci.yml`: release gate running portability validation, the race suite, and memory evals on Ubuntu and Windows; eval failures are tolerated only for the not-yet-wired external-model oracles (M05/M06/M28/M31).
- Python 3.12 is now the declared deterministic-core minimum so Windows junction checks are consistent across providers.

### Known-red by design

- Memory evals M05/M06/M28/M31 require a live target model; M34 requires a POSIX filesystem for symlink coverage.
