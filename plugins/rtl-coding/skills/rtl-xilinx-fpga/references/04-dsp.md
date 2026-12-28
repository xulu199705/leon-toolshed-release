# Dedicated DSP arithmetic

Determine whether the project mandates a specific primitive, an arithmetic
IP, or only a resource budget. For a designated DSP block an arithmetic
expression or `USE_DSP` attribute alone cannot meet explicit instantiation.
Keep ordinary counters, address updates and control expressions in RTL.

Check the device library before selecting a slice. Examples include
[DSP48E2 on UltraScale](https://docs.amd.com/r/2024.1-English/ug974-vivado-ultrascale-libraries/DSP48E2)
and [DSP58 on Versal AI Core](https://docs.amd.com/r/2025.1-English/ug1353-versal-architecture-ai-libraries/DSP58).
Use the actual target template for port widths, modes, cascade and tie-offs.

1. Define signedness, binary point, full intermediate widths, accumulator
   range, extension, truncation, rounding ties, saturation or wrap and flags.
   Compare the selected primitive mode or IP configuration at each boundary.
2. Trace operands, coefficients, mode controls, enable, reset and the result
   through the actual parallel and cascaded register paths. Calculate latency
   from sample acceptance to visible output. Track valid, channel ID and
   sidebands through stalls and pipeline flushes.
3. If a replacement adds a cycle, report the changed output edge and affected
   consumers. A new delay on valid alone cannot preserve an existing fixed
   latency contract. Keep the original path until a functional change is
   authorized.
4. Compare bit-exact results at zero, signed extrema, overflow, rounding ties,
   reset and back-to-back samples. Check initiation rate under throttling.
   Confirm slice count, residual fabric logic, internal registers, cascade
   placement and routed timing on the selected build.
