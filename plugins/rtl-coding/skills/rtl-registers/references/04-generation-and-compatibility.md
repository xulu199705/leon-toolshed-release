# Generation and compatibility

## Trace the generation path

1. Identify the authoritative sources for field behavior and integrated
   addresses. Locate the project entry point, generator version and options,
   input dependencies, feature flags and owned outputs. Check which generated
   RTL, header, drivers and models the selected build actually uses.
2. Compare the requested behavior to the current public view. Preserve
   existing offsets, reset behavior, access policy and exported symbols
   unless a change is in scope. When sources conflict, show the competing
   definitions and a transaction that exposes the difference.
3. For authorized generation, update the owning input where permitted.
   Inspect the entry point for side effects and prefer isolated output.
   Compare expected outputs, retain unrelated changes and apply only the
   requested files. Keep generated code traceable to its inputs. If the
   generator is unavailable, continue the independent review, identify
   stale outputs and avoid patching a downstream file to hide the mismatch.
4. With hand-maintained designs, derive the requested RTL, documentation
   and constants from the same reviewed field view. Use the existing language
   mode, library, accessors and naming. No new exchange format is required.

Check generated artifacts from the perspective of actual consumers.

| View | Verify |
| --- | --- |
| RTL | Full decoder, write enable, mask and priority, read mux, reset mask, side effects, response buffering and external activation |
| Header | Base and offset units, field masks and shifts, enum encoding, legal access width, signed extraction and whole-width constants |
| Driver | Effective address after pointer arithmetic, endianness, access order, concurrency, retry, polling side effects and timeout |
| Documentation | Read and write meanings, undefined and reserved bits, update events, reset values, example transactions and recovery |
| Verification | Prediction of side effects and volatile values from independent events, including concurrent software and hardware updates |

For example, an 8-bit field at bits [15:8] of a 32-bit register uses mask 0x0000FF00 and shift
8. Validate the input before encoding. A byte offset of 0x20 maps to word
index 8 with 32-bit words. Confirm that the project accessor takes that
unit before passing a constant. Avoid assumptions about language bit-field
layout. A read-modify-write is safe only when the read itself, concurrent
updates and writes to every other affected field are safe.

## Compare both ways

Match stable identities first to find moves and renames. Then replay each
old access at its original location against the new map to detect reuse.
Check added views against previously unused addresses or reserved bits
that old software may write. Include direction, access size, reset defaults,
timing, permissions, units, errors, side effects and interrupt behavior.
Separate source compatibility from deployed binary compatibility. A new
header cannot repair a previously compiled driver.

### Worked software change

The old header declares bit 0 as RW with mask 0x1. The new device has
W1C bits [1:0] with mask 0x3 at the same address. Both are readable.
Assume the low byte is selected, no hardware events occur, and zeros
are safe for all other fields. Compare what the legacy driver writes
with what the new device does.

| Intent | Read | Write | Expected by caller | New stored value |
| --- | --- | --- | --- | --- |
| Legacy set bit 0 | 0x2 | 0x3 | 0x3 | 0x0 |
| Clear only bit 0 | 0x3 | 0x1 | 0x2 | 0x2 |

The old operation loses the pending event on bit 1. For the second row
write the explicit clear mask without a read. That correction works only
for a request to clear bit 0. To set it requires a supported set operation
or keeping the old interface. If the header and RTL disagree within one
release, report the risk and resolve ownership before choosing which to
change. For deliberate incompatibility, identify a safe version or feature
check, affected callers and upgrade order.

## Build a checkable handoff

Use the project's own vector format. For each case include the instance,
address, direction, byte enables, input, pre-state, hardware events by
edge, expected read value and validity mask, post-state, response, side
effect count, applicable clock/reset scenario and allowed latency. Keep
planned results distinct from observations.

- Pair a positive case with a discriminating counterexample. Include first
  and last addresses, a gap, wrong access direction, partial and zero masks,
  both write arrival orders, stalls, collisions, read-clear and restart as
  applicable. Use the [worked writes and reads](02-access-and-effects.md)
  and [snapshot and recovery examples](03-atomicity-and-recovery.md) as
  patterns, adapting each policy to the actual contract.
- Derive selected predictions independently of generated models. One bad
  description can propagate to both RTL and its checker. Trace mismatches
  to the first source, decode or event where the views differ.
- Keep evidence tied to the same revision, top and parameters. Separate
  static agreement, exercised behavior, crossing and recovery checks and
  real software results. State which configurations and activities remain
  unverified. Never read the device to fill a documentation gap.
