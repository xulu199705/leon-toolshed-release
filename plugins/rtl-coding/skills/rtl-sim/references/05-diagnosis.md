# Failure diagnosis

Start with the earliest supported failure in the correct run. Read nearby
original lines and the failing source statement. Keep secondary messages,
exit status, timeout and cleanup problems as context. A parser category
is a lead. Confirm causality before assigning responsibility.

| Observation | Next evidence |
| --- | --- |
| No launch or license failure | Product identity, executable, environment initialization, actual checkout error and last process |
| Compile failure | First diagnostic, language mode, include origin, package order, library, macros and generated files |
| Load or optimization failure | Testbench top, design binding, parameter overrides, missing units, library map and version |
| Scoreboard, assertion or UVM failure | Earliest divergence, legal stimulus, expected model, clock edge, sampling region and outstanding work |
| Wall timeout | Last completed command, last simulation time, license wait, stopped clocks, CPU loop or blocked I/O |
| Simulated-time limit | Completion condition, watchdog, traffic counts, blocked handshakes, reset release and end-of-test drain |
| Different result on replay | Actual seed, command order, tool and model identity, untracked data, X states and scheduling races |

For a waveform, verify readability, scope, timestamp units and signal
visibility. Narrow the interval around the first divergence. Align inputs,
reset, enables, transfer events, sidebands and expected outputs at the
actual sampling edge. Distinguish an idle test from zero progress and
protocol failures from unconstrained environmental waiting.

For independent clocks and resets identify which endpoints remained active.
Pair observed deliveries with expected, canceled and in-flight work. Preserve
the crossing skill's path identifiers and unresolved scenarios. An apparent
success in a behavioral model cannot verify a vendor implementation.

When a correction is explicitly requested, retain the initial result,
make the smallest coherent fix, compare the failing case with the same
inputs and seed, then run the affected regression within scope. Record
new failures separately. Never weaken checks to obtain a passing verdict.
