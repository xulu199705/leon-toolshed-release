# Verification and conclusions

Match each conclusion to the evidence needed for the user's request. For one
instance a few lines suffice. Across instances reuse the crossing path ID or
instance name and operating scenario. State the target, top, configuration,
constraint revision, tool release and stage once per shared build.

| Check | Evidence to cite |
| --- | --- |
| Source and elaboration | Active wrapper and leaf, parameters, filesets, libraries, unresolved modules and generated products |
| Functional simulation | Stimulus, expected and observed data, cycle alignment, reset, corner cases, stalls and first transaction after restart |
| Synthesis | Actual cell types, counts, hierarchy and comparison to required resources or budget |
| Implementation | Placement, clocking, I/O packing, cascade or region crossings, routed paths, constraints, setup, hold and skew as applicable |
| CDC and RDC | Separate findings per direction and reset scenario, including uncovered paths and assumptions |
| Hardware | Only when requested and authorized. Identify the image, board, setup and observations separately |

Use `PASS` for a covered check with matching evidence, `FAIL` for a demonstrated
violation, `OPEN` for a required check with missing or inconclusive evidence,
`WAIVED` only for the approved scope and `N/A` with the reason it does not apply.
State if a check was never run or stopped due to a missing dependency. Keep
known failures visible alongside gaps. Skip unrelated stages on a focused task.

For example, if a BRAM implementation has a verified XPM configuration and
passing simulation but no synthesized netlist, report the tested behavior and
source checks separately. Physical resource mapping remains `OPEN`. A routed
timing report cannot resolve an untested reset sequence.

For a replacement compare accepted inputs, output cycles, data, sidebands,
ordering, enables, errors, reset and recovery against the baseline. Exercise
limits from the selected resource rules. Validate the updated use sites,
constraints and generated inputs. Name the smallest missing check that would
settle each unresolved decision. Never infer a pass from an exit code or a
successful earlier stage.
