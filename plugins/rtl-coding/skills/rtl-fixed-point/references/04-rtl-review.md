# Generate and review arithmetic RTL

## Follow the expression to the first difference

Use the active language per file, parameter overrides, generated branches,
coefficient revision and instantiated IP modes. Trace a concrete sample.
For each operator record input types, expression width and signedness, full
mathematical result, effective bits and next consumer. Include assignment
context, self-determined subexpressions, literal widths, casts and port
boundaries. Keep a numerical discrepancy distinct from a sample that arrived
on the wrong cycle or used a different coefficient.

1. Decode at the source width. Match the binary points before addition,
   subtraction or comparison. For signed arithmetic with an unsigned source,
   prepend a zero sign bit before signed interpretation. Sign-extend the
   signed operand. Check whether a concatenation, part-select, mixed ternary
   or parameter conversion changed the type.
2. Widen **before** an operation that can overflow. A signed cast changes
   interpretation at its operand's width. It cannot restore a lost carry.
   For left shifts retain the required high bits. For right shifts verify
   the left operand is signed when sign fill is intended. Arithmetic shift
   and toward-zero division can disagree on negative inputs.
3. At each multiply, add or narrowing stage compare full precision and actual
   storage against [range bounds](01-formats-and-ranges.md). Form the
   [rounded candidate](02-quantization.md) in a widened type, then compare
   against explicitly sized limits in the intended signedness. Trace the
   flag before discarding high bits.
4. For a required DSP implementation, map operands, modes, internal register
   enables, rounding, cascade, saturation and latency to the actual configuration.
   Preserve the project wrapper and simulation libraries. Confirm physical
   mapping and timing from matching build evidence separately.

For example, a raw unsigned 8-bit operand `0xFF` represents +255. A same-width
`$signed` cast makes it −1. For addition to signed 8-bit −1 with a 10-bit
result, extend the unsigned source with two zeros and the signed source with
two sign bits, interpret both as signed, then add. The expected result is
254. Also check 0 + (−1) to catch inadvertent zero extension of the other
operand. Keep Verilog-2001 compatible by using explicitly sized intermediate
nets and supported casts instead of SystemVerilog-only types or assertions.

## Guard the parameter boundaries

- Use well-formed declaration widths for every legal configuration, including
  single-bit, zero-discard, one-discard and widening cases. At zero discard
  no guard bit exists. At one discard the sticky contribution is zero.
  Separate generate branches or equivalent safe constructions prevent
  out-of-range selects and zero-width vectors at elaboration.
- For variable shifts check the allowed minimum, maximum and encoded unused
  values, including shifts as wide as the operand when supported. Bound both
  data and shift arithmetic before shifting. Keep any required bypass latency.
- Reject illegal configurations for the intended reason at a safe stage.
  Do not rely on a runtime assertion to repair an invalid declaration. Record
  which parameter combinations were actually elaborated or simulated.

## Check sample ownership

Trace data, valid, ready or clock enable, flags, coefficient version and
sample identity across every register. Distinguish initial presentation from
acceptance. In a hold-until-accepted interface, a stalled output sample retains
its flags through the accepting edge. For a nonstallable IP, account for the
remaining outputs in the downstream capacity. Apply reset, flush and clear
priority to pending samples and any sticky state.

For a specific positive control use RNE from `S(7,2)` to `S(4,0)` with
saturation and a per-sample post-round overflow flag. Keep output valid high.

| Output edge | Ready | Source raw code for this output | Output bits | Flag |
| --- | ---: | ---: | ---: | ---: |
| E0 | 0 | 30 | 0x7 | 1 |
| E1 | 0 | 30 | 0x7 | 1 |
| E2 | 1 | 30 | 0x7 | 1 |
| E3 | 1 | 29 | 0x7 | 0 |

Only two outputs are accepted. A checker comparing bits alone misses an early
flag change or a one-sample delay. Also exercise consecutive extrema, zero,
both sides of negative and positive ties, clear on the final accumulation,
pending data across reset and a coefficient update at a sample boundary.
Count valid accepted work and check completion so an idle trace cannot pass.

For RTL edits reuse the project's checks. Use independent small-domain
enumeration where practical. For larger domains disclose sample limits.
Report the earliest mismatching code, its node and edge, an input that
distinguishes the alternatives, the expected correction and the affected
interfaces. Keep mathematical, RTL, cross-domain and post-route evidence
separate.
