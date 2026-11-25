# CREQs for aiumi-libc

[crs-summary.md](crs-summary.md) is our work guideline for the CRS: its chapters, the CREQ syntax and the wording.
Read it first. This file says how it applies to the libc.

The ground rules of the skill decide what a CREQ says. The guideline decides how it is written.
Where the two do not fit, the ground rules win, and the report names the point. Two such points are known:

- The guideline links a standard instead of repeating it. Here every CREQ states the behavior in full,
  and its `:trace:` links the paragraphs.
- The guideline wants the behavior for a condition that is not met. Write it only where the spec states it.

## The CRS

```text
<repo>/BSW/aiumi-libc/requirements/
    index.rst                   INDEX: the CRS with its mandatory chapters
    <header>/<function>.rst     FILE: one sub-chapter of Services
```

`<header>` is the header of the SYNOPSIS, named like the aiumi-libc module: without `.h`, and with `_` for `/`.

If `INDEX` is missing, write it exactly like this. If it exists, never change it.

```rst
Requirement Specification
#########################

Services
********

.. toctree::
   :glob:

   */*

States
******

Intentionally left empty.

Usage Scenarios
***************

Intentionally left empty.

Miscellaneous
*************

Intentionally left empty.
```

## The file

```rst
``<function>``
==============

Requirements for ``<function>()`` from
`POSIX.1-2024 <function>() <https://pubs.opengroup.org/onlinepubs/9799919799/functions/<function>.html>`__.

.. creq:: CREQ-Libc-<function>-<Topic>
   :name: <function>() <topic in plain words>
   :trace: <SPEC ids>

   When ``<function>()`` is called and <condition>, the aiumi-libc shall <one outcome>.

   Hint: The caller <what the caller ensures>.

..
   Not covered
   SPEC-<function>-<n>: no requirement: <reason in a few words>
   SPEC-<function>-<n>: open: <the question>
   SPEC-<function>-<n>: decided: <the decision>, CREQ-Libc-<function>-<Topic>
```

- **Title and intro**: the function as title, underlined with `=` as long as the title. Then one sentence that links the page.
- **ID**: `<Topic>` names the outcome in one to three words, UpperCamelCase.
  The first CREQ is `CREQ-Libc-<function>-Interface`. It says that the aiumi-libc shall declare the function
  in its header with the prototype of the SYNOPSIS.
- **`:name:`**: the function and the topic in plain words.
- **`:trace:`**: the SPEC ids of every paragraph that the CREQ and its hints take their content from,
  comma-separated. Never invent an id, and never trace a PREQ.
  A long list continues on the next line, indented below the first id.
- **Leave out** `:type:` (write `:type: non-functional` only for a non-functional requirement) and `:safety:`,
  unless the user gave it.
- **Requirement sentence**: one of the patterns of the guideline, with `the aiumi-libc` as the component.
  - The subject is `the aiumi-libc`. The function moves into the condition.
  - Keep the condition, the keyword and the outcome of the spec text. Only what keeps the meaning changes:
    the condition moves to the front, passive becomes active, "Otherwise" becomes the negated condition in full,
    and a pronoun or "these functions" becomes the function name.
  - Keep the qualifiers of the spec text and the parameter names of the SYNOPSIS.
  - One `shall` in each CREQ.
  - Names of functions, parameters, headers, macros and error numbers get double backticks.
    An error number loses its brackets.
- **`Hint:`**: one paragraph for each duty of the caller that limits this CREQ, written as a fact about the caller.
  Never `shall` in a hint.
- A blank line between the paragraphs and between the CREQs. Lines up to 120 characters.
- No `Source:`, no quotes of the spec and no test hints: the trace leads to the text.

## Not covered

The comment at the end of the file accounts for the rest of the page.
The check wants every normative paragraph either in a `:trace:` or here. A paragraph can be in both.

- `no requirement:` The paragraph binds nobody, binds only the caller without limiting a CREQ,
  or is about another function of the page.
- `open:` POSIX leaves a choice to us (ground rule 9). Write the question. Never answer it yourself.
- `decided:` The user answered an open question. Write the decision in the user's words.
  If the decision is a behavior, write its CREQ, trace the paragraph that permits it, and name the CREQ in the line.

A decided question is never asked again.

## Revision

If the file exists, this is a revision. A CREQ whose meaning survives keeps its ID, and the ID of a removed CREQ
is never used again. Keep attributes and text that you did not write (`:safety:`, `:tags:`, extra `:trace:` ids, notes),
and keep the `decided:` lines with their CREQs.
