# Buffering and backpressure

## Draw the storage boundary

Specify the common unit, starting occupancy and what counts as a usable slot
in this configuration. Distinguish space for payload, metadata, descriptors,
requests and responses. State whether an output register can store an extra
item or mirrors the head already counted in a FIFO. Check read latency,
flag latency and whether the front word is visible before a read request.

For edge k let Q[k] be work inside the boundary **before** the edge.
A[k] is new accepted work, D[k] delivered work and X[k] work cancelled by
an allowed event. Use consistent units and account for each disposition once.

```text
Q[k+1] = Q[k] + A[k] - D[k] - X[k]
0 <= Q[k+1] <= usable_capacity
```

For required capacity, include all **compulsory** arrivals, even if the
candidate would reject them. Check that a deasserted ready really stops
the source in time. A trace clipped by overflow or premature backpressure
can understate the requirement. Count initial work even for an idle trace.

## Budget reserved space

Distinguish physical occupancy from promises. A pending read that cannot
be stopped reserves a destination before issue. With one return per read,
a return moves a reservation to stored data, leaving their sum unchanged.
When Q already counts that pending transaction, do not add the reservation
a second time. Release capacity on guaranteed consumption or cancellation.
Account for the delay before the source can safely reuse a released credit.

If a stop decision still permits r additional arrivals and no service is
guaranteed, leave at least r reachable free slots at that point. Include
arrivals on the decision edge according to the actual sampling convention.
Trace simultaneous enqueue and dequeue at full, empty bypass, slot replacement,
wrap, prefetch and first transfer after restart. A free count alone does not
guarantee a write port or allow a full FIFO to accept a push on a pop.

## Handle width and clock changes

- Compare valid bytes and packet boundaries. A partial output word can occupy
  a whole slot and a packet end can need space even for zero useful bytes.
- Bound partial assemblies, buffered complete words and outstanding metadata
  separately. Include lane or bank restrictions that prevent packing.
- For asynchronous queues use each domain's accepted transfers, visibility
  of credits and restart rules. Use a common time reference for capacity
  analysis while keeping each side's local acceptance edge.

## Check a transient stall

The output slot starts with A. At E0 and E1 the sink is stalled but B and C
must still be accepted before the throttle takes effect. From E2 there are
no new inputs and the sink accepts every cycle. The slot is included in
the counts. A dash means none.

| Edge | Before | Accepted | Delivered | Count after | After |
| --- | --- | --- | --- | --- | --- |
| E0 | A | B | - | 2 | A B |
| E1 | A B | C | - | 3 | A B C |
| E2 | A B C | - | A | 2 | B C |
| E3 | B C | - | B | 1 | C |
| E4 | C | - | C | 0 | - |

A two-slot design fails at E1. The trace requires at least three usable slots
or a change that stops the source earlier within its admission contract.
Validate order and holding of A through E2, including the accepting edge.
For a more general guarantee cover all allowed prefixes, starting states,
service phases and repeat patterns or derive an invariant that bounds them.

## Test repeated stalls

A compulsory arrival every cycle and one blocked cycle in every four can
defeat any fixed depth. Assume no cancellations, no bypass, and best possible
service of one item on every unblocked edge. The first edge of each period
is blocked.

| Period | Arrivals | Max departures | Minimum backlog from empty |
| --- | --- | --- | --- |
| 1 | 4 | 3 | 1 |
| 2 | 4 | 3 | 2 |
| 3 | 4 | 3 | 3 |

Every additional period increases the lower bound by one. A single-cycle
maximum stall supplies no finite lossless depth here. Increase service,
limit admission or obtain an explicit loss policy. When the average rates
do fit, still check the largest burst against minimum service over **every**
relevant interval, especially immediately after prior service gaps.
