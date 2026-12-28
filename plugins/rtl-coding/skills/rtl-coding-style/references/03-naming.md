# Naming Conventions

## Identifiers

| Construct | Naming style |
| --- | --- |
| Modules, packages, classes, interfaces | `lower_snake_case` |
| Instances, named blocks, functions, tasks | `lower_snake_case` |
| Nets, ports, variables | `lower_snake_case` |
| Enumeration types | `lower_snake_case_e` |
| Other typedefs, including signal groups | `lower_snake_case_t` |
| Enumeration values | Prefer `ALL_CAPS` for fixed encodings and `UpperCamelCase` for FSM states |
| `parameter` and `localparam`, including derived and package constants | `UPPER_SNAKE_CASE` |
| Macros | Prefer `ALL_CAPS` with underscores |

Use descriptive names and whole words. Avoid contractions and abbreviations
unless they are widely understood. Never use reserved Verilog or SystemVerilog
keywords as names. Watch for keywords in other languages when interfacing with
them.

New parameter and local parameter names must use uppercase words separated by
underscores, such as `DATA_WIDTH` and `ADDR_WIDTH`. Preserve names fixed by a
vendor or an existing public contract, including named overrides.

## Signal names

- Use lowercase letters, digits, and underscores. Avoid a final underscore
  followed by digits, such as `_1`. Synthesis tools may use that form for
  individual bits of a bus.
- Give related signals a common prefix. In a module with multiple clocks,
  prefixes should also identify the clock domain.
- A directly connected signal should keep the same name as its port across the
  hierarchy. When connecting an array element or mapping a generic port to a
  design-specific signal, keep the mapping consistent and unambiguous.

## Signal suffixes

| Suffix | Meaning |
| --- | --- |
| `_i`, `_o`, `_io` | Module input, output, bidirectional port |
| `_n` | Active low. Signals otherwise default to active high. |
| `_p`, `_n` | Positive and negative legs of a differential pair |
| `_d`, `_q` | Register input (next value) and output (current value) |
| `_d1`, `_d2`, ... | Optional numbering for pure delay stages |
| `_q`, `_q2`, `_q3`, ... | Compatible register numbering for a delay chain |
| `_pipe` | Vector or array of pipeline stages |

Always mark active-low signals with `_n`. Join suffixes without extra
underscores. Put the active-low `n` first and the port direction last, as in
`_ni`. Register suffixes `_d` and `_q` need not cross module boundaries.

### Pipeline stages

- Prefer `state_d` for the next value presented to D and `state_q` for the
  current value at Q. An unnumbered `_d` does not mean one cycle of delay.
- For a short pure delay, `data_d1` is the first registered copy of `data_i`
  and `data_d2` the second. Use one numbering scheme throughout each chain.
- For parameterized chains or roughly three or more stages, prefer a vector
  for a single bit or an array of words for a bus, such as `data_pipe`.
  The three-stage threshold is a guideline. Define the index of the first stage.
- For stages that transform data, prefer functional names such as `product_q`
  and `rounded_q`. Stage suffixes such as `_s1` and `_s2` may clarify alignment.
  With enables or stalls, count stage advances. Elapsed clock cycles may vary.

## Clocks

All clock names must begin with `clk`. Name the main system clock `clk`. A
module may use `clk` for the default clock driving most of its logic.

Additional clocks should have unique `clk_<domain>` names. Use the domain
part as the prefix for associated signals, so `clk_dram` corresponds to `dram_`.

## Resets

Use `rst` for an active-high reset and `rst_n` for an active-low reset.
Input ports are `rst_i` and `rst_ni` respectively. Include a domain identifier
when needed, as in `rst_axi_i` or `rst_axi_ni`. Preserve external interface names.

The suffix encodes polarity only. Follow the per-domain
[reset behavior](09-sequential-logic.md#reset-behavior) for timing and release.
