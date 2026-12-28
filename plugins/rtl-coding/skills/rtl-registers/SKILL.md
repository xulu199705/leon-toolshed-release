---
name: rtl-registers
description: >-
  Design, generate, compare or review software-visible RTL register maps,
  control and status registers (CSR) and MMIO side effects across bus
  logic, specifications, headers and drivers. Use for address aliases,
  field updates, read-clear, W1C, atomic configuration and compatibility.
  Skip ordinary pipeline registers and placement.
metadata:
  version: "1.0.0"
---

# Software-visible RTL registers

Follow one access from software intent to the decoded instance, the field
update or read snapshot and the response. Identify what the caller can
actually observe. Use the user's language and preserve the project's bus
semantics and software ABI.

## Choose the mode

| Mode | Goal | Deliver |
| --- | --- | --- |
| Design | Allocate a map or define new behavior | Address and field tables, concurrency decisions, access sequence, recovery and acceptance checks |
| Generate | Produce specified artifacts | Update the authoritative input and requested outputs in scope. Give the entry point, changed files, consistency checks and gaps |
| Review | Explain or assess existing behavior | Read-only findings with locations, expected and actual effects, a distinguishing trace and a correction |
| Compare | Assess version compatibility | Read-only comparison by identity and location, affected consumers and migration conditions |

Keep a single-field question local to its access path, shared word and relevant
competitors. Expand all instances and consumers for a full map review.
Design alone produces a proposal. Keep Review and Compare read-only. A request
for code, analysis or test vectors does not authorize live MMIO, even a read.
Reads may clear status or consume data.

## Reference index and loading rules

Resolve these links relative to this file. Read only applicable rows, once.
For a full generation or comparison include 01, 02 and 04, adding 03 when
the affected state needs it.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 01 | [Map and fields](references/01-map-and-fields.md) | Address translation, instances, decode, field definitions and reset masks |
| 02 | [Access and effects](references/02-access-and-effects.md) | Bus handshakes, commits, byte enables, collisions and read side effects |
| 03 | [Atomicity and recovery](references/03-atomicity-and-recovery.md) | Snapshots, shadow commits, interrupts, crossings, reset and retries |
| 04 | [Generation and compatibility](references/04-generation-and-compatibility.md) | Derived files, software sequences, version changes and acceptance vectors |

## Establish the baseline

Find the sources defining the register layout, integrated base address and
access behavior for the selected revision, instance and configuration.
Trace generated files to their inputs and options. Compare the actual RTL,
documentation, header and consumers as available. Keep requirements, observed
behavior and proposed changes distinct. A newer file or agreement between
generated views cannot settle a conflict in a shared input.

For a material gap, show the alternatives and one access that distinguishes
them. Preserve existing behavior until the controlling requirement is clear.
State which findings depend on assumptions. Continue independent checks.

## Coordinate with other skills

Use the sibling paths below relative to this file when available, otherwise
look for a registered skill of the same name. Load only needed topics. Reuse
the original mode, scope, address and path IDs. Never route back recursively.
When a companion is absent, use project evidence and report uncovered checks.

- `../rtl-coding-style/SKILL.md` handles RTL edits, language constraints
  and channel rules. Route a pure AXI handshake review there. Keep field
  semantics and side effects here.
- `../rtl-microarchitecture/SKILL.md` handles queue capacity, arbitration
  and timing of outstanding requests or configuration changes.
- `../rtl-fixed-point/SKILL.md` resolves numeric encoding, signed range,
  scaling and quantization. Reuse the same raw bits in software and RTL.
- `../rtl-cdc-rdc/SKILL.md` checks coherent crossings, stopped clocks and
  independent resets including same-clock recovery. Trace the return path.
- `../rtl-xilinx-fpga/SKILL.md` checks designated vendor IP, wrappers and
  implementation evidence when a Xilinx target requires them.
- `../rtl-verification/SKILL.md` turns event traces and field expectations
  into independent checkers, stimuli and coverage goals.
- `../rtl-sim/SKILL.md` judges existing evidence or executes authorized
  simulation and replay. A verification plan alone never starts a run.

## Deliver

Lead with the outcome and scope. For each relevant uncertainty or failure,
give the field and instance, triggering access, before and after state,
observable response, impact and source location. Include a distinguishing
test for each proposed behavior change. Report static consistency, functional
evidence, CDC/RDC and software validation separately. Identify any untested
assumption that changes the conclusion.
