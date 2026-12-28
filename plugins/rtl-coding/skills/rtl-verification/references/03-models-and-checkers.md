# Independent checks

## Prediction and comparison

Start from accepted inputs, configuration as it took effect and the stated
specification. Do not use the DUT's result, internal queue or arithmetic
routine to predict itself. If sharing a library is unavoidable, add hand
vectors or another oracle that can distinguish the same underlying error.

1. Capture all events at the edge before updating expectation state. For
   ordered streams compare the presented output with the old queue head,
   even when stalled. Retire it on acceptance. Append simultaneous input
   afterward. An empty queue can match an incoming beat immediately only
   if the contract allows bypass. Apply capacity and simultaneous access
   rules separately.
2. For permitted reordering keep each ID's sequence, cross-ID fences and
   observable reset identity. Do not accept any element with matching data
   when the protocol fixes order. On recovery classify each entry by its
   specified disposition. Canceling a request after a visible write does
   not undo the write.
3. For equal units reconcile initial work plus accepted work with delivered,
   explicitly canceled and outstanding work. Track work still owed by the
   source. Equal totals cannot detect loss of A plus duplication of B.
4. For width changes unpack meaningful bytes in the specified lane order
   and preserve boundaries, identifiers and meaningful sidebands. For
   example, 4 valid bytes followed by 1 final byte on a 32-bit input may
   become one 64-bit transfer with 5 valid bytes. Compare those 5 bytes and
   last, ignore permitted invalid data, and separately check legal packing.
   A zero-byte final marker may still matter.
5. For fixed-point compare raw code, flags and sample identity against
   an independent integer model before assessing the algorithm tolerance.
   For a register use the pre-access state and specified snapshot/commit
   rules. Count effects independently from responses and check collisions.

### Byte packing control

For a low-lane-first, byte-preserving packer, use the following independent
example. Units are hex. On the input the two rows are consecutive accepted
beats. On the output each row is a separate candidate for the same packet.

| Side | Data | Keep | Last | Expected comparison |
| --- | --- | --- | --- | --- |
| In | 44332211 | F | 0 | Append |
| In | CCBBAA55 | 1 | 1 | Append |
| Out | 0000005544332211 | 1F | 1 | Match |
| Out | 1234565544332211 | 1F | 1 | Match |
| Out | 0000005444332211 | 1F | 1 | Mismatch |
| Out | 0000005544332211 | 1F | 0 | Mismatch |
| Out | 0000005544332211 | 0F | 1 | Mismatch |

These checks assume meaningful lanes pack contiguously from lane zero.
A held but corrupted value can pass a stability assertion. Compare the
expected bytes against the output at every required observation.

## Assertions and checker tests

Separate a safety assertion from its antecedent count, observed completion
and bounded response checks. Use the actual clock and reset semantics. For
a synchronous reset that cancels transfers and all bits meaningful, an
example hold check is

```systemverilog
a_hold : assert property (@(posedge clk)
    (!rst && valid && !ready) |=> (rst || (valid && $stable({data, last}))));
```

A source that never raises valid can pass this assertion. Independently
check a known obligation to produce work, including the final legal edge
and a one-edge-late control. Distinguish progress measured in eligible
service opportunities from elapsed cycles. Do not assume fairness is a
fixed maximum wait. A watchdog is a harness limit unless it implements a
documented functional bound under confirmed preconditions.

Test the checker with a legal reference trace, then corrupt one observed
field in a separate fixture. For the [tail example](02-stimulus-and-sampling.md)
drop last on E2, change data on E3 or repeat the output on E4. For a FIFO
already holding A, accept B while presenting B instead of A. Detect the
first mismatch even if A is delivered later and totals match. Capture
the sample edge, transaction key, expected and actual values.

## Optional ordered stream monitor

[ordered_stream_checker.sv](../assets/ordered_stream_checker.sv) is verification
code for a single rising-edge clock, active-high synchronous cancellation,
no empty bypass and an in-order, one-to-one, unmodified stream. Pack all
meaningful data and sidebands into each word, including last if applicable.
Set WIDTH to the positive packed width. Drive the two valid/ready pairs and
words from independent input and output monitors. Give it a sampled reset
before the first transaction.

It checks presented output, order, unknowns and stalled output withdrawal.
It counts accepted, delivered, pending and canceled beats since simulation
start using 64-bit totals. Sample the totals after the edge has settled.
Keep expected traffic, legal stimulus, capacity, time bounds, final drain
and scenario-hit checks in the parent test. Bound the run so the reference
queue cannot grow indefinitely. This monitor cannot detect an old response
identical to a new one. Replace the prediction or matching policy for
transformations, reordering, bypass, unqualified bits or different reset
semantics. Do not add a second competing checker to an existing sound bench.
