# Wrappers and dependencies

1. Search nearby instantiations, common libraries, file lists, project Tcl and
   IP configuration sources. Check the same part, release, width, mode and
   latency. Prefer a proven compatible wrapper over creating a duplicate.
2. Follow parameter overrides, defines, generate conditions, library binding
   and fileset order through each wrapper. Identify the active leaf and its
   exact instance path. Check both synthesis and simulation selections.
3. For direct instantiation use the target primitive template. For XPM compare
   the target declaration, legal parameter combinations, port widths, clock
   ownership, enables, reset defaults, tie-offs and diagnostics. Preserve
   names in vendor interfaces. Do not guess defaults from another family.
4. For IP record the core version, configuration source (such as `.xci`, block
   design or Tcl), output products, simulation targets, constraints and any
   out-of-context checkpoint. Check that the generated files match the
   configuration. Use the project regeneration flow if changes are authorized.
   Edit the maintained inputs. Regenerate derived HDL only within scope.

## When dependencies are missing

Identify the missing module, compiled library, search path, simulator mapping,
initialization file or generated product. For example, check the appropriate
XPM library, UNISIM device models or IP simulation products for the target
release and simulator. Use the project's compile order and library mapping.
If an XPM model references `glbl.GSR`, check that the matching `glbl.v` was
compiled and `glbl` is present as a simulation root where required. A compiled
XPM library alone may leave that hierarchical reference unresolved.

A declaration stub can support a limited interface check. A black box cannot
establish configuration, function or mapping. Keep any explicitly requested
test model in a simulation-only fileset. Verify exclusion from synthesis and
identify what the model omits. Never add a fallback branch in production to
make a missing library appear to pass.

Report each affected stage separately. Continue checking source connections,
contract, filesets, constraints or other available evidence. A failed simulation
setup leaves functional verification open unless other valid evidence resolves it.
