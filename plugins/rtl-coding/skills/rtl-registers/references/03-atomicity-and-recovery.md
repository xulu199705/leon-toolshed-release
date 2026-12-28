# Atomicity and recovery

## Multiword observations

Identify the physical producer, the time it becomes observable and the
identity of the reader. Two individually valid words can describe a value
that never existed during the read.

A 64-bit counter is read in two 32-bit words, low first. A coherent snapshot
captures both parts at the first read. The live counter advances once before
the high read. Compare the reconstructed values.

| At low read | At high read | Live halves combined | Snapshot combined |
| --- | --- | --- | --- |
| 0x00000001FFFFFFFF | 0x0000000200000000 | 0x00000002FFFFFFFF | 0x00000001FFFFFFFF |
| 0x0000000200000000 | 0x0000000200000001 | 0x0000000200000000 | 0x0000000200000000 |

- For hardware snapshots, specify the full capture event, lifetime, release,
  read order, reset and behavior on a repeated low read or high read first.
  A second reader can replace the first reader's snapshot. Require exclusion,
  per-reader state or a version check according to real concurrency.
- High-low-high retry needs three ordered, side-effect-free reads of coherent
  live parts of the same monotonically increasing value. Exclude reset, reload
  and full wrap during the sequence. Accept matching highs, otherwise retry
  within a bound and return an explicit failure on exhaustion. Check that a
  stable interval is achievable. Two equal high reads do not validate low
  and high words independently synchronized across domains.

## Shadow writes and activation

Separate the writable shadow, the frozen payload of a submission and the
active configuration. Define how partial writes accumulate and whether a
complete set is required. Capture all fields and the submission identity
together. Hold until the transfer contract releases them. Decide whether
new shadow writes are buffered separately, rejected or delayed while busy.
Keep the target update atomic at the agreed sample or frame boundary.

For each acknowledgement name what it guarantees. Distinguish bus acceptance,
enqueue, delivery, activation and software-visible confirmation. Locate all
forward and return crossings. Independently synchronizing related bits can
produce a mixed configuration, and a transient acknowledgement can disappear.

### Worked recovery

Assume a two-word shadow with a single pending slot. Writes to a separate
shadow are allowed while busy. A successful command response confirms
enqueue only. The target clock stops before delivery. A destination reset
invalidates the active value. In this example the source keeps the frozen
pair and busy until a coordinated abort confirms the old request cannot
be consumed. The abort is reported to software. No automatic replay occurs.

| Event | Shadow pair | Frozen pair | Busy | Active pair | Result seen by software |
| --- | --- | --- | --- | --- | --- |
| Prepare | A B | - | 0 | X Y | idle |
| Enqueue | A B | A B | 1 | X Y | queued |
| Edit while stopped | C B | A B | 1 | X Y | queued |
| Target reset | C B | A B | 1 | - | queued |
| Abort confirmed | C B | - | 0 | - | canceled |
| Submit new pair | C D | C D | 1 | - | queued |
| Stale confirmation rejected | C D | C D | 1 | - | queued |
| Target activates | C D | C D | 1 | C D | queued |
| Matching confirmation | C D | - | 0 | C D | applied |

The abort requires a functioning recovery path and exclusion of stale
requests and confirmations before reuse. Include clock restart and peer
readiness in that proof. This example assumes a confirmed pre-activation
abort. If the target might have committed before reset and no reliable
record survives, report the outcome as unresolved. Do not infer cancellation
from timeout or clear busy optimistically. Verify that an old return cannot
complete the new submission, including when sequence numbers wrap or reset.

## Interrupts and reset

Trace raw events, sticky pending state, enable, masking, reported status
and the outgoing interrupt separately. Test an event while masked, unmasking
a pending event, an asserted level during clear and coincident arrival and
clear. If one sticky bit coalesces multiple arrivals, it cannot guarantee
a count of events. When every event matters, check storage, rate and overflow
against the service budget.

For each phase including a captured half-write, an unread snapshot and an
already executed command, record who owes a response or effect after source,
target or joint reset. Include stopped clocks and independent resets within
one clock domain. Define draining, cancellation, error or retention and the
first subsequent legal access. Planned draining cannot handle an unexpected
reset by itself. Require durable completion evidence, idempotency for the
actual operation or duplicate suppression before retrying an uncertain
effect. Keep behavioral checks separate from CDC and RDC evidence.
