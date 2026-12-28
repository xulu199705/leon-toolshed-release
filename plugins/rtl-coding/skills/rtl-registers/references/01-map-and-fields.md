# Register map and fields

## Establish the address space

Use the selected top, integration window, bridge configuration and actual
software accessor. Keep each source unit beside its byte equivalent. Track
CPU address, bus address, local offset and register index separately. A
byte address passed to a word-indexed accessor can scale the offset twice.

- Record address width, reachable window, access sizes, alignment, endianness,
  byte-lane mapping and response policy. Check privilege and read/write
  enables at the stage that enforces them.
- For an array or channel bank record its base, offset, count, stride,
  occupied span per element and configuration predicate. Derive the physical
  span from the decode and access granularity. A one-bit field can occupy
  an entire bus word. Check zero-count behavior before expanding.
- In unbounded integers, use `start[i] = base + offset + i * stride` for
  byte quantities and `0 <= i < count`. Check the half-open interval
  `[start[i], start[i] + span)` against the window and representable range
  before truncating anything. Check the first and last legal access and the
  first excluded one. Include access size when testing a boundary.
- Intersect occupied ranges in each simultaneously enabled view. Check
  access direction and aliases. Shared read and write addresses, alternate
  banks and set/clear windows can be intentional. Document the selection
  predicate, storage owner and operation for each.
- Reconstruct actual decoder matches including masks, omitted high and low
  bits, priorities and translations. Report a reachable wrong hit or multiple
  hit with its initiating address. A priority decoder can hide an overlap by
  making one target unreachable. A truncated bit upstream may also exclude
  an address entirely. Trace reachability before deciding.

## Worked decode

The following deliberately broken map uses byte offsets, a zero base and
aligned 32-bit accesses. Both targets are writable. The fabric forwards
0x000 through 0x1FF, but the peripheral compares only the low eight bits.
No mirror or shared address is intended.

| Register | Offset | Count | Stride | Span | Expanded starts |
| --- | --- | --- | --- | --- | --- |
| CHANNEL | 0x20 | 3 | 4 | 4 | 0x20 0x24 0x28 |
| CTRL | 0x28 | 1 | 4 | 4 | 0x28 |

CHANNEL[2] and CTRL both claim bytes 0x28 through 0x2B. Independently,
a write at 0x120 reaches CHANNEL[0] just like 0x020. Moving CTRL alone
leaves the mirror. Checking the full reachable address alone leaves the
overlap. Keep existing offsets stable when possible. If a change affects
an established offset, trace [software compatibility](04-generation-and-compatibility.md)
before choosing which interface to move.

## Define a field precisely

Use stable block, instance and field identities across views. For each field
capture the following where relevant.

| Property | Check |
| --- | --- |
| Bit range | Inclusive high and low bits, mask, shift, signedness, encoding, legal values, units and scale |
| Storage | Clock, reset source, reset value and defined mask, retention, software and hardware writers |
| Read | Source of the value, effective permissions, snapshot event, read side effects, validity and error behavior |
| Write | Write transform, eligible lanes, allowed values, side effects, busy policy, collision priority and commit event |
| Consumer | Where a change takes effect, what confirms it and how software may safely observe it |

For [h:l] require `0 <= l <= h < width`. Compute the field mask exactly as
`(2^(h-l+1) - 1) * 2^l` using mathematical exponentiation. For a whole-word
field use a representable all-ones constant in the target language. Check
bounds before narrowing an override, sign-extending or encoding a negative
value. Validate enumerations, reserved encodings and reset values against
the actual field width.

Check field-mask intersections and unassigned bits. Give each reserved bit
a read and write policy from the contract. Preserve unknown reset bits with
a defined-bit mask. Compare defined bits only when they become valid and
flag unknowns on required bits. Include externally driven status whose
initial value depends on another domain becoming ready.

Use [access and effects](02-access-and-effects.md) to translate RO, WO, RW,
W1C, RC or command labels into explicit behavior. The access label alone
does not determine response errors, sampling time or priority.
