# Asynchronous FIFOs

## Capacity and transfers

Determine which offered items must be accepted, the minimum guaranteed service
and the longest service interruption. Bound peak occupancy over every relevant
burst window. Include initial occupancy, arrivals already in flight after a stop
request and unusable reserved entries. Count each contribution once. Compare
against usable depth in common units when widths differ.

Do not infer adequate capacity from writes already suppressed by backpressure.
For an unthrottled source, check losses before the queue as well as inside it.
Sustained excess input requires a rate limit or an explicit loss policy.

## Ownership and boundaries

- Identify the precise write and read acceptance rules. Advance local pointers
  on the corresponding accepted operations. Distinguish a rejected request
  from illegal access and internal prefetch from external consumption.
- Verify write-domain full and read-domain empty decisions, synchronized remote
  position visibility, flag latency and conservative deassertion. Check the
  chosen architecture's depth and wrap restrictions. For Gray pointers read 06.
- Check empty, full, near-boundary traffic, concurrent activity, pointer wrap,
  prolonged stalls, different clock ratios, and the output valid and data
  latency of the configured read mode.

## Restart

Check both domains' reset requirements even if the interface exposes two resets.
Establish whether one side may restart with queued data. Track local pointers,
synchronized copies, status flags, buffered output and the first legal transfer.
Do not reopen a side on an unsynchronized remote ready or busy indication.
Compare complete transactions across the restart using the declared flush,
drain, retain, retry or error policy.
