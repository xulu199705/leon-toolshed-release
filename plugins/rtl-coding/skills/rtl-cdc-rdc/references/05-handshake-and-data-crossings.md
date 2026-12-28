# Handshakes and bundled data

Identify the source acceptance, destination consumption, return acknowledgement
and earliest source reuse. Trace the forward and reverse crossings independently.
For one outstanding transfer, prevent a second overwrite until permitted. For
pipelined transactions track credits, tags or queue entries.

## Control protocol

- A level request must persist until the protocol permits withdrawal. Each new
  acknowledgement must correspond to an outstanding request. In a four-phase
  handshake the acknowledgement may remain high while the request returns low.
  Wait for rearm before reuse.
- In a toggle handshake, track request and acknowledgement parity. Do not change
  phase again before the matching response. Prove any required reset overlap.
- Specify whether acknowledgement means buffered, consumed or completed. The
  source may release the data only when the receiver has secured it.

## Coherent capture

Hold the entire payload and qualifiers stable for the required capture window.
For a direct data path protected by a synchronized control, prove the latest
data arrival precedes the earliest possible capture with setup margin. Keep
the data through the latest permitted capture and hold interval. Include
backpressure and asymmetric delays. Check reverse read data on its own window.

Compare service latency plus acknowledgement and rearm against the required
initiation interval. Check abort and retry on each side of the consumption
point. A restarted protocol can regain alignment while still losing or
duplicating the interrupted transaction.
