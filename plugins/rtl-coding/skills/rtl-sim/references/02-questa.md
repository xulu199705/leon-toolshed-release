# Native QuestaSim

Use this flow when the project can be represented faithfully by ordered
`vlog` calls and a `vsim` load. For mixed languages, multiple writable
libraries, explicit `vopt`, complex filelist dialects or an existing
export, prefer [reviewed project steps](03-project-scripts.md).

## Example plan

Assume the plan is in the project root, the original invocation directory
is `sim`, and the test checks 64 accepted transactions before printing
`RESULT sent=64 received=64 pending=0`, `TEST_PASS` and calling `$finish`.

```json
{
  "case": "axis_stall",
  "configuration": "lanes3",
  "inputs": ["rtl", "tb", "sim/design.f", "sim/vectors.hex"],
  "cwd": "sim",
  "compile": [
    ["-vlog01compat", "-f", "design.f"],
    ["-sv", "+incdir+../tb", "../tb/tb_axis.sv"]
  ],
  "tops": ["work.tb_axis"],
  "options": ["-gLANES=3"],
  "plusargs": ["+STALL"],
  "seed": 173,
  "duration": "2 ms",
  "wall_seconds": 120,
  "contract": {"counts": {"sent": 64, "received": 64, "pending": 0}}
}
```

Each inner `compile` array supplies the arguments to **one** `vlog` process.
Keep package order, compilation-unit boundaries, macro scope and language
selection. Use the actual source flags. The example assumes `LANES` is an
overridable top parameter. The compiler resolves nested filelists and
headers using its own semantics in the copy. Review nested lists first.
The helper checks common `-f`, `-F`, `+incdir+` and source paths. Use
portable relative paths with forward slashes and include all dependencies.
Use the original project launcher if escaping or preprocessing is ambiguous.

- `target: compile` ends after the compiler. Omit functional checks.
- `target: elaborate` loads `tops` with the project's `options` and exits
  before advancing simulation time. Inspect binding and warnings.
- `target: simulate` requires `duration` as a positive integer and one of
  `fs`, `ps`, `ns`, `us`, `ms`, `sec`. Choose a bound beyond the expected
  self-terminating test. A run returning to Tcl at the bound receives
  `TIMEOUT`, even if a marker appeared earlier. Use a real DUT deadline
  assertion to distinguish a functional failure from the harness time limit.
- `options` supplies additional `vsim` arguments. `plusargs` supplies test
  inputs. The runner owns `-c`, `-do`, `-sv_seed`, `-onfinish`, `-wlf`,
  output locations and the local work mapping. Do not override them.
- `libraries` maps precompiled names locally and passes `-L` in declaration
  order. The default work library is private. Select a matching toolchain.
  The runner clears inherited `MODELSIM` for its child processes. Copy a
  reviewed `modelsim.ini` into the selected working directory when required.

## Observe the execution

The native flow emits `RTL_SIM_LOADED` from the generated control file.
A failure before it remains a load issue. Later console output belongs
to simulation. These slices share a physical transcript and line numbering.
The runner expects normal testbench termination. An early `$stop`, failed
Tcl command or unfinished self-check needs separate investigation.

For selected WLF traces, supply e.g. `"waves": ["/tb_axis/valid", "/tb_axis/ready"]`.
Ensure the paths exist after optimization. Use the project's visibility flags
in `options` when needed. For a small diagnostic run an option such as
`-voptargs=+acc` can expose optimized signals at a cost. Keep the original
run and identify the additional visibility as a comparison. Inspect
`waves/selected.wlf` for readability and actual signal content. The
helper logs selected signals for the run. Use a reviewed project script
for a time-gated trace.
