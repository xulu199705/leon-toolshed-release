# Single-bit synchronization

Use a level synchronizer when intermediate values may be skipped and the level
remains stable long enough for the chosen receiver. Establish the minimum input
dwell time against the slowest sampling opportunity, including gating and clock
switches. Treat unbounded interruptions as a separate operating mode.

## Trace the chain

- Prefer a registered source when controllable. Inspect combinational glitches,
  external bounce and short transitions. Synchronization alone does not debounce.
- Follow the first sampling stage through the final destination register. Ensure
  a common receiving clock and compatible sampling enables. Keep intermediate
  stages private to the chain. Reject intermediate taps into functional logic
  and combinational processing that reduces resolution time or breaks the chain.
- Verify that implementation preserved the intended stages. Assess available
  settling time and reliability with target-specific evidence. More stages
  add latency and cannot recover an event missed by the first sampler.

## Check reconvergence

Prefer one synchronized copy distributed to consumers with the same clock and
reset requirements. Independent captures may differ by a cycle. Trace fanout
through edge detectors, enables and state decoders. Examine every legal relative
arrival order, including different reset releases.

A vector of chains works for independent flags only. If the receiver needs a
particular combination, transfer one encoded event or use a coherent handshake.
Sampling an arbitrary word twice and observing equality is insufficient when
mixed values can persist.
