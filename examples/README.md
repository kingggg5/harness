# Examples

Each file is an executable fixture checked by the portability gate; the command beside it runs the contract it exercises.

| Fixture | Command |
|---|---|
| `graph-engineering-feature.json` | `harness graph-validate --graph examples/graph-engineering-feature.json` |
| `loop-engineering-performance.json` | `harness loop-validate --contract examples/loop-engineering-performance.json` |
| `performance-baseline.json`, `performance-current.json`, `performance-budget.json` | `harness perf-check --baseline examples/performance-baseline.json --current examples/performance-current.json --budget examples/performance-budget.json` |
| `jev-snapshot.json` | `harness turn-build --snapshot examples/jev-snapshot.json --query "<question>"` |
| `jev-route-cost.json` | `harness route-cost --input examples/jev-route-cost.json` |
