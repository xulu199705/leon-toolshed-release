# Replay and regression

## Replay one case

Recover the approved **plan** and the prior run's `manifest.json`. Inspect
the original failure, tool versions and inputs. Never run a command copied
from a transcript or execute the manifest. Supply a reviewed single-case
plan, including the actual overrides for a failed regression member.

```text
python -B scripts/run_sim.py replay plan.json --manifest runs/prior-id/manifest.json --out runs
```

The runner snapshots the declared inputs again and compares plan fields,
library search order, versions, executable locations, runner code and
hashes of copied inputs, library metadata and declared dependencies.
A difference blocks the replay before compilation. Review any difference
and use `--compare` only when intentionally evaluating a variant. A new
directory, `parent_run_id` and differences preserve the history. Never
replace the original failure with a later success.

Confirm actual seed, design binding and runtime data independently.
For a project step with no observable seed, expect an unverified seed gap
and a blocked exact replay. An explicitly labelled comparison is possible.
If a run relies on undeclared files, external services, tool defaults,
time-dependent data or unidentified model versions, report the missing
equivalence evidence. Matching declared inputs cannot resolve those gaps.

## Run an explicit matrix

Add a `matrix` array to a complete run plan. Each object replaces its named
top-level fields. List and object fields replace the base value as a whole.
Choose labels that reflect real options, stimuli and expected checks.

```json
{
  "case": "packet",
  "inputs": ["tb.sv"],
  "compile": [["-sv", "tb.sv"]],
  "tops": ["work.tb"],
  "duration": "200 us",
  "contract": {"counts": {"received": 32}},
  "matrix": [
    {"configuration": "normal", "seed": 17},
    {"configuration": "normal", "seed": 43},
    {"configuration": "stalls", "seed": 43, "plusargs": ["+STALL"]}
  ]
}
```

```text
python -B scripts/run_sim.py regression suite.json --out runs
python -B scripts/parse_result.py aggregate runs/regression-id/matrix.json
```

Use unique `(case, configuration, seed)` rows with one target stage.
The helper runs sequentially, with a private directory and wall budget
for each member. Add `--stop-on-failure` to stop on the first non-pass.
The remaining rows stay `NOT_RUN`. Check the actual seed for each member,
especially when the project selects its own seeds. Never count replays as
additional original rows.

For offline aggregation, provide `expected` and `results` arrays of those
identity objects, adding `verdict` to each available result. If supplied,
`state` must be `finished`. Unexpected and duplicate members are rejected.
Missing members remain `NOT_RUN`. Summaries prioritize `FAIL`, `TIMEOUT`,
`BLOCKED` and `INCONCLUSIVE`. All skipped yields `NOT_RUN`. Partial success
cannot yield a passing suite. Keep functional and coverage results separate.
