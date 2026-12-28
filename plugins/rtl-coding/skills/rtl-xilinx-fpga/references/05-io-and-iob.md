# Dedicated I/O and IOB registers

## Trace the physical interface

- Identify the top port, package pin, bank, voltage, I/O standard, termination,
  direction and external device. For differential pairs confirm polarity,
  pair assignment and clock capability. Check the board and device data
  before proposing pin or electrical constraints.
- For differential, DDR or serialized interfaces use the target family's
  supported buffer, DDR, SERDES, delay or interface IP. Verify the active
  primitive ports, any automatic buffer insertion and the top-level hierarchy.
  Avoid a second buffer around an already terminated IP port.
- Map both DDR edges to the intended bits. Verify clock/data phase, forwarded
  clocks, alignment, output enable, high impedance and turnaround. Derive
  input and output delay minima and maxima from the actual launch/capture
  relationship, external timing and board skew. Include both edges as needed.

## Prove placement independently

A buffer instance identifies a pad function. A register packing requirement
concerns the connected input, output or three-state register for each bit.
Trace the named register, including any intervening logic, fanout, enable and
reset that may affect packing. Do not insert a register solely to force packing
if that changes latency.

Use the prescribed I/O primitive or project-approved placement mechanism.
For an allowed RTL attribute, [UG901 IOB](https://docs.amd.com/r/2025.2-English/ug901-vivado-synthesis/IOB)
describes `IOB = "TRUE"` on the intended register. Confirm valid targets and
constraint syntax for the release. The [IOB property](https://docs.amd.com/r/2025.2-English/ug912-vivado-properties/IOB)
expresses placement intent.

Inspect actual placed register cells, their sites or BELs and connectivity to
each port in the implemented design. Verify I/O timing, clocking and DRCs.
Identify each missed or unverified bit. RTL, an attribute, a buffer instance
or a behavioral simulation alone leaves placement `OPEN`.
