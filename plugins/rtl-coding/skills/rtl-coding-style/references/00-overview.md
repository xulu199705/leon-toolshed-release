# Verilog and SystemVerilog Coding Style

## Scope

These conventions cover synthesizable RTL and testbench code written in
Verilog-2001 or SystemVerilog. Unless a rule distinguishes the languages,
"Verilog" refers to both.

Use these conventions as defaults across projects. Follow the project's
interface specifications and implementation constraints where they prescribe
a different convention.

## Terminology

- **Must** indicates a mandatory requirement. **Must not** and **do not** prohibit an action.
  Imperative and declarative rules have the same force as **must**.
- **Should**, **prefer**, and **recommended** indicate a preference.
  **Should not**, **discouraged**, and **not recommended** describe
  an unsuitable but permitted approach. Understand the reasons and consequences
  before choosing another option.
- **May** indicates an optional, permitted choice.
- **Can** indicates what is possible given material, physical, or causal constraints.

## Language and formatting

Prefer **SystemVerilog-2017** for RTL and tests. Use Verilog-2001 alternatives
when compatibility requires them. Determine the actual mode for each source
from the project, file list and compiler flags. Extensions are defaults.
A tool accepting an extension does not establish strict language compliance.
Keep verification language support separate from synthesis support.

| Construct | Verilog-2001 | SystemVerilog |
| --- | --- | --- |
| Drivers and processes | `wire` for nets, `reg` for procedural variables, `always @*` or edge-triggered `always` | `logic`, nets where needed, `always_comb` and `always_ff` |
| Types and constants | Vectors, `integer`, module-local constants, explicit widths | Packages, typedefs, enums, size casts and context-sized fills |
| Structural loops | [Explicit generate region](14-generate-and-elaboration.md#structure-and-language), separate `genvar` | Implicit region and loop-local `genvar` preferred |
| Functions | [Assign the function name](12-functions-and-tasks.md#arguments-and-return-value) | Explicit `return` |
| Checks | Project-supported checks or a separate harness | Assertions where supported |

Apply SystemVerilog-specific rules and examples only in a compatible mode.
Do not silently switch language modes to make a source compile.

Choose descriptive names and use consistent indentation, spacing, punctuation,
and comments throughout the design.

## Exceptions

Justify every necessary deviation with a brief comment explaining the design
constraint or tool issue. Add a lint waiver pragma where appropriate.
