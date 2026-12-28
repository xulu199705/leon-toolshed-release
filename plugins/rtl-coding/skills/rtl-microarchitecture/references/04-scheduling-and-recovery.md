# Scheduling and recovery

## Schedule each resource

Map the demands of each active transaction onto actual ports, banks, bus
channels, operating units, credits and response slots. Include operations
that occupy multiple cycles and turnarounds between reads and writes.
Check the first and last iteration, overlapping starts and all distinct
phases of the repeating schedule. Account for the time when the consumer
can use each result. A request sitting in a queue is still waiting for
service.

At E0 two reads of different word addresses target a memory with two banks.
Each bank accepts one read per edge. The first read wins any tie, deferred
work may issue at E1 and there are no new requests at E1.

| Bank selector | Word addresses | Banks at E0 | Issued at E0 | Deferred to E1 |
| --- | --- | --- | --- | --- |
| bit 0 | 0 2 | 0 0 | 0 | 2 |
| bit 1 | 0 2 | 0 1 | 0 2 | - |

An idle bank cannot serve a word it does not contain. A new mapping helps
only for verified access patterns. Check another pair such as 0 and 1,
plus the write path, before selecting bit 1. Replication costs storage
and requires coherent updates. Time sharing needs buffering and affects
the response bound. Verify actual port modes and collision behavior.

## Arbitrate and check progress

State the arbiter's scheduling unit, priority, lock duration, when ownership
can change and when fairness state advances. A held offer must retain its
identity until accepted if the protocol requires it. In the example H and
L request continuously, H wins the initial tie and each transfer uses one
service opportunity. The round-robin pointer moves only after transfer.
A dash indicates that no item transfers.

| Edge | Sink ready | Fixed priority transfer | Round-robin transfer |
| --- | --- | --- | --- |
| E0 | 1 | H | H |
| E1 | 0 | - | - |
| E2 | 1 | H | L |
| E3 | 1 | H | H |
| E4 | 0 | - | - |
| E5 | 1 | H | L |

With fixed priority, the same requests and tie decision can recur forever,
starving L even with a continuously ready sink. Here round-robin allows at
most one other successful transfer before a continuously requesting client
is served. Convert service opportunities to cycles only with a bound on
service gaps and any lock or grant overhead. Packet arbitration also needs
bounds on packet length and pauses within a packet.

Trace each blocked operation to what it needs and who can provide it. Include
credit return, response space, locks, clock restart and reset completion.
A dependency cycle needs a reachable simultaneous wait with no independent
release to demonstrate deadlock. Check whether a blocked head prevents
independent work behind it. Reordering needs explicit permissions and a
way to match the correct response. A finite timeout by itself gives no
proof of a protocol violation.

## Recover each in-flight transaction

At each reset, flush, error, cancellation or clock halt, identify the current
owner and the obligations that survive.

| Phase | Decision and evidence |
| --- | --- |
| Offered, unaccepted | May the source withdraw, hold or resend the offer during recovery? |
| Accepted, uncommitted | Identify buffered work, which side drains or cancels it and how consumption is prevented after cancellation. |
| Committed, no response yet | Establish the visible effect and how a lost acknowledgement is recovered without a duplicate effect. |
| Response stalled | Identify who retains the response, recognizes stale work and releases the outstanding slot. |

For example, a write increments a **retained** counter. The target resets
its volatile transaction state and loses the response. The source saw a
request accepted and no acknowledgement. A retry after restart reaches the
counter once. Compare two histories with the same observations at the source.

| History | Increments before reset | Acknowledgements seen | Total if dropped | Total if retried |
| --- | --- | --- | --- | --- |
| Before commit | 0 | 0 | 0 | 1 |
| After commit | 1 | 0 | 1 | 2 |

The target is exactly one increment. Neither unconditional source choice
works in both histories. A retained record atomically associated with the
effect and a stable request identity could permit deduplication. Confirm
its lifetime, ID reuse and response handling. Alternatively prove one
history impossible or use a contract that permits a different outcome.
Without such evidence leave recovery unresolved.

Test planned drain and unexpected reset separately. Define when clocks and
peers are ready, old data and responses cannot leak, and new admissions may
resume. Trace the first new transfer and subsequent ordinary traffic. Check
both directions for unilateral restart and repeated reset during release.

## Compare a refactor

Drive the same legal offers, external stalls, resets and errors in both
designs. Record the first difference in acceptance, presentation, order,
partial updates, commit, response, cancellation or restart. For a fixed
cycle contract, a changed visible edge can reject equivalence even if the
aggregate rate and final payload match. For an allowed range verify all
windows and callers. If equivalence remains unproven, keep the original
behavior and explain what change or evidence would allow the alternative.
