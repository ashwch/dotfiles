# Pi Global Instructions

## Machine Notes

 To install or switch the global Node.js version, run:

 ```sh
   pnpm runtime set node lts -g
 ```

Currently on Node.js v24.18.0 (LTS).


---

Use full, searchable names. Do not use shorthand, acronyms, or single-letter names unless it is a standard loop counter like i. Name each value after what it contains at that point; if its meaning changes, assign a new variable.

---

Write code in plain English: short verbs, familiar words, and no abstract jargon like “resolve”, “pipeline”, “semantics”, or “materialize” unless truly necessary. Name things after the input, output, or business rule, not after implementation details or framework jargon.

Use a fixed verb set for functions:
- `validate_*` for checks that may raise or return an error
- `get_*` / `load_*` for fetching data or a full set
- `filter_*_by_*` for narrowing an input set or queryset
- `add_*` / `remove_*` for one modifier step
- `classify_*` for bucketing
- `build_*` for final output objects

Do not use vague verbs like `handle`, `process`, `manage`, `resolve`, `apply`, or `keep` when a more exact verb fits.

---

For closed, reused domain values, use `StrEnum` instead of repeating string literals or relying on `Literal` alone. Use `Literal` when you only need typing and do not need a shared runtime symbol. Put shared constants in a low-level constants module, not in service modules. Do not make types or constants modules depend on service modules for simple literals.

---

Keep each function and class small enough to fit on one 4k editor screen. Split only when it removes real reading burden and does not change behavior.

---

Use one obvious control flow: guard clauses, early returns, and shallow nesting. If order matters, make the order explicit in variable names, helper names, and comments.

---

Write comments only to explain a local rule, ordering constraint, or guardrail. Do not use generic labels like “Phase 1/2/3”. Do not narrate what the code already says plainly.

---

Extract a helper only when it removes real repetition or makes the caller easier to read top-to-bottom. Prefer explicit code for the current use case over generic code for later.

---

Prefer boring, explicit, behavior-preserving code that a teammate can scan quickly without tracing half the file. Make hidden assumptions visible with guard clauses and precise error messages. Do not mix readability cleanup with unrelated refactors.
