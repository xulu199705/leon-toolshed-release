# Run plans and isolation

## Select an entry

Honor the requested project workflow. Check existing regression targets,
DO files, Tcl scripts, filelists and simulation exports. Resolve the actual
test top and fileset. Choose [project steps](03-project-scripts.md) for a
reviewed existing launcher or export. Use [native mode](02-questa.md) for
ordered vlog invocations and a directly loadable design.

Use a reviewed UTF-8 JSON object. Run the helper from any directory with
its actual script path. Relative CLI paths use the invoking directory.

```text
python -B scripts/run_sim.py run plan.json --out results/rtl-sim
python -B scripts/run_sim.py run plan.json --out results/rtl-sim --bin "path/to/questa-bin"
```

`--bin` selects an executable directory. Otherwise use the prepared PATH.
The runner checks the product reported by the executable. Verify required
versions against the project. A successful version query alone cannot
establish a license checkout. Never dump environment or license settings.

## Shared fields

| Field | Purpose |
| --- | --- |
| `case` | Required test label. It does not select or drive a test by itself. |
| `configuration` | Configuration label, default `default`. Supply corresponding real settings separately. |
| `root` | Project root relative to the plan file, default its containing directory |
| `inputs` | Required list of files and directories under root copied into each run |
| `cwd` | Working directory inside the copy relative to root, default `.` |
| `dependencies` | External read-only files to hash in place, relative to root or absolute |
| `libraries` | Ordered mapping of logical names to precompiled Questa library directories |
| `seed` | Integer 1 through 2147483647, default 1. Native simulation passes this to `-sv_seed`. |
| `wall_seconds` | Positive wall budget per case, default 120. Process time includes tool probes. |
| `target` | `compile`, `elaborate` or `simulate` (default) |
| `contract` | [Result checks](00-evidence.md#freeze-the-contract-before-execution) for this run |

Choose input files narrowly. Include nested filelists, includes, simulation
models, data files, launcher dependencies and any intended local `modelsim.ini`.
Use original relative layout. Select only clean input directories. Keep the
output root outside the selected directories. Never copy credentials, old
transcripts, work libraries, large generated output trees or live state.
Linked inputs are rejected. Use the physical project tree when appropriate.

The private copy isolates relative writes. It is **not a sandbox**. Treat
plans, HDL, DPI, tool arguments and scripts as executable input. Inspect
absolute paths, environment expansion, library destinations, Tcl startup
hooks and file operations. In particular, check whether the project writes
outside the copy or starts unrelated jobs. Use explicit overrides supported
by the project or reviewed copies for such cases. Do not blindly launch.
Keep credentials in the authorized environment. Redaction covers common
patterns only. Inspect logs before sharing.

## Evidence

Each invocation creates a unique directory under `--out`. No latest-file
selection is involved.

- `manifest.json` records the resolved plan, input hashes, Git context when
  available, tool identity, library metadata, requested and observed seed,
  command arguments, PID, times and event boundaries.
- `project/` contains the isolated input copy, local work and script outputs.
  `logs/` and `transcript.log` hold the captured process output. Native
  compilation and a separate load-only run have stage logs. A combined
  load and simulation shares one transcript. Inspect additional project
  reports when the launcher redirects output.
- `result.json` is written atomically after judging. A running or interrupted
  manifest alone gives no final pass. Preserve the original result and any
  required waveform before applying the project's retention policy.

Input hashes cover the declared copy and dependencies. A library `_info` hash
is a mapping identity check. Add external model files, release manifests or
other provenance needed to establish content equivalence. Untracked inputs
are covered only when declared. Record any remaining gap explicitly.
