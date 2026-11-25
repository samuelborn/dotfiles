# Reading POSIX.1-2024

## Keywords

Defined in XBD 1.6 (`SPEC-XBD-1.6-<n>` in `SPEC/basedefs/V1_chap01.html`).

| Text                                                               | Meaning                                         | Becomes                                                                                             |
| ------------------------------------------------------------------ | ----------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| shall, shall not                                                   | mandatory for the subject of the sentence       | a CREQ when the subject is the function or the implementation; a `Hint:` when it is the application |
| no keyword: a plain statement of what the function does or returns | same as shall                                   | a CREQ                                                                                              |
| should                                                             | recommended                                     | an open question. Advice to the application: nothing                                                |
| may, need not                                                      | optional for the implementation                 | an open question                                                                                    |
| a may that describes the input, not the implementation             | a form of input that the function has to accept | a CREQ                                                                                              |
| may fail if                                                        | the implementation may detect the error or not  | an open question                                                                                    |
| implementation-defined                                             | we choose, and we document the choice           | an open question that names the documentation duty                                                  |
| unspecified                                                        | any outcome is allowed                          | an open question                                                                                    |
| undefined                                                          | the caller has to avoid it                      | a `Hint:` in the CREQ whose behavior it limits                                                      |
| can, must, will, might                                             | not requirement keywords                        | decide per sentence and name it in the report. Never invent a shall                                 |

## Margin codes

Shaded text starts with a code in brackets and `[Option Start]`, and ends with `[Option End]`.

- `CX` and `OB`: every POSIX system has to support them. They are normal requirements.
- Any other code is an optional feature: an open question, unless the user said that we support it.
- Take the code from the shading around the exact words. A sentence can be partly shaded:
  then it holds two statements, and each one follows its own code and keyword.
- Shading of the whole SYNOPSIS applies to everything on the page.

## Errors

- ERRORS: one CREQ per (errno, condition). Join it with the return value on failure from RETURN VALUE
  and trace both paragraphs.
- Also look for "fail", "errno" and "[E" in DESCRIPTION and RETURN VALUE: errors live there too.
- If several errors apply, any one of them may be reported (XSH 2.3). Never invent an order.
- "No errors are defined." and "no return value is reserved to indicate an error" are not requirements.
- After a successful call `errno` is unspecified, unless the page says that the function shall not change it.
- Some functions return the error number instead of setting `errno`. Follow RETURN VALUE.

## Beyond the page

| Source        | Where                                                                                     | What to take                                                                                                                                                                                                                                                                                           |
| ------------- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| The header    | `SPEC/basedefs/<name>.h.html`, with `_` for `/` in the name. Ids: `SPEC-XBD-<name>.h-<n>` | The declaration. The Interface CREQ traces the SYNOPSIS and the prototype block of the header.                                                                                                                                                                                                         |
| Delegation    | the page or section named by "as if by", "equivalent to", "refer to" or "as described in" | Follow at most 2 hops. Write the rules that this function inherits as its own CREQs, traced to the ids over there. SEE ALSO is not delegation.                                                                                                                                                         |
| Definitions   | XBD 3, `SPEC/basedefs/V1_chap03.html`. Grep `<h3>3\.\d+ <Term></h3>`                      | The meaning of a term. Use it to get the CREQ right, not to add CREQs.                                                                                                                                                                                                                                 |
| General rules | XSH 2, `SPEC/functions/V2_chap02.html`. Ids: `SPEC-XSH-<section>-<n>`                     | Nothing: they hold for the whole libc and belong in `States` of the CRS, not in every function file. These are invalid arguments and macros (2.1.1), async-signal safety (2.4.3), stream locking (2.5), thread safety (2.9.1) and cancellation points (2.9.5). The report says that they are left out. |
| ISO C         | not in `SPEC`                                                                             | Nothing. If the page says that it defers to the ISO C standard, the report says that rules stated only there are not covered.                                                                                                                                                                          |

The chapter files are large: never Read them whole. Grep for the heading or the id and read the lines around it.

One general rule shapes the CREQs: an invalid argument, a null pointer included, is undefined behavior
unless the page says otherwise (`SPEC-XSH-2.1.1-2`). So write nothing about null pointers or invalid values
that the page does not state. A page that names a null pointer as an allowed argument says otherwise.

## Shared pages

A page can describe several functions. Each of them has its own copy of the page with its own ids.
Write only the requirements of `<function>`: "these functions" becomes `<function>()`,
and of a "respectively" list only its part counts.
A paragraph that is only about another function is `no requirement` in `Not covered`.

## Text that looks normative but is not

- NAME, and every section after "The following sections are informative.": EXAMPLES, APPLICATION USAGE, RATIONALE,
  FUTURE DIRECTIONS, SEE ALSO and CHANGE HISTORY. They never create requirements, even when they say "shall".
  CHANGE HISTORY helps to understand the intent and is never a source.
- "Note:" blocks in the normative sections.
- Advice to the application in DESCRIPTION.
- The notice at the start of DESCRIPTION that the page is aligned with the ISO C standard and defers to it.
