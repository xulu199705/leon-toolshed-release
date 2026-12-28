# Packages and Macros

## Package dependencies

Packages and imports apply only to SystemVerilog. For Verilog-2001 use
[module constants or shared headers](04-constants-and-parameters.md#choosing-the-declaration).

Packages may reference constants and types from other packages. Keep the
dependency graph acyclic. A package must never depend on itself, directly or
through another package.

## Wildcard imports

Use a wildcard import such as `import ip_pkg::*;` only when **both** conditions
hold.

- The package and the importing module belong to the same IP.
- The import appears in the module header or inside the module body.

A header import makes unqualified package types available in the port list.
Never place a wildcard import at compilation-unit scope, where it can affect
later modules. Moving an import inside a module does not permit a wildcard
import from another IP.

## Macro definitions

Macro names should be uppercase with underscores. Prefer
[package parameters](04-constants-and-parameters.md#choosing-the-declaration)
for SystemVerilog global constants.

### Global macros

A global macro is defined in a header shared across the project. Its name
should start with the group name followed by **two underscores**, as in
`GROUP__NAME`, to reduce collisions.

### File-local macros

- Limit a local macro to a single source file. Its name should start with
  one underscore, as in `_NAME`.
- Explicitly remove the definition with `` `undef `` after use.
- Avoid `` `include `` directives between the definition and `` `undef ``.
  The macro would also be visible in the included text.

For macro arguments and backslashes, apply the
[call and continuation spacing rules](02-spacing-and-parentheses.md#calls-and-keywords).
