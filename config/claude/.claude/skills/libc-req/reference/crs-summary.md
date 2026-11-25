# CRS in short

## File

These chapters are mandatory, in this order:

```rst
Requirement Specification
#########################

Services
********

States
******

Usage Scenarios
***************

Miscellaneous
*************
```

| Chapter         | Content                                                                         |
|-----------------|---------------------------------------------------------------------------------|
| Services        | One sub-chapter per functionality with its CREQs. Not only APIs.                |
| States          | States, terms and non-functional CREQs that belong to no single functionality.  |
| Usage Scenarios | When and how to use the component. No tool or generator options.                |
| Miscellaneous   | The rest, e.g. supported protocol specifications, performance.                  |

- Empty chapter: write `Intentionally left empty.`
- Sub-chapters are allowed anywhere, new main chapters only at the end.
- Use plain text outside of CREQs to introduce and explain.
- No process requirements.

## CREQ syntax

```rst
.. creq:: CREQ-<Ma>-<...>
   :type: functional|non-functional
   :safety: DEVELOPMENT|QM|ASIL_A|ASIL_B|ASIL_C|ASIL_D
   :trace: SPEC-1
   :tags: review

   <content>
```

| Part           | Need        | Default      | Meaning                                                        |
|----------------|-------------|--------------|----------------------------------------------------------------|
| ID             | mandatory   |              | e.g. `CREQ-Det-Initialization`. Keep legacy IDs (`CREQ-12345`). |
| content        | mandatory   |              | No headlines, no nested CREQs.                                 |
| `:type:`       | optional    | `functional` | `functional` = service, callout, hook or runtime behavior.     |
| `:safety:`     | optional    | `QM`         | Not higher than the highest traced TSR.                        |
| `:trace:`      | optional    |              | Inputs: SPEC, TSR, TCR, PAD. Comma-separated.                  |
| `:tags:`       | optional    |              | `review` or `staticAnalysis` if not verified by test.          |

Rules:

- One functionality per CREQ. Several sentences are fine.
- ASIL and TSR go together: an ASIL CREQ traces at least one TSR, and a CREQ that traces a TSR has an ASIL.
- Design items (CAD/CDD) and TCASEs trace the CREQ, never the other way around.
- More than 10 TCASEs on one CREQ means it is too complex. Split it.
- If a standard defines the behavior, link the exact chapter instead of repeating it. Add restrictions.
- If the title is in the content, write it as the first paragraph in `**bold**`.

## Wording

Sentence patterns:

```text
The <component> shall provide [a service to|a state to] <functionality>.
The <component> shall <verb> ...
The <component> shall provide <user> the possibility to <verb> ...
The <component> shall be capable to <verb> ...
When <condition> the <component> shall ...
While <condition> the <component> shall ...
If <condition> the <component> shall ...
```

- American English, short and complete sentences, active voice.
- Write `the Det shall`, not `Det shall`.
- Do not write `shall provide an implementation`.
- `shall`/`must` = required, `should` = recommended, `may` = optional.
- Use `shall` only for the own component. For others write a statement: `Hint: The component X does ...`
- Use concrete nouns, and always the same word for the same thing.
- Give verbs their objects: what, from where, to where.
- A condition also needs the behavior when it is not met.
- Be careful with `all`, `each`, `any`, `always`, `never`, `none`.
- Avoid negative statements, compound statements, vague words and noise.
- A tester must be able to tell from the text what the expected behavior is.

