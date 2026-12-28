# Mapping crossings to XPM and protocol IP

Use the same path and transaction IDs for source, destination, return path
and the first real consumer. Identify clock rates in every mode, allowed loss,
stable interval, burst, backpressure, latency, reset ordering and recovery.
The following XPM contracts are scoped to UG974 2025.1. Verify the installed
template, `DEST_SYNC_FF`, applicable `SRC_SYNC_FF`, pipeline options, initial
values and any `SIM_ASSERT_CHK` settings. Account for latency and reliability.

## Levels, independent flags and counters

- [xpm_cdc_single](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_SINGLE) fits a stable level. The destination
  must be able to sample it at least twice. Check glitches and `SRC_INPUT_REG`.
  For an external input without a source clock use a supported unregistered
  input mode and documented tie-off. Never invent a sampling clock.
- [xpm_cdc_array_single](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_ARRAY_SINGLE) requires the same
  stability per bit and independent meaning under all relative arrivals.
  Reject an atomic configuration word, encoded event or correlated controls.
- [xpm_cdc_gray](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_GRAY) takes **binary** input and performs the
  encoding. Each normal change must be +1 or −1. Check wrap, reload, reset
  and at least two destination samples of each stable input. The optional
  `SIM_LOSSLESS_GRAY_CHK` step check cannot prove sampling or physical skew.
  A generic asynchronous FIFO may permit skipped pointer values. Do not
  transfer that assumption to this macro or feed it pre-encoded Gray bits.

## Events

For [xpm_cdc_pulse](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_PULSE), measure from the **falling edge**
of one input pulse to the **rising edge** of the next. Require

`minimum low interval >= 2 × max(Tsrc, Tdst)`.

Check the shortest gap and slowest clocks over reachable modes. At 250 MHz
to 100 MHz the required gap is 20 ns. A 4 ns pulse every 20 ns leaves only
16 ns low and fails the condition. Rising edges need at least 24 ns separation
in this example. A stopped destination needs a separate delivery guarantee.

With `RST_USED=1` both resets must overlap for at least
`(DEST_SYNC_FF + 2) × Tdst + 2 × Tsrc`. Keep input quiescent and disregard the
output during reset. With `RST_USED=0` keep simulation input known at all times.
In both cases verify that a local application restart cannot consume a false
event. If the rate or restart requirements cannot be met, use a producer that
can obey a handshake or a vendor queue sized for worst-case backlog.

## One coherent transfer

For [xpm_cdc_handshake](https://docs.amd.com/r/2025.1-English/ug974-vivado-ultrascale-libraries/XPM_CDC_HANDSHAKE) finish
`src_send↑ → src_rcv↑ → src_send↓ → src_rcv↓` before sending again.
Hold `src_in` stable while waiting for receipt. Verify that `dest_clk` can
sample the stable input at least twice and that bundled data arrives before
the earliest capture. Include return synchronization and rearm in throughput.

- `DEST_EXT_HSK=0` gives one cycle of `dest_req`. The consumer must accept
  immediately. Tie the unused `dest_ack` low per the template.
- `DEST_EXT_HSK=1` allows waiting for capture. Consume each request once, assert
  `dest_ack` after capture and drop it after `dest_req` drops. Check how local
  resets affect the application state, outstanding work and both sides' progress.

## Queues and bus bridges

For sustained or burst traffic check 03 and 06. A finite queue cannot guarantee
losslessness when a source cannot stall and backlog has no upper bound.

| Interface | Candidate and contract |
| --- | --- |
| AXI4-Stream | [Clock Converter](https://docs.amd.com/r/en-US/pg085-axi4stream-infrastructure/AXI4-Stream-Clock-Converter) or verified asynchronous FIFO wrapper. Transfer `TDATA`, `TKEEP`, `TLAST`, `TUSER` and all other enabled qualifiers together. Check continuous beats, stalls and partial packets. |
| AXI4 or AXI4-Lite | [AXI Clock Converter](https://docs.amd.com/r/en-US/pg059-axi-interconnect/AXI-Clock-Converter) or suitable interconnect. Check conversion mode, address/data pairing, outstanding limits, IDs where supported, response order, side effects and reset recovery. |

Handshake locally on each side. Never synchronize ready, valid and payload
independently. Verify clock and reset requirements for the actual IP version.
A converter cannot define the project's missing retry or discard policy.
