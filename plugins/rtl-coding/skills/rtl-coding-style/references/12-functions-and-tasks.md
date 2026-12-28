# Functions and Tasks in Synthesizable RTL

These restrictions apply only to **synthesizable RTL**. For testbench
functions and tasks, follow the project's verification conventions.

## Declaration and scope

Declare functions as `automatic`. Avoid tasks in synthesizable RTL. A function
should represent a reusable block of combinational logic.

In Verilog-2001 declare functions inside the module. In SystemVerilog
choose a package or module.

- Choose a package when the function relates to other package definitions
  and could serve multiple modules, even if it currently has one caller.
- Choose a module when the function is specific to that module's internals.

## Arguments and return value

Use input arguments only. Specify argument and result widths and signedness.
Produce a single result, assigned on every path using blocking semantics.

- **SystemVerilog** — use four-state `logic` or types derived from it.
  The `input` keyword is optional. Use an explicit `return result;` instead
  of assigning the function name.
- **Verilog-2001** — declare at least one explicit `input` and assign the
  function name with `=`. Group multiple statements inside `begin` and `end`.
  Use a range or a suitable Verilog type. Avoid SystemVerilog-only syntax.

```verilog
function automatic [3:0] invert_nibble;
  input [3:0] value;
  begin
    invert_nibble = ~value;
  end
endfunction
```

## Combinational behavior

Assign every local variable on every path. Provide an initial default
assignment in the function body or cover all alternatives with `else` and
`default:`. Do not infer a latch.

Pass signals and variables through arguments. Avoid references to non-local
signals and variables. Non-local parameters and constants are allowed.
