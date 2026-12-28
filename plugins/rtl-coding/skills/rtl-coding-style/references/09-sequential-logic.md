# Sequential Logic

## Assignment discipline

Use **non-blocking assignments** (`<=`) exclusively in sequential blocks.
Never mix blocking and non-blocking assignments in a block. Mixing them can
make simulation depend on event scheduling.

## Registers

Prefer `always_ff` for clocked SystemVerilog processes. In Verilog-2001
use an edge-triggered `always`. Use consistent
[register and pipeline names](03-naming.md#pipeline-stages).

Keep the clocked process simple. It should normally contain only reset values
and the transfer from the next value (`_d`) to the register (`_q`). A load
enable or increment may also fit. Prefer to compute more complex next
values in a separate [combinational process](10-combinational-logic.md#combinational-blocks)
using blocking assignments.

For [transaction controllers](11-finite-state-machines.md#controller-selection),
keep FSM transitions out of the clocked state register process. Independent
flags, counters, and pipeline registers may use their own clocked blocks.

## Reset behavior

First determine which state must be initialized or cleared for correct operation.
Follow the reset contract for each clock domain, including polarity, priority
relative to enable, pulse width, and release. Use the appropriate
[reset names](03-naming.md#resets).

- For new FPGA logic that needs a reset and has no overriding requirement,
  use **active-high synchronous reset** (`rst_i`). Sample it in the clocked
  process, with only the clock edge in the event control. The reset must meet
  timing and be present at an active edge of that domain.
- For ASIC or unspecified targets, follow the system and cell requirements.
  When reset timing affects observable behavior and is unresolved, clarify it.
- Power-up, stopped clocks, an external interface, or IP requirements may
  require asynchronous assertion. Synchronize deassertion in each receiving
  clock domain and check recovery and removal. An external asynchronous source
  must be conditioned before use as a synchronous reset.
- Prioritize FSM state, valid flags, control state, and counters whose initial
  values matter. Avoid blanket resets on wide datapaths. A payload register
  may omit reset only if no consumer uses it before valid data arrives and
  the design imposes no initialization or clearing requirement.

## Module outputs

Classify the output by its driver. `assign data_o = data_q;` exposes an
existing register directly with no extra cycle. A combinational expression
driving `reg` or `logic` remains combinational. A port's type alone cannot
establish whether it is registered.

Prefer registered boundaries for high-speed datapaths when the latency budget
allows. Combinational operators, bit slicing, and transparent wrappers may
drive outputs directly. Respect the configured latency of memories and FIFOs.

Never add an output register for style alone. Preserve data, valid, and
sideband alignment. Delaying `ready` can admit an extra transfer. Any authorized
change to that path must account for in-flight beats and sufficient storage,
such as a skid buffer. Check for loss or duplication during
[stalls and recovery](15-ready-valid-and-streaming.md#storage-and-progress).

## Multiple writes

Do not make multiple non-blocking assignments to the same bit in one update.
Use `if`/`else if` to express priority, even when the conditions are mutually
exclusive. With independent `if` statements, a later assignment can overwrite
an earlier one.

A default assignment followed by specific overrides is allowed. Prefer to
express this pattern in the combinational next-state block.

## Latches

Prefer flip-flops. Use a latch only when necessary. When a latch is required,
use `always_latch` in SystemVerilog or `always @*` in Verilog-2001.
Document the intentional hold condition. Use only non-blocking assignments.

## Delay modeling

Use a zero-delay simulation model for **all synthesizable design modules**.
Do not use any form of `#delay`, including `#0`.
