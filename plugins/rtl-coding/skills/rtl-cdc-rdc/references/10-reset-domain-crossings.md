# Reset domain crossings

A reset domain is defined by effective reset behavior. Trace beyond the reset
pin to each live data or control consumer. Include endpoints with no reset,
retained state, soft resets, and independently gated or conditioned branches.

## Analyze each reachable reset scenario

1. Identify which source registers can change without a clock edge. Determine
   which consumers can still sample them. Include same-clock paths and indirect
   propagation through muxes, enables and combinational logic.
2. For asynchronous changes, require evidence that protection is effective
   before hazardous data can arrive and lasts through recovery. Examples include
   guaranteed destination reset, stable isolation, safely inhibited sampling or
   appropriate synchronization. Check the timing and domain of the protection
   itself. A downstream valid flag cannot repair an upstream metastability risk.
3. Examine independent or skewed releases, including two synchronizers fed by
   one root. Test all feasible startup orders at points of reconvergence.
4. For fully synchronous local resets, check stale values, missing responses
   and partial state updates separately. A functional restart defect does not
   by itself establish an asynchronous sampling hazard.

Different reset names alone do not prove a violation. A common clock or reset
name does not prove safety. For a same-clock interface, CDC may be `N/A` while
RDC remains `OPEN` or `FAIL`. Cite the scenario, affected path and missing or
ineffective protection.
