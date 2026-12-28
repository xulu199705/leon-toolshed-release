# Signal Widths, Arithmetic, and Number Formatting

## Literal widths

Give number literals explicit widths. The following exceptions are allowed.

- Decimal integers in static bounds, constant expressions and `genvar`
  loop control may omit widths when their range and signedness are safe.
  This exception does not apply to arithmetic on datapath signals.
- A unit increment may use `1'b1` for unsigned data where the result width
  is established. Keep signed expressions signed.
- In SystemVerilog a size cast such as `DATA_WIDTH'(1)` can set the width.
  Use `'0` for a context-sized zero fill. In Verilog-2001 use a sized literal
  or `{DATA_WIDTH{1'b0}}` for a positive width.
- Literals assigned to `byte`, `shortint`, `int`, `integer`, or `longint`
  need no explicit width.

## Connections and slices

Match the width of every port connection to its declaration. Prefer explicit
extension or truncation wherever practical.

Use a bit slice only when selecting or assigning part of a vector. Refer to
the whole vector by name. Redundant full-width slices can mask width warnings.

## Overflow

- Check that shifts preserve the intended result width. For a constant shift,
  bit selection and concatenation may express the desired bits more clearly.
- Addition and negation can require an extra bit. When the carry is intentionally
  discarded, assignment to the narrower destination is allowed. Use a slice of a
  named intermediate or a SystemVerilog size cast for explicit truncation.
- Check [parameter boundaries](16-parameterization.md#width-and-indexing)
  before relying on expression widths, especially for shifts and counts.

## Signed arithmetic

Use signed types and operators for signed calculations. An unsigned operand
can cause the entire arithmetic expression to be evaluated as unsigned.

Convert unsigned operands explicitly with `signed'(...)` in SystemVerilog or
`$signed(...)` in Verilog-2001. If a nonnegative value needs its full magnitude,
prepend a zero sign bit before casting. Resolve signed-to-unsigned warnings in
both simulation and synthesis.

## Logical and bitwise operators

- Prefer logical operators (`!`, `||`, `&&`, `==`, `!=`) for Boolean tests,
  including `if` conditions and ternary selectors.
- Prefer bitwise operators (`~`, `|`, `&`, `^`) for data, including scalar data.
  Logical operators are appropriate when the result clearly serves as a
  Boolean condition.
- Do not use a multibit signal directly as a Boolean. Compare it explicitly
  with a width-matched zero, such as `!= '0` in SystemVerilog.

## Number formatting

Declare constants in the base in which they are normally displayed. Prefer
underscore separators in binary and hexadecimal literals wider than eight
bits. Leading zeros are optional when they improve readability.

In logs, prefix binary numbers with `0b` and hexadecimal numbers with `0x`.
Print decimal numbers without a prefix. Decode the individual fields of large
structures so readers can interpret them directly.
