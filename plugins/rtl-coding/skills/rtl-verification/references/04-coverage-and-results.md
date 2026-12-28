# Coverage and evidence

## Decide completion before generating the test

Complete all expected stimuli, final input and output checks, allowed drain
or cancellation, tail observation, assertion and scoreboard summaries.
Print a success marker only after those checks. Keep time limits independent.
An isolated monitor without an end check can silently miss a lost last item.

Preserve the existing framework's authoritative results. When integrating
with rtl-sim use its run-plan and verdict rules if available. The following
is a **contract fragment** for the directed one-byte example. It is usable
as a standalone offline checks file, or as the value of `contract`.

```json
{
  "required_markers": ["TAIL_STALL_SEEN", "SCOREBOARD_DONE"],
  "counts": {"sent": 1, "received": 1, "pending": 0, "mismatches": 0}
}
```

A successful execution of that case must actually observe the stall, check
the held beat through recovery, drain, observe the tail and emit once each

```text
TAIL_STALL_SEEN
SCOREBOARD_DONE
RESULT sent=1 received=1 pending=0 mismatches=0
TEST_PASS
```

Under a normal exit with otherwise consistent simulation evidence, omitting
the first marker leaves the scenario unconfirmed. A mismatched total or
a subsequent fatal error fails the run. Never append missing evidence.
Use a different contract when a different outcome is due.

For an intentional idle test use `idle: true`, a zero traffic count and two
distinct required markers for the measured interval and completed idle check.
For a rejection test use only `negative` with exact `stage`, `contains` and
`exit_code`. Preserve its raw error. A missing library is not a successful
parameter rejection. An injected failure to validate the checker should
normally remain a failed simulation with the expected first diagnostic.

## Handoff and assess

Give the executor the real source order, top, parameters, plusargs or selected
test, dependencies, seed, simulation and wall limits and checks. In rtl-sim
`case` and `configuration` are labels. Matrix overrides replace whole fields
including the entire contract. Do not embed requirement or coverage keys in
that JSON. Keep their many-to-many links separately, in the project's plan.

1. Start from the expected set. Match case, effective configuration, seed,
   source/model/checker revisions and the specific run ID. Separate stale,
   duplicate, missing, blocked, timed out and unstarted rows. Keep the
   original failure and each replay. Record the executor's `verdict` and
   `functional_verdict` unchanged. A successful compile leaves functionality
   untested.
2. Record which legal stimuli actually arrived, which assertion antecedents
   fired, which comparisons ran, their outcome and source location. Separate
   these from code coverage and from the coverage of requirement scenarios.
   Label unobservable, disabled, unreachable and waived goals with reasons.
   Apply exclusions only to approved scope. Preserve the original denominator.
3. For each requirement report confirmed behavior within tested conditions,
   demonstrated violation or open evidence. A testbench failure can invalidate
   a run without proving a DUT defect. Prioritize the first discriminating
   follow-up for an uncovered interaction.

Example with two configurations and two seeds each, one planned goal per row

| Configuration / seed | Evidence | Goal |
| --- | --- | --- |
| A / 17 | Current, clean, stalled tail checked | Met |
| A / 19 | Current, no final stall | Not reached |
| B / 17 | Old configuration, high code coverage | Not attributable |
| B / 19 | None | Missing |

Two of four rows have matching evidence. Only one of four exercised and
checked the target. If a checked row fails, keep it in the checked numerator
and report the violation separately. Do not convert coverage into correctness.
