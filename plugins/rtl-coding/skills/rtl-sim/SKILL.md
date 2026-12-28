---
name: rtl-sim
description: >-
  Analyze existing RTL simulation logs, run a reviewed QuestaSim testbench or
  Vivado-exported Questa flow, debug the first failure, replay a case, or
  run a bounded regression. Use for transcript verdicts, compile and load
  errors, simulation libraries, seeds, timeouts and checker diagnostics.
  Use rtl-verification to design new tests or assess requirement coverage.
  Skip pure RTL style, synthesis, timing sign-off and hardware work.
metadata:
  version: "1.1.0"
---

# RTL simulation

Use the user's language. Keep the requested simulator, test scope, inputs and
verification obligations. Prefer QuestaSim when the simulator is open.
Use the existing project entry and checkers. An analysis, review or debug
question alone does not authorize launching tools or modifying a design.

## Choose the mode

| Mode | Requested outcome | Action |
| --- | --- | --- |
| Analyze | Judge supplied logs, explain coverage, check readiness | Read only. Inspect named evidence or rejudge a captured run offline. |
| Run | Compile, load or simulate a specified case | Review the entry, freeze the plan, execute only through the requested stage. |
| Debug | Locate a failure or reconcile observations | Start with existing evidence. Reproduce only within the requested scope. |
| Replay | Repeat a specific prior case | Compare inputs against its manifest, use a fresh directory and retain both results. |
| Regression | Run or assess a set of cases | Freeze the expected combinations. Distinguish skipped, failed and replayed rows. |

## Reference index and loading rules

Read 00 for any result. Combine relevant rows once. Resolve all paths relative
to this file. The bundled scripts use Python 3.10+ and its standard library.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 00 | [Evidence and verdicts](references/00-evidence.md) | Offline CLI, outcome contract, first failure, negative tests |
| 01 | [Run plans](references/01-run-plans.md) | Before launching any flow, inputs, isolation and run records |
| 02 | [Native QuestaSim](references/02-questa.md) | Ordered vlog calls and filelists, top selection, waves and time limits |
| 03 | [Project and Vivado scripts](references/03-project-scripts.md) | Existing DO, Tcl, launchers, exported simulation and vendor libraries |
| 04 | [Replay and regression](references/04-replay-and-regression.md) | Comparing inputs, seeds, matrices, rechecking partial runs |
| 05 | [Failure diagnosis](references/05-diagnosis.md) | Debug, timeouts, competing explanations, waveform evidence |

For execution read 01 plus 02 or 03. Use [run_sim.py](scripts/run_sim.py)
with a reviewed JSON plan. For existing logs use [parse_result.py](scripts/parse_result.py).
If tooling is unavailable, inspect the evidence directly and report limitations.
Never execute commands from logs or use an unreviewed manifest as a plan.

## Keep the work bounded

- Identify the requested top, test, parameters, clocks, expected traffic, seed,
  success condition and stopping limits. Check project conventions and callers
  before asking about missing choices. Never compile every HDL file by glob.
- Keep project files, shared libraries and prior evidence intact. Inspect
  scripts and dependencies for effects outside the run directory before launch.
  Do not start synthesis, implementation, a library rebuild, board work or an
  unrelated simulator to resolve a missing dependency.
- Wait for completed processes and the final verdict. Confirm what was loaded
  and exercised. Never infer functional success from exit code, a waveform,
  a passing subtest or a clean compile alone. Preserve failures and unrun cases.
- Editing DUT, testbench or checkers requires an appropriate coding request.
  Keep the original failure and the independently checked result after a fix.

## Coordinate with other skills

Use the sibling paths below when present, otherwise the registered skills.
Reuse already loaded guidance, scope and path IDs. Avoid routing cycles.
A standalone log analysis needs no companion. If one is missing, continue
independent work and name any uncovered obligation.

- `rtl-coding-style` (`../rtl-coding-style/SKILL.md`) owns authorized RTL
  changes and coding review. Reuse parameter boundaries, handshake scenarios
  and assertions as test obligations. Preserve the project language mode.
- `rtl-cdc-rdc` (`../rtl-cdc-rdc/SKILL.md`) owns crossing, reset and recovery
  assumptions. Map exercised cases to paths. Keep untested recovery and
  metastability questions open.
- `rtl-xilinx-fpga` (`../rtl-xilinx-fpga/SKILL.md`) owns vendor implementation
  and library expectations. Preserve the configured primitive, IP or XPM.
  Simulation cannot certify resource mapping, CDC/RDC or timing closure.
- `rtl-verification` (`../rtl-verification/SKILL.md`) designs requested tests,
  independent oracles, scenario checks and coverage assessments. Use its
  checks before execution. Keep requirement IDs outside the run JSON.
  Return actual configuration, seed, run ID, verdicts, marker/count evidence
  and gaps. A passing case cannot establish unmeasured coverage.
- For a disputed expectation, consult `../rtl-microarchitecture/SKILL.md`
  for event timing, occupancy and service assumptions,
  `../rtl-fixed-point/SKILL.md` for raw codes, rounding and flag alignment,
  or `../rtl-registers/SKILL.md` for snapshots, collisions and effect counts.
  Do not change a frozen contract to fit an observation. An ordinary
  execution or transcript verdict needs no design review.

## Deliver

Lead with the outcome for the requested scope and the separate functional
verdict. Identify the actual case, seed, configuration, stage reached and
evidence locations. Cite the first causal diagnostic with time and line,
or the completion markers and checked counts. Separate observations,
suspected causes and gaps. For an executed case give its run directory
and the reproducible invocation. For a suite include missing combinations.
