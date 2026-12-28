# Plan and traceability

Find the specification, actual instance and configuration, integration
contract and existing tests. Keep the project's requirement and path IDs.
An observation derived from the DUT alone is characterization. Seek a
separate basis before treating it as the expected behavior.

## Keep three linked records

Use the project's test plan or a small table. Many cases may protect one
requirement and a single case can protect several. Do not require a new schema.

| Record | Include | Example |
| --- | --- | --- |
| Obligation | ID, source, configuration, trigger, permitted behavior, observation and deadline | PKT-7, one registered byte, hold the final beat throughout backpressure and deliver once |
| Case | ID, real parameter and stimulus selection, assumptions, oracle, trigger evidence, end conditions | tail_stall, byte 0x5A with last, two stalled edges then one acceptance, observe two more edges |
| Evidence | Case, actual inputs and checker revision, seed, run ID, location, hit, comparison and gaps | Leave actual results empty until matched to evidence |

Split broad promises by failure mechanism. Prioritize irreversible actions,
unsafe recovery, loss, corruption, silent rounding or duplicated work. Ask
which two behaviors a test can actually distinguish. For ambiguous reset
semantics, show how an accepted pending transaction would differ under drain,
cancellation or replay. Keep unaffected checks usable while that choice is open.

## Select cases

- Start with a short directed sequence that distinguishes legal behavior
  from the suspected fault. Add constrained random sequences for interactions
  and vary relative phase, legal stalls, reset and occupancy where relevant.
  Record the generator and external input versions as well as effective seeds.
- Choose actual overrides, legal minima and maxima, bypass, single-entry,
  odd widths, partial groups, wrap points and interacting options where
  they change behavior. Mark illegal, unsupported and unspecified inputs
  separately. Avoid assuming every combination is legal or required.
- Include a discriminating positive and negative control. An intentionally
  invalid design configuration must be rejected for the intended reason at
  the intended stage. A deliberate checker test alters a known observation
  in an isolated fixture and must expose that specific error. Do not change
  production RTL or retrospectively accept arbitrary failures.
- Define expected work, observation window, drain rules and bounds before
  execution. State whether a bound belongs to the design, environment or
  test harness. A legal idle test needs a measured interval and active checks.

A useful next case addresses a specific uncovered condition. For example,
if valid stalls and final beats were seen separately, drive a final beat
into a prolonged stall and then restore service. Extra unrelated seeds
cannot substitute for observing that intersection.
