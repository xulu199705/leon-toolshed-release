# Error budgets and bit-exact models

## Separate the questions

Define the input set, units, error reference, permitted error and whether input
quantization is inside the budget. Use three matched values per sample.

| Value | Source | Compare |
| --- | --- | --- |
| Ideal y | Original algorithm, unquantized coefficients and enough precision | Basis for the requested accuracy metric |
| Predicted yq | Independent arithmetic with actual coefficient codes and each specified loss of precision | Compare yq with y in the same units |
| Observed output | RTL at the required sample event and configuration | Compare exact codes, timing and flags with the prediction |

Preserve hand-derived cases or an independent project oracle. Copying the DUT
expression into a checker can reproduce its sizing bug. When a mismatch occurs,
identify the earliest discrepant operation on that sample. A valid trace record
includes sample ID, coefficient version, input bits, intermediate raw values
and scales, output bits and flags, acceptance and observation events, and the
precision metric. Mark unobserved internal values as predictions.

## Bound error

- Without overflow, RNE contributes at most half a destination step. Downward
  and toward-zero truncation each have absolute error below one step, with
  different bias. Treat errors from clipping or wrap separately.
- For a linear chain, multiply each local bound by the maximum downstream
  absolute gain and sum the contributions. If the ideal operands are a and b
  with errors ea and eb, the product deviation before local quantization is
  `a × eb + b × ea + ea × eb`. Include coefficient error even for a constant.
- Compare the bound to the requested peak or LSB budget. For relative error
  establish the denominator near zero. For MSE or RMS use the specified
  distribution or dataset, account for bias and correlation, and distinguish
  samples from a worst-case guarantee.
- Quantize again at the actual output. A wider coefficient alone may fail the
  budget after conversion to the original interface. Compare cost, affected
  configuration fields, multiplier width and downstream storage.

### Candidate comparison

Compute `y = x / 3` for integer x in 0 through 6. Require peak absolute error
at most 1/8. Round coefficients and outputs with RNE and keep each product
at full precision until its output conversion. Assume sufficient integer bits.

| Coefficient | Output F | Peak error | Witness x |
| --- | ---: | ---: | --- |
| `U(4,3)` = 3/8 | 3 | 1/4 | 6 |
| `U(5,4)` = 5/16 | 4 | 1/8 | 6 |
| `U(5,4)` = 5/16 | 3 | 1/6 | 5 |
| `U(6,5)` = 11/32 | 3 | 1/12 | 2 and 5 |

With F=3 fixed and coefficient storage allowed to grow, the last candidate
meets the requirement. The third rounds 25/16 to 12/8 at x=5. The first
candidate can match RTL exactly and still fail the algorithm target.

## Optional Python reference

The [reference module](../scripts/fixed_point.py) uses standard-library
integers and `Fraction`. Run the following from the skill's `scripts` directory
with Python 3.10+ or import that directory explicitly. It requires no simulator.

```python
from fractions import Fraction
from fixed_point import accumulator_range, decode, quantize, quantize_value, width_for

policy = dict(rounding="rne", overflow="saturate")
n = decode(0x5d, 7, signed=True)
v = quantize(n, 2, 0, 4, signed=True, **policy)
assert (v.rounded, v.raw, v.bits, v.out_of_range) == (-9, -8, 8, True)
lo, hi = accumulator_range(-16256, 16384, 4)
assert width_for(lo, hi, signed=True) == 18

c = quantize_value(Fraction(1, 3), 5, 6, signed=False, **policy)
errors = []
for x in range(7):
    yq = quantize(x * c.raw, 5, 3, 6, signed=False, **policy)
    assert not c.out_of_range and not yq.out_of_range
    errors.append(abs(Fraction(yq.raw, 8) - Fraction(x, 3)))
assert max(errors) == Fraction(1, 12)
```

`quantize(n, fin, fout, width, ...)` takes a decoded input integer, with
destination width and signedness. `quantize_value(value, fout, width, ...)`
accepts an integer or exact rational in algorithm units before any external
gain or offset. Supply `floor`, `toward_zero` or `rne`, and `saturate` or `wrap`.
The result reports the widened rounded integer, decoded stored integer,
unsigned output bit pattern and post-round range diagnostic. Derive any project
sticky or pre-round flag separately. The helper assumes rounding before range
handling. It does not model pipeline state, X/Z data or a particular IP.
