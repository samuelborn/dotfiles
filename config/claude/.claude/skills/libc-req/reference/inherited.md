# Inherited sources

Reference pages leave out rules that still apply to them. Work through every item below.
Each item goes into `inherited_checklist` with its key, `applies` (and the records) or `n/a` (and why).
Quote the general section itself; fetch it first so the checker can verify the quote.
Follow a reference only until its effect on this page's functions is settled.
If a source cannot be fetched, add an `unresolved` entry and leave its records out; do not fill them in from memory.
A list says something about a function only together with its rule: read the lead-in that `spec.py xsh2` prints,
and trust "not in list" only when the script found the list. If it prints `LIST NOT FOUND`, the membership is unresolved.
`spec.py xsh2` also prints XSH 2.1.1 and 2.9.5.2-8 in full, so these need no lookup in the chapter.

Page names for `spec.py page`: `V1_chap01` … `V1_chap14` (XBD chapters), `V2_chap02` (XSH 2, also written by `spec.py xsh2`),
`<header>.h` (e.g. `string.h`, `sys/stat.h` becomes `sys_stat.h`), `<function>` (another reference page).
Chapter sentence ids look like `2.9.1-1`: section number, then sentence number.

## Checklist

| Key | Source | What to take |
|---|---|---|
| `xsh-1.2` | XSH 1.2 (`V2_chap01`) | Only SYNOPSIS, DESCRIPTION, RETURN VALUE, ERRORS are normative. "Upon successful completion" means no error was detected. "No errors are defined" means errno values are implementation-dependent. Usually `applies` with no records. |
| `xsh-2.1.1` | XSH 2.1.1 | 2.1.1-2: invalid argument values, including null pointers, are undefined "unless explicitly stated otherwise" (APP record). The page may override it, e.g. "provided that endptr is not a null pointer" permits null: then no APP record for that argument. 2.1.1-3: a function may also be a macro (one `gen.` record with modality may, no decision). 2.1.1-6, -7: `#undef` gives the real function, arguments are evaluated once (`gen.` DECL records). 2.1.1-10, -11, -13: no access to objects of other threads except through the arguments, no modification except through non-const arguments, all visible operations in the calling thread (`gen.` CONCURRENCY records; with only const pointer arguments, -11 means the function modifies no such object). 2.1.1-12 is the implementation's own permission: no record. |
| `xsh-2.2` | XSH 2.2 | Feature test macros (`_POSIX_C_SOURCE` 202405L, `_XOPEN_SOURCE` 800) and name space rules. Records only if the header page or SYNOPSIS needs a feature test macro for this function: then the macro is the `When` condition of the DECL record. |
| `xsh-2.3` | XSH 2.3 + errno page | See the error model in terminology.md. Usually the DOC record for may-fail conditions, and the errno-after-success rule. |
| `xsh-2.4.3` | `spec.py xsh2` | In the async-signal-safe table: `gen.` record "f() shall be async-signal-safe". Not in it: `n/a` (no requirement; never write "shall not be async-signal-safe"). |
| `xsh-2.5` | XSH 2.5, 2.5.1, 2.5.2 | stdio functions only: stream locking as if by flockfile() (2.5-32), byte output as if by fputc(), stream orientation and encoding rules, interaction with file descriptors. |
| `xsh-2.9.1` | `spec.py xsh2` | Not in the list: `gen.` record "f() shall be thread-safe". In the list: `n/a` plus any data-race rule the page gives. Check the conditional sentences after the list (null `ps` argument, `_unlocked` functions, environment changes). |
| `xsh-2.9.5` | `spec.py xsh2` | "shall occur" list: `gen.` record "f() shall be a cancellation point". "may also occur" list: `may` record plus decision. Neither: `gen.` record "f() shall not be a cancellation point" (2.9.5.2 "An implementation shall not introduce cancellation points into any other functions"). Async-cancel-safe list only names three functions. |
| `header` | the header page from the SYNOPSIS | Declaration, "may also be defined as macros" (cite it in the 2.1.1-3 `gen.` record), shading of the declaration. One DECL record normally cites both SYNOPSIS and header. Types and constants the function uses (`size_t`) are part of the prototype, not records of their own. |
| `options` | XBD 2.1.6 (`V1_chap02`), the `unistd.h` page | Only for a margin code that names an option with a constant in `<unistd.h>` (XSI, TSA, TPP, SPN, …; not CX, OB, MX). The constant decides (unistd.h DESC-19 to DESC-21): undefined or -1, the functions need not exist (2.1.6-5); greater than 0, they always work (2.1.6-10); 0, they are declared but work only if `sysconf()` says so at run time, else their behavior is unspecified (2.1.6-15, 2.1.6-18). So keep the DECL record apart from the behavior records, and name the constant and the `sysconf()` name in the `option` decision. `n/a` when the page has no such code. |
| `definitions` | XBD 3 (`V1_chap03`) | Terms that change meaning: string, byte, character, white space, null byte, null pointer, file descriptor, pathname. Search the chapter for the term; follow chained definitions. Use them to resolve, not to add requirements, unless the definition itself states one. |
| `delegation` | pages named by "as if by", "equivalent to", "refer to", "as described in" | Fetch them (at most 2 hops). Inherit the delegated rules for this function with origin `delegated`, plus the stated differences. Informative "see also" links are not delegation. |
| `iso-c` | C17 via `spec.py c17` | Only if the page says it defers to the ISO C standard. Load the function's clause (`spec.py c17-find` prints its number), the subclause conventions (e.g. 7.24.1 for `<string.h>`, 7.22.1 for strto*, 7.21.6 for printf/scanf, 7.12 for math), and 7.1.4. Add C17 facts the page does not state (records with origin `iso-c`) when a test can tell them apart from the page's records; otherwise cite the C17 text as a further source. If POSIX is stricter, POSIX applies; if they conflict, the page usually says so ("except …") — record that. |
| `c23` | knowledge of C23 changes, checked against the C17 text you loaded | The only item that may use memory (ground rule 1). POSIX.1-2024 binds C17, not C23. Never change a requirement for C23. If C23 changes this function (e.g. `0b` prefixes in strto* and scanf `%i`, `%b` in printf, realloc size 0 made undefined), add a `c23-variance` decision. Mark it as unverified knowledge in `notes`. |
| `locale` | XBD 7 (`V1_chap07`), XBD 6 (`V1_chap06`) | Functions whose text mentions the current locale, LC_*, white space, radix character, collation, character classes, multibyte or wide characters. Write the POSIX-locale behavior exactly, and the general rule in terms of the current locale. Say `n/a` with the reason for byte functions (strcmp compares bytes; strcoll is the locale-aware one). |
| `environment` | XBD 8 (`V1_chap08`), tzset page | Functions that read environment variables (TZ, LANG, LC_*, PATH, TMPDIR). |
| `math` | XBD 4.23, 4.24 (`V1_chap04`) | Math functions: error handling depends on `math_errhandling`; errno unchanged when there is no error; NaN arguments give NaN without error unless stated. |
| `general-concepts` | other XBD 4 sections | 4.12 file times, 4.15 memory synchronization (pthread_* sync functions), 4.16 pathname resolution (anything taking a path), 4.19 seconds since the Epoch (time functions), 4.7 file access permissions. |

## Function classes

| Class | Load |
|---|---|
| byte strings and memory (str*, mem*) | header page; C17 7.24.1 + the function's clause + 7.1.4. No locale. |
| character classes (is*, to*) | XBD 7.3.1 LC_CTYPE; C17 7.4p1 (argument must be EOF or representable as unsigned char, else undefined). |
| multibyte and wide (mb*, wc*, btowc) | XBD 6, XBD 7.3.1; C17 7.29.6; XSH 2.9.1 null `ps` rule. |
| numeric conversion (strto*, ato*) | XBD 7.3.1 (white space), 7.3.4 (radix character for floating point); C17 7.22.1 + the function's clause. |
| formatted I/O (printf, scanf families) | XSH 2.5; the fputc/fgetc pages for errors; XBD 7.3.4; C17 7.21.6. Long pages: work in chunks of about 40 sentences. |
| stdio (fopen, fread, fgets, …) | XSH 2.5, 2.5.1, 2.5.2; C17 7.21. |
| file descriptors and paths (open, read, write, close) | XSH 2.6 lowest available descriptor; XBD 4.16 pathname resolution; XBD 4.12 file times; XSH 2.9.7 thread interactions with file operations. |
| threads (pthread_*) | XSH 2.9.x for the topic (2.9.3 mutexes, 2.9.6 rwlocks); XBD 4.15.2 memory synchronization. |
| memory allocation (malloc, free, realloc, …) | C17 7.22.3; XBD 4.15.1 data races and total order (stated on the page). |
| time (time, localtime, strftime, mktime) | XBD 4.19; XBD 8 TZ; tzset page; XBD 7.3.5 LC_TIME. |
| math (pow, sqrt, …) | XBD 4.23, 4.24; `<math.h>`; C17 7.12.1 + F.10 (MX shading). |
| signals | XSH 2.4.x. |

## Trigger words

If the page contains any of these, the matching item applies:
"current locale", LC_*, "white-space", "radix character", "shift state", "mbstate_t", "[EILSEQ]", "wide character" (`locale`);
"as if by", "equivalent to", "refer to", "as described in" (`delegation`);
"TZ", "environment variable" (`environment`); "math_errhandling", "NaN", "IEC 60559" (`math`);
"stream", "FILE" (`xsh-2.5`); "pathname", "path" argument (`general-concepts` 4.16);
"defers to the ISO C standard" (`iso-c`).

## ISO C edition

- The deferred-to standard is C17 (ISO/IEC 9899:2018). `spec.py c17` reads the N2176 ballot draft, the closest public text.
  Cite it as `c17:C17-<clause>p<n>`.
- Clause numbers differ between C editions. Only use numbers that `spec.py c17` or `c17-find` finds.
  If `c17-find` finds no heading, fetch the chapter (`spec.py c17 7.24 --children`) and Grep its headings.
- The text comes from a PDF. Copy quotes from `OUT/src/c17-*.md` exactly, including odd hyphenation.
