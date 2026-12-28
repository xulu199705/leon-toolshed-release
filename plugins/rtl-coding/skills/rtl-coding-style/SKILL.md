---
name: rtl-coding-style
description: >-
  Generate, review, or refactor Verilog-2001 and SystemVerilog RTL using consistent
  coding conventions. Use for new modules and snippets, style reviews, lint cleanup,
  formatting, naming, port tie-offs, parameterization, generate constructs,
  elaboration, interfaces, widths, signedness, resets, pipelines, output latency,
  combinational logic, ready/valid, AXI4-Stream, AXI4-Lite, protocol controllers,
  FSM design and decomposition, and assertions. Apply shared style rules to
  testbench code when requested. For verification planning, self-checking
  benches and coverage use rtl-verification.
metadata:
  version: "1.6.0"
---

# RTL Coding Style

## Choose the mode

Infer the mode from the requested outcome. Use the [reference index](#reference-index-and-loading-rules)
to select the rules for that task.

| Mode | User intent | Deliverable |
| --- | --- | --- |
| [Generate](#generate) | Write new RTL or add functionality | Requested implementation or code snippet |
| [Review](#review) | Inspect, explain violations, or suggest fixes | Findings without editing the design |
| [Refactor](#refactor) | Apply style fixes to existing code | A focused, behavior-preserving change |

For a review with requested fixes, review first, then refactor the authorized scope.
Keep intentional functional changes separate from style edits. Advice alone
defaults to Review. An explicit Refactor plan stays read-only until edits are
requested.

## Establish the contract

Inspect the target code, applicable project instructions, and relevant interfaces
or callers. Identify the language, FPGA or ASIC target when known, synthesis or
testbench context, and project tools and exceptions. Use the supplied context
for standalone snippets. Check the actual language mode per file. Preserve
the project's compiler flags and distinguish strict Verilog-2001 from
SystemVerilog even if the simulator accepts extensions.

Preserve explicit user requirements and project contracts. Apply these references
as defaults where the project leaves a choice. Prefer SystemVerilog-2017 for new
code when supported. Keep Verilog-2001 targets compatible and apply synthesis-only
restrictions only to synthesizable code.

For new FPGA logic that needs reset, default to active-high synchronous reset
unless the design specifies otherwise. For ASIC or unspecified targets, use
the design's reset contract. Do not infer reset timing from polarity.

## Coordinate with rtl-cdc-rdc

Before choosing an architecture or assessing affected logic, look for signals
crossing clocks, asynchronous inputs, synchronizers, asynchronous FIFOs,
protocol bridges, and clocks that stop or switch. Check for asynchronous reset
release and independent resets, including a same-clock path to a consumer that
keeps running or has no reset.

For these paths, use `rtl-cdc-rdc` in the requested mode. Route a request only
to map domains or choose a crossing strategy to its read-only Analyze mode.
Read the sibling `../rtl-cdc-rdc/SKILL.md` relative to **this file** if present,
otherwise use the registered skill. If already working with it, reuse the current
analysis without calling it again. Share one path inventory and one response.
Use that skill for transfer, recovery and evidence, and this one for coding
rules. Keep functional changes separate from style fixes.

If the companion is unavailable, continue the requested work using the project's
rules. Identify unresolved crossing assumptions and coverage gaps. Never claim
crossing sign-off from a style review. Skip this handoff for isolated formatting,
naming or width tasks, ordinary logic with one clock and consistent reset, and
clock pairs with no signal exchange or reset dependency.

## Coordinate with rtl-xilinx-fpga

When the project or request identifies a Xilinx synthesis target, use
`rtl-xilinx-fpga` **before** implementing or assessing RAM, ROM, FIFO, designated
DSP, dedicated I/O, IOB registers, clock resources, reset adapters or crossing
structures. Check `../rtl-xilinx-fpga/SKILL.md` relative to this file, then
the registered skill. Keep the original scope. For a crossing apply the
transfer and recovery contract above to the selected vendor implementation.

Skip the platform step for unspecified FPGA targets, ordinary counters and
control logic, pure style edits and simulation-only models. Respect explicit
resource requirements even when the companion or a library is missing.
Keep vendor identifiers and the production path intact. Report missing
platform checks. Reuse any loaded skill and never invoke it recursively.

## Coordinate design and verification

Use a sibling below only when the requested outcome needs its contract.
Resolve paths from this file, then try the registered skill. Reuse previous
analysis without routing back. Preserve the same scope, evidence and modes.
If a companion is missing, use project specifications and identify gaps.

- `../rtl-microarchitecture/SKILL.md` for end-to-end throughput, pipeline
  partitions, scheduling and buffer capacity. Check the first affected edge
  before proposing structural changes. Keep local FSM coding rules here.
- `../rtl-fixed-point/SKILL.md` for binary points, quantization boundaries,
  error budgets or bit-exact arithmetic. Keep purely syntactic width and
  signedness checks local.
- `../rtl-registers/SKILL.md` for software-visible address decode, field
  updates and side effects. Share channel acceptance and response events.
  Ordinary flip-flops and isolated bus wiring do not need a register map.
- `../rtl-verification/SKILL.md` for requested test plans, stimulus, oracles,
  scoreboard or assertion adequacy and functional coverage. Pass legal
  configurations and counterexamples. A naming or style-only request
  does not add a testbench or change checks.

## Coordinate with rtl-sim

When the task includes RTL simulation or interpreting its results, use
`../rtl-sim/SKILL.md` relative to this file or the registered `rtl-sim` skill
if available. Share the language modes, parameter cases, expected transfers,
latency and assertion checks. Reuse the same run IDs and evidence in one
report. If already working with `rtl-sim`, return the relevant coding rules
without routing back.

Use Analyze for existing logs. Start Debug from the available evidence.
Use Run, Replay, Regression or a debug rerun only when execution is in scope.
A review or plan alone never starts a simulation. For compile-only or
elaboration-only runs, report the functional verdict as `NOT_RUN`.

## Reference index and loading rules

Resolve links relative to this file. Read the selected references before writing
or evaluating code. Combine matching rows once, and add a topic if the work
exposes another relevant construct. Follow cross-links only as needed.

- **New module** — start with 00, 01, 02, 03, 06, 07, 09, and 13. Add rows for its logic.
- **Control design** — read 11 **before choosing an architecture** for controllers,
  multi-phase transactions, or protocol sequencing, even if the request never
  mentions an FSM. Also read 11 when reviewing or changing controller behavior
  or structure.
- **Focused task** — select by the requested change or review scope. Formatting
  alone uses 01 and 02. A naming-only check uses 03. A width check starts with 08.
- **Language compatibility** — read 00 and the affected topics. For port
  connections read 06 and 08. Determine legal tie-offs per configuration
  from the component contract. Never assume zero is safe.
- **Parameterization** — use 04, 13 and 16 for limits, dependencies and
  configuration checks. Add 07 and 08 for array bounds, widths or arithmetic.
- **HDL generate** — for structural replication or conditional elaboration
  read 06 and 14. Add 16 for parameter-controlled variants. The Generate
  task mode alone does not trigger 14.
- **Flow control** — read 15 before designing or reviewing ready/valid,
  AXI4-Stream or AXI4-Lite behavior, even within one clock domain. Add 06
  for interface structure, 09 for buffering or latency, 11 for sequencing,
  and 13 for checks. Keep 03 and 09 for reset and pipeline design.
- **Full coding-style review** — read all 17 references and assess every
  applicable rule in the requested files. Report any gaps in coverage.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 00 | [Overview](references/00-overview.md) | Language choice, rule strength, exceptions |
| 01 | [General](references/01-general.md) | Files, indentation, wrapping, blocks, comments |
| 02 | [Spacing and parentheses](references/02-spacing-and-parentheses.md) | Alignment, delimiters, grouping |
| 03 | [Naming](references/03-naming.md) | Identifiers, delay stages, clocks and reset names |
| 04 | [Constants and parameters](references/04-constants-and-parameters.md) | Parameter types, defaults, constraints, units |
| 05 | [Packages and macros](references/05-packages-and-macros.md) | Dependencies, imports, macro scope |
| 06 | [Modules and generate](references/06-modules-and-generate.md) | Instances, ports, tie-offs, interfaces, modports. Add 14 for generate. |
| 07 | [Types and arrays](references/07-types-and-arrays.md) | Declarations, enums, array ordering and indexing |
| 08 | [Widths and arithmetic](references/08-widths-and-arithmetic.md) | Literals, casts, overflow, Boolean tests, signedness |
| 09 | [Sequential logic](references/09-sequential-logic.md) | Resets, registers, latches, output latency, backpressure |
| 10 | [Combinational logic](references/10-combinational-logic.md) | Assignments, case coverage, defaults, wildcards |
| 11 | [FSM design and coding style](references/11-finite-state-machines.md) | Controller selection, concurrency, state transitions, complexity review. Also read 03, 07, 09, 10. |
| 12 | [Functions and tasks](references/12-functions-and-tasks.md) | RTL function arguments, scope, returns, tasks |
| 13 | [Assertions and X handling](references/13-assertions-and-x-handling.md) | Parameter checks, FIFO, ready/valid, unknowns, SVA |
| 14 | [Generate and elaboration](references/14-generate-and-elaboration.md) | Structural choices, genvar, replication, labels, hierarchy and drivers |
| 15 | [Same-clock ready/valid and AXI](references/15-ready-valid-and-streaming.md) | Source and sink dependencies, AXI4-Stream, AXI4-Lite, stalls and progress |
| 16 | [Parameterization](references/16-parameterization.md) | Legal values, derived widths, edge cases and configuration matrix |

## Generate

1. Establish ports, parameter ranges, clock and reset behavior, latency, and
   handshake semantics as applicable. Clarify missing choices that materially
   change observable behavior. State routine assumptions briefly.
2. Identify operations that must overlap and the required transfer rate. Prefer
   flags, counters, pipelines, or handshakes where sufficient. Use an FSM for
   distinct phases with sequencing dependencies. Never generate a single-process
   FSM. Keep transition logic separate from the state register and datapath.
   Avoid one state per beat or cycle.
   Apply the [complexity review](references/11-finite-state-machines.md#complexity-review)
   to the proposed controller and recheck the resulting RTL.
3. Write the requested code at the requested scope. For a new file, match the
   module and file names. Check widths, signedness, complete assignments, and
   register ownership against the selected rules. Resolve static inputs
   from the selected component mode. Check generated drivers and hierarchy.
4. Enforce parameter restrictions beyond the type. Select protocol and validity
   checks by risk and by the project's verification conventions. Respect
   synthesis guards and language support. Avoid undefined macro dependencies.
5. Check the result and deliver the code or changed paths with verification status.

## Review

1. Review the requested files, diff, or snippet without modifying them. Inspect
   surrounding declarations and callers when a finding depends on context.
2. Lead with findings ordered by impact. For each, give the location (file and
   line or snippet identifier), relevant rule, evidence, consequence, and a
   concrete correction. Group repeated instances of the same issue.
3. Distinguish mandatory violations, recommendations, and potential functional
   defects. Apply conditional rules only when their preconditions hold. Check
   the actual driver, reset contract, and data validity before flagging a port.
   Honor documented exceptions and identify missing context. For structural
   issues give the affected configuration. For handshake issues show a
   legal transfer sequence that exposes the failure or state the assumption.
4. For controller reviews, flag single-process FSMs and datapath work embedded in
   transition logic. Check for redundant states, lost concurrency and throughput
   gaps. Apply 11's complexity review. Cite the affected path or transfer sequence
   for performance findings. A threshold alone is not a violation.
5. If there are no findings, say so and identify the scope and checks performed.

## Refactor

1. Record the existing behavior and available baseline checks before editing.
   Limit changes to the requested scope and preserve unrelated work.
2. Preserve public names and connections, parameter defaults, widths, signedness,
   reset semantics, cycle timing, update priority, and behavior for unknowns.
   Preserve named overrides, generated hierarchy, interface shapes and
   per-channel acceptance and response timing. For authorized renames,
   update affected references and check external users.
   Never insert a pipeline stage, convert a reset, or change buffering to
   satisfy a style preference.
3. Preserve simulation behavior too. During a style-only refactor, report
   missing checks separately. Do not add assertions, change failure conditions,
   or infer new parameter restrictions. Add checks only when requested against
   an established contract.
4. When restructuring an FSM, check cycle-by-cycle equivalence of state updates,
   outputs, handshakes, stalls, and recovery against the baseline. If the evidence
   is insufficient, report the proposed split separately and leave the controller
   intact. Never split a machine just to meet a size threshold.
5. Inspect the diff for unintended changes. If a proposed fix could change
   behavior, isolate it as a finding and continue with the safe edits.
6. Compare the result against the baseline. Report what changed, any deferred
   findings, and the evidence for behavior preservation.

## Verification

Use available project checks appropriate to the scope. Inspect the final text
for formatting changes. For RTL edits, use the project's language mode, file
list, defines, and include paths when running lint or elaboration. For changes
to executable logic, run relevant regression or equivalence checks when available.
For parameterized designs report which configurations and branches were
checked. For protocol tests confirm that the expected traffic actually ran.
Separate compile, elaboration and functional results. Keep reviews read-only.

Report only checks actually performed, their outcomes, and material limitations.
Lint and elaboration alone cannot establish functional equivalence.
