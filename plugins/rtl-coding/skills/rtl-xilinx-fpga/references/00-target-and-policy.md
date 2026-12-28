# Target and implementation policy

Start with the build that matters. Inspect the exact part including package and
speed grade, device family, Vivado release, top, active configuration, clocks
and constraint set. Use the project, build scripts and reports to resolve them.
An installed tool or a board nickname alone cannot identify the target build.

## Make three independent decisions

| Question | Evidence to seek |
| --- | --- |
| Is the source form allowed? | Project policy, active wrapper branch, instantiated primitive, macro or IP configuration |
| Does it implement the contract? | Accepted operations, latency and stall rules, reset and recovery, numerical or protocol checks |
| Did it map as required? | Matching synthesized cells and counts, implemented sites, connectivity and timing |

A behavioral RAM that synthesized into block RAM can fail the first test.
An approved XPM with automatic mapping can satisfy the first while the last
remains open. A budget for DSP count alone does not require that every add
or multiply instantiate a DSP. Identify the designated compute block first.

This skill adopts an explicit vendor implementation policy for the specified
resource classes. AMD discusses the general inference tradeoffs in
[UG949](https://docs.amd.com/r/2025.1-English/ug949-vivado-design-methodology/Deciding-When-to-Instantiate-or-Infer).
Record any approved exception, owner or authority, affected instances and limits.
If project requirements conflict, surface the conflict before changing the path.

## Check the right generation

Check the target's installed templates, IP catalog and applicable AMD Libraries
Guide. Use UG953 for 7 Series, UG974 for UltraScale / UltraScale+, and the
matching Versal series guide for a Versal part. Recheck legal attributes,
port names, supported combinations and generated constraints across releases.

XPM examples in these references use **UG974 2025.1** for UltraScale and
UltraScale+. Vivado report examples use **2025.2**. They are scoped examples.
Confirm actual support before using them on another target. If a named resource
is unavailable, evaluate an allowed vendor alternative against the same
contract. If none is established, leave the choice `OPEN` and state what is
needed. A request for analysis can still receive a conditional answer.
