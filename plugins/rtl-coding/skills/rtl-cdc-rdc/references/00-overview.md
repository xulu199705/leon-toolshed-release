# Scope and evidence

A crossing decision starts with what must be observed at the consumer. Keep
signal sampling, event delivery and transaction recovery distinct. A receiver
can sample a stable level correctly and still miss a required event.

- Use the actual top, parameters, file list, modes, constraints and relevant
  project rules. For a snippet, work from the stated conditions. Mark assumptions.
- Inspect the implementation behind a wrapper where available. For a black box,
  require its interface guarantees and evidence of applicable configuration.
- Reuse an existing verified project block when its contract fits. If the
  target platform requires specific resources, honor that requirement. Missing
  libraries leave an evidence gap. Do not substitute an unauthorized implementation.
- Choose reset timing, polarity and synchronizer depth from actual requirements.
  State the reliability target, clock ranges and allowed latency when relevant.
  Avoid fixed technology assumptions or a universal synchronization depth.

## Status per path and scenario

| Status | Meaning |
| --- | --- |
| `PASS` | Matching evidence covers the stated check and satisfies its criteria |
| `FAIL` | A demonstrated violation or reachable counterexample contradicts a requirement |
| `OPEN` | Missing, incomplete, incompatible or inconclusive evidence, including a failed tool run |
| `WAIVED` | An approved exception with scope, rationale and review conditions |
| `N/A` | The check does not apply, with a stated reason |

Keep failures and coverage gaps visible even when both affect one interface.
A waiver applies only to its stated finding. If a counterexample depends on an
unconfirmed operating mode, report the conditional risk and keep applicability
`OPEN` until reachability is established. Distinguish a conclusion about an abstract design from one about a
particular built implementation.
