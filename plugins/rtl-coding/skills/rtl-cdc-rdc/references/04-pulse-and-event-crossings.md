# Pulse and event crossings

Determine whether the contract permits merging, missing, duplicating or deferring
an event. Distinguish pulse width, time between active edges, inactive gap and
burst length. Use worst-case bounds across supported clock rates.

- **Level or stretched pulse** — Show that the active time spans the required
  sampling window and that the inactive time rearms the detector before another
  event. A longer high level can merge adjacent events.
- **Toggle** — Change a registered phase bit once per accepted event. Synchronize
  it before detecting a change. Two transitions between destination observations
  can cancel. Prove separation for the particular implementation, including
  stalls, clock outages and receiver service time.
- **Handshake** — If the producer can wait, retain the event until acceptance.
  Include acknowledgement and rearm time in the sustainable rate. Busy must
  actually inhibit or buffer new arrivals.
- **Queue** — Bound the backlog if the producer cannot wait. Specify overflow
  behavior when service guarantees are insufficient.

A pulse detector can see a reset-induced transition as a new event. Trace the
two endpoints' initial phases and the consumer enable. Verify that a unilateral
restart cannot cause false delivery or hide the first real event. An unobserved
internal transient is acceptable only with proven suppression at every consumer.
