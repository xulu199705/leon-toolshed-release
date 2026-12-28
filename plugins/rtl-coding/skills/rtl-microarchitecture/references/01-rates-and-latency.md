# Rates and latency

## Normalize the workload

Pick a unit the consumer needs, such as useful samples per second or complete
packets per frame. Keep a conversion for each stage. For a width converter
track enabled bytes and packet boundaries. For a vector multiply count
operations per vector. A burst size in beats says little about the useful
sample rate without lane masks, headers, gaps and partial tails.

For each path record the following when they affect feasibility.

| Quantity | Boundary and units |
| --- | --- |
| Demand | Offered work, compulsory admissions, maximum burst and repeat interval |
| Service | Work per start, initiation interval (II), clock range, interruptions and arbitration share |
| Delay | From which accepted input to first visible output, actual delivery, effect or response |
| Evidence | Specification, source location, configuration, measured interval or stated assumption |

At clock frequency `f`, a stage accepting `P` useful units once every `II`
cycles has ideal capacity `f * P / II`. Calculate the actual average over
the repeating schedule when intervals vary. Include refill, drain, turnaround
and recurring service gaps. Bound each shared resource using the total demand
from all of its clients. Analyze finite bursts separately from persistent load.

For unrelated clocks use elapsed time, worst relevant phase, source rate and
guaranteed sink service over the same interval. Use only jointly reachable
clock combinations. A paused clock may remove a service guarantee entirely.
Do not subtract indices belonging to different clocks.

## Establish necessary bounds

For a fixed integer group II, `K` operations per group and `C` available
operation starts per cycle require `II >= ceil(K/C)` when `C > 0`. If service
can vanish, state who stalls or retains work. For a feedback value consumed
`D` iterations later with earliest reuse after `Lf` cycles, check
`D * II >= Lf` for `D > 0`. Include actual bypass and storage latency.
Meeting the bounds still requires a legal assignment of operations, ports,
intermediate storage and response slots to edges.

Consider one four-product group per cycle at 200 MHz, independent products
and one start per multiplier per cycle. Assume sufficient fetch, join and
write bandwidth. M denotes one million.

| Multipliers | Required M products/s | Available M products/s | Min group II | Max M groups/s | Issue at E0 | Issue at E1 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 800 | 400 | 2 | 100 | A0 A1 | A2 A3 |
| 4 | 800 | 800 | 1 | 200 | A0 A1 A2 A3 | B0 B1 B2 B3 |

Two lanes reduce multiplier demand but need a group tag and partial storage.
Extra pipeline registers leave their start capacity unchanged. For the hard
rate target prefer four lanes if all downstream and supply checks pass,
including [bank conflicts](04-scheduling-and-recovery.md#schedule-each-resource).
A higher clock is an option only if the clock contract permits it and timing
can be demonstrated for the corresponding build.

## Locate first and last delivery

In one domain, name sampling edges E0, E1, ... . If the first input transfers
at E0 and its result can transfer at EL, the transfer latency is L cycles.
A value loaded after E0 into an output register can ordinarily transfer at E1.
Record the edge on which a held result first becomes observable separately
from the edge on which the sink accepts it.

For N consecutive starts at fixed interval II and constant latency L, the
last delivery is at edge `L + (N - 1) * II` under continuous sink service.
Count elapsed cycles separately from the number of observations including
both endpoints. For a serial chain align producer availability with the
consumer's actual sampling edge. For parallel branches trace when matching
results can rendezvous. Count a shared register boundary only once.

A unit has latency 3 and can accept independent work every cycle. With
one feedback chain the next request needs the prior result at its input.
Assume the result is consumable exactly three cycles later with no earlier
bypass, no stalls and no other initiation restriction.

| Workload | Start edges | Delivery edges | Effective II |
| --- | --- | --- | --- |
| Independent | 0 1 2 3 | 3 4 5 6 | 1 |
| Feedback | 0 3 6 9 | 3 6 9 12 | 3 |

In the independent case the fourth input and first output both transfer at E3.
Interleaving independent feedback chains might fill the pipeline. Check context
availability, per-chain state, tags and ordering before counting that gain.
For variable backpressure, derive a separate worst-case bound or show why
delivery can be delayed indefinitely.
