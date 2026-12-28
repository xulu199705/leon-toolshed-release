# Gray-coded crossings

Use a Gray representation for a sampled position or pointer where skipping
intermediate observations is allowed by the protocol. Confirm any tighter
sampling requirement of the selected component.

1. Inspect the actual sequence of source values. Verify single-step changes
   including direction reversals and wrap. A jump, arbitrary reload or truncated
   count range can invalidate adjacency. Analyze reset and flush separately.
2. Register the encoded value before crossing. Synchronize the bits and consume
   the resolved vector. Consider decode hazards before asynchronous controls.
3. Bound path delays and inter-bit skew at the receiving first-stage inputs
   relative to the closest legal source changes. Prevent successive updates
   from overtaking or overlapping at the sampling boundary.
4. On consecutive valid source samples, check that at most one encoded bit
   changes. Check exactly one on a required normal advance and zero on hold.
   Guard the first sample and reset transitions.

A slower receiver may observe multiple changed bits between legitimate samples.
For example, a source can advance `00 → 01 → 11` while the receiver samples only
`00` and `11`. Verify the receiver's permitted history and pointer arithmetic.
Do not claim that a destination one-bit-change assertion is generally valid.
