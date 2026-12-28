# Timing requirements

Translate the crossing into physical checks before proposing exceptions. Use
the project's target-specific flow for syntax and actual reporting.

| Path | Required reasoning |
| --- | --- |
| Related clocks | Define sources, generated relationships, phase, uncertainty and normal timing checks |
| Level synchronizer | Locate the first sampling pin and preserve timing between resolution stages |
| Bundled data | Derive maximum arrival and minimum stability from control capture and return paths |
| Gray bus | Bound relative arrival of successive changes at the first-stage inputs against the shortest update interval |
| Reset | Check pulse width, distribution skew, release timing and the ordering of isolation or enables |

For every exception record the reason, mode, direction, exact start and end
points and expected object count. Check that it matches those paths after
elaboration and implementation, including generated or IP constraints. Review
precedence and ignored constraints. Never exempt an entire pair of domains
when some paths still need a delay bound or ordinary timing analysis.

Absolute delay and skew answer different questions. Do not copy a period
fraction from another design. Check actual routing, stage placement, settling
budget and reliability assumptions. If the target or routed results are
unavailable, state the intended checks and keep implementation timing open.
