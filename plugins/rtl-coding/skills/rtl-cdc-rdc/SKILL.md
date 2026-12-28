---
name: rtl-cdc-rdc
description: >-
  Analyze, generate, review, or refactor RTL clock domain crossings (CDC) and
  reset domain crossings (RDC). Use for asynchronous inputs, cross-clock events
  or data, synchronizers, async FIFOs, protocol bridges, clock switching or
  stoppage, asynchronous reset release, independent resets even on one clock,
  restart sequencing, and crossing constraints, reports or waivers. Skip pure
  formatting and ordinary single-domain logic with consistent reset.
metadata:
  version: "1.3.0"
---

# RTL clock and reset domain crossings

Trace what the consumer can observe in each reachable mode. Share the path inventory
between CDC and RDC. Give each a separate conclusion. Use the user's language.

## Choose the mode

| Mode | Request | Deliver |
| --- | --- | --- |
| [Analyze](#analyze) | Map domains, explain a risk, choose an architecture | Read-only inventory, assumptions, choices and gaps |
| [Generate](#generate) | Design a crossing or implement new behavior | Requested design or RTL, operating limits and checks |
| [Review](#review) | Evaluate existing RTL, constraints, evidence or a diff | Read-only findings by impact and coverage |
| [Refactor](#refactor) | Restructure existing logic without changing behavior | Scoped change with comparison to the baseline |

Honor the scope of the request. For a review with authorized fixes, review first.
Distinguish fixes that change behavior from refactoring. Keep analysis and review
read-only. Do not extend a narrow naming, formatting or width task into sign-off.

## Coordinate with RTL coding style

For writing or modifying RTL, or a combined style review, use `rtl-coding-style`
if available. Read its `SKILL.md` and relevant references once. Check the sibling
`../rtl-coding-style/SKILL.md` relative to **this file** first, then a registered
skill of that name. If it already routed here, reuse the selected rules. Never
call back recursively or change the user's mode. A crossing-only analysis or
report review needs no style pass.

This skill owns transfer semantics, reset interaction and evidence. The style
skill owns coding conventions. Honor explicit project and interface requirements.
If the companion is absent, continue with local conventions and identify any
requested style coverage that is missing. No companion is required to run.

## Coordinate with rtl-xilinx-fpga

First establish the transfer and recovery contract using 00–02 and applicable
topics below. When the task or project identifies a Xilinx implementation,
XPM, XDC or Vivado evidence, use `rtl-xilinx-fpga` to check candidate support,
parameter limits, reset sequencing, constraints and report coverage before
selecting a solution or declaring a finding resolved. Read the sibling
`../rtl-xilinx-fpga/SKILL.md` relative to this file or the registered skill.

Keep one set of path IDs, the original mode and a single report. Reuse prior
work without routing back. A confirmed vendor restriction can disqualify a
generic candidate. If the companion is missing, continue generic analysis,
honor known project restrictions and identify unverified implementation
conditions. Do not assume a vendor for a generic crossing question.

## Apply the path contract

For the affected path only, share domain IDs, acceptance and recovery
conditions with the relevant sibling below. Resolve relative to this file
or use the registered name. Reuse prior work without recursion. If absent,
continue with the project contract and name remaining uncertainties.

- `../rtl-microarchitecture/SKILL.md` can bound arrivals, stalled service,
  in-flight capacity and control dependencies across a bridge. Check those
  bounds against actual CDC, reset and flag delays here.
- `../rtl-registers/SKILL.md` defines snapshots, command commits, interrupts
  and when software may assume configuration has taken effect. Check both
  sides of unilateral reset before allowing a retry.
- `../rtl-fixed-point/SKILL.md` is relevant when a coefficient, scale or
  flag must stay coherent with a particular sample. Transfer a consistent
  group. Ordinary multi-bit crossings need no numerical analysis.
- `../rtl-verification/SKILL.md` can turn the requested path scenarios into
  stimuli, independent recovery checks and coverage goals. Keep the original
  mode and separate functional observations from CDC/RDC evidence.

## Coordinate with rtl-sim

For simulation evidence or an authorized run, use `../rtl-sim/SKILL.md`
relative to this file or the registered `rtl-sim` skill if available. Reuse
the current analysis without routing back. Keep Analyze and Review read-only.
A verification plan alone never starts a simulation.

Map each run ID to the paths and conditions actually exercised, including
clock ratios or stoppage, independent resets, in-flight transfers and recovery
as applicable. Report untested scenarios. Functional simulation cannot prove
metastability safety or close CDC or RDC sign-off.

## Reference index and loading rules

Resolve paths relative to this file. Start with **00–02**. Before selecting or
assessing a solution, read the applicable rows below, including return paths.
Combine rows once. Add topics when a newly traced dependency needs them.

| ID | Reference | When to read |
| --- | --- | --- |
| 00 | [Scope and evidence](references/00-overview.md) | Every crossing task |
| 01 | [Clocks and resets](references/01-clock-and-reset-domains.md) | Endpoints, operating modes, clocks and reset roots |
| 02 | [Path inventory](references/02-crossing-classification.md) | Transfer contracts, grouping and structure selection |
| 03 | [Single-bit synchronizers](references/03-single-bit-synchronizers.md) | Levels, independent bits, fanout and reconvergence |
| 04 | [Pulse and event crossings](references/04-pulse-and-event-crossings.md) | Event rates, pulse capture and toggles |
| 05 | [Handshakes and bundled data](references/05-handshake-and-data-crossings.md) | Acknowledgements, commands, coherent words, return data |
| 06 | [Gray code](references/06-gray-code-crossings.md) | Counters and encoded pointers |
| 07 | [Asynchronous FIFOs](references/07-asynchronous-fifos.md) | Queues, capacity and flags. Add 06 for Gray pointers |
| 08 | [Protocol crossings](references/08-protocol-crossings.md) | Streams and multi-channel bridges. Add 05 or 07 as implemented |
| 09 | [Reset synchronization](references/09-reset-synchronization.md) | Reset generation, distribution, assertion or release |
| 10 | [Reset domain crossings](references/10-reset-domain-crossings.md) | Reset impact on consumers, including same-clock paths |
| 11 | [Sequencing and recovery](references/11-reset-sequencing-and-recovery.md) | Independent resets, restarts, clocks that stop, in-flight work |
| 12 | [Timing requirements](references/12-timing-constraints.md) | Path budgets, exceptions and implementation checks |
| 13 | [Verification](references/13-assertions-and-verification.md) | Properties, stimulus, regressions and equivalence |
| 14 | [Review and sign-off](references/14-review-and-signoff.md) | Findings, reports, waivers, evidence and release decisions |

- Read **09–11** for reset-sensitive paths, including stateful crossings whose
  endpoints can restart separately. Check reset assumptions even for a CDC-only
  question. Inspect same-clock paths for RDC even when CDC is inapplicable.
- Read **12** when clock relationships or exceptions affect the decision, **13**
  for verification plans or checks and **14** to evaluate reports or waivers.
- For a full crossing review, include **12–14** and every applicable structure.
  Report missing coverage. If no path exists within scope, explain why and stop.

## Analyze

Trace sources, sinks and real consumers in each relevant scenario. Classify the
clocks and resets separately. Identify the required delivery guarantees before
choosing any synchronizer. Compare viable structures against rate, latency,
stall and recovery limits. State which missing facts could change the choice.

## Generate

Use the analysis above, then read 12 and 13. Reuse verified project blocks when
their contract fits. Observe any mandatory platform implementation rules. Check
both directions, reset recovery and feasibility before writing code. Resolve
materially different delivery or reset choices with the user when the project
cannot settle them. Give safe conditional options while a choice remains open.
Deliver only the requested scope, with timing intent and actual verification status.

## Review

Read 14. Follow the changed path beyond the diff where necessary. Compare actual
drivers, consumers, constraints and evidence against the contract. Lead with
the failing path, operating condition, consequence and concrete correction.
Separate proven violations from missing inputs. State the scope even if clean.

## Refactor

Read 12–14. Capture the baseline before edits. Preserve ports, cycle guarantees,
ordering, data, handshake capacity, latency bounds, reset and simulation behavior.
Compare both sides under equivalent traffic and reset scenarios. Adding stages,
changing protocol, changing depth or introducing retries needs its own behavioral
justification and authorization. When equivalence is unresolved, leave that path
intact, explain the gap and continue with independent safe edits.

## Report the result

Use the same path IDs throughout. A single path can use a few lines. For multiple
paths, use a table with endpoints, clocks and resets, transfer contract, structure,
recovery and evidence. Record **functional behavior, CDC, RDC and implementation
timing separately** as applicable, using the statuses in 00. Never infer sign-off
from a clean simulation, a tool exit code or a lack of reported violations.
