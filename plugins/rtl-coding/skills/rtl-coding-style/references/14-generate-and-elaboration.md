# Generate and Elaboration

## Choose what varies

- Use module-level `if` or `case` generate for a structural choice fixed at
  elaboration. Use a `for` generate to replicate hardware such as lanes,
  instances, or independent processes.
- Use procedural control for decisions made from live signals. A procedural
  loop can describe repeated operations in one evaluation. Neither loop form
  schedules one iteration per clock. Use a counter or pipeline for work over time.
- Use preprocessing only when the source text itself must change. An unselected
  generate branch must still parse in the active language. Do not hide
  incompatible syntax there.

## Structure and language

Use constant conditions, choices and loop limits. Use a `genvar` with a finite
iteration sequence for structural loops. Name every generated branch and loop
body with `begin : lower_snake_case`, including alternatives and defaults.
Avoid tool-assigned `genblk` names. Do not use bare module-level `begin` blocks
or wrap a construct in an extra block. Nest constructs inside a single region
when needed. Never nest `generate`/`endgenerate` regions.

For strict Verilog-2001, use an explicit region, declare the `genvar` separately
and use an assignment for the step. Keep parameter declarations and helper
functions at module scope for portability. For a positive `LANES` and matching
vectors, use this form.

```verilog
genvar lane;
generate
  for (lane = 0; lane < LANES; lane = lane + 1) begin : gen_lane
    assign data_o[lane] = data_i[lane] & enable_i;
  end
endgenerate
```

In SystemVerilog, prefer the implicit region and a loop-local index.

```systemverilog
for (genvar lane = 0; lane < LANES; lane++) begin : gen_lane
  assign data_o[lane] = data_i[lane] & enable_i;
end
```

## Check the elaborated structure

- Map every legal option to its instances, connections and drivers. Cover
  disabled features explicitly when they still have visible outputs. Check
  [port defaults](06-modules-and-generate.md#port-connections) per configuration.
- Check the first and last indices, slice direction, lane order, empty loops
  and overlaps. Each driven bit must have one intended owner. A generated
  scope is a hierarchy instance. Expose runtime-selectable values as data
  vectors or arrays instead of indexing hierarchy with a live signal.
- Check replicated resources, shared control fanout and the depth of a chain
  across iterations. An elaboration count alone says nothing about timing closure.
- Preserve labels, indices and hierarchy paths used by constraints, probes,
  testbenches, binds or scripts. Check external users before an authorized
  rename or topology change. Leave a breaking rename out of a style edit.
- Apply the [configuration matrix](16-parameterization.md#configuration-matrix)
  to exercise each distinct structural alternative. Check the elaborated
  hierarchy and drivers in addition to parsing the source.
