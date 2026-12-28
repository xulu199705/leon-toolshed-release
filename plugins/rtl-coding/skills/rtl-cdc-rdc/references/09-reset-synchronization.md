# Reset synchronization

Start with the reset waveform required at the actual receiving registers.
Polarity and the timing of assertion and release are independent choices.
Preserve the project contract and any stricter block-specific requirements.

- **Synchronous reset** — Verify that the consuming clock runs and a qualifying
  edge occurs. Check setup, hold, minimum duration and priority against enables.
  Condition an asynchronous input before synchronous use. A stopped clock
  cannot apply a synchronous reset until an eligible edge occurs.
- **Asynchronous assertion** — Check the minimum pulse width and glitch-free
  path, including reset source selection and gating. Synchronize release to
  each receiving clock. Check recovery and removal at actual endpoints and
  verify that distribution skew is acceptable.
- **Distribution** — Prefer a common release for logic that must restart
  together within one domain. If release chains differ, analyze their relative
  arrival and reconvergence. Gate transactions on coordinated readiness when
  release order matters. Check reset reassertion during release.

Synchronize or otherwise qualify external status and clock-valid signals before
functional logic uses them. Trace how their loss and recovery affect reset and
clock controls. Synchronizing release alone cannot protect data consumers when
an upstream register changes asynchronously on reset assertion.
