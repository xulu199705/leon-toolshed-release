# File and Block Formatting

## File extensions

| Extension | Language | Contents |
| --- | --- | --- |
| `.sv` | SystemVerilog | Module or package |
| `.svh` | SystemVerilog | Header |
| `.v` | Verilog-2001 | Module |
| `.vh` | Verilog-2001 | Header |

Only `.sv` and `.v` files are intended as compilation units. Include `.svh`
and `.vh` headers using the `` `include `` directive.

Except for netlists, each `.sv` or `.v` file should contain only one module.
The file name should match the module name.

## File appearance

- Use only ASCII characters and UNIX line endings (`"\n"`). End every line in a
  non-empty file with a newline, including the last line.
- Limit lines to **100 characters**. An unbreakable token such as a long include
  path may exceed the limit.
- Use spaces for indentation and alignment. Do not use tabs anywhere.
- Remove trailing whitespace.

## Begin and end

Use `begin` and `end` whenever a statement wraps at a block boundary. They may
be omitted only if the entire statement, through its semicolon, fits on one line.

- Place `begin` at the end of the line containing the preceding keyword and
  condition. Start `end` on a new line.
- Keep `end else begin` together on one line. In SystemVerilog, if `end` has a
  label, put the following `else` on a new line. In Verilog-2001, label
  only `begin` and put block-local declarations first inside a named block.
- Apply the same rule to each case item. Count both the case expression and
  its statement when deciding whether the item fits. For a multiline item,
  place `begin` on the same line as the case expression.

## Indentation

Indent **two spaces per level**. Configure the Tab key to insert spaces.
Add one level inside each pair of keywords,
including `begin`/`end`, `module`/`endmodule`, `package`/`endpackage`,
`class`/`endclass`, and `function`/`endfunction`.

### Line wrapping

- Indent continued expressions by **four spaces**. If it improves readability,
  align the continuation with the opening parenthesis or brace instead.
- Put operators at the beginning or end of wrapped lines consistently within
  each file.
- If `(` or `{` ends a line in a multiline expression, the matching `)` or `}`
  should appear on its own line.

### Preprocessor directives

Keep `` `ifdef ``, `` `ifndef ``, `` `else ``, `` `elsif ``, and `` `endif `` in
column zero, even when nested. Indent the conditional text as if the
directives were absent. Indent non-branching directives like ordinary code.

## Comments

Prefer `//` comments. Block comments using `/* ... */` are also permitted.

- A standalone comment describes the code that follows. A trailing comment
  describes the code on its line.
- Use consistent punctuation, spelling, and grammar. Follow the project's
  conventions for TODO and deprecation comments.
- For major functional sections, prefer a one-line title framed by lines of
  slashes. For the beginning and end of a nested block, prefer plain one-line
  comments without decorative separators.
