# Synchronous and asynchronous FIFOs

Use a matching project wrapper, [xpm_fifo_sync](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_FIFO_SYNC),
[xpm_fifo_async](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_FIFO_ASYNC) or approved vendor FIFO IP.
A controller around a generic RTL queue cannot satisfy a vendor FIFO requirement.

## Capacity and interface

- Check write and read widths, usable capacity in common units, output buffering
  and documented depth restrictions for this mode. Compare the worst backlog
  of required arrivals against minimum service. Include in-flight writes after
  throttle and reserved space once. Indefinite stalls need flow control or a
  defined overflow policy.
- Map `READ_MODE` and `FIFO_READ_LATENCY` to the external contract. In standard
  mode trace accepted reads to valid responses. In first-word fall-through
  (FWFT) mode distinguish presentation of the front word from its consumption.
  Never derive data validity from `rd_en` alone.
- Check boundary rules for simultaneous access, flag latency, programmable
  thresholds, count widths, optional status outputs, underflow, overflow and
  ECC. Verify any `USE_ADV_FEATURES` settings before using the corresponding
  signals. Align data, valid, qualifiers and stall handling.

## Dual-clock startup and restart

For UG974 2025.1 `xpm_fifo_async`, verify free-running `wr_clk` and `rd_clk`.
The active-high `rst` is synchronous to `wr_clk`. Release only after clocks are
stable. A stopped read clock during initialization violates this contract.
Verify `CDC_SYNC_STAGES` against the exact depth and the resulting flag latency.

Use this wrapper policy to meet the reset and busy restrictions.

1. Inhibit both enables before a planned reset. Keep `wr_en` and `rd_en` low
   throughout reset and while either `wr_rst_busy` or `rd_rst_busy` is active.
   Show how the reset controller handles unplanned resets as well.
2. Observe completion of the current reset in each clock domain. Exchange
   readiness safely, reject stale readiness, and resume only after both sides
   are ready. Never combine raw busy signals across domains to drive enables.
   Wait for both busy outputs to clear before asserting another reset.
3. One local reset cannot be assumed to flush or preserve this FIFO. Define
   the disposition of buffered words and prefetched output. If a restart is
   unsupported, coordinate both sides, isolate traffic and reestablish state.
   Draining needs guaranteed service. If the clock can stop, establish a
   supported sequence or select another approved implementation.

Exercise both clock ratios, full and empty boundaries, wrap, prolonged stalls,
nonempty restart and the first new transfer. Check requested traffic against
actual accepted and delivered payloads, including frame metadata.
