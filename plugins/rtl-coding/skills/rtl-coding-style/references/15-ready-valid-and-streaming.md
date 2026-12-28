# Same-Clock Ready/Valid and AXI Channels

## Establish the transfer contract

Identify the source, sink, sampling edge, reset behavior, payload, sidebands,
capacity, allowed outstanding work, latency and required rate for each channel.
Check whether a pending offer can change or be withdrawn. Apply AXI obligations
only to AXI or to a local protocol that adopts them. Some local protocols
sample a changing value or permit cancellation.

Outside reset, count a transfer on the sampling edge with `valid && ready`
(`fire`). Apply the specified default for an omitted signal. Track input and
output events separately. A source can create an offer before acceptance.
Advance the **presented** beat on its own transfer, independent of upstream
prefetch into other free slots. Count a packet end on `fire && last`.

Use the crossing rules for different clocks or independent reset recovery.
A same-clock handshake alone cannot transport data across asynchronous clocks.

## AXI channel dependencies

- Once an offer is due, the source must assert `VALID` without waiting for
  `READY`, including a registered or remembered readiness condition. The
  receiver may wait for `VALID` before asserting `READY`. Two sides waiting
  for each other can deadlock even with no combinational loop.
- Keep `VALID` asserted and all required information stable from a stalled
  offer through the accepting edge. After acceptance a new beat can follow
  immediately with `VALID` still high. Clear source valid signals during
  reset and obey the protocol's release timing.
- Do not create combinational paths from interface inputs to outputs at
  AXI boundaries. Also check the connected system for combinational loops
  and long backpressure paths.

### AXI4-Stream

Hold `TVALID`, meaningful `TDATA` bytes and applicable `TKEEP`, `TSTRB`,
`TLAST`, `TUSER`, `TID` and `TDEST` information together. Check the configured
byte qualifiers and metadata mapping. Ignore don't-care bytes in a protocol
checker unless the project requires whole-bus stability. Preserve packet
boundaries, including an accepted `TLAST` with no kept bytes where supported.
A gap in `TVALID` does not end a packet. Check byte and packet conservation
across width changes instead of requiring equal input and output beat counts.

### AXI4-Lite

- Treat AW, W, B, AR and R as separate handshakes. The manager must allow AW
  and W to progress without waiting for either channel's `READY` to issue
  the other. Accept AW first, W first or both together. A subordinate may
  wait for both offers before accepting either if the rate contract permits.
- Once accepted, retain each address and control or data and `WSTRB` until
  paired in order. Never require an already accepted offer to reappear.
  Apply each specified write effect exactly once for the pair. After both
  handshakes issue one B response without waiting for `BREADY`. Hold
  `BVALID` and `BRESP` through a stall.
- Memory targets honor byte strobes. Check the documented peripheral policy
  for full-width-only writes, unsupported masks, partial and zero strobes.
  With byte enables, an all-zero mask updates no bytes. Even a no-op write
  that was accepted needs a response.
- For each accepted AR, return one R response without waiting for `RREADY`.
  Hold `RVALID`, `RDATA` and `RRESP` as required until accepted. Account for
  simultaneous reads and writes, read side effects, errors and response
  capacity. Never acknowledge work that will be dropped when both arrive.
- Limit acceptance to the supported number of outstanding requests. Do not
  apply Lite's single-beat assumptions to full AXI4. Check its burst length,
  last beat, ID, ordering and response rules against the selected profile.

## Storage and progress

Select direct paths, elastic stages, skid buffers or register slices against
the specified latency and throughput. Budget space for all beats that can
still be accepted while backpressure propagates. Check simultaneous enqueue
and dequeue, empty bypass, full behavior and restart. Never change buffering
or add a cycle during a [style refactor](09-sequential-logic.md#module-outputs).

Test consecutive transfers, ready before valid, a sink waiting for valid,
long stalls on the last beat, release, and reset with work pending. For Lite,
vary AW/W order and spacing, stall B and R independently, and check effects
and responses against the accepted requests. Track expected transactions
independently of the DUT. Reconcile received, pending and explicitly canceled
work at completion, including ordering and contents.

A [hold assertion](13-assertions-and-x-handling.md#runtime-checks) can pass
vacuously when no offer appears. Confirm the scenario was reached and expected
work completed. For a progress check state the source obligation and the
environment's readiness or fairness assumptions. An arbitrary timeout alone
cannot prove a protocol violation.
