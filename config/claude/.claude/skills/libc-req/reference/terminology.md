# POSIX.1-2024 terminology for extraction

## Keywords (XBD 1.6 Terminology)

| Term | For the implementation | For the application | Record |
|---|---|---|---|
| shall | mandatory | mandatory behavior of the application | IMPL `shall`, or APP when the subject is the application |
| shall not | mandatory prohibition | | IMPL `shall not` |
| declarative ("returns", "is", "fail and set errno") | same as shall | | IMPL `declarative` |
| should | recommended, not mandatory | recommended practice | IMPL `should` (not blocking). An application "should" is guidance: NON-REQ |
| may | optional | must not rely on it | IMPL `may` + decision. The opposite is "need not", not "may not" |
| need not | not required | must not rely on it | IMPL `need not` (an exemption; never test for presence) |
| can | XBD 1.6: a capability the application can rely on, so mandatory for the implementation. XBD 1.2: "is able to" | | Decide per sentence, record the reason in `review` |
| implementation-defined | chooses and must document | must not rely on a value | IMPL `IMPL-DEFINED` + DOC record + decision |
| unspecified | any behavior, no documentation | must accept any | IMPL `UNSPECIFIED` with the allowed set + decision |
| undefined | no requirement at all | must avoid | APP precondition, class `UNDEFINED` |
| legacy / OB | still required | new code should avoid | normal record, option `OB` |
| must, will | not requirement keywords in Issue 8 normative text | | flag in `review`; never invent a shall |
| might, may not | possibility statements | | flag; do not map to may or shall not |

Exact definitions: `V1_chap01` sentences 1.6-2 to 1.6-30 (`spec.py page V1_chap01`).
XBD 1.6 has implementation and application meanings for shall and should; choose by the subject of the sentence.

## Phrase table

| Source phrase | Class / modality | Actor | Kind |
|---|---|---|---|
| "`f`() shall …", "`f`() returns …" | DEFINED, shall / declarative | IMPL | BEHAVIOR, OUTPUT, RETURN |
| "`f`() shall not …" | DEFINED, shall not | IMPL | FRAME or BEHAVIOR |
| ERRORS "shall fail if: [E] cond" | error_mode shall-fail | IMPL | ERROR |
| ERRORS "may fail if: [E] cond" | error_mode may-fail + decision; DOC duty from XSH 2.3 (see below) | IMPL | ERROR |
| "shall not return an error code of [EINTR]" | error_mode prohibited | IMPL | ERROR |
| "No errors are defined." | NON-REQ (XSH 1.2: errno values are then implementation-dependent) | | |
| "may" about what the implementation does | may + decision | IMPL | BEHAVIOR |
| "may" describing an accepted input form ("may be preceded by a '+' or '-' sign") | the implementation shall accept it; modality `may`, say so in `notes` | IMPL | BEHAVIOR |
| "is implementation-defined", "either … or …" chosen by the implementation | IMPL-DEFINED + DOC + decision | IMPL | |
| "is unspecified", "it is unspecified whether" | UNSPECIFIED, list the allowed outcomes + decision | IMPL | |
| "the behavior is undefined" | UNDEFINED | APP | PRECONDITION |
| "The application shall ensure …", "Applications shall …" | APP obligation; UB only if the page, XSH 2.1.1 or C17 says so | APP | PRECONDITION |
| "shall document", "shall be documented" | | DOC | DOC |
| "as if by a call to X()", "equivalent to X() except", "refer to X()" | delegation: inherit X's rules plus the stated differences | | origin `delegated` |
| "defers to the ISO C standard" | load the C17 clause | | origin `iso-c` |
| "Upon successful completion" | XSH 1.2: no error was detected | | condition |
| nothing: the text is silent about a case | no class. Undefined only where XSH 2.1.1 or C17 says so (invalid argument value); otherwise a decision of kind `other`. Never a requirement | | |

## Normative boundary

- Only SYNOPSIS, DESCRIPTION, RETURN VALUE and ERRORS create requirements (XSH 1.2). NAME does not.
- Everything after "The following sections are informative." is informative. The fetch script marks those sections `(informative)`.
- "Note:" blocks and footnotes inside normative text are informative. In C17, footnotes and EXAMPLEs are informative.
- If an example contradicts normative text, the normative text wins.

## Margin codes (XBD 1.8.1, 1.8.2)

| Code | Meaning | Record |
|---|---|---|
| none | base requirement | option `base` |
| CX | extension to ISO C. Required on every POSIX system. "The markings are for information only." | option `CX`, no Where clause |
| XSI | X/Open System Interfaces option | option `XSI`, statement starts "Where the implementation conforms to XSI," |
| OB | obsolescent, still required | option `OB` |
| OH | optional header in SYNOPSIS | not a behavior condition |
| MX, MXX, MXC | IEC 60559 floating point (MXX: extension beyond ISO C) | "Where IEC 60559 Floating-Point is supported," and keep the fallback branch |
| ADV, CPT, FSC, IP6, ML, MLR, MSG, PIO, PS, RPI, RPP, RS, SHM, SIO, SPN, SS, TCT, TEF, TPI, TPP, TPS, TSA, TSH, TSP, TSS, TYM, … | optional feature groups | "Where <option> is supported," |
| `A B` | both options required | |
| `A|B` | either option is enough | |

- Take the option from the shading around the exact words you quote. A sentence can be partly shaded:
  then split the shaded part into its own record (e.g. malloc RET-2: null pointer is base, "and set errno" is CX).
- Whole-page shading of the SYNOPSIS (e.g. memccpy is XSI) applies to every record of the page.
- An option can be declared and still not work at run time: see `options` in [inherited.md](inherited.md).

## Error model (XSH 2.3 and the errno page)

Sentence ids refer to `spec.py xsh2` output (`V2_chap02`) and `spec.py page errno`.

- shall fail: every implementation detects the condition and reports that error (2.3-11).
- may fail: detection is optional (2.3-11). If detected, that errno is used (2.3-15).
  Each may-fail condition is a decision for us. The conformance document must say which optional conditions are detected (2.3-16):
  write one DOC record per page that cites 2.3-16 and lists the page's may-fail conditions.
- If several errors occur, any one of them may be returned; the order of detection is undefined (2.3-9).
  Never invent a precedence; write allowed sets ("[ENOENT] or [ENOTDIR]").
- An implementation must not report a different errno for a described condition, but may report additional errors unless the page forbids it (2.3-15).
- If no error condition is detected, the action succeeds (2.3-12). If one is detected, the action may have been partly done,
  unless the page says otherwise (2.3-13; e.g. open: "no files shall be created or modified").
- No function sets errno to zero (2.3-5). errno is per thread (2.3-6).
- After a successful call errno is unspecified, unless the page says errno shall not be modified (errno DESC-7).
  Do not write "errno unchanged on success" unless the page says so.
- Some functions return the error number directly and return zero on success (2.3-7, 2.3-8), e.g. most pthread_* functions.
  Follow the page's RETURN VALUE; do not assume they also set errno.
