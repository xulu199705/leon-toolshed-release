# XDC scope, exceptions and physical bounds

## Establish the active constraints

1. Identify the top, clock sources, operating mode, constraint set and target
   build stage. Inspect IP-generated and user XDC files, scope, processing
   order, active file usage and any out-of-context assumptions.
2. Trace primary and generated clocks. Inspect existing auto-derived clocks
   before adding `create_clock` or `create_generated_clock`. Use `check_timing`,
   `report_clocks` and `report_clock_interaction` to find missing definitions,
   duplicate clocks and unexpected relationships.
3. For each affected path record direction, intended check, precise start and
   end objects, expected and actual counts, source file and line. Verify the
   matched objects in the relevant design. Investigate empty, overbroad or
   partially covered sets. Do not invent a clock relationship or I/O delay
   to silence warnings or make a report include a path.

## Preserve the necessary timing checks

Use normal timing for related clocks. Unknown relationships remain open.
An exception cannot make an unsafe transfer reliable. Preserve timing between
synchronizer stages. Derive bundled-data limits from earliest capture and
latest stable release. For Gray paths use the minimum source update spacing
and actual arrival windows. Check both directions independently.

Validate startpoints **before** interpreting exception priority. A literal
`-from` on a flip-flop output pin such as `/Q` can cause
[path segmentation](https://docs.amd.com/r/2025.2-English/ug903-vivado-using-constraints/Path-Segmentation).
The cut path can lose its launch clock association and fall outside the clock
group. Check segmentation warnings, clock ownership, other affected paths and
hold coverage. Select a valid startpoint such as the launch register cell or
its clock pin. Do not rely on segmentation to avoid an exception.

A `set_clock_groups -asynchronous` covering a path overrides a
`set_max_delay -datapath_only` on that path. An ordinary `set_false_path` also
takes precedence by default. If some paths require bounded delay, remove the
overlap in the proposed scope and apply exceptions only to the remaining
eligible paths. Reordering lines alone cannot fix clock-group priority.

Check effective coverage with `report_exceptions` and `report_methodology`.
The `-ignored` view covers fully ignored exceptions. Check partial overlap,
scoped overrides and timing on the named endpoints as well. See
[UG949 CDC constraints](https://docs.amd.com/r/2025.2-English/ug949-vivado-design-methodology/Defining-Clock-Groups-and-CDC-Constraints),
[UG903 priorities](https://docs.amd.com/r/2025.2-English/ug903-vivado-using-constraints/Exceptions-Priority)
and [UG835 exception reporting](https://docs.amd.com/r/2025.2-English/ug835-vivado-tcl-commands/report_exceptions).

## Check skew separately

[Bus skew](https://docs.amd.com/r/2025.2-English/ug903-vivado-using-constraints/About-Bus-Skew-Constraints)
limits relative capture spread. It is independent of timing exception priority.
A `set_bus_skew` assertion cannot bound absolute delay. Derive each required
limit from the protocol and check that the intended bits are grouped together.
Review `report_bus_skew` after routing as well as actual path delays.
`report_timing_summary` alone leaves skew verification open.
