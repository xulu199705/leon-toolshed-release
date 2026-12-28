# Stimulus and sampling

## Construct an unambiguous trace

Define the sampling edge in each domain, reset priority, offer, acceptance,
commit, visibility, consumption and cancellation. Mark the current and next
state separately. The producer's intent, actual input transfers and actual
output transfers need independent observations.

- Use the project's clocking block and skew, or prepare stimulus on a safe
  earlier edge for the specified receiving edge. Do not race a posedge DUT
  with blocking drives at the same posedge. Sample the transfer from the
  stable values at the edge. Observe post-update state separately after the
  nonblocking updates settle. A delay that moves a transfer check past those
  updates can accidentally inspect the next item.
- For strict Verilog-2001 keep procedural monitors compatible, for example
  drive at negedge, observe at posedge, use case inequality against a known
  expected word and report a failing project marker. Compile SV checkers
  separately only where supported. Never silently switch the DUT language.
- Apply the actual protocol. On a holding ready/valid channel, once due,
  present a valid offer independently of ready. Keep valid, meaningful data
  and metadata stable until acceptance, including the accepting edge.
  Count only accepted beats. Hold and check final markers through stalls.
  Track independent request channels separately.
- Reject unknown control values when the contract requires them known.
  Check meaningful payload bits while valid, before any two-state conversion.
  Ignore permitted don't-care bytes. A known-looking value alone need not
  be valid. Monitor source legality independently of DUT responses.

## Directed example for a one-cycle registered path

Assume synchronous reset has cleared all pending work. The source offers
one final byte. The receiver can stall. No other work is offered.

| Sample | Input | Expected output valid / ready | Required observation |
| --- | --- | --- | --- |
| E0 | Accept 0x5A, last=1 | 0 / 1 | Predict one beat from the input |
| E1 | Idle | 1 / 0 | 0x5A, last=1, retain expectation |
| E2 | Idle | 1 / 0 | Same beat, second consecutive stall |
| E3 | Idle | 1 / 1 | Check again before retiring exactly once |
| E4, E5 | Idle | 0 / 1 | No duplicate over this observation window |

Derive the scenario hit from *observed* valid, last, ready and acceptance.
Driving ready low twice is insufficient. Check the E1 presentation deadline
even if valid never rises. A test of an elastic, variable latency stream
needs its own bounds instead of these example edges.

## Reset and independently clocked interfaces

Exercise pending work on each side, reset before and after commit, both
orders of release, allowed stopped clocks and the first post-recovery
operation. Use local monitors with domain, sample index and transaction
identity. Log time helps correlate events but print order does not establish
protocol order. Do not rely on draining work after a clock has stopped.

A reset fence must have an actual basis such as a returned flush indication,
a propagated generation tag or a guarantee that old responses cannot survive.
A local counter in the testbench cannot make two identical wire responses
distinguishable. Vary old and new data under reused IDs when possible.
Preserve cancellation counts, late responses and any visibility gap.
