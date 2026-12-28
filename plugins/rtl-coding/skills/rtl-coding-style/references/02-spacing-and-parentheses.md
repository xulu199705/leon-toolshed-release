# Spacing and Parentheses

## Lists and operators

- Separate a comma from the next item on the same line with one space.
  Additional spaces are allowed for readability.
- Put spaces on both sides of binary operators. Compact ranges such as
  `[DATA_WIDTH-1:0]` are allowed in bit-vector declarations.
- When wrapping a ternary expression, align its alternatives like the
  corresponding `if`/`else` branches.

## Tabular alignment

Align matching parts of similar lines with spaces where practical. A blank
line starts a new alignment group. A comment without a blank line keeps the
group together.

Alignment is **required** for
[port expressions in module instances](06-modules-and-generate.md#port-connections).

## Array dimensions

Put a space on each side of the group of packed dimensions. Attach unpacked
dimensions directly to the identifier. Leave no spaces between adjacent
dimensions of the same group.

In SystemVerilog these rules also apply to dynamic arrays, associative arrays, and queues.
The spacing pattern is `logic [7:0][3:0] data[128][2]`.

## Parameterized types

In SystemVerilog put one space before the type parameter list (`type_name #(A, B)`). If the type
is part of a qualified name containing `::`, omit that space, whether the scope
operator precedes or follows the parameterized type. Keep normal comma spacing.

## Labels and case items

| Context | Before `:` | After `:` |
| --- | --- | --- |
| Block label | One space | One space |
| Case item | No space | At least one space |

Always include the colon in `default:`.

## Calls and keywords

- Attach the opening `(` directly to a function, task, or macro name in a call.
- Put whitespace before and after SystemVerilog keywords. Omit the leading
  space at the start of a line or immediately after an opening delimiter.
  Omit the trailing space at the end of a line.
- In particular, put a space between `if` and `(`.

## Macro continuations

Right-align all continuation backslashes (`\`) in a multiline macro. Place them
at least one space beyond the longest line of macro text, provided the space
does not split a token. Stay within the line length limit where possible.

## Parentheses

Use parentheses whenever a reader might have to look up operator precedence.

Enclose a ternary nested in the **true branch** of another ternary in
parentheses. In a chain of **false branches**, parentheses may be omitted
when alignment makes the priority order clear.
