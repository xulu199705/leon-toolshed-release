---
name: rtl-fixed-point
description: >-
  Design and review binary fixed-point RTL formats, bit growth, scaling,
  quantization, overflow and error budgets. Generate bit-exact models,
  boundary vectors or requested conversion logic for arithmetic datapaths.
  Use rtl-coding-style alone for purely syntactic width and signedness checks.
metadata:
  version: "1.0.0"
---

# RTL fixed-point arithmetic

Use the user's language and the project's actual arithmetic, interfaces and
parameter settings. Separate the required algorithm, the bit-exact prediction
and the implemented expression. Answer the requested numerical question first.

## Choose the mode

| Mode | Requested outcome | Deliverable |
| --- | --- | --- |
| Analyze | Is this accumulator wide enough? | Read-only bounds, assumptions, headroom and a limiting input |
| Design | Where can I round to meet the error target? | Compare viable formats at the same interface and workload, recommend one and name the conditions that change it |
| Generate | Give me conversion RTL, a model or vectors | Deliver the requested artifacts with their numerical and timing contract and checks |
| Review | Why does the hardware differ by one LSB? | Read-only first discrepancy, actual and expected codes, sample, cause, impact and correction |

Preserve existing narrowing points, rounding, overflow, flag timing, coefficient
versions and observation edges during a behavior-preserving edit. A change to
any of them needs functional scope. Analysis or review alone does not authorize
editing files, launching simulation or changing production resources.

## Reference index and loading rules

Read only the applicable rows. Resolve paths relative to this file. Reuse facts
already established in the project or in a companion analysis.

| ID | Reference | Read when working with |
| --- | --- | --- |
| 01 | [Formats and ranges](references/01-formats-and-ranges.md) | Q notation, units, alignment, signed endpoints, products, sums or accumulator bounds |
| 02 | [Quantization](references/02-quantization.md) | Scaling, rounding, ties, saturation, wrap, guards or flags |
| 03 | [Errors and models](references/03-errors-and-models.md) | Precision targets, coefficient tradeoffs, bit-exact vectors or independent reference calculations |
| 04 | [RTL review](references/04-rtl-review.md) | Generating or reviewing RTL, finding the first error, parameter or timing changes |

For arithmetic RTL, combine 04 with the relevant numerical rows. For a model
use 03 and the rules for each conversion. The optional [reference functions](scripts/fixed_point.py)
use Python 3.10+ and its standard library. Hand calculations and existing
independently checked project models work without that helper.

## Establish and verify the contract

- Map each affected value to signedness, total width W, binary point F,
  physical unit, legal range and provenance. Use `raw × 2^(-F)` before any
  additional gain or offset. Resolve ambiguous Q notation using declarations,
  known constants or boundary values. Keep competing interpretations visible
  if a missing convention affects the answer.
- Follow sample acceptance through every operation, storage or IP boundary,
  including actual coefficient codes, initial values and reset events.
  At each loss of precision state the order of rounding and range handling.
- Compare raw codes and flags at matched transactions. Separately compare
  the predicted algorithm error with the specified metric and input domain.
  A tolerance in physical units cannot excuse a violation of bit equivalence.
- State what is proved by bounds, exhaustive enumeration, selected traces,
  RTL execution or device reports. Mark gaps separately. Report the affected
  widths, consumers, tests and compatibility risks of a proposed change.

## Coordinate with other skills

Load an available sibling below, or the registered skill, only when the task
needs its expertise. Reuse the same configuration, transaction IDs and results.
Do not route back to an already active skill. If a sibling is absent, finish
the numerical work and identify any dependent checks that remain open.

- `../rtl-coding-style/SKILL.md` handles HDL syntax, context sizing and
  language-compatible RTL implementation or review.
- `../rtl-microarchitecture/SKILL.md` handles staging, operation sharing,
  stalls and throughput with these widths and quantization boundaries.
- `../rtl-registers/SKILL.md` handles software-visible coefficient encoding,
  update atomicity, status flags and compatibility.
- `../rtl-cdc-rdc/SKILL.md` handles transfer and recovery across clocks or
  independent resets, including coherent coefficient changes.
- `../rtl-xilinx-fpga/SKILL.md` handles designated Xilinx DSP configuration,
  ports, pipelines and implementation evidence. Preserve required primitives.
- `../rtl-verification/SKILL.md` consumes independent vectors, error budgets,
  flags and sample alignment for checkers and coverage.
- `../rtl-sim/SKILL.md` handles simulation evidence, authorized runs and replay.
  A numerical calculation alone needs no simulator.
