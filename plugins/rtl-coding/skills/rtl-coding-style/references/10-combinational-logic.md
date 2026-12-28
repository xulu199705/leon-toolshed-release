# Combinational Logic and Case Statements

## Combinational blocks

- Prefer continuous `assign` statements wherever practical.
- Use `always_comb` in SystemVerilog. Use `always @*` when limited to
  Verilog-2001. Never write an explicit sensitivity list for combinational
  logic. Use a continuous assignment for a constant drive. An `always @*`
  process with no changing inputs may never execute.
- Use only **blocking assignments** (`=`) in combinational processes. Never
  mix assignment types in one block.
- Prefer to give each output a default value at the beginning of the process.
  Ensure every output is defined on every path.
- Do not use three-state logic (`Z`) for on-chip logic such as multiplexers.
  Do not infer latches inside functions.
- A combinational output is permitted when the
  [module boundary](09-sequential-logic.md#module-outputs) requires no added latency.

## Case statements

In SystemVerilog, put each combinational case statement in its own
`always_comb` block. Prefer `unique case` so simulation can check the
selection. Never use `full_case` or `parallel_case` pragmas.

For priority logic in SystemVerilog, `priority` may replace `unique`.
Use plain `case` or ordered `if`/`else` in Verilog-2001. Prefer an aligned
chain of ternary expressions for a priority encoder.

### Coverage and defaults

Always include `default:`, even if every binary value is covered. A selector
containing `X` can still miss every explicit item.

- A variable assigned a default before the case needs an assignment only
  where its value changes. An empty `default: ;` is permitted when all
  required defaults are already in place.
- Without a preceding default for a variable, assign it in every case item,
  including `default:`. Missing assignments can infer latches and cause
  simulation and synthesis to disagree.

## Wildcard matching

| Selection | Construct |
| --- | --- |
| Exact matching | `case` |
| SystemVerilog wildcard matching | `case inside` |
| Wildcards with Verilog-2001 compatibility | `casez` |

Write wildcards as `?` in case items. Avoid `casex` because an `X` in the
selector can act as a wildcard. With `casez`, a selector `Z` can still act
as a wildcard. With `case inside`, neither `X` nor `Z` in the selector acts
as a wildcard.

Consider [checking selectors](13-assertions-and-x-handling.md#selectors-and-validity)
with assertions when branches depend on a value that may be unknown.
