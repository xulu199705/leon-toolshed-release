# Parameterization and Boundary Cases

## Public contract

Separate [tunable parameters](04-constants-and-parameters.md#parameterized-objects)
from derived constants. Establish legal values, units, signedness, defaults
and relationships from the specification and callers. Check named overrides
and any configuration supplied by the build. Preserve public names, types,
defaults and interpretation during style edits.

- Document whether zero disables a feature, selects bypass or is illegal.
  Never infer these choices from a name. Specify latency and behavior of
  status, data and handshake signals in bypass or single-entry modes.
- Account for conversions at the parameter boundary. A narrow or unsigned
  declaration can truncate or reinterpret an override before a local check.
  Validate raw overrides upstream if the conversion can mask an error.
- Enforce actual restrictions with
  [parameter checks](13-assertions-and-x-handling.md#parameter-checks).
  Make port ranges, array bounds, divisors, shifts, replication counts and
  part-selects safe before startup. Reject invalid inputs at configuration
  time when the language cannot safely elaborate them. A safe internal
  placeholder must never silently turn an illegal request into a valid one.

## Width and indexing

For a positive count `N`, distinguish an **index** (`0` through `N-1`) from
an **occupancy** (`0` through `N`). In SystemVerilog, the following assumes
`N + 1` is representable in the expression type.

```systemverilog
localparam int unsigned INDEX_WIDTH = (N > 1) ? $clog2(N) : 1;
localparam int unsigned COUNT_WIDTH = $clog2(N + 1);
```

- `$clog2(1)` is zero. A declaration `[-1:0]` has two bits. Use a positive
  storage width or remove unused state structurally. If zero is legal,
  guard both widths and every use, including the interface. Avoid zero-width
  slices and invalid arithmetic even in single-entry designs.
- For strict Verilog-2001, use a verified constant function or explicit
  constant expression available where the dimension is declared. Do not
  assume `$clog2` support. Check port widths as well as internal storage.
- Widen operands **before** adding, multiplying or shifting when intermediate
  results could overflow. Check signed comparisons, unsized constants and
  narrowing at the destination. A cast after truncation cannot recover bits.
- A wide enough index can encode unused values. For a circular index with
  `N = 3`, wrap from 2 to 0 on the advance event. Binary overflow alone
  would visit 3. With `N = 1` the only legal index is 0. Guard external
  indices and check the invalid-index policy. Respect requirements such
  as a power-of-two depth where the chosen structure actually needs them.

## Configuration matrix

Choose representative cases within the requested scope. Label each as
supported, intentionally rejected or unspecified before judging the result.

| Case | What to check |
| --- | --- |
| Default and actual overrides | Effective values, interface shape, latency and downstream assumptions |
| Minimum, 0 and 1 where relevant | Disabled or bypass path, legal widths, empty loops and single-entry behavior |
| Odd or non-power-of-two value | Last legal index, wrap, partial groups, byte enables and invalid encodings |
| Power of two and its neighbors | Width transitions, full versus empty, carry and terminal counts |
| Maximum or largest feasible case | Intermediate precision, resource growth and tool limits |
| Interacting options | Each [generate branch](14-generate-and-elaboration.md#check-the-elaborated-structure), conflicting combinations and boundary relationships |
| Invalid configuration | Expected rejection at the intended stage for the intended reason |

For changed configurations, distinguish source review, compile, elaboration
and functional checks. Record values actually exercised, expected failures,
untested combinations and why. Compiling the default configuration cannot
establish support for the whole range.
