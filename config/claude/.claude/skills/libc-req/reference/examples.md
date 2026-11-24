# Worked examples

All quotes and sentence ids below were checked against the Issue 8 pages. Use these as patterns, not as content:
derive the target page from its own text. If the target is one of these functions, extract it again from scratch.

## 1. Annotation rows (step 2), from strtol

| Sentence | Keyword phrase | Subject | Actor | Class | Option | Conditions | Disposition |
|---|---|---|---|---|---|---|---|
| DESC-1..3 | declarative | this volume | - | - | CX | - | NON-REQ: ISO C alignment notice (load C17, checklist `iso-c`) |
| DESC-10 | "may be preceded by" | input form | IMPL | DEFINED | base | base is 0 | REQ (accepted input form: the function shall accept the sign) |
| DESC-22 | "shall be stored" | strtol() (passive) | IMPL | DEFINED | base | provided that endptr is not a null pointer; carried: subject sequence has the expected form (DESC-19) | REQ |
| DESC-23 | "may be accepted" | strtol() | IMPL | DEFINED | base (only "or POSIX" is CX) | locale is neither C nor POSIX | REQ (may) + DECISION |
| DESC-25 | "shall not change" | strtol() | IMPL | DEFINED | base | if successful | REQ (FRAME) |
| DESC-26 | "should set errno to 0" | an application | APP | - | base | - | NON-REQ: advice to the application ("should") |
| RET-2 | "shall be returned" / "may be set" | strtol() | IMPL | DEFINED | base / CX | no conversion | REQ x2: split by modality and shading |
| ERR-4/ERR-5 | "may fail if" | strtol() | IMPL | DEFINED | base | no conversion | REQ (may-fail) joined with RET-2 + DECISION |

## 2. A complete small page: memcpy

Sources were fetched with `spec.py page memcpy`, `spec.py page string.h`, `spec.py xsh2 memcpy` and
`spec.py c17 7.24.2.1 7.24.1 7.1.4`. This file passes `check.py` with 0 errors and 0 warnings.

```json
{
 "function": "memcpy",
 "page": "memcpy",
 "functions": ["memcpy"],
 "requirements": [
  {
   "id": "memcpy.1", "title": "declared-in-string-h", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "DECL", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "explicit",
   "statement": "The <string.h> header shall declare memcpy() with the prototype void *memcpy(void *restrict s1, const void *restrict s2, size_t n).",
   "sources": [
     {"doc": "memcpy", "sid": "SYN-2", "quote": "void *memcpy(void *restrict s1, const void *restrict s2, size_t n);"},
     {"doc": "string.h", "sid": "DESC-5", "quote": "The following shall be declared as functions and may also be defined as macros."},
     {"doc": "string.h", "sid": "DESC-7", "quote": "void *memcpy(void *restrict, const void *restrict, size_t);"}
   ],
   "verification": {"method": "test", "fit": "A translation unit that includes <string.h> and does void *(*p)(void *restrict, const void *restrict, size_t) = memcpy; compiles without diagnostics, and a call through p links."}
  },
  {
   "id": "memcpy.2", "title": "copy-n-bytes", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "OUTPUT", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "explicit",
   "statement": "memcpy() shall copy n bytes from the object pointed to by s2 into the object pointed to by s1.",
   "sources": [
     {"doc": "memcpy", "sid": "DESC-4", "quote": "The memcpy() function shall copy n bytes from the object pointed to by s2 into the object pointed to by s1."},
     {"doc": "c17", "sid": "C17-7.24.2.1p2", "quote": "The memcpy function copies n characters from the object pointed to by s2 into the object pointed to by s1."}
   ],
   "verification": {"method": "test", "fit": "src = {1,2,3,0x80,0xff}, dst = 5 zero bytes; memcpy(dst, src, 5) leaves dst equal to src byte for byte."}
  },
  {
   "id": "memcpy.3", "title": "n-zero-copies-nothing", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "OUTPUT", "modality": "declarative", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "WHEN", "origin": "iso-c",
   "statement": "When n is 0, memcpy() shall copy no bytes.",
   "sources": [
     {"doc": "c17", "sid": "C17-7.24.1p2", "quote": "a function that copies characters copies zero characters"}
   ],
   "verification": {"method": "test", "fit": "dst = \"xyz\"; memcpy(dst, \"abc\", 0) leaves dst == \"xyz\" and returns dst."}
  },
  {
   "id": "memcpy.4", "title": "errno-unchanged-on-valid-input", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "FRAME", "modality": "shall not", "class": "DEFINED", "error_mode": null, "option": "CX", "pattern": "WHEN", "origin": "explicit",
   "statement": "When memcpy() is called with valid arguments, memcpy() shall not change the value of errno.",
   "sources": [
     {"doc": "memcpy", "sid": "DESC-6", "quote": "The memcpy() function shall not change the setting of errno on valid input."}
   ],
   "verification": {"method": "test", "fit": "errno = 12345; memcpy(dst, src, 4); errno == 12345. Repeat with n == 0."}
  },
  {
   "id": "memcpy.5", "title": "returns-s1", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "RETURN", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "explicit",
   "statement": "memcpy() shall return the value of s1.",
   "sources": [
     {"doc": "memcpy", "sid": "RET-1", "quote": "The memcpy() function shall return s1"},
     {"doc": "c17", "sid": "C17-7.24.2.1p3", "quote": "The memcpy function returns the value of s1."}
   ],
   "notes": "RET-1 also says no return value is reserved to indicate an error, which matches ERR-1.",
   "verification": {"method": "test", "fit": "memcpy(dst, src, 3) == dst; memcpy(dst, src, 0) == dst."}
  },
  {
   "id": "memcpy.gen.1", "title": "async-signal-safe", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall be async-signal-safe.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.4.3-67", "quote": "The following table defines a set of functions and function-like macros that shall be async-signal-safe."},
     {"doc": "V2_chap02", "sid": "2.4.3-70", "quote": "memcpy()"}
   ],
   "verification": {"method": "analysis", "fit": "Review: the implementation takes no locks, uses no static or thread-local state and calls only async-signal-safe functions."}
  },
  {
   "id": "memcpy.gen.2", "title": "thread-safe", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall be thread-safe.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.9.1-1", "quote": "All functions defined by this volume of POSIX.1-2024 shall be thread-safe"}
   ],
   "notes": "memcpy() is not in the 2.9.1 list of functions that need not be thread-safe.",
   "verification": {"method": "analysis", "fit": "Review: memcpy() reads and writes no object besides the two argument objects. A run of 8 threads that each copy into their own buffers under TSan supports this, but a finite run cannot show it."}
  },
  {
   "id": "memcpy.gen.3", "title": "not-a-cancellation-point", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall not", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall not be a cancellation point.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.9.5.2-8", "quote": "An implementation shall not introduce cancellation points into any other functions specified in this volume of POSIX.1-2024."}
   ],
   "notes": "memcpy() is in neither cancellation point list of 2.9.5.2.",
   "verification": {"method": "analysis", "fit": "Review: no path through memcpy() calls a function of the cancellation point lists or acts on a pending cancel request. A thread with a pending deferred cancel request that calls memcpy() and then sets a flag supports this: the flag is set."}
  },
  {
   "id": "memcpy.gen.4", "title": "real-function-behind-macro", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "DECL", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "WHERE", "origin": "inherited",
   "statement": "Where <string.h> defines memcpy as a macro, #undef memcpy shall leave a declaration of an actual memcpy() function.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-6", "quote": "The use of the C-language #undef construct to remove any such macro definition shall also ensure that an actual function is referred to."}
   ],
   "verification": {"method": "test", "fit": "#include <string.h> then #undef memcpy; calling memcpy(dst, src, 3) and taking &memcpy both work."}
  },
  {
   "id": "memcpy.gen.5", "title": "macro-evaluates-arguments-once", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "DECL", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "WHERE", "origin": "inherited",
   "statement": "Where memcpy() is implemented as a macro, an invocation of memcpy() shall expand to code that evaluates each argument exactly once, fully protected by parentheses where necessary.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-7", "quote": "Any invocation of a function that is implemented as a macro shall expand to code that evaluates each of its arguments exactly once, fully protected by parentheses where necessary"}
   ],
   "verification": {"method": "test", "fit": "i = 0; memcpy(buf + i++, src, 1); then i == 1. memcpy(flag ? a : b, src, 1) writes to a when flag is non-zero and to b when it is 0."}
  },
  {
   "id": "memcpy.gen.6", "title": "no-data-race-outside-arguments", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall not", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall not modify objects that other threads can access, except through its non-const argument s1.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-11", "quote": "A function shall not directly or indirectly modify objects accessible by threads other than the current thread unless the objects are accessed directly or indirectly via the function's non-const arguments."}
   ],
   "notes": "This rules out writing bytes outside the n-byte destination, even if they are restored later (C17 footnote 193, informative).",
   "verification": {"method": "test", "fit": "Guard bytes before and after a 7-byte destination, written concurrently by another thread, stay intact; TSan reports no race."}
  },
  {
   "id": "memcpy.gen.7", "title": "may-be-a-macro", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "DECL", "modality": "may", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "<string.h> may also define memcpy() as a macro.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-3", "quote": "Any function declared in a header may also be implemented as a macro defined in the header"},
     {"doc": "string.h", "sid": "DESC-5", "quote": "may also be defined as macros"}
   ],
   "notes": "A permission for every function of the libc: no decision on this page (ground rule 10).",
   "verification": {"method": "inspection", "fit": "Reading <string.h> shows whether memcpy is a macro; memcpy.gen.4 and memcpy.gen.5 apply if it is."}
  },
  {
   "id": "memcpy.gen.8", "title": "no-access-outside-arguments", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall not", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall not access objects that other threads can access, except through its arguments s1 and s2.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-10", "quote": "A function shall not directly or indirectly access objects accessible by threads other than the current thread unless the objects are accessed directly or indirectly via the function's arguments."}
   ],
   "verification": {"method": "analysis", "fit": "Review: memcpy() reads and writes only the n bytes at s2 and s1. Supporting test: TSan reports no race while other threads write objects next to both buffers."}
  },
  {
   "id": "memcpy.gen.9", "title": "runs-in-calling-thread", "functions": ["memcpy"],
   "actor": "IMPL", "kind": "CONCURRENCY", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
   "statement": "memcpy() shall perform all operations whose effects are visible to applications solely within the calling thread.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-13", "quote": "Functions shall perform all operations solely within the current thread if those operations have effects that are visible to applications."}
   ],
   "verification": {"method": "analysis", "fit": "Review: memcpy() starts no thread and hands no work to another thread."}
  },
  {
   "id": "memcpy.app.1", "title": "no-overlap", "functions": ["memcpy"],
   "actor": "APP", "kind": "PRECONDITION", "modality": "none", "class": "UNDEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
   "statement": "If the n-byte objects pointed to by s1 and s2 overlap, the behavior of memcpy() is undefined.",
   "sources": [
     {"doc": "memcpy", "sid": "DESC-5", "quote": "If copying takes place between objects that overlap, the behavior is undefined."}
   ],
   "verification": {"method": "none"}
  },
  {
   "id": "memcpy.app.2", "title": "valid-pointers", "functions": ["memcpy"],
   "actor": "APP", "kind": "PRECONDITION", "modality": "none", "class": "UNDEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "inherited",
   "statement": "If s1 or s2 is a null pointer, or does not point to an object of at least n bytes, the behavior of memcpy() is undefined. This also holds when n is 0.",
   "sources": [
     {"doc": "V2_chap02", "sid": "2.1.1-2", "quote": "If an argument to a function has an invalid value, such as a value outside the domain of the function, a pointer to an object whose lifetime has ended (even if a new object now has the same address), a pointer outside the address space of the program, or a null pointer, the behavior is undefined."},
     {"doc": "c17", "sid": "C17-7.24.1p2", "quote": "pointer arguments on such a call shall still have valid values, as described in 7.1.4"}
   ],
   "verification": {"method": "none"}
  }
 ],
 "dispositions": [
  {"sid": "SYN-1", "disposition": "NON-REQ", "reason": "header include line; the declaration is memcpy.1"},
  {"sid": "DESC-1", "disposition": "NON-REQ", "reason": "ISO C alignment notice; handled by checklist item iso-c"},
  {"sid": "DESC-2", "disposition": "NON-REQ", "reason": "ISO C alignment notice"},
  {"sid": "DESC-3", "disposition": "NON-REQ", "reason": "ISO C deferral; C17 7.24.2.1 and 7.24.1 were loaded and used"},
  {"sid": "ERR-1", "disposition": "NON-REQ", "reason": "no errors are defined; XSH 1.2 says errno values are then implementation-dependent. memcpy.4 covers errno on valid input"}
 ],
 "ambiguities": [],
 "decisions": [],
 "inherited_checklist": [
  {"item": "xsh-1.2", "status": "applies", "reason": "ERR-1 'No errors are defined.' has its XSH 1.2 meaning", "reqs": []},
  {"item": "xsh-2.1.1", "status": "applies", "reason": "invalid pointers are UB; macro rules; data-race rules; 2.1.1-12 is the implementation's own permission", "reqs": ["memcpy.app.2", "memcpy.gen.4", "memcpy.gen.5", "memcpy.gen.6", "memcpy.gen.7", "memcpy.gen.8", "memcpy.gen.9"]},
  {"item": "xsh-2.2", "status": "applies", "reason": "memcpy is ISO C; no feature test macro is needed to make it visible", "reqs": []},
  {"item": "xsh-2.3", "status": "applies", "reason": "no errors are defined; the page fixes errno on valid input", "reqs": ["memcpy.4"]},
  {"item": "xsh-2.4.3", "status": "applies", "reason": "memcpy() is in the async-signal-safe table", "reqs": ["memcpy.gen.1"]},
  {"item": "xsh-2.5", "status": "n/a", "reason": "not a stdio function"},
  {"item": "xsh-2.9.1", "status": "applies", "reason": "not in the need-not-be-thread-safe list", "reqs": ["memcpy.gen.2"]},
  {"item": "xsh-2.9.5", "status": "applies", "reason": "in neither cancellation point list", "reqs": ["memcpy.gen.3"]},
  {"item": "header", "status": "applies", "reason": "<string.h> declares memcpy as a function and may define a macro", "reqs": ["memcpy.1"]},
  {"item": "options", "status": "n/a", "reason": "the only margin code is CX, which is required on every POSIX system"},
  {"item": "definitions", "status": "n/a", "reason": "the page uses no XBD 3 term that changes the requirements (byte, object are plain)"},
  {"item": "delegation", "status": "n/a", "reason": "no 'as if by' or 'refer to' text"},
  {"item": "iso-c", "status": "applies", "reason": "page defers to ISO C; C17 7.24.2.1, 7.24.1 and 7.1.4 loaded", "reqs": ["memcpy.2", "memcpy.3", "memcpy.app.2"]},
  {"item": "c23", "status": "n/a", "reason": "no behavior change for memcpy in C23"},
  {"item": "locale", "status": "n/a", "reason": "byte copy, no locale dependency"},
  {"item": "environment", "status": "n/a", "reason": "no environment variables involved"},
  {"item": "math", "status": "n/a", "reason": "not a math function"},
  {"item": "general-concepts", "status": "n/a", "reason": "no file, path, time or memory-ordering concepts beyond 2.1.1"}
 ]
}
```

Points to copy:
- The SYNOPSIS prototype and the header page are one DECL record with three sources.
- The C17 text that restates DESC-4 is a second source on memcpy.2, not a new record.
  C17 7.24.1p2 adds n == 0 behavior that the page does not state: a new record with origin `iso-c`.
- "No errors are defined." is a NON-REQ disposition, not an invented error.
- The overlap rule is undefined behavior, so it is an APP precondition with no test.
- General rules become `gen.` records that quote XSH 2. Not being in the cancellation point lists is still a requirement (2.9.5.2-8).
- Quote the whole obligation. 2.1.1-7 demands one evaluation of each argument and protection by parentheses:
  a record that stops after "exactly once" is understated.
- Thread safety, async-signal safety and "no cancellation point" hold for every execution, so their method is `analysis`.
  A test can support them but not show them.
- The declaration is checked by a test: take the address of the function, so that a macro cannot stand in for it.
- [creq.md](creq.md) shows the CREQ file that these records become.

## 3. Carry the inherited condition (strtol)

DESC-22 is in a paragraph whose sentences all start "If the subject sequence has the expected form".
Dropping that condition makes the record wrong for input `"  abc"` (DESC-24 stores nptr instead).

```json
{
 "id": "strtol.7", "title": "endptr-final-string", "functions": ["strtol", "strtoll"],
 "actor": "IMPL", "kind": "OUTPUT", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "WHEN", "origin": "explicit",
 "statement": "When the subject sequence has the expected form and endptr is not a null pointer, strtol() and strtoll() shall store a pointer to the final string in the object pointed to by endptr.",
 "sources": [
   {"doc": "strtol", "sid": "DESC-22", "quote": "A pointer to the final string shall be stored in the object pointed to by endptr, provided that endptr is not a null pointer."},
   {"doc": "strtol", "sid": "DESC-19", "quote": "If the subject sequence has the expected form"}
 ],
 "notes": "Rewrite ops: active voice, carry inherited condition. DESC-24 covers the no-conversion case.",
 "verification": {"method": "test", "fit": "s = \"  42xy\"; strtol(s, &e, 10) == 42 and e == s + 4."}
}
```

## 4. Split by modality and shading, join RETURN VALUE with ERRORS (strtol)

RET-2 reads: "If no conversion could be performed, 0 shall be returned ⟦CX⟧ and errno may be set to [EINVAL]. ⟦/CX⟧"

```json
{
 "id": "strtol.10", "title": "no-conversion-returns-zero", "functions": ["strtol", "strtoll"],
 "actor": "IMPL", "kind": "RETURN", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If no conversion can be performed, then strtol() and strtoll() shall return 0.",
 "sources": [
   {"doc": "strtol", "sid": "RET-2", "quote": "If no conversion could be performed, 0 shall be returned"}
 ],
 "verification": {"method": "test", "fit": "strtol(\"xyz\", &e, 10) == 0 and e points to the start of the string (DESC-24)."}
}
```
```json
{
 "id": "strtol.11", "title": "no-conversion-einval", "functions": ["strtol", "strtoll"],
 "actor": "IMPL", "kind": "ERROR", "modality": "may", "class": "DEFINED", "error_mode": "may-fail", "option": "CX", "pattern": "IF", "origin": "explicit",
 "statement": "If no conversion can be performed, then strtol() and strtoll() may set errno to [EINVAL].",
 "sources": [
   {"doc": "strtol", "sid": "RET-2", "quote": "errno may be set to [EINVAL]"},
   {"doc": "strtol", "sid": "ERR-5", "quote": "[EINVAL] No conversion could be performed."}
 ],
 "notes": "RET-2 shades this part CX; ERR-5 lists it under 'may fail' without shading. See strtol.dec.1.",
 "verification": {"method": "test", "fit": "errno = 0; strtol(\"xyz\", &e, 10); errno is 0 or EINVAL, and matches the documented choice."}
}
```

Decision for strtol.11:

```json
{"id": "strtol.dec.1", "kind": "may-fail", "question": "Does strtol() set errno to [EINVAL] when no conversion can be performed?",
 "options": ["set errno to [EINVAL]", "do not detect: return 0 without setting errno"], "reqs": ["strtol.11"]}
```

A required CX error, joined from RETURN VALUE and ERRORS:

```json
{
 "id": "strtol.12", "title": "unsupported-base", "functions": ["strtol", "strtoll"],
 "actor": "IMPL", "kind": "ERROR", "modality": "shall", "class": "DEFINED", "error_mode": "shall-fail", "option": "CX", "pattern": "IF", "origin": "explicit",
 "statement": "If the value of base is not supported, then strtol() and strtoll() shall return 0 and set errno to [EINVAL].",
 "sources": [
   {"doc": "strtol", "sid": "RET-3", "quote": "If the value of base is not supported, 0 shall be returned and errno shall be set to [EINVAL]."},
   {"doc": "strtol", "sid": "ERR-2", "quote": "[EINVAL] The value of base is not supported."}
 ],
 "verification": {"method": "test", "fit": "errno = 0; strtol(\"10\", &e, 1) == 0 and errno == EINVAL; same for base 37."}
}
```

## 5. Implementation-defined, documentation duty, application obligation (malloc)

DESC-10: "If the size of the space requested is 0, the behavior is implementation-defined: either a null pointer shall be returned,
or the behavior shall be as if the size were some non-zero value, except that the behavior is undefined if the returned pointer is used to access an object."

```json
{
 "id": "malloc.6", "title": "size-zero", "functions": ["malloc"],
 "actor": "IMPL", "kind": "BEHAVIOR", "modality": "shall", "class": "IMPL-DEFINED", "error_mode": null, "option": "base", "pattern": "WHEN", "origin": "explicit",
 "statement": "When size is 0, malloc() shall either return a null pointer or behave as if size were some non-zero value; which one is implementation-defined.",
 "sources": [
   {"doc": "malloc", "sid": "DESC-10", "quote": "If the size of the space requested is 0, the behavior is implementation-defined: either a null pointer shall be returned, or the behavior shall be as if the size were some non-zero value"}
 ],
 "verification": {"method": "test", "fit": "p = malloc(0) matches the documented choice (malloc.doc.1): NULL, or a unique non-null pointer that free() accepts."}
}
```
```json
{
 "id": "malloc.doc.1", "title": "document-size-zero", "functions": ["malloc"],
 "actor": "DOC", "kind": "DOC", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "inherited",
 "statement": "The implementation shall document which behavior malloc() has when size is 0.",
 "sources": [
   {"doc": "malloc", "sid": "DESC-10", "quote": "the behavior is implementation-defined"},
   {"doc": "V1_chap01", "sid": "1.6-9", "quote": "The implementor shall document such a value or behavior so that it can be used correctly by an application."}
 ],
 "verification": {"method": "doc-review", "fit": "The libc documentation states the malloc(0) behavior."}
}
```
```json
{
 "id": "malloc.app.1", "title": "size-zero-no-access", "functions": ["malloc"],
 "actor": "APP", "kind": "PRECONDITION", "modality": "shall", "class": "UNDEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If size is 0 and the application uses the returned pointer to access an object, the behavior is undefined.",
 "sources": [
   {"doc": "malloc", "sid": "DESC-10", "quote": "except that the behavior is undefined if the returned pointer is used to access an object"},
   {"doc": "malloc", "sid": "RET-1", "quote": "if size is 0, the application shall ensure that the pointer is not used to access an object"}
 ],
 "verification": {"method": "none"}
}
```

## 6. Partly shaded failure sentence (malloc)

RET-2: "Otherwise, it shall return a null pointer ⟦CX⟧ and set errno to indicate the error. ⟦/CX⟧"
The null pointer is base; errno is CX. "Otherwise" is expanded from DESC-9.

```json
{
 "id": "malloc.7", "title": "failure-null", "functions": ["malloc"],
 "actor": "IMPL", "kind": "RETURN", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If the space cannot be allocated, then malloc() shall return a null pointer.",
 "sources": [
   {"doc": "malloc", "sid": "DESC-9", "quote": "If the space cannot be allocated, a null pointer shall be returned."},
   {"doc": "malloc", "sid": "RET-2", "quote": "Otherwise, it shall return a null pointer"}
 ],
 "verification": {"method": "test", "fit": "With RLIMIT_AS at 64 MiB, malloc(1 GiB) == NULL."}
}
```
```json
{
 "id": "malloc.8", "title": "enomem", "functions": ["malloc"],
 "actor": "IMPL", "kind": "ERROR", "modality": "shall", "class": "DEFINED", "error_mode": "shall-fail", "option": "CX", "pattern": "IF", "origin": "explicit",
 "statement": "If insufficient storage space is available, then malloc() shall fail, return a null pointer and set errno to [ENOMEM].",
 "sources": [
   {"doc": "malloc", "sid": "ERR-2", "quote": "[ENOMEM] Insufficient storage space is available."},
   {"doc": "malloc", "sid": "RET-2", "quote": "and set errno to indicate the error"}
 ],
 "notes": "The null pointer is base (malloc.7); setting errno is CX.",
 "verification": {"method": "test", "fit": "With RLIMIT_AS at 64 MiB: errno = 0; malloc(1 GiB) == NULL and errno == ENOMEM."}
}
```

## 7. Prohibited error, undefined behavior, table cell (pthread_mutex_lock)

```json
{
 "id": "pthread_mutex_lock.20", "title": "no-eintr", "functions": ["pthread_mutex_lock", "pthread_mutex_trylock", "pthread_mutex_unlock"],
 "actor": "IMPL", "kind": "ERROR", "modality": "shall not", "class": "DEFINED", "error_mode": "prohibited", "option": "base", "pattern": "UBIQ", "origin": "explicit",
 "statement": "pthread_mutex_lock(), pthread_mutex_trylock() and pthread_mutex_unlock() shall not return [EINTR].",
 "sources": [
   {"doc": "pthread_mutex_lock", "sid": "ERR-19", "quote": "These functions shall not return an error code of [EINTR]."}
 ],
 "verification": {"method": "test", "fit": "A thread blocked in pthread_mutex_lock() receives SIGUSR1 (handler installed without SA_RESTART); the call later returns 0, never EINTR."}
}
```
```json
{
 "id": "pthread_mutex_lock.app.1", "title": "initialized-mutex", "functions": ["pthread_mutex_lock", "pthread_mutex_trylock", "pthread_mutex_unlock"],
 "actor": "APP", "kind": "PRECONDITION", "modality": "none", "class": "UNDEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If mutex does not refer to an initialized mutex object, the behavior of pthread_mutex_lock(), pthread_mutex_trylock() and pthread_mutex_unlock() is undefined.",
 "sources": [
   {"doc": "pthread_mutex_lock", "sid": "DESC-32", "quote": "If mutex does not refer to an initialized mutex object, the behavior of pthread_mutex_lock(), pthread_mutex_trylock(), and pthread_mutex_unlock() is undefined."}
 ],
 "notes": "RAT-8 recommends [EINVAL] for this case, but RATIONALE is informative: at most a ub-hardening decision.",
 "verification": {"method": "none"}
}
```
```json
{
 "id": "pthread_mutex_lock.5", "title": "normal-relock-deadlocks", "functions": ["pthread_mutex_lock"],
 "actor": "IMPL", "kind": "BEHAVIOR", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "WHEN", "origin": "explicit",
 "statement": "When the calling thread already owns a PTHREAD_MUTEX_NORMAL non-robust mutex and calls pthread_mutex_lock() on it, pthread_mutex_lock() shall deadlock.",
 "sources": [
   {"doc": "pthread_mutex_lock", "sid": "DESC-4", "quote": "If a thread attempts to relock a mutex that it has already locked, pthread_mutex_lock() shall behave as described in the Relock column of the following table."},
   {"doc": "pthread_mutex_lock", "sid": "DESC-7", "quote": "Mutex Type: NORMAL | Robustness: non-robust | Relock: deadlock"}
 ],
 "notes": "One record per table cell. The Unlock When Not Owner cell of this row is undefined behavior: an APP record.",
 "verification": {"method": "test", "fit": "A thread locks a NORMAL mutex and locks it again; after 1 s it is still blocked (checked from another thread)."}
}
```

## 8. Error inside DESCRIPTION, frame rule, application obligation (open)

```json
{
 "id": "open.21", "title": "o-directory-enotdir", "functions": ["open", "openat"],
 "actor": "IMPL", "kind": "ERROR", "modality": "declarative", "class": "DEFINED", "error_mode": "shall-fail", "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If oflag includes O_DIRECTORY and path resolves to a non-directory file, then open() and openat() shall fail, return -1 and set errno to [ENOTDIR].",
 "sources": [
   {"doc": "open", "sid": "DESC-32", "quote": "O_DIRECTORY If path resolves to a non-directory file, fail and set errno to [ENOTDIR]."}
 ],
 "notes": "Error stated in DESCRIPTION without 'shall': declarative means shall (XRAT A.1.6).",
 "verification": {"method": "test", "fit": "open(\"/etc/passwd\", O_RDONLY | O_DIRECTORY) == -1 and errno == ENOTDIR."}
}
```
```json
{
 "id": "open.30", "title": "failure-no-side-effects", "functions": ["open", "openat"],
 "actor": "IMPL", "kind": "FRAME", "modality": "shall not", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "IF", "origin": "explicit",
 "statement": "If open() or openat() returns -1, then it shall not have created or modified any file.",
 "sources": [
   {"doc": "open", "sid": "RET-3", "quote": "If -1 is returned, no files shall be created or modified."}
 ],
 "notes": "Overrides the XSH 2.3 default that a failed call may have partly acted.",
 "verification": {"method": "test", "fit": "open(\"dir/new\", O_CREAT|O_WRONLY, 0600) fails with EACCES on a read-only directory; dir/new does not exist afterwards."}
}
```
```json
{
 "id": "open.app.1", "title": "one-access-mode", "functions": ["open", "openat"],
 "actor": "APP", "kind": "PRECONDITION", "modality": "shall", "class": "DEFINED", "error_mode": null, "option": "base", "pattern": "UBIQ", "origin": "explicit",
 "statement": "The application shall specify exactly one of the file access modes O_EXEC, O_RDONLY, O_RDWR, O_SEARCH and O_WRONLY in oflag.",
 "sources": [
   {"doc": "open", "sid": "DESC-12", "quote": "Applications shall specify exactly one of the first five values (file access modes) below in the value of oflag:"}
 ],
 "review": "The page does not say what happens otherwise. XSH 2.1.1 makes an invalid argument value undefined; check ERRORS for [EINVAL] before calling it undefined.",
 "verification": {"method": "none"}
}
```

## 9. Traps: informative text that looks normative

| Page, sentence | Text | Why it is not a requirement |
|---|---|---|
| open FUT-2 | "If O_CREAT and O_NOCLOBBER are set, open() shall fail if the file exists …" | FUTURE DIRECTIONS is informative. O_NOCLOBBER is not in Issue 8. |
| pthread_mutex_lock RAT-8 | "it is recommended that the function should fail and report an [EINVAL] error" | RATIONALE is informative. The normative text (DESC-32) makes this undefined. At most a `ub-hardening` decision. |
| strtol DESC-26 | "an application wishing to check for error situations should set errno to 0" | Advice to the application, not an implementation requirement. |
| any CHANGE HISTORY | "adding a requirement that …" | History. Use it to understand intent, never as a source. |

## 10. Fit criteria that tell right from wrong

A fit criterion names the precondition, the call and a pass predicate. The predicate accepts every outcome the quote
allows, and a plausible wrong implementation fails it. The values are our test design, not part of the requirement.

| Requirement | Weak fit | Strong fit |
|---|---|---|
| strcmp: the sign follows the first pair of bytes that differ, as unsigned char | `strcmp("a", "b") < 0` | `s1 = {0x80, 1, 0}`, `s2 = {0x7f, 2, 0}`: `strcmp(s1, s2) > 0` and `strcmp(s2, s1) < 0`. A signed char comparison fails, and so does one that lets the later bytes decide. `"ab"` against `"abc"` is `< 0`. Check the sign, never -1, 1 or the byte difference. |
| strcmp: equal strings give 0 | `strcmp("a", "a") == 0` | Two different arrays with the same bytes up to the first null byte and different bytes after it give 0. So do two empty strings. |
| a header declares the function | search the header for the name | Take the address of the function and call through the pointer: a macro of the same name cannot satisfy this. |
| errno is unchanged on valid input | `errno == 0` after the call | Set errno to a non-zero value right before the call and read it right after. Call through a function pointer. |
| errno may be set to [EINVAL] | `errno == EINVAL` | `errno` is 0 or EINVAL: the predicate accepts each allowed outcome. |
| thread-safe, async-signal-safe, not a cancellation point | a stress run passes | Method `analysis`: review every path. A finite run supports the claim and cannot show it. |
| behavior is undefined for a null pointer | `f(NULL)` returns an error | No test. Undefined behavior is never a test input. |
