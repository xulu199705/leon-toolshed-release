# Review and sign-off

## Reconcile evidence

1. Match the top, configuration, parameters, operating modes, constraints,
   build revision and analysis stage. Identify black boxes, excluded paths,
   undefined clocks, unsupported structures and unavailable reset scenarios.
2. Check that the intended analysis ran to completion and that the requested
   report exists, is readable and covers the same design. A script, successful
   exit, empty report or zero new warnings cannot establish a pass.
3. Compare the inventory with the reported directions, endpoints and scenarios.
   Inspect existing and new findings as well as waived or suppressed entries.
   Prefer correcting the underlying defect. Verify approval, rationale,
   applicability and review triggers before accepting a waiver.
4. Separate demonstrated behavior, structural evidence, reset safety and
   physical timing. Revisit evidence after any relevant input changes.

## Communicate the decision

Lead with high-impact issues. Cite path ID, location, trigger, consequence,
evidence and a concrete remedy. For a short review a single sentence per
finding can suffice. Keep confirmed defects visible alongside unknowns.

| Path and scenario | Functional | CDC | RDC | Implementation timing | Evidence or next check |
| --- | --- | --- | --- | --- | --- |
| Event A, source restart | FAIL | OPEN | FAIL | OPEN | A reset-induced toggle is consumed as a new command in the supplied trace |

Use the status definitions in [00](00-overview.md#status-per-path-and-scenario).
The row illustrates the format. Derive all actual entries from the current task.
When only structural CDC evidence exists, state its scope and leave unverified
RDC, behavior or timing checks open. Do not declare global sign-off while
relevant gaps or unresolved violations remain.
