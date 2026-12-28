---
name: rtl-verification
description: >-
  Plan functional RTL verification, build or review self-checking Verilog
  and SystemVerilog testbenches, stimulus, independent reference models,
  scoreboards and assertions, or assess coverage against requirements.
  For running an existing test or judging a transcript use rtl-sim.
metadata:
  version: "1.0.0"
---

# RTL functional verification

Use the user's language. Start from the observable requirement and a concrete
way the test could miss a violation. Reuse the project's testbench, framework,
models and IDs. Keep the requested simulator, design and language modes.
A plan, review or assessment is read-only. A testbench request does not grant
permission to change the DUT, weaken checks, run tools or replace vendor models.

## Choose the mode

| Mode | Work | Return |
| --- | --- | --- |
| Plan | Derive legal stimuli, an independent oracle and evidence needed to discriminate each risk | Prioritized requirement-to-case matrix, limits and unresolved decisions |
| Generate | Implement only the requested tests, checkers or model in the existing flow | Usable sources, dependencies, configuration, invocation, expected result and a fault control |
| Review | Trace a check backwards to what can trigger and falsify it | Location, shortest false pass or false alarm, cause, proposed correction and remaining gaps |
| Assess | Join the original obligations to matching evidence, including failed and missing runs | Hit, checked and satisfied sets, violations, exclusions and the smallest useful follow-up |

For a combined request, keep a single matrix through planning, generation,
authorized execution and assessment. Separate planned, implemented, exercised
and demonstrated behavior. Never infer a pass from a test name or a clean build.

## Reference index and loading rules

Read the matching topics relative to this file. For a new self-checking bench
combine 01–03 and the applicable completion rules in 04. A focused review
can start directly with the affected monitor or evidence.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 01 | [Plan and traceability](references/01-plan.md) | Scope, risk, boundary configurations, selection, negative tests |
| 02 | [Stimulus and sampling](references/02-stimulus-and-sampling.md) | Targeted sequences, reset, clocks, races, progress |
| 03 | [Independent checks](references/03-models-and-checkers.md) | Predictors, ordering, transformations, assertions, fault controls |
| 04 | [Coverage and evidence](references/04-coverage-and-results.md) | Completion, coverage holes, simulation contracts and result attribution |

For a compatible registered, ordered stream, adapt the optional
[SystemVerilog monitor](assets/ordered_stream_checker.sv) under the conditions
in 03. Copy into the project's verification fileset only when useful and in
scope. Never put verification assets in the synthesis fileset.

## Coordinate with the other skills

Resolve sibling paths from this file, otherwise use the registered skill
if available. Consult a companion only for the affected obligation. Reuse
work already done, without routing back or changing the user's scope.
When standalone, use the supplied contracts and state any missing evidence.

- `../rtl-microarchitecture/SKILL.md` supplies precise cycle bounds, admission,
  outstanding work, conserved units and recovery. Test the limiting trace.
- `../rtl-fixed-point/SKILL.md` supplies signed formats, quantization points,
  independent raw-code vectors and numerical tolerance. Check flags separately.
- `../rtl-registers/SKILL.md` supplies decode, byte lanes, atomicity, snapshots,
  commit events and collision rules. Check effects as well as responses.
- `../rtl-coding-style/SKILL.md` supplies language and interface constraints,
  parameter limits and assertion conventions for relevant code.
- `../rtl-cdc-rdc/SKILL.md` supplies domains, path IDs, unilateral resets and
  restart requirements. Functional tests alone cannot close CDC or RDC.
- `../rtl-xilinx-fpga/SKILL.md` supplies actual IP settings, models and libraries
  on vendor paths. Keep physical evidence separate from behavioral results.
- `../rtl-sim/SKILL.md` owns log verdicts, authorized execution, debugging,
  regression and replay. Send actual selections and checks. Preserve returned
  run IDs and verdicts. A verification gap can remain after a passing run.

## Deliver

Lead with the requested artifact or finding. Give a reproducible scenario,
expected observations at named events, evidence or untested conditions, and
any limitations of the checker. Distinguish a design violation from a bad
stimulus, model, harness, unsupported assumption or unavailable tool.
