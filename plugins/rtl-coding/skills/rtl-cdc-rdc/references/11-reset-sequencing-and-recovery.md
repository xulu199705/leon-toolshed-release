# Reset sequencing and recovery

For each transfer, define what happens before acceptance, after acceptance,
after a side effect, and before the response returns. Identify who owns any
remaining work. Specify completion, discard, retry or error for each phase.
A replay of a non-idempotent operation needs a duplicate-prevention guarantee.

| Scenario | Check at the actual consumer |
| --- | --- |
| Joint reset with staggered release | Compatible initial states, no premature traffic, first valid transfer |
| Source-only reset | No reset-induced phase transition consumed as an event, no stale return accepted |
| Destination-only reset | No lost acknowledgement trapping the source, no duplicate consumption |
| Outstanding transfer, full or nonempty queue, backpressure | Policy for each accepted item, pending output and partial packet |
| Clock stopped, switched or restarted | Which actions still work, restart order and freedom from circular waits |
| Reassertion during release | Minimum spacing, partially initialized state and stale responses |

Check false events, lost work and progress in **both** unilateral cases. If a
scenario is unreachable, cite the enforced ordering or exclusion. A software
sequence needs a demonstrated guarantee for the reset sources it claims to cover.

For a planned reset, consider stopping admission, draining or cancelling work,
then isolating and resetting. Unexpected resets cannot rely on advance draining.
Resume only after required clocks are available, state is compatible and peers
are ready. Pass readiness safely between domains. Verify the first new transfer
and subsequent ordinary traffic. State clock and peer-response assumptions
for any claim of eventual progress.
