---
name: rtl-microarchitecture
description: >-
  Design, analyze or review RTL datapaths, pipelines, buffering, arbitration
  and resource schedules against latency, throughput and recovery requirements.
  Use for cycle budgets, bottlenecks, backpressure capacity, resource sharing
  and architectural refactoring. Skip isolated coding style and syntax changes.
metadata:
  version: "1.0.0"
---

# RTL microarchitecture

Trace a transaction from admission through service, externally visible effects
and retirement. Decide whether the architecture can honor its contract. Keep
the requested scope and use the user's language.

## Choose the mode

| Mode | Start from | Deliver |
| --- | --- | --- |
| Analyze | Required traffic and available resources | Read-only bounds, bottlenecks and conditions that would change the conclusion |
| Design | Required behavior, budgets and reusable blocks | Recommended partition, state owners, schedule, capacity, recovery and checks |
| Review | Configured RTL, diagram, traces or reports | Read-only findings by impact with location, reachable sequence, first missed obligation and correction |
| Refactor | Original observable behavior and requested restructuring | Compare equivalent stimuli and boundary events before and after. Change only authorized logic |

An architecture request can end with a design. Keep a requested plan read-only.
Do not infer permission to change the interface, add latency or launch tools.
For pure formatting, naming or local expression questions use `rtl-coding-style`.

## Establish the boundary

Use the applicable project rules, top, parameters, clock modes, callers and
actual wrapper settings. For a snippet work within the stated conditions.
Distinguish a requirement, a measured value and an assumption. Preserve
project names for channels, paths, transactions and configurations.

- Identify each endpoint, unit of work, sampling event, peak burst, sustainable
  rate and allowable loss, cancellation, reordering or retry. Distinguish an
  offer from acceptance, visibility, commit and response transfer.
- Establish first-result, repeated-service and worst-case requirements. Check
  clock availability, stall recurrence, throttle delay, outstanding limits and
  what must survive reset. Trace backward pressure as well as forward data.
- If a bound is missing, give a conditional result or a counterexample and
  show the missing condition. Resolve choices that would change the contract
  before committing to one in RTL. Continue independent checks.

## Reference index and loading rules

Read the applicable rows once, relative to this file. Add a topic as soon as
a dependency affects the conclusion. A capacity question can start with 03.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 01 | [Rates and latency](references/01-rates-and-latency.md) | Throughput, initiation intervals, feedback, end-to-end latency or clock conversion |
| 02 | [Datapath and control](references/02-datapath-and-control.md) | Partitioning, stage enables, joins, controller boundaries or observable latency |
| 03 | [Buffering](references/03-buffering.md) | Backpressure, width changes, credits, prefetch, compulsory returns or FIFO sizing |
| 04 | [Scheduling and recovery](references/04-scheduling-and-recovery.md) | Shared resources, arbitration, progress, in-flight recovery or refactoring |

## Coordinate with other skills

Use a sibling path relative to this file when present, then the registered
name. Follow only relevant handoffs. Keep one mode, path inventory and report.
Reuse active work without routing back. If a companion is absent, use available
project contracts and state the remaining gap.

- Use `../rtl-cdc-rdc/SKILL.md` before choosing or reviewing a transfer across
  clocks, independent resets or clock stoppage. Share delivery and recovery
  obligations in both directions.
- For a Xilinx target, use `../rtl-xilinx-fpga/SKILL.md` for actual primitive,
  wrapper or IP modes, port constraints, usable depth and physical evidence.
- Use `../rtl-fixed-point/SKILL.md` when changing arithmetic width, ordering,
  scaling or quantization. Preserve the specified rounding and overflow points.
- Use `../rtl-registers/SKILL.md` for software-visible state, side effects,
  configuration activation, snapshots and the meaning of acknowledgements.
- Use `../rtl-coding-style/SKILL.md` for coding or style review and relevant
  controller, parameter and handshake rules. Keep architectural choices and
  style-only changes separate.
- Pass timing windows, assumptions and counterexamples to
  `../rtl-verification/SKILL.md` for test planning, checker design or coverage.
- For simulation evidence or requested execution use `../rtl-sim/SKILL.md`.
  Share the exact configuration, observation events and run IDs. Analysis and
  review stay read-only.

## Deliver a decision

Lead with the result, limiting resource or failing edge. When there is a real
choice, compare candidates under the same workload and assumptions. Include
latency, service interval, storage, port and arithmetic costs, combinational
paths, interface impact and verification effort as applicable. Explain what
change would favor a different design.

Give enough of the stage diagram, cycle trace, bounds and recovery policy to
check the critical claim. Include the first failing condition or a minimal
control case. Separate architectural deductions, RTL inspection, simulation,
CDC/RDC, synthesis mapping and routed timing. Identify unverified obligations.
A valid impossibility result needs no speculative implementation.
