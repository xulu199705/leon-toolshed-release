# Datapath and control

## Partition around observable events

Start from one accepted transaction, then overlap it with its successor.
Mark operations with real dependencies and those which may proceed in
parallel. Identify where ownership changes, an operation becomes irrevocable
or a result must wait. Reuse project blocks only after checking the selected
configuration, including bypass paths and small parameter values.

A stage sketch should make the control direction visible. For example, a
tagged lookup can have the following structure.

```text
request -> admit -> issue read -> fixed return -> join -> output slot -> sink
              |                                    ^
              +---- held tag, mode and flags ------+
              ^                                    |
              +---- free response capacity ---------+
```

| Owner | Advance event | What to preserve |
| --- | --- | --- |
| Admission logic | Request accepted with required capacity | One request identity and configuration version |
| Read controller | Command accepted by the memory | Address, reserved return slot and exactly one issue |
| Join | Matching result and tag, destination space available | Association, byte enables, flags and order |
| Output slot | Item accepted by the sink or explicitly cancelled | Offer and meaningful payload through a stall |

A request held before issue still needs storage. If issue happens after
admission, distinguish admitted, issued and returned work. Check the data
return path can always reach a reserved slot. A blocked join can strand a
response even when some unrelated storage is free.

## Choose what can move

- A fixed pipeline that never pauses requires guaranteed service or space for
  every inevitable return. Include memory response and arithmetic stages
  lacking a clock enable. Place a throttle **before** the irreversible issue.
- A globally enabled pipeline can freeze on a blocked output if every stateful
  element can freeze coherently. Check whether the contract still requires
  accepting more inputs while earlier stages have empty slots.
- An elastic stage can load when empty or when its current item transfers
  on that edge, if the implementation supports simultaneous replacement.
  For a full, stalled stage, retain valid, data and required metadata.
  Check long combinational ready chains, loops and protocol restrictions.
  Registering backpressure can add [storage demand](03-buffering.md).
- For fanout with independent consumers, remember which branches already
  accepted an item. Reissuing it to every branch until the slowest accepts
  can duplicate work. For merges, align tags, packet boundaries, rounding
  flags, exceptions and any configuration changes. A fixed delay balances
  two paths only when relative progress is guaranteed.

Give each state variable one owner. Define update, hold, invalidation and
priority under simultaneous advance, error, flush and reset. Use counters
for repeated transfers, flags for a single obligation and independent control
for concurrent jobs. Sequence distinct protocol phases with an FSM where
needed. A state per arithmetic stage or data beat can introduce bubbles.

## Detect unintended stage changes

Compare edge observations with identical external inputs and readiness.
In this example the interface requires fixed latency 2, the source sends
A then B, the sink always accepts and no cancellation is allowed. A dash
means no valid item. Both designs can still deliver one item per cycle.

| Edge | Accepted | Required output | Extra stage output |
| --- | --- | --- | --- |
| E0 | A | - | - |
| E1 | B | - | - |
| E2 | - | A | - |
| E3 | - | B | A |
| E4 | - | - | B |

E2 is the first mismatch. Shifting valid and all sidebands along with the
payload preserves their association but misses the fixed deadline. Keep
the original interface timing unless the contract change is authorized.
For a latency range compare the allowed window, ordering, service rate and
stall behavior. A target frequency gives no evidence of physical closure.
