# Formats and integer ranges

## Normalize the values

Keep the incoming bit pattern b, the decoded integer n and the physical value
separate. In `S(W,F)`, W includes the sign. The binary step is `2^(-F)`.
Use the project's external gain, zero point and units separately.

| Representation | Inclusive raw range | Decode W valid bits |
| --- | --- | --- |
| `U(W,F)` | 0 to `2^W − 1` | n = b |
| `S(W,F)` | `−2^(W−1)` to `2^(W−1) − 1` | For a set sign bit subtract `2^W` from b |

Require a positive integer W. Integer F can be zero or outside the word if the
project uses such scales. Check that b fits before decoding. To encode n, check
its range first, then retain its low W bits. A deliberate wrap belongs at an
explicit [conversion boundary](02-quantization.md).

For Q1.7 the integer digit may include the sign (8 bits) or exclude it (9 bits).
For `S(8,7)` the codes `0x80`, `0xFF` and `0x7F` represent −1, −1/128 and
127/128. A raw negative value printed as an unsigned decimal can masquerade as
an arithmetic error. Resolve the active width before interpreting a log.

Trace the smallest relevant operation graph. For each node keep its operands,
scale, full raw bounds, actual stored W and F, quantization and source of the
legal input range. Distinguish a guaranteed operating envelope from a few
observed samples. Use the full domain for a conservative bound when necessary.

## Propagate full precision

- For **addition, subtraction and comparison**, align physical units first. Set F to the larger
  input F and left-shift each raw value by the difference in a widened type.
  For aligned intervals A and B use `[Alo + Blo, Ahi + Bhi]` for addition
  and `[Alo − Bhi, Ahi − Blo]` for subtraction. Comparing unequal binary
  points without alignment compares different units.
- For **negation and magnitude**, the absolute value of the minimum negative
  code may need one more signed bit. `abs(−128)` fits in 8 unsigned or 9
  signed bits. Widen before negation. A mixed `U(8,0) + S(8,0)` sum spans
  [−128, 382] and needs 10 signed bits. Use both `255 + (−1)` and `0 + (−1)`
  to expose incorrect extension or a coincidentally correct low byte.
- For **multiplication**, the full F is the sum of the two input F values. On an
  independent rectangular domain take min and max of the four endpoint
  products. For coupled operands check reachability. Squaring cannot give
  negative values and may reach zero inside the interval. For fixed coefficients
  use their stored codes for the hardware range and their specified values for
  the algorithm error.
- For **accumulation**, start with the actual initial value. Add only enabled terms
  at the active scale. Bound every prefix and intermediate tree node before
  applying any storage loss. With N independent terms from [lo, hi] at one
  scale and no intermediate quantization, every prefix including reset lies in
  `[initial + N × min(0,lo), initial + N × max(0,hi)]`. For feedback with
  intermediate quantization, propagate through that operation each update.
  Check whether the final term is included on a simultaneous clear or emit.

For an indefinite sum, a finite passing trace cannot establish a bound.
If a positive term can repeat forever with no clear or attenuation, any fixed
signed accumulator eventually overflows. Request the maximum update count or
derive a reachable invariant. If clipping is required, bound intermediate
arithmetic and report clipping separately.

## Justify width and margin

Use the smallest positive W whose range includes both raw endpoints. For
unsigned storage reject negative endpoints unless a conversion is specified.
Report lower and upper spare codes against the stored limits. A conservative
interval proves a sufficient width. Claim a minimum only with a reachable
counterexample at the next smaller width or a proof that the limit is tight.

Example with independent full-domain `S(8,7)` products, accumulated from zero
without intermediate rounding, all at F=14.

| Terms | Raw minimum | Raw maximum | Minimum signed W |
| --- | ---: | ---: | ---: |
| 1 | -16256 | 16384 | 16 |
| 2 | -32512 | 32768 | 17 |
| 3 | -48768 | 49152 | 17 |
| 4 | -65024 | 65536 | 18 |

Four pairs of `0x80 × 0x80` yield raw 65536. In 17 bits the upper limit is
65535 and wrap gives −65536, changing +4 to −4. For a balanced tree, two-term
partial sums also need 17 bits. A wider final adder cannot restore lost carries.
