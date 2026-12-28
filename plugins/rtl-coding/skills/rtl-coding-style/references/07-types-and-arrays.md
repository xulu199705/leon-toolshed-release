# Declarations, Types, and Arrays

## Signal declarations

Declare every signal with an explicit data type before its first use.
Implicit nets are prohibited. Within a module, prefer to declare signals,
types, enums, and local parameters near their first use.

### Verilog-2001

Use `wire` for continuous and instance-driven connections and `reg` for
procedural assignments. Declare the output kind accordingly. Neither keyword
specifies latency. Use explicit ranges for memories and expose vectors or
individual signals at module ports. Keep internal memory dimensions distinct
from SystemVerilog packed dimensions and unpacked array ports.

## Four-state RTL

All synthesizable SystemVerilog signals must use four-state `logic` or types
based on `logic`. Prefer `logic` over `reg` and `wire`. Use explicit widths and
signedness in place of ambiguous integer storage types. Two-state types such
as `bit` and `int` are unsuitable for RTL signals. They can be useful for
[constraining parameters](04-constants-and-parameters.md#parameterized-objects).

### Nets and initialization

Use `wire` where a net is necessary. In particular, nets connected to `inout`
ports must be declared with `wire`. A continuous connection from an existing
register to a `wire` output is also allowed. Explain unusual choices in a short
comment.

A `wire` declaration with an assignment is a permitted shorthand for a
continuous assignment. An assignment in a `logic` variable declaration is an
initialization. It does not track subsequent changes to the expression.
Some FPGA tools support constant initialization.

### Verification boundary

Design verification (DV) code may use two-state types. At every conversion
from four-state to two-state, assert that the four-state signal is free of
`X` before the conversion can hide it.

## Enumerations

These rules apply to SystemVerilog. For Verilog-2001 use explicitly sized
constants and matching vectors.

- Always name an enum with `typedef` and specify its storage type. Anonymous
  enums are prohibited.
- Use a four-state storage type based on `logic` for synthesizable enums.
- Use `lower_snake_case_e` for enum types and `lower_snake_case_t` for other
  typedefs.
- Prefer `ALL_CAPS` for members with fixed values such as opcodes. For arbitrary
  encodings, both `ALL_CAPS` and `UpperCamelCase` are allowed. Prefer
  `UpperCamelCase` for [FSM states](11-finite-state-machines.md#state-enumeration).

## Array ordering

| Dimension | Required index order | Declaration form |
| --- | --- | --- |
| Bit vector or packed array | Descending or equal (little-endian) | `[DATA_WIDTH-1:0]` |
| Unpacked array | Ascending or equal (big-endian) | `[LO:HI]` with `LO <= HI` |

Use the short form `[SIZE]` for a zero-based unpacked dimension in SystemVerilog.
It means `[0:SIZE-1]`. Keep the [dimension spacing](02-spacing-and-parentheses.md#array-dimensions)
consistent for multidimensional declarations.

## Dynamic indexing

An out-of-range index can produce an implicit `X`. Where possible, size the
array to cover the full index range, typically a power of two. Otherwise,
guard the access with a bounds check and supply a defined result for invalid
indices.
