# Writing the records

## Statement grammar

Fixed clause order, based on EARS (Mavin et al. 2009):

```
[Where <option>,] [While <state>,] [When <input condition>, | If <error or unwanted condition>, then] <subject> <keyword> <one outcome>.
```

| Pattern | Use for | Example |
|---|---|---|
| UBIQ | always true | "memcpy() shall return the value of s1." |
| WHEN | an input or call-time condition on a success path | "When n is 0, memcpy() shall copy no bytes." |
| WHILE | a state that exists before the call | "While the stream is wide-oriented, …" |
| IF | an error or unwanted condition | "If the value of base is not supported, then strtol() shall return 0 and set errno to [EINVAL]." |
| WHERE | an option or feature | "Where IEC 60559 Floating-Point is supported, if x is a NaN, then pow() shall return a NaN." |
| COMPLEX | more than one of the above | |

- Subject: `<function>()` for IMPL, "the application" or the UB form for APP, "the implementation" for DOC.
- Keyword: shall, shall not, should, should not, may, need not. Use the one in the source.
- Undefined: "If <condition>, the behavior of <function>() is undefined."
- Unspecified: "If <condition>, <aspect> is unspecified; it is one of {…}." Only list outcomes the text allows.
- Implementation-defined: "If <condition>, <function>() shall <A> or <B>; which one is implementation-defined."
- Use only identifiers from the SYNOPSIS, errno names, `{LIMITS}` and terms the spec defines. Never rename a parameter; check its role against the prototype.
- A condition is sufficient, not necessary, unless the text says "only if". The rendered report states this once.
- Return value and errno: one record when they share modality and shading ("shall fail, return -1 and set errno to [ENOTDIR]").
  Split them when they differ (strtol: "0 shall be returned" is base, "errno may be set to [EINVAL]" is CX and may).

## Rewrite operations

Apply only what keeps the meaning. Name the ones you used in `notes` when they are not obvious.

1. **Front the condition.** "X shall happen if C" becomes "If C, then … shall X".
2. **Active voice.** "A pointer … shall be stored in the object pointed to by endptr" becomes "strtol() shall store a pointer … in the object pointed to by endptr".
3. **Split "respectively".** One record per pair (strcmp: greater / equal / less; strtol: long / long long).
4. **Restore ellipsis.** "…shall be returned, and errno set to [ERANGE]" means "shall set errno to [ERANGE]".
5. **Split mixed modality or shading.** One record per keyword and per margin code.
6. **Expand "Otherwise".** Write the negated condition in full.
7. **Carry inherited conditions.** Conditions from the paragraph start, the list lead-in or the previous sentence go into the record.
   strtol: "A pointer to the final string shall be stored …, provided that endptr is not a null pointer" sits in a paragraph whose
   sentences start "If the subject sequence has the expected form"; the record keeps that condition.
8. **Resolve references.** "these functions", "it", "the call" become the function names. "as described above" becomes the content.
9. **Keep qualifiers.** "both interpreted as type unsigned char", "on valid input", "if successful", "(if any)" stay.
   So do quantifiers, order, units and types: "all", "any", "at least", "the first", "before", "bytes".
10. **No new bounds.** Do not add ranges, magnitudes, orders or limits the text does not state. "returns the difference" is wrong when the text only fixes the sign.
    The same holds for algorithms, complexity, allocation, argument checks and platform assumptions (8-bit bytes, ASCII, signed char).
11. **Accepted input forms.** "may be preceded by a sign" describes valid input: the function shall accept it.

## Quality checklist

Blocking (fix before step 6 passes):

| ID | Rule |
|---|---|
| Q1 Grounded | Quote is an exact substring of the cited sentence (the checker verifies). |
| Q2 Faithful | Same subject, condition, keyword and scope as the quote. Nothing added, nothing dropped. |
| Q3 Keyword | Keyword copied from the quote (XBD 1.6 meanings). |
| Q4 Actor | IMPL, APP or DOC is right for the subject of the sentence. |
| Q5 Singular | One condition set, one observable outcome. Noun lists that form one condition ("s1 and s2 point to strings") are not split. Alternatives the implementation chooses from ("either … or …") are not split either. |
| Q6 Standalone | No pronouns, no "otherwise", no reliance on headings or the previous record. |
| Q7 Boundaries | Zero, empty string, terminating null byte, null pointer and limits are stated when the text states them. Bytes, characters and wide characters are not mixed up. |
| Q8 Observable | Return value, errno, memory written or untouched, state seen by later calls, signals, file or stream state, safety properties. No algorithm, no internals. |
| Q9 Verifiable | `verification.fit` gives the precondition, the call and a pass predicate. UB gets method `none`: undefined behavior is never a test input. A property of every execution (thread-safe, async-signal-safe, no cancellation point) gets `analysis`: a finite test can support it but not show it. Use `doc-review` for a documentation duty. |
| Q10 Falsifiable | A plausible wrong implementation fails the fit criterion (e.g. comparing as signed char), and every implementation the text allows passes it (check the sign, not -1; accept each allowed errno). The concrete values are test design, not part of the requirement. No assumption the text does not make (ASCII, 8-bit bytes, signed char). No record that only restates a C type. See examples.md section 10. |
| Q11 Option | Option from the shading of the quoted words. |
| Q12 Before/after | Say whether a value means before or after the call when the function changes it. |

Advisory: avoid vague words (appropriate, sufficient, etc., and/or, normally, if possible) unless the source uses them; then keep them and add an ambiguity if they matter.
Prefer an observable statement to "shall not", but never drop a prohibition.

Set level (the whole file):

| ID | Rule |
|---|---|
| S1 | Every normative sentence of the page has records or a NON-REQ disposition with a reason (the checker verifies). |
| S2 | No record cites informative text (the checker verifies). |
| S3 | Every kind was considered: DECL, BEHAVIOR, OUTPUT, RETURN, ERROR, ERRNO, FRAME, STATE, CONCURRENCY, PRECONDITION, DOC. |
| S4 | Every parameter: valid values, invalid values, boundaries, null pointer, each defined, UB or not stated. |
| S5 | Every outcome has its return value and errno. |
| S6 | Every errno condition is its own record; shall-fail and may-fail are not mixed. |
| S7 | Behaviors do not contradict. Overlapping cases are written as allowed sets. |
| S8 | Every inherited checklist item is `applies` or `n/a` with a reason (the checker verifies). |
| S9 | No duplicates. If two sentences say the same thing, one record cites both. |
| S10 | Unknowns are explicit: unspecified (with allowed set), implementation-defined (with DOC), undefined (APP), not stated (decision). |

## Schema of `reqs.json`

```json
{
  "function": "strtol",               // file name of the report; usually the page name
  "page": "strtol",                   // page stem in OUT/src/
  "functions": ["strtol", "strtoll"], // every function the page specifies
  "requirements": [ RECORD, ... ],
  "dispositions": [ {"sid": "DESC-1", "disposition": "NON-REQ", "reason": "ISO C alignment notice"} ],
  "ambiguities": [ {"id": "AMB-1", "sid": "DESC-23", "text": "quote", "readings": ["...", "..."], "impact": "..."} ],
  "decisions": [ {"id": "strtol.dec.1", "kind": "may-fail", "question": "...", "options": ["...", "..."], "reqs": ["strtol.11"], "notes": "..."} ],
  "inherited_checklist": [ {"item": "xsh-2.4.3", "status": "applies", "reason": "...", "reqs": ["strtol.gen.1"]} ],
  "unresolved": [ {"what": "C17 7.22.1.4 could not be fetched", "impact": "strtol.3 to strtol.9 have no C17 source; C17-only rules may be missing"} ],
  "crs": "../..",                     // step 8: the directory of the CREQ files, relative to OUT (or absolute)
  "creq": { "strtol.11": "open-question" }  // step 8: where each record went, see creq.md
}
```

`unresolved` is optional. Each entry is a source that could not be read or a question the fetched text does not settle.
With entries, the report has the status `partial`. Never drop a source or a checklist item to avoid `partial`.

RECORD:

| Field | Values |
|---|---|
| `id` | `<function>.<n>` (IMPL), `<function>.gen.<n>` (IMPL, inherited general rule), `<function>.app.<n>` (APP), `<function>.doc.<n>` (DOC). Never reuse. In a revision, a record whose meaning survives keeps its id. |
| `title` | short kebab-case slug |
| `functions` | the functions it applies to, all from `functions` |
| `actor` | `IMPL`, `APP`, `DOC` |
| `kind` | `DECL`, `BEHAVIOR`, `OUTPUT`, `RETURN`, `ERROR`, `ERRNO`, `FRAME` (what must not change), `STATE`, `CONCURRENCY`, `PRECONDITION` (APP only), `DOC` (DOC only) |
| `modality` | `shall`, `shall not`, `should`, `should not`, `may`, `need not`, `declarative` (no keyword in the text), `none` (UB, unspecified without keyword) |
| `class` | `DEFINED`, `UNSPECIFIED`, `IMPL-DEFINED`, `UNDEFINED` (APP only) |
| `error_mode` | `shall-fail`, `may-fail`, `prohibited` for kind ERROR, else `null` |
| `option` | `base` or the margin code as printed (`CX`, `XSI`, `MX`, `RPP|TPP`) |
| `pattern` | `UBIQ`, `WHEN`, `WHILE`, `IF`, `WHERE`, `COMPLEX` |
| `origin` | `explicit` (this page), `inherited` (general section), `delegated` (page this one refers to), `iso-c` (C17), `derived` (follows from several sentences or definitions: cite every premise in `sources`, give the inference in `notes`; needs `review`) |
| `statement` | the requirement sentence |
| `sources` | `[{"doc": "<page stem or c17>", "sid": "<sentence id>", "quote": "<exact words>"}]`. Several sources are fine. |
| `verification` | `{"method": "test|inspection|analysis|doc-review|none", "fit": "precondition, call -> pass predicate"}`. `test` includes a translation unit that has to compile and link. `inspection` is reading a header or the source, `analysis` is reasoning about every execution. |
| `notes` | optional: rewrite operations used, links to related records |
| `ambiguity` | optional: `AMB-<n>` |
| `review` | optional: why a human should look at it. Set it for: splits into 3+ records, "Otherwise"/"respectively" rewrites, "can", derived records, open questions |

Decision `kind`: `may-fail`, `impl-defined`, `unspecified`, `option` (which optional feature we support), `ub-hardening` (what we do where POSIX says undefined), `c23-variance`, `other`.
