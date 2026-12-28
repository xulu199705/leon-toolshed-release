# Access and effects

## Recover the events

Separate request acceptance, validation, field commit, read snapshot,
response presentation and response acceptance. Name the clock and predicate
for each. A local request held high may represent one waiting access or a
new access each cycle. Follow the local protocol and count actual events.

For AXI4-Lite, use a separate `VALID && READY` sampling event per channel.
Preserve the project's maximum outstanding count. Check for lost writes
when reads and writes arrive together.

1. Track accepted AW address and control independently of W data and WSTRB.
   Pair in order including an already held half and a new half on the same
   edge. Accepting either first is legal. A subordinate may wait for both
   offers before accepting if its rate contract permits. Do not require
   an accepted half to appear again.
2. Reserve capacity for each accepted item and response. Check decode,
   permissions, alignment, lanes and busy state for the **saved pair**.
   Consume a pair once. Distinguish effect, legal no-op and rejection.
   Identify whether field effects occur on pairing or later. A pending
   B response cannot trigger the same commit again.
3. A B response follows both handshakes. For each accepted AR produce
   one R response. Present responses without waiting for BREADY or RREADY.
   Keep VALID and the associated payload stable through the accepting edge.
   Avoid combinational paths from interface inputs to outputs.
4. At drain without reset or cancellation, reconcile accepted AW count,
   accepted W count, pair count and B handshakes. Check AR against R.
   Also verify address/data association, individual actions and response
   codes. Equal totals can conceal two actions on one request and none on
   the next. Exercise independent B and R stalls and simultaneous traffic.
   For reset during any phase use [recovery](03-atomicity-and-recovery.md).

## Resolve each affected bit

Map enabled lanes to a word-wide mask in the actual byte order. For an
eligible write let M be that mask intersected with the writable field mask,
otherwise zero. Evaluate every producer from the same old state q and
choose a single owner for the next value. Constrain complements to the
register width.

| Kind | Transition to check | Collision or exception |
| --- | --- | --- |
| RW | Replace selected bits with data, retain unselected bits | Merge or prioritize simultaneous hardware updates as specified |
| RO or WO | Determine forbidden-direction behavior, supported read value and returned status | A rejected access may share its word with writable or destructive fields |
| W1C | Clear only selected bits written as one | Check hardware set versus clear on the same bit |
| RC | Separate the read snapshot event from the clear event, which can coincide | Protect a new event while an older response is pending |
| Command | Trigger on the specified accepted value and lanes at commit | Define busy rejection, consecutive commands, action count, retries and pulse duration |
| Self-clearing | Name the condition and time of clearing | Check another write on the clear edge and whether readback means pending or complete |

For mixed words define the error policy for the whole access. Check unsupported
strobe patterns, zero strobes, unmapped addresses and reserved bits before
updating state. If read and write hit together, specify old, new or bypassed
data and the order of both side effects relative to hardware and reset.
Where priority is missing, show the distinguishable results and leave it open.

## Worked writes

This example uses a 32-bit peripheral with one outstanding write, no reset
and WSTRB[0] selecting bits [7:0]. Each row below is a separate access.
STATUS at 0x10 has W1C bits [8] and [1:0], others read zero. CMD at
0x14 issues one pulse when selected bit 0 is written as one. Zero strobes
are accepted no-ops. This example returns SLVERR for an unmapped write
and suppresses its effects. The response policy is project-specific.

```text
clear = write_data & byte_mask & 0x103    on STATUS commit, else 0
set wins      = (old & ~clear) | hw_set
clear wins    = (old | hw_set) & ~clear
```

Here hardware drives only STATUS bits. Compare the two possible priorities
before choosing the project rule. Every accepted pair needs one response.

| Address | Old | WDATA | WSTRB | HW set | Priority | STATUS after | CMD pulses | BRESP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0x10 | 0x103 | 0x103 | 0x1 | 0x001 | set | 0x101 | 0 | OKAY |
| 0x10 | 0x103 | 0x103 | 0x1 | 0x001 | clear | 0x100 | 0 | OKAY |
| 0x10 | 0x103 | 0x103 | 0x2 | 0x000 | set | 0x003 | 0 | OKAY |
| 0x10 | 0x103 | 0x103 | 0x0 | 0x000 | set | 0x103 | 0 | OKAY |
| 0x14 | 0x103 | 0x001 | 0x0 | 0x000 | set | 0x103 | 0 | OKAY |
| 0x14 | 0x103 | 0x001 | 0x1 | 0x000 | set | 0x103 | 1 | OKAY |
| 0x54 | 0x103 | 0x103 | 0xF | 0x000 | set | 0x103 | 0 | SLVERR |

For the first row, commit on pairing and present B from the next cycle.
The hardware event coincides with commit. Keep BREADY low on the first
two cycles of BVALID, then accept. Each number is an edge index.

| Order | AW edge | W edge | Commit | First BVALID | B handshake | STATUS after B |
| --- | --- | --- | --- | --- | --- | --- |
| W first | 1 | 0 | 1 | 2 | 4 | 0x101 |
| AW first | 0 | 1 | 1 | 2 | 4 | 0x101 |
| Together | 0 | 0 | 0 | 1 | 3 | 0x101 |

The unpaired half leaves STATUS unchanged. At commit the low byte requests
clears of bits 0 and 1, hardware sets bit 0 and bit 8 is untouched. Hold the result
through the B stall in the absence of new events. Repeating the clear
after commit loses bit 0. Repeat with CMD to catch duplicates even when
the final stored value cannot reveal them.

## Worked read-clear

One sticky bit snapshots and clears on AR acceptance. At E0 accept a read.
At E1 a new event sets the bit while R stalls. E2 accepts the response.
At E3 accept another read. No other events occur.

| Initial | After E0 | RDATA E1 | RDATA E2 | After E2 | E3 snapshot |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 1 | 1 | 1 | 1 |
| 0 | 0 | 0 | 0 | 1 | 1 |

A second clear on R acceptance loses the new event. The initially empty
case also detects live status substituted for the saved response. If a
project instead clears on R acceptance, specify how arrivals since the
snapshot survive or coalesce before implementing that policy.
