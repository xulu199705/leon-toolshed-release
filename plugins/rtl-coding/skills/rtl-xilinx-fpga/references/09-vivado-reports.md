# Interpreting Vivado evidence

Confirm design revision, part, top, configuration, constraints, operating mode,
tool version and stage before relying on a report. Check the run completed,
the report is readable and the expected objects were analyzed. Use existing
artifacts for a read-only review. The following command examples use Vivado
2025.2. Check local help and availability on the target release.

## Resource and physical evidence

Use the synthesized netlist and hierarchical utilization to identify actual
cells, counts, widths, replication and unexpected fabric implementations.
Follow renamed or flattened hierarchy by connectivity. Reconcile out-of-context
IP with the linked top. For placement inspect placed cells and sites, including
IOB bits and DSP chains. For routed claims check route status, timing paths,
clock interactions, unconstrained endpoints, DRCs and any required skew checks.

## CDC and RDC coverage

Where supported review [report_cdc](https://docs.amd.com/r/2025.2-English/ug835-vivado-tcl-commands/report_cdc)
using `-details -show_waiver -all_checks_per_endpoint` together.

- Reconcile the inventory against actually analyzed directions and endpoints.
  Both clocks must be defined. I/O coverage depends on appropriate input or
  output delay constraints. Synchronous clock pairs generally enter this check
  only for paths with applicable timing exceptions. Check uncovered external
  inputs separately. See [UG906 scope](https://docs.amd.com/r/2025.2-English/ug906-vivado-design-analysis/Overview?tocId=S2sS6DhoQLFQdl9O9tm7kg).
- Inspect the actual netlist for synchronizer stages, `ASYNC_REG`, first-stage
  fanout, combinational logic, duplicates and reconvergence. Even the expanded
  report can suppress unsafe matches alongside a safe match at a register.
  Check [UG906 rule precedence](https://docs.amd.com/r/2025.2-English/ug906-vivado-design-analysis/Understanding-the-Clock-Domain-Crossings-Report-Rules).
- Review waived and unrecognized structures. Bind each waiver to the matching
  path, IP version, configuration, justification and review conditions. Never
  suppress a whole rule number based on one IP waiver.
- This is structural evidence. Keep actual delays, lossless delivery and RDC
  checks separate. Trace independent reset assertion, release, isolation and
  restart to every live consumer, including same-clock paths. Missing reset
  evidence leaves RDC `OPEN` even with no CDC warnings.

## Synchronizer reliability

Check actual placement, settling time, sampling frequency, activity assumptions
and chain length. Where supported use
[report_synchronizer_mtbf](https://docs.amd.com/r/2025.2-English/ug835-vivado-tcl-commands/report_synchronizer_mtbf)
on the implemented design. UG835 2025.2 specifies UltraScale support and
excludes 7 Series. Confirm exact target support. Check recognition of at least
two stages with `ASYNC_REG` on the chain. Missing clock constraints, timing
violations on the chain or zero toggle rate can yield `UNDEFINED`. Investigate
the inputs and keep reliability open. Never substitute a nominal toggle rate
without justification or infer transaction safety from MTBF.
