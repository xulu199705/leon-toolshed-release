# Quantization and overflow

Specify each conversion separately, including the input encoding and scale,
target limits, discarded bits, tie rule, operation order and flags. If the
specification just says "round", give distinguishing values such as ±0.5,
±1.5 and ±2.5. Check whether clipping is symmetric, asymmetric or custom.

## Compute a rounded integer

Let n be the decoded signed or unsigned integer and `d = Fin − Fout`.
For d below zero multiply by `2^(-d)` after widening. For d equal to zero
keep the integer and still check the new range. For positive d use the
following exact calculation.

```text
m = 2^d
q = floor(n / m)
r = n - q*m    with 0 <= r < m
```

| Rule | Result before range handling |
| --- | --- |
| Floor | q |
| Toward zero | q + 1 when n is negative and r is nonzero, otherwise q |
| Round to nearest, ties to even (RNE) | q + 1 when 2r exceeds m, or 2r equals m and q is odd, otherwise q |

This uses a floor quotient even for negative inputs. With d=2 and n=−5,
floor produces −2 and toward zero produces −1. For n=−6, q=−2 and r=2,
so RNE keeps −2. For n=−10, q=−3 and r=2, so RNE increments to −2.
Adding half a unit before dropping bits chooses the higher tie even when
the lower one is even.

For a bit implementation using the floor quotient, increment for RNE if the
highest discarded bit is set and either a lower discarded bit is set or the
retained integer is odd. At d=1 the OR of lower bits is false. At d=0 omit
the entire rounding-bit selection. Handle d at or beyond the source width by
mathematical sign or zero extension, or reject it only if the contract excludes
it. Keep room for carry and the signed interpretation of the increment.

## Apply the specified range policy

For a round-then-limit contract, compare the widened rounded value z to the
destination limits before storing bits. For saturation choose the nearest limit
when z lies outside. For wrap, reduce z modulo `2^W` to a nonnegative residue,
then decode with the target signedness. Compare in a type able to represent both
the negative and positive limits, including a signed source into an unsigned
destination. If clipping precedes rounding, model that order and its thresholds
explicitly.

Track input overrange, discarded nonzero bits, overflow after rounding and any
sticky status independently. Define whether each flag is per-sample, latched
until clear, or suppressed on an invalid cycle. A wrap mode need not expose a
saturation flag. Check flag and data on the same accepted sample.

### Boundary vectors

For `S(7,2)` to `S(4,0)` with RNE, use the following alternative policies.
The flag column measures overflow of the rounded integer before storage.

| Input raw | Rounded | Saturate | Flag | Wrap |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 0 | 0 | 0 |
| -2 | 0 | 0 | 0 | 0 |
| 6 | 2 | 2 | 0 | 2 |
| -6 | -2 | -2 | 0 | -2 |
| 10 | 2 | 2 | 0 | 2 |
| -10 | -2 | -2 | 0 | -2 |
| 29 | 7 | 7 | 0 | 7 |
| 30 | 8 | 7 | 1 | -8 |
| -34 | -8 | -8 | 0 | -8 |
| -35 | -9 | -8 | 1 | 7 |

A payload-only test misses differences between 29 and 30 or between −34 and
−35 after saturation. To test operation order, take two raw inputs of 2 at
F=2. RNE to F=0 on each produces 0 + 0. Adding first and rounding only once
produces 1. Preserve both quantization locations and their order during edits.
