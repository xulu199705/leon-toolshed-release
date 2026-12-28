# Clocks, resets and restart

## Trace usable clocks

Map each source and generated clock to the actual buffer, mux, divider, MMCM,
PLL or IP and the consuming registers. Check target-specific frequency limits,
feedback, phase, duty cycle, enables, clock switching and stop conditions.
Use approved clock resources and documented switching sequences. Avoid fabric
gates or a data mux driving a clock. A register enable can be appropriate when
the contract only requires holding data.

Check when lock is valid, which clock qualifies it, and which logic remains
clocked through loss and reacquisition. Do not use an unconditioned asynchronous
lock indication as a synchronous reset. Check for a deadlock where the clock
waits for ready while ready requires an edge of that clock.

## Choose the required reset behavior

Preserve each primitive or IP port's own timing, polarity, pulse width, clock
availability and enable priority. Adapt it at the wrapper when necessary. New
FPGA application logic needing reset defaults to active-high synchronous reset
only when the project leaves the choice open.

| Candidate | Required checks under UG974 2025.1 |
| --- | --- |
| [xpm_cdc_async_rst](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_ASYNC_RST) | Asynchronous assertion and synchronous release. Verify `RST_ACTIVE_HIGH`, minimum assertion width, `DEST_SYNC_FF`, receiving clock and endpoint recovery/removal. |
| [xpm_cdc_sync_rst](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_SYNC_RST) | Synchronous assertion and release. Ensure at least two destination samples of the input. Exclude this choice when assertion must take effect with the clock stopped. |

Trace each reset to all active and resetless consumers. On asynchronous assertion
a source value can change between clock edges even on a same-clock path.
Verify protection is already effective at the affected receiver. Release
synchronization alone cannot provide that protection.

Map joint, source-only, destination-only, in-flight and repeated resets plus
clock loss to the supported IP sequence. Prove isolation, state convergence,
pending transaction disposition and the first post-reset operation. Recheck
independent release chains that reconverge. For FIFO busy and pulse reset
requirements use 03 and 07 respectively.
