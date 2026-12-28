# FSM Design and Coding Style

## Controller selection

Identify which operations can run concurrently, which events advance each
operation, and which decisions depend on the current phase. Preserve the
required latency, throughput, and number of outstanding transactions.

| Design need | Prefer |
| --- | --- |
| Fixed delay or data and valid alignment | Shift register or pipeline |
| Repetition, length, or address progression | Counter with an explicit enable |
| Simple busy, pending, or enable condition | Flag or enable logic |
| Streaming transfers | Ready/valid handshake and appropriate buffering |
| Continuous arithmetic | Datapath with pipelining as required |
| Distinct transaction phases or protocol dependencies | Finite state machine (FSM) |
| Independent concurrent transactions | Independent control logic with explicit coordination |

Do not introduce an FSM solely to enumerate clock cycles, register updates,
pipeline stages, or individual beats. A wait for a distinct protocol event
can justify a state. Repeated beats with identical behavior usually share one
phase. A simple flag, counter, or pipeline may update in a single clocked block.

## Separate control and datapath

An FSM selects the active phase, issues commands and enables, selects paths,
and tests completion or error conditions. Keep the following implementations
outside the transition decode, in separate processes, assignments, or modules.

- Counters, address generators, buffers, shifts, and pipeline registers.
- Arithmetic, CRCs, checksums, and memory or FIFO datapaths.
- Independent timers, error detectors, and complex channel handshake logic.

Give each register a single owner. Use events such as transfer acceptance,
buffer load, or timeout to enable the corresponding updates. For ready/valid,
count a transferred beat only on `valid && ready`. Keep a stalled offer stable
when required by the [protocol](15-ready-valid-and-streaming.md#establish-the-transfer-contract).
Do not serialize independent work or insert bubbles between beats to simplify
the state diagram.

## Process structure

**Do not implement a single-process FSM.** This includes clocked transition
logic written with `if` chains instead of `case`. Keep these two processes
separate even for a small FSM.

1. A combinational process computes the next state. It may also decode simple
   control outputs.
2. A clocked process resets and loads only the state register.

Prefer this two-process form. A three-process FSM may use a separate output
process for combinational decode or required registered outputs. Preserve
[output timing](09-sequential-logic.md#module-outputs), including whether
the current state, next state, or inputs determine each output. Never add a
cycle for style. Complex designs should use additional independent functional
blocks around this FSM. The process count applies only to the FSM itself.

## State enumeration

- In SystemVerilog, list every state in a `typedef enum` with an explicit
  four-state storage type based on `logic`. Give it a `lower_snake_case_e` name.
- For Verilog-2001, use explicitly sized `UPPER_SNAKE_CASE` local parameters
  and matching state registers. Use `always @*` and a separate clocked `always`.
- For SystemVerilog enum members prefer `UpperCamelCase`, such as `Idle`
  or `StIdle` for the initial idle state.
- Prefer names that differ near the beginning so states are easy to
  distinguish in waveform traces.
- Prefer one cohesive FSM per module. If independent controllers belong in
  one module, give their states and signals distinct prefixes or suffixes.
  Avoid encoding every combination of their phases in one machine.

## Combinational decode

Use `always_comb` in SystemVerilog and blocking assignments for next state
and combinational control outputs.

1. Set defaults for every combinational output before the case statement.
   Default the next state to the current state (`state_d = state_q`).
2. Decode the current state with a [case statement](10-combinational-logic.md#case-statements).
   Prefer `unique case` in SystemVerilog. Always provide `default:`.
3. Place a comment before each state item explaining its function. Keep these
   descriptions with the decode logic.
4. Assign only values that differ from the defaults. Update the next state
   only when making a transition.

## State register

Use non-blocking assignments, preferably in `always_ff` for SystemVerilog
or an edge-triggered `always` for Verilog-2001.
Reset the state register to its initial state. On each enabled update, load
the computed next state (`state_q <= state_d`). Respect the specified priority
between reset and enable. Keep [registered outputs](09-sequential-logic.md#module-outputs)
aligned with the state through stalls and recovery.

## Complexity review

Reassess the design when **any** trigger below applies. These are review
heuristics. Crossing a threshold alone never requires a split or proves a
functional problem. Count code lines excluding blanks and comment-only lines.

| Trigger | Check |
| --- | --- |
| More than 8 states | Look for repeated phases or combinations of independent states. |
| More than 100 lines in a decode block | Identify unrelated functions in the block. |
| More than 20 lines in one state | Look for embedded datapath work or independent controls. |
| More than 3 nested condition levels within a state | Review priorities and event conditions. |
| 3 or more consecutive states with unconditional exits | Check for a fixed delay or pipeline. |
| A state implements several independent functions | Check for artificial serialization. |

Trace both back-to-back transfers and stalls where applicable. Check whether
a counter, pipeline, or independent controller would preserve the contract and
simplify the design. Compare the achievable transfer sequence to the required
rate. A phase that only issues enables to several units can be appropriate.

Briefly explain a retained complex machine, for example when distinct recovery
steps require different actions. Do not split a coherent sequence into tightly
coupled FSMs to meet a numeric target. During refactoring, preserve priority,
illegal-state handling, reset behavior, and output timing. If equivalence is
uncertain, report the proposed change without applying it.
