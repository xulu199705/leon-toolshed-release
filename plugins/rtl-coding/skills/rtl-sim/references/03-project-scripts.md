# Existing scripts and Vivado exports

## Review and reuse

Preserve the entry selected by the project. Follow nested DO files, Tcl,
shell, PowerShell, Make and batch scripts. Check the effective working
directory, source paths and library mappings. Identify destructive cleanup,
absolute destinations, global changes, unbounded loops and external launches.
Do not run an unsafe script in place. Use its supported output override or
a reviewed isolated copy. The working copy cannot contain arbitrary effects
of scripts or HDL file I/O.

`steps` is a list of `{"stage":"...","argv":[...]}` objects. Each argument
is one string. A step launches one process with shell expansion disabled.
Use explicit interpreters where required. Keep stages ordered, ending at
the requested target, with a single simulation step at most. Use one
`simulate` step for an integrated launcher. An opaque integrated run can
have a valid functional result while separate compilation and load results
remain inconclusive.

```json
{
  "case": "smoke",
  "inputs": ["rtl", "tb", "sim/run.do", "sim/config.tcl"],
  "cwd": "sim",
  "seed": 173,
  "watchdog": "run.do passes its argument to -sv_seed and bounds run to 2 ms",
  "wall_seconds": 120,
  "steps": [
    {"stage": "simulate", "argv": ["vsim", "-c", "-do", "do run.do {seed}; quit -f"]}
  ],
  "contract": {"pass_marker": "ALL_CHECKS_PASSED"}
}
```

Use this template only when the reviewed DO file implements those arguments,
limits and checks. The runner substitutes `{seed}` in argument strings.
`watchdog` documents the verified in-simulation limit. It **does not inject
one into a project launcher**. Check its timeout behavior, self-termination
and final exit. A project that returns at a fixed time must signal incomplete
work explicitly. A separate wall budget applies to tracked processes.

A direct `vsim` step uses the selected installation. Ensure child wrappers
use it too. Preserve the simulation banner and self-check output on the
captured console. If reports are redirected, review the additional original
logs and correlate their run identity. A wrapper with missing simulator
evidence must not yield a confident pass. An outer seed does not prove an
inner invocation used it. Check `actual_seed` and the effective test arguments.
An explicit seed, a `{seed}` placeholder or a regression requires observable
seed evidence to pass. For a script with its own fixed seed and no request
to override it, use its observed value for replay. Report unknown seeds.

## Vivado-generated flow

Verify the Vivado and simulator versions, active simulation fileset, design
top, testbench, part, model versions, language mix, library maps and additional
roots such as `glbl`. Prefer existing exports over manually reconstructing IP
builds. When an export is requested, check `export_simulation -help` in the
installed release. Select `questa` explicitly. ModelSim is a different target.

For a verified active simulation set a suitable release may support
`export_simulation -simulator questa -directory <new_dir> -lib_map_path <libs> -export_source_files -runtime 300ns`.
Replace the example duration and arguments with project settings. Confirm
the active set and inspect the actual scripts after export. Some exports
reference source files outside their directory. Preserve their relative
layout in the input copy. Check switches against the installed release.

For an export with three reviewed DO files and all sources copied under
`copy/questa`, the following plan illustrates the stage boundaries.

```json
{
  "case": "tb_export",
  "cwd": "copy/questa",
  "inputs": ["copy/questa"],
  "watchdog": "Testbench deadline 250 ns, exported simulation bound 300 ns",
  "wall_seconds": 90,
  "libraries": {
    "unisims_ver": "precompiled/unisims_ver",
    "unimacro_ver": "precompiled/unimacro_ver",
    "secureip": "precompiled/secureip",
    "xpm": "precompiled/xpm"
  },
  "steps": [
    {"stage": "compile", "argv": ["vsim", "-c", "-do", "file mkdir questa_lib; do {compile.do}; quit -f"]},
    {"stage": "elaborate", "argv": ["vsim", "-c", "-do", "do {elaborate.do}; quit -f"]},
    {"stage": "simulate", "argv": ["vsim", "-c", "-do", "do {simulate.do}"]}
  ],
  "contract": {"counts": {"verified": 2}}
}
```

Use only libraries actually needed by that export. The runner checks each
directory's `_info` and maps it with `vmap` in the copy. Check the copied
`modelsim.ini` for inherited mappings, pins to old installations and writable
targets. Verify loaded units, encrypted models and initialization data.
Keep shared libraries read-only. Missing IP models or a wrong version require
a concrete dependency report. Do not silently replace the design, switch
backends or rebuild shared libraries.
