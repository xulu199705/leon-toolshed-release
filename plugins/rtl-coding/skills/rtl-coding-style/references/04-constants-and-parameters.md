# Constants and Parameters

## Choosing the declaration

Prefer symbolic names for commonly used values. Declare explicit types or
ranges and signedness appropriate to the language.

| Purpose | Declaration |
| --- | --- |
| Project-wide SystemVerilog constant | `parameter` in the project's main package |
| Constant shared within a SystemVerilog IP | `parameter` in the IP package |
| Constant local to a module or class | `localparam` |
| Value set by the user at instantiation | `parameter` in the parameter list |
| Value derived from another module parameter | `localparam` in the module body or a SystemVerilog parameter port list |

In SystemVerilog, declare global constants as package parameters. Prefer a
package for shared constants. Refer to them through that package instead of
passing them through each level of the hierarchy. A constant used in only
one file may stay in that file.

In Verilog-2001, use `` `define `` macros for global constants because top-level
parameters are unavailable. When sharing definitions through includes, keep
them in a dedicated `.vh` or `.svh` header.

## Naming

- All new `parameter` and `localparam` names must use `UPPER_SNAKE_CASE`.
  This includes tunable values, type parameters, package constants, and
  derived values such as `ADDR_WIDTH`. The declaration conveys mutability.
- Preserve names defined by third-party IP or a public API. A rename of an
  existing parameter requires checking named overrides and build scripts.
- Append units to a constant's name unless it is unitless or measured in bits.
  The suffix should distinguish quantities such as bytes, words, pixels, or Hz.

## Parameterized objects

Expose the values that instances are expected to change. Use parameters to
specialize instances, such as selecting a bus width. Keep derived values local.
Never parameterize a module with `` `define `` or `defparam`.

- Tunable parameters should have reasonable defaults.
- Constrain values with an appropriate type. SystemVerilog allows `int unsigned`
  and `bit`. In Verilog-2001 use `integer` or an explicit range, signed when
  needed. Only tunable `parameter` declarations go in a Verilog-2001 `#(...)`.
- Check [derived widths and boundary configurations](16-parameterization.md)
  when values affect storage, indexing or structure.
- Enforce restrictions beyond the type, including relationships between
  parameters, with [parameter checks](13-assertions-and-x-handling.md#parameter-checks).
