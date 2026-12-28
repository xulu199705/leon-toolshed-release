# Assertions and verification

Use local sampling clocks for protocol properties and a transaction-level
comparison or suitable multiclock method for end-to-end checks. Reuse project
checkers. Keep assertions compatible with the verification environment.

- At the source check admission, busy behavior, stable data until secured,
  legal pointer updates and capacity. For an input that cannot wait, count
  required arrivals before any internal gating.
- At the destination check that each consumption has an eligible source,
  sidebands remain aligned, and stalled offers obey the protocol. Check the
  return channel against outstanding work.
- Compare identities or ordered payloads, qualifiers and responses for every
  accepted transaction. Equal totals can hide one loss and one duplicate.
  Reconcile outstanding items explicitly at reset boundaries.
- Check recovery separately. A broad reset disable can hide precisely the
  spurious pulse, bad first transfer or stale acknowledgement under review.
  Test any reset during an active transfer, including each side alone when legal.

Vary relative phase, frequency extrema, bursts, stalls and restart order. Where
supported, vary synchronization latency to expose assumptions of lockstep
arrival. Use clock progress and peer response assumptions for liveness. Do not
promise fixed latency unless the contract establishes it.

For changes, compare the original and revised behavior against identical legal
stimuli. Preserve exact cycles when specified and otherwise compare within the
agreed bounds. Record the checks actually performed. Neither simulation nor
formal protocol proofs alone establish physical metastability reliability.
