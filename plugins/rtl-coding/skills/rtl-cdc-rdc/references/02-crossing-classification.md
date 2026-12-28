# Path inventory and structure selection

Follow the data or event from its source to the logic that consumes it. Include
external inputs without a source clock. Give each direction a stable path ID and
associate related data, qualifiers, feedback and reconvergent paths with one
transaction. Reuse the IDs for constraints, tests and findings.

| Field | Information to capture |
| --- | --- |
| Path | ID, scenario, hierarchy or snippet, producer, transfer direction, actual consumer |
| Domains | Clocks and relationship, rate bounds, stops, reset roots and independent restart capability |
| Contract | Acceptance event, stability window, minimum separation, burst bound, flow control, allowable loss, order and latency |
| Implementation | Existing or proposed structure, assumptions, reset disposition and first legal transfer |
| Evidence | Separate functional, CDC, RDC and timing results with references and unresolved inputs |

## Choose by meaning

| Consumer needs | Candidate | Disqualifying condition to check |
| --- | --- | --- |
| Latest stable level | Multi-stage level synchronizer | A required intermediate state may be missed |
| Independent flags | One chain per flag | A combination is decoded as a coherent word |
| Separable events | Stretch or toggle | No bound on event spacing or destination outage |
| Every event | Acknowledged request or buffered transfer | New arrivals can overrun the available capacity |
| One coherent word | Bundled data with handshake | Data can change before capture |
| Sampled position or pointer | Registered Gray encoding | Source can jump, or consumer needs every intermediate value |
| Sustained traffic | Asynchronous FIFO or protocol bridge | Capacity or transaction behavior is unspecified |

Compare the fastest arrivals with the minimum guaranteed service, including
return latency and stalls. If the producer cannot wait and the backlog is
unbounded, no finite buffer guarantees lossless delivery. Report that conflict.

For example, a one-cycle event at 250 MHz lasts 4 ns. With unrelated 100 MHz
sampling, the event can fit between edges 10 ns apart. Direct level sampling
fails an every-event requirement. Independent-reset recovery remains a separate
question even after the pulse transfer is corrected.
