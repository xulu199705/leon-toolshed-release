# RAM and ROM

## Select the ports first

| Contract | Candidate when XPM is allowed |
| --- | --- |
| One shared read/write port | `xpm_memory_spram` |
| One write port and one read port | [xpm_memory_sdpram](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_MEMORY_SDPRAM) |
| Both ports can write | `xpm_memory_tdpram` |
| One or two read-only ports | `xpm_memory_sprom` or `xpm_memory_dprom` |

Use the matching vendor primitive or IP if required. A dual-port request alone
does not say which ports can write. Verify clock relationships, simultaneous
access, asymmetric widths, address units and byte enables before deciding.

## Verify the configuration

- Derive storage in bits. Reconcile depth × word width on each view, alignment,
  lane masks, parity and ECC. Check legal addresses beyond simple port width,
  especially for a partial final range. Validate the actual size and width rules.
- Select a supported memory resource if BRAM, URAM or distributed RAM is
  prescribed. For XPM check `MEMORY_PRIMITIVE` and all dependent parameters.
  An automatic choice leaves the realized type to be checked in the netlist.
- Trace a read from the enabling edge through memory registers, output enable
  and wrapper pipeline to valid data. For simple dual port, A writes and B
  reads. Reconcile `READ_LATENCY_B` with any extra stages or stalls. Check
  output reset separately from memory contents. Never infer whole-array
  clearing from an output reset.
- Determine which same-address operations are allowed. Check the relevant
  write mode, masks and same-port versus cross-port behavior. For independent
  clocks require a documented safe access protocol or enforced exclusion.
  Do not promise deterministic data in an undefined collision window.
- For ROM and initialized RAM verify file inclusion in both runs, format,
  base address, bit and byte order, depth and first/last words. Check that
  the same image reaches synthesis and simulation.

Test latency and holds with consecutive reads, writes, mask boundaries,
reset, relevant collisions and error indications. Inspect per-instance cell
types, counts, cascade and output registers after synthesis. Explain any
unexpected LUT or register implementation or budget excess.
