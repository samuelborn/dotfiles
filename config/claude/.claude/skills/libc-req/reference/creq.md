# CREQs for aiumi-libc

Step 8. The CREQs are a second, shorter view of the checked records in `OUT/reqs.json`.
They are not a second extraction: do not go back to the POSIX page, and do not add or drop content.
A CREQ holds only the requirement. The quotes, sentence ids, fit criteria, decisions and the reasons for every
left-out record stay in `reqs.json`, which is committed next to the CREQs (see SKILL.md).

Format and wording follow the company work guideline for the Component Requirement Specification
(WG CRS: the skill `wg-crs`, or `doc/crs/` in pes/process/specification/pes-dep-specification).
This file holds the part of it that these files need. If the guideline says something else, the guideline wins: tell the user.

## Where the files go

`CRS/<header>/<function>.rst`, one file for each function of the page.

- `<header>` is the header of the SYNOPSIS, named like the aiumi-libc module: `string` for `<string.h>`,
  `sys_socket` for `<sys/socket.h>`.
- `<function>` is the function name. The strtol page gives `stdlib/strtol.rst` and `stdlib/strtoll.rst`.
- If the file exists, this is a revision. A CREQ whose meaning survives keeps its ID, and the ID of a removed CREQ
  is never used again. Keep attributes and text that you did not write (`:safety:`, `:tags:`, extra `:trace:` ids, notes).
- Do not edit `index.rst` files: other runs may write to the same header directory at the same time.
  Step 9 names the new files, so that someone adds them to a toctree once.

## Which record becomes what

| Record | In the file of each function in `functions` | Entry of the record in the `creq` map |
|---|---|---|
| DECL record of the SYNOPSIS | `CREQ-Libc-<function>-Interface`, the first CREQ | the CREQ ids |
| IMPL, class DEFINED, modality shall, shall not or declarative, origin `explicit`, `delegated`, `iso-c` or `derived` | one CREQ | the CREQ ids |
| the same, with a second record for the errno value or return value of the same case | one CREQ for both, when no test can check one without the other | the same CREQ id on both records |
| IMPL `gen.` record, any modality (thread safety, async-signal safety, cancellation, macros, data races) | nothing: the rule holds for the whole libc and belongs in one library-wide CREQ, not in every function file | `left-out: library-wide rule` |
| APP with origin `inherited` (XSH 2.1.1: valid pointers, no null pointer, live objects) | nothing: it holds for every function, like the `gen.` rules | `left-out: library-wide rule` |
| APP from the page itself (overlap, valid `base`, array length) | a `Hint:` in each CREQ whose behavior it limits, never a CREQ of its own | one `hint: <CREQ id>` per CREQ |
| APP that limits no CREQ of the file | nothing | `left-out: <reason>` |
| modality may, should or need not; `may-fail`; class IMPL-DEFINED or UNSPECIFIED | no CREQ: it is an open question | `open-question` |
| DOC | no CREQ: name the duty in the open question of its decision | `open-question` |
| option CX or OB | as above: every POSIX system has to support them | |
| any other option | a CREQ only if the user said we support the option, else an open question | the CREQ ids, or `open-question` |

The open questions are the `decisions` and `ambiguities` of the report, plus one question for each should record
("Do we follow this recommendation?"). Do not answer them and do not write CREQs for them.
Nothing is left out silently: step 9 reports every `left-out` and `open-question` record.

## The file

```rst
``<function>``
##############

Requirements for ``<function>()`` from
`POSIX.1-2024 <page>() <https://pubs.opengroup.org/onlinepubs/9799919799/functions/<page>.html>`__.

.. creq:: CREQ-Libc-<function>-<Topic>
   :name: <function>() <topic in plain words>
   :trace: <the PREQ ids that check.py --trace prints>

   When ``<function>()`` is called and <condition>, the aiumi-libc shall <one outcome>.

   Hint: The caller <what the caller ensures>.
```

- **Title and intro**: the function as title (underline as long as the title), then one sentence that links the page.
  This is the only link to POSIX in the file. For a function on another function's page:
  "Requirements for ``strnlen()`` from `POSIX.1-2024 strlen() <…/strlen.html>`__."
- **ID**: `<Topic>` names the outcome in one to three words, UpperCamelCase (`Return`, `ZeroLength`, `UnsupportedBase`).
  It is unique in the file and need not repeat the record's `title`.
- **`:name:`**: the function and the topic, e.g. `strtol() unsupported base`.
- **`:trace:`**: the PREQs of the repository that list this function, from `check.py OUT --trace`.
  If it prints no PREQ, leave `:trace:` out and say so in the report. Never invent an id.
- **`:tags: review`**: only when every record of the CREQ has the method `analysis`, `inspection` or `doc-review`.
- **Leave out** `:type:` (the default is `functional`; write `:type: non-functional` only for a non-functional record),
  and `:safety:` unless the user gave it (the default is `QM`: say so in the report).
- **No `Source:` and no `Test hint:`.** They are in `reqs.json`.
- **Requirement sentence**: the subject becomes `the aiumi-libc`, the function moves into the condition.
  Keep the condition, the keyword and the outcome of the record's `statement`. Change nothing else.
  - Patterns: `When <condition>, the aiumi-libc shall …`, `While <state>, …`, `If <unwanted condition>, …`,
    `The aiumi-libc shall …`.
  - Never write `The aiumi-libc shall provide an implementation …`. Never write `shall` for the caller or another component.
  - Complete sentences in American English. One requirement in each sentence.
  - Names get double backticks: ``` ``strtol()`` ```, ``` ``errno`` ```, ``` ``EINVAL`` ``` (`[EINVAL]` loses its brackets).
- **`Hint:`**: one paragraph for each APP record from the page, as a fact about the caller:
  `Hint: The caller passes objects that do not overlap.`
- A blank line between the paragraphs and between the CREQs. Lines up to 120 characters. No CREQ inside another CREQ.

## Example: the memcpy records of examples.md

Added to the top level of `reqs.json` (an entry is a string, or a list when a record has several):

```json
 "crs": "../..",
 "creq": {
  "memcpy.1": "CREQ-Libc-memcpy-Interface",
  "memcpy.2": "CREQ-Libc-memcpy-Copy",
  "memcpy.3": "CREQ-Libc-memcpy-ZeroLength",
  "memcpy.4": "CREQ-Libc-memcpy-Errno",
  "memcpy.5": "CREQ-Libc-memcpy-Return",
  "memcpy.gen.1": "left-out: library-wide rule",
  "memcpy.app.1": "hint: CREQ-Libc-memcpy-Copy",
  "memcpy.app.2": "left-out: library-wide rule"
 }
```

memcpy.gen.2 to memcpy.gen.9 have the same entry as memcpy.gen.1.

`CRS/string/memcpy.rst` (it passes `check.py`):

```rst
``memcpy``
##########

Requirements for ``memcpy()`` from
`POSIX.1-2024 memcpy() <https://pubs.opengroup.org/onlinepubs/9799919799/functions/memcpy.html>`__.

.. creq:: CREQ-Libc-memcpy-Interface
   :name: memcpy() interface
   :trace: PREQ-Aiumi-Posix-C-Lang-Support-Memory

   The aiumi-libc shall declare ``memcpy()`` in ``<string.h>`` with the prototype
   ``void *memcpy(void *restrict s1, const void *restrict s2, size_t n)``.

.. creq:: CREQ-Libc-memcpy-Copy
   :name: memcpy() copy
   :trace: PREQ-Aiumi-Posix-C-Lang-Support-Memory

   When ``memcpy()`` is called, the aiumi-libc shall copy ``n`` bytes from the object pointed to by ``s2``
   into the object pointed to by ``s1``.

   Hint: The caller passes objects that do not overlap.

.. creq:: CREQ-Libc-memcpy-ZeroLength
   :name: memcpy() zero length
   :trace: PREQ-Aiumi-Posix-C-Lang-Support-Memory

   When ``memcpy()`` is called and ``n`` is 0, the aiumi-libc shall copy no bytes.

.. creq:: CREQ-Libc-memcpy-Errno
   :name: memcpy() errno
   :trace: PREQ-Aiumi-Posix-C-Lang-Support-Memory

   When ``memcpy()`` is called with valid arguments, the aiumi-libc shall not change the value of ``errno``.

.. creq:: CREQ-Libc-memcpy-Return
   :name: memcpy() return
   :trace: PREQ-Aiumi-Posix-C-Lang-Support-Memory

   When ``memcpy()`` is called, the aiumi-libc shall return the value of ``s1``.
```

Points to copy:
- memcpy.3 cites only C17. It is still a CREQ: the page defers to ISO C, so the rule is part of this function's contract.
- memcpy.app.2 (valid pointers, from XSH 2.1.1) and the nine `gen.` records are not in the file. The report names them,
  so that they can go into a library-wide CREQ once.
- A page with several functions repeats a shared record in each file, with that function's name:
  strtol.12 becomes `CREQ-Libc-strtol-UnsupportedBase` in `stdlib/strtol.rst`
  and `CREQ-Libc-strtoll-UnsupportedBase` in `stdlib/strtoll.rst` (its entry is the list of both):
  "When ``strtol()`` is called and the value of ``base`` is not supported, the aiumi-libc shall return 0 and set ``errno`` to ``EINVAL``."
- strtol.11 (may set errno) gets `"open-question"`.

## Steps

1. With one Edit, add to the top level of `OUT/reqs.json`: `"crs"`, the path of `CRS` relative to `OUT`
   (`"../.."` for `CRS/_libc-req/<page>`), and the `"creq"` map with an entry for every record.
   Do not edit the records for this. In a revision, change the map; if the records of an older run carry
   their own `creq` lists instead, keep that form and change those.
   In the same message, run `check.py OUT --trace`. It prints the `:trace:` line for each function.
2. Write `CRS/<header>/<function>.rst` for each function, all in one message.
3. Run `check.py OUT --render` until it has no errors. It checks the map and the files against the table and the rules above,
   and writes the report of step 9.
