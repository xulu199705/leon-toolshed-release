# Protocol crossings

Use a bridge whose contract covers all channels. Trace handshakes in the local
clock domain at each end. Synchronizing `valid`, `ready` and a payload separately
can invent a transfer or split a data word.

## Streaming

Transfer data and all meaningful sidebands as a unit. Include byte qualifiers,
packet boundaries, identifiers and error indications. Check stability under
stall when required. A delayed return of backpressure requires capacity for
transfers already accepted. Account for packing, framing and partial words.

Compare the sequence of accepted items on each side after the specified
transformation. Check continuous throughput, start and end of packet, prolonged
backpressure and restart in the middle of a packet.

## Multiple channels

Map each command, address, payload and response channel to its actual acceptance
event. Keep independent channels independent while preserving required pairing,
ordering, credits, IDs, outstanding limits and error responses. Verify that
no channel waits on an event that it is also blocking.

For reset or clock loss, locate externally visible side effects before deciding
whether a retry is safe. Specify who completes or cancels pending responses and
how stale responses are prevented from matching new requests.
