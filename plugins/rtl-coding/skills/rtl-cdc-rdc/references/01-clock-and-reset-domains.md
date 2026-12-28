# Clock and reset domains

## Establish the clock relationship

Trace each producer and sampling element to its actual clock, including edge,
source, phase, division or multiplication, enables, muxes and gating. Record
which combinations can run together, start late, change frequency or stop.

| Relationship in this mode | Treatment |
| --- | --- |
| Same clock or proven related clocks with a bounded edge relationship | Check normal setup and hold timing and the functional sampling enables |
| Unrelated clocks or asynchronous input | Identify a transfer contract and appropriate protection |
| Mutually exclusive clocks | Justify exclusion and examine the switch, restart and retained state |
| Unknown relationship | Keep timing assumptions open. Obtain the clock tree, constraints or mode guarantees |

Equal frequencies do not establish alignment. Different names or rates do not
prove independence. Keep an unknown relationship `OPEN` and do not disable
timing checks on that basis. A timing exception does not prove a relationship.
Avoid inserting a synchronizer solely because two clocks exist.

## Build a separate reset map

For each endpoint trace reset requests through selection and conditioning to
the actual register, including resetless or retained state. Record polarity,
assertion and release timing, priority relative to enables and which registers
can remain active. Include software resets and independent local restarts.

Inspect both the data path and control paths that determine when data is used.
A stopped clock can prevent synchronous assertion, release or acknowledgement.
A common reset source can reach consumers on different cycles. Two named resets
may have proven ordering. Check these properties per mode.
