---
name: rtl-xilinx-fpga
description: >-
  Analyze, generate, review or refactor AMD Xilinx FPGA RTL and its Vivado
  implementation. Use for target-specific primitive, XPM, IP and wrapper
  choices, RAM/ROM, FIFOs, dedicated DSP, I/O and IOB placement, clock and
  reset resources, CDC/RDC mapping, XDC and Vivado evidence. Skip generic
  RTL style, ordinary control logic and simulation-only models.
metadata:
  version: "1.2.0"
---

# Xilinx FPGA implementation

Use this policy on a confirmed Xilinx synthesis path or when assessing a
specific Xilinx candidate. A generic FPGA request alone does not select a vendor.
Keep other targets, verification-only models and unrelated logic out of scope.
Answer in the user's language.

## Choose the mode

| Mode | Intent | Deliverable |
| --- | --- | --- |
| [Analyze](#analyze) | Map resources, compare choices or explain a report | Read-only assessment of contracts, options and evidence gaps |
| [Generate](#generate) | Add a resource, wrapper or design | Requested implementation, settings, dependencies and checks |
| [Review](#review) | Check RTL, IP, constraints or existing results | Read-only findings ordered by impact and actual coverage |
| [Refactor](#refactor) | Restructure or replace an implementation | Authorized changes, behavior comparison and unresolved risks |

## Enforce the implementation contract

- **MUST** use a verified project wrapper when it meets this configuration and
  contract. Trace the selected synthesis branch to an allowed device primitive,
  XPM or vendor IP. If none fits, select an allowed vendor implementation.
- **MUST NOT** implement RAM, ROM, FIFO, designated DSP, dedicated I/O,
  clock resources, reset synchronizers or other crossing resources with
  generic behavioral RTL. A matching inferred cell cannot satisfy explicit
  instantiation. Ordinary counters, address arithmetic, local register resets
  and control logic remain ordinary RTL.
- **MUST** respect a direct-primitive requirement, even inside a wrapper.
  An XPM, IP or attribute alone cannot satisfy it. For IOB registers, use the
  placement method the project permits and verify actual placement per bit.
  Apply only explicitly authorized exceptions within their stated scope.
- **MUST NOT** switch production logic to a behavioral substitute because a
  library, IP product, license or tool is missing. Report the affected check,
  keep the vendor path intact and continue independent work.

## Coordinate with the other skills

Keep the original mode, scope, path IDs and one response. Resolve companion
paths relative to this file, then try the registered name. Load each skill
and selected references once. Reuse work already done. Never route in a loop.

- Use `rtl-cdc-rdc` (`../rtl-cdc-rdc/SKILL.md`) **before** choosing or reviewing
  a crossing, including a dual-clock FIFO, a protocol bridge, stopped clocks
  and same-clock consumers with independent reset. It owns delivery, reset
  scenarios and recovery. Add the device, wrapper, macro settings, constraints
  and actual endpoints to the same inventory here.
- Use `rtl-coding-style` (`../rtl-coding-style/SKILL.md`) for writing or
  modifying RTL and for requested style checks. Keep vendor port names,
  parameters, timing and reset contracts intact. A report-only review needs
  no style pass.
- Use `../rtl-microarchitecture/SKILL.md` when latency, initiation interval,
  access schedule or usable capacity constrains the choice. Return actual
  port modes, collision rules and flag latency to the same budget.
- Use `../rtl-fixed-point/SKILL.md` for numerical bounds, quantization,
  saturation and flag timing on an arithmetic path. Check the selected
  DSP or IP configuration against those exact requirements here.
- Use `../rtl-registers/SKILL.md` for software-visible controls or status
  of a wrapper, including the moment configuration becomes effective.
  IOB placement and ordinary pipeline registers need no CSR review.
- Use `../rtl-verification/SKILL.md` for requested checkers, reference models
  and coverage goals. Share model identity and real interface behavior.
  Verification models cannot replace designated synthesis resources.
- Use `rtl-sim` (`../rtl-sim/SKILL.md`) for simulation evidence or an authorized
  run. Identify the wrapper, primitive, XPM or IP configuration, simulation
  fileset, exported scripts and matching libraries as applicable. Record
  missing models or mappings against the affected run ID. Keep Analyze and
  Review read-only. A simulation request alone does not authorize regenerating
  IP or launching synthesis or implementation. Simulation cannot establish
  resource mapping, XDC coverage or routed timing.
- If working standalone, establish those contracts from the task and project.
  Continue with these references and identify missing checks. An absent
  companion never relaxes an implementation requirement.

## Reference index and loading rules

Read 00 for an in-scope task. Select only relevant rows relative to this file.
Combine matches once. Follow new dependencies as they arise.

| ID | Reference | When to read |
| --- | --- | --- |
| 00 | [Target and implementation policy](references/00-target-and-policy.md) | Every platform task |
| 01 | [Wrappers and dependencies](references/01-wrappers-and-dependencies.md) | Tracing or editing RTL, IP, build inputs or simulation libraries |
| 02 | [RAM and ROM](references/02-memory.md) | Memory ports, latency, initialization, collisions or mapping |
| 03 | [FIFOs](references/03-fifos.md) | Capacity, interface mode, flags, startup or reset |
| 04 | [DSP](references/04-dsp.md) | Dedicated arithmetic, numeric behavior, pipeline or cascade |
| 05 | [I/O and IOB](references/05-io-and-iob.md) | Pins, differential buffers, DDR, serialization or register placement |
| 06 | [Clocks and resets](references/06-clocks-and-resets.md) | Clock resources, reset adaptation, lock, restart or clock loss |
| 07 | [Crossings and bridges](references/07-crossings-and-bridges.md) | XPM CDC selection, rates, handshake or protocol IP |
| 08 | [XDC](references/08-xdc.md) | Timing intent, clock relationships, exceptions, delay or skew |
| 09 | [Vivado reports](references/09-vivado-reports.md) | Netlist, implementation, CDC, RDC coverage, waivers or reliability |
| 10 | [Verification and conclusions](references/10-verification.md) | Code changes, verification plans, evidence or findings |

For an asynchronous FIFO combine 03, 06 and 07. For crossing constraints
include 08 and 09. Full implementation reviews include 01, 08–10 and the
applicable resources. For a pure resource choice, stop once its conditions
and unresolved facts are clear.

## Analyze

Trace the requested instance or path. Separate the required hardware, permitted
source form and observable behavior. Compare candidates against all three.
If inputs are missing, explain which choice depends on them and give conditional
options. Do not invent a part, tool release, budget or result.

## Generate

Read 01 and 10. Verify the selected template and legal settings against the
target. Resolve material interface or recovery choices before committing to a
design. Deliver the requested RTL or design, explain non-obvious parameters,
and name required libraries, initialization data, constraints and checks.
Preserve the surrounding project flow. Do not regenerate unrelated IP.

## Review

Read 10. Follow the active fileset through the wrapper to its consumers and
the matching reports. Give the file, instance or endpoint, operating condition,
evidence, impact and correction for each finding. Keep missing evidence separate
from demonstrated violations. Do not edit files or rebuild a project for a
read-only review.

## Refactor

For a plan-only request, evaluate the proposed changes without editing files.
Read 01 and 10. Record the original interface, cycle behavior, reset, enables,
capacity, backpressure, error and collision semantics. Compare both paths under
the same legal stimuli. Update callers and build inputs within authorized scope.
If the replacement changes observable behavior or equivalence is unresolved,
leave that change unapplied, explain the tradeoff and proceed with safe edits.
Report regressions and implementation checks actually performed.
