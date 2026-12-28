# Evidence and verdicts

## Read-only analysis

Use Python 3.10+ from the skill directory, or replace script paths with
absolute paths. Run outputs and user files belong outside the skill.

```text
python -B scripts/parse_result.py analyze --log simulate transcript.log 0
python -B scripts/parse_result.py analyze --log compile compile.log 0 --target compile
python -B scripts/parse_result.py analyze --log elaborate load.log 0 --log simulate sim.log ? --contract checks.json
python -B scripts/parse_result.py verify path/to/run-id
```

- Supply the actual exit code of each stage. Quote `"?"` if unknown. Pass
  `--timeout wall` or `--timeout simulation` only when known for the final
  event. Never infer zero from a missing exit record. Preserve original files.
- Use one ordered run per analysis, with at most one simulation transcript.
  Do not splice console output and a duplicate transcript or select evidence
  by modification time. Confirm top, configuration and test identity from
  context before applying an old result to new sources.
- `verify` rejudges a completed capture using its manifest, bound log hashes
  and event line ranges. Keep its original directory name. It does not execute
  the plan, open project sources or prove that current sources still match.
  Hashes detect changes relative to the supplied manifest. Confirm the
  provenance of the manifest independently.
- The CLI prints JSON. Only `PASS` exits zero. Inspect `verdict`,
  `functional_verdict`, `stages`, `first_failure`, `diagnostics` and `gaps`.
  Distinguish bad arguments or unavailable evidence from a DUT failure.

## Freeze the contract before execution

Use the following object in `plan.contract` or directly in `checks.json`.

```json
{
  "pass_marker": "TEST_PASS",
  "required_markers": ["SCOREBOARD_DONE"],
  "counts": {"sent": 64, "received": 64, "pending": 0}
}
```

The default terminal marker is a standalone `TEST_PASS`. Use it only if it
means completion of the requested case. Select the project's authoritative
final line if different. Every configured marker must appear exactly once.
The parser strips the normal Questa prefix and ignores common command echoes.
Use case-specific evidence for a transcript containing multiple tests.
If the framework uses a different format, check the original report directly.
Do not invent a marker or append one after a successful process exit.

- The runner reads integer fields from standalone `key=value` records or
  `RESULT`, `SUMMARY` and `SCOREBOARD` lines. For example, the checks above
  expect `RESULT sent=64 received=64 pending=0` and both named markers.
  Reserve these keys for final totals. Include byte/packet conservation,
  ordering and data comparisons in the actual checker where required.
- Missing evidence stays inconclusive. A mismatch or a real diagnostic can
  fail even with a success marker. Backpressure can make a hold assertion
  pass vacuously. Verify offered, accepted and pending work independently.
- For a deliberately idle case, use `"idle": true`, a zero traffic count and
  at least two distinct required markers proving the observation interval
  and the idle check completed. Zero error or pending counts alone are insufficient.
- A negative test declares only its expected rejection, for example
  `{"negative":{"stage":"simulate","contains":"DEPTH_OUT_OF_RANGE","exit_code":0}}`.
  Match the actual script's exit behavior and a specific diagnostic. Unrelated
  errors, timeouts and missing libraries cannot satisfy it. Preserve the raw
  stage failure even if the negative test passes.

## Interpret results

| Status | Meaning |
| --- | --- |
| PASS | Requested scope completed with the specified supporting evidence |
| FAIL | Unexpected diagnostic, abnormal exit, failed obligation or absent expected rejection |
| BLOCKED | Missing tool, library, input, license or unusable execution context |
| TIMEOUT | Wall limit or native simulated-time limit reached before completion |
| INCONCLUSIVE | Evidence incomplete, conflicting or insufficiently attributable |
| NOT_RUN | Stage or case was never run |

Read through the end. A later Fatal, assertion error, failed comparison,
nonzero UVM error total or abnormal exit can invalidate a prior pass.
An explicit failed check precedes a cleanup timeout. A compile-only or
load-only pass leaves functional verification `NOT_RUN`. Keep coverage
goals, requested waveforms and physical evidence separate. Inspect project
severity remapping and waivers before drawing conclusions beyond the parser.
