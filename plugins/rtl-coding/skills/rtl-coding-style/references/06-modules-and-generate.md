# Modules and Generate Constructs

## Module declarations

Use the Verilog-2001 full port declaration style. Declare each port's direction,
type, and name in the module header. Do not use a Verilog-95 name list with
separate I/O declarations.

- Declare all clock ports first, followed by all reset inputs.
- The opening parenthesis should be on the module declaration line. For a
  parameterized module, the parameter list starts with `#(` and the port list
  follows it with `) (`.
- The first port should start on the next line. Indent parameters and ports
  by two spaces. The closing `);` should start in column zero on its own line.

## Port connections

Use named connections for every port present in the selected module variant,
in declaration order. Follow explicit connection or omission requirements
for external components.
Positional port connections and `.*` are prohibited.

| Connection | Form |
| --- | --- |
| Explicit signal or expression | `.port(expression)` |
| Identically named signal in SystemVerilog | `.port` is allowed |
| Intentionally unused output | `.port()` when permitted |
| Static input | Explicit connection to the specified value at the port width |
| Required input | Connect the actual source |
| Optional or bidirectional port | Follow the documented connection, open or omission rule |

Resolve direction, width, polarity, role and legal tie-offs from the selected
configuration, wrapper and component specification. **Never default all unused
inputs to zero.** An inactive active-low reset or a permanently enabled
active-high clock enable can require `1'b1`. Use these constants only when
the design explicitly permits the function to be static. Never disable a
required reset, clock, handshake or safety control to silence a warning.

If a port is truly ignored and a constant is permitted, prefer a defined
width-matched value. If its contract is unknown, identify the missing evidence
and leave the connection unresolved. Do not invent a tie-off or silently
change existing connections during a style refactor.

Match each port's width. Indent the port list by two spaces and align the
opening parentheses within each group of port expressions. Attach `(` directly
to the longest port name in that group. Leave no whitespace just inside the
parentheses. A blank line starts a separate alignment group.

## Instance parameters

Use named parameter overrides. A positional override is allowed only when
there is a single parameter and its meaning is obvious, such as register width.
Indent parameter overrides by two spaces. Do not use `defparam`.

A module must never instantiate itself recursively.

## Generate constructs

Use [generate and elaboration rules](14-generate-and-elaboration.md) for
structural `if`, `case` and `for`. Name every generated block. Retain explicit
`generate`/`endgenerate` regions in Verilog-2001. Check each configuration's
ports, drivers and hierarchy.

## SystemVerilog interfaces

Consider an `interface` for a stable, reusable protocol such as AXI4,
AXI4-Lite, AXI4-Stream, APB, or an established project bus. Prefer an existing
protocol definition when it reduces repeated wiring and keeps roles clear.
Protocol maturity alone does not require an interface. Apply the same
[handshake rules](15-ready-valid-and-streaming.md) with or without bundling.

- Each synthesizable interface port **must** select a `modport` with explicit
  directions for its role, such as source, sink, or a read-only monitor.
  Use named connections.
- Confirm support in the target simulator, synthesis and integration flow,
  and the editor or debugger used to trace signals across hierarchy. If support
  is uncertain, prefer explicit ports for new connections.
- Prefer flat ports or a thin wrapper at block design, third-party IP, or
  mixed-language boundaries that need them. Preserve existing external contracts.
- Prefer discrete ports for a few controls or a one-off connection. Avoid
  bundling unrelated signals or hiding business logic in the interface.

## Language restrictions

The `alias` statement is discouraged.

Do not use hierarchical references in synthesizable RTL. Such references are
allowed in code that macros remove for synthesis, such as verification-only
assertions.
