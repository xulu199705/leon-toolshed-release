# Unknown Values and Assertions

## Defined RTL behavior

The use of `X` literals in RTL is strongly discouraged.
**Never drive `X` to express a synthesis don't-care.** Define signal values
even for illegal or unreachable inputs. Use SystemVerilog assertions (SVAs)
where supported. For strict Verilog-2001, use compatible procedural monitors
or a separately compiled checker. Keep SVA and SystemVerilog-only system
functions out of the Verilog input to the compiler.

Where possible, guard [dynamic indexing](07-types-and-arrays.md#dynamic-indexing)
against out-of-range accesses that can introduce an implicit `X`.

## Parameter checks

Each parameter restriction beyond its declared type **must** be checked.
These can include nonzero sizes, alignment, and relationships between
parameters. Apply only constraints that the module actually requires.
Do not invent a legal range from a parameter name. During a style-only
refactor, report missing checks separately and preserve simulation behavior.

In SystemVerilog use an immediate assertion in an `initial` block with a
clear failure message. In Verilog-2001 use a compatible project check or
verification harness. Ensure the test flow detects the intended failure.
Check [boundary configurations](16-parameterization.md#configuration-matrix).
Startup checks cannot repair a declaration that fails elaboration.

## Runtime checks

The following checks are **recommended** where the corresponding contract
applies. Reuse existing verification checks before adding duplicate assertions.

- **FIFO access** — Check forbidden writes when full and reads when empty
  in the appropriate clock domains. Account for simultaneous transfers,
  bypass, and whether a request may legally be rejected. A stalled request
  by itself need not be an error.
- **Ready/valid** — For a protocol that requires holding a stalled transfer,
  check that valid stays asserted and that payload and applicable sidebands
  remain stable through the accepting edge. Check each stalled cycle, including
  consecutive stalls. Apply the protocol's reset and cancellation semantics.
- **Known values** — Check critical control signals after reset. Check payload
  when valid, including during backpressure if the protocol requires it.
  Memory, FIFO, and unreset pipeline data may be unknown while invalid.
  Avoid blanket known-value checks on every module output.

For a synchronous active-high reset that cancels pending transfers, sample
the following SystemVerilog property on the channel clock. Here every data
bit and `last_o` must remain stable. Adapt the fields and masks to the protocol.

```systemverilog
a_hold : assert property (@(posedge clk_i)
    (!rst_i && valid_o && !ready_i)
    |=> (rst_i || (valid_o && $stable({data_o, last_o}))));
```

A passing hold check alone cannot establish progress. If both endpoints wait,
`valid_o` can remain low forever. Check that the intended stalls occurred and
reconcile [expected and completed transactions](15-ready-valid-and-streaming.md#storage-and-progress).
Use the verification plan for bounded response, fairness and ordering checks.

## Selectors and validity

- Assertions on `case` selectors, ternary conditions, and `if`/`else`
  conditions are encouraged. Check that the selector is known or use a
  functional assertion that checks the allowed values.
- If a signal may legitimately be unknown while invalid, qualify the check
  with its validity signal, as in `valid |-> !$isunknown(value)`. Apply the
  check whenever the value is valid. Avoid extra conditions that would
  unnecessarily narrow the check.
- Internally generated data can be invalid even when every bit is known.
  When an action consumes such data, an assertion that the action implies
  validity is recommended. A known-value check alone cannot catch a defined
  but invalid value.
- When the verification environment drives invalid inputs to `X`, a
  known-value check on the resulting action enable can suffice.

## Assertion forms

In SystemVerilog use assertions directly or equivalent project macros.
For concurrent checks, specify the sampling clock. If a check is
disabled during reset, use the reset condition for its clock domain.
Preserve synchronous versus asynchronous reset semantics in the checker.
Keep verification-only code behind the project's synthesis guards or in a
separate checker. Respect the target language and simulator's supported subset.

| Purpose | Assertion form |
| --- | --- |
| Check a condition inside a process | Immediate `assert` |
| Validate parameter values at startup | Immediate `assert` in an `initial` block |
| Check behavior across clock cycles | Concurrent `assert property` |
| Check that a signal is known | Assert `!$isunknown(signal)` when its value is required |

## Security-critical applications

Identify assertions guarding security-critical case statements and ternaries
using the project's naming or tagging convention. If the project uses a
dedicated macro suffix such as `_SEC` for post-processing, keep the assertion
behavior identical to that of the corresponding untagged check.
