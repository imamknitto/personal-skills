# Data contract

The frontend ships without a backend, so the contract is the backend. It is derived from the requirement docs, never from legacy SQL, table names, or legacy field types.

## What to read

Per screen, from the requirement docs (for mapping output: `semantik-ui-mapping.md` and the matching `forms/*.md`; for other inputs: the PRD/spec/screen doc):
- the element's semantic type and allowed values — tells you input, select, table, action, date, link, number;
- the "asal nilai / pilihan" / option list — tells you where values come from and, for selects, the exact enum members;
- the "Data yang Ditampilkan" / data columns section — tells you every visible column;
- state rules (role/session-gated visibility, disabled states, modes) — tells you which state fields the view model and fixtures need.

Ignore entirely: anything about connections, queries, database tables, or legacy field types. The web contract describes what the screen shows, not how the old system fetched it.

## Shape

Two layers, kept apart:

**Shared entities** — one type per real-world thing, used by many screens. Use the domain entities the requirement docs actually name (e.g. items, categories, users, branches/units, transactions, history records). Give each a stable id field and nothing speculative.

**View models** — one type per screen, holding exactly the columns that screen displays plus the state fields it needs (selected row, current mode, loading, error). A view model may compose entities, but never exposes a field the screen does not show.

Keep view models flat where the screen is flat. Deep nesting makes fixtures harder to write and hides which column feeds which cell.

## Enums

Every `pilihan tunggal` (single choice) becomes a union type whose members are the literal strings from the requirement docs, character for character. Case matters, spacing matters, typos matter.

If the requirement records a value with a raw field name or an odd spelling, the enum keeps it. Note it as a finding rather than normalising it — normalising breaks the verbatim rule and hides a real defect from the old system.

## Fixtures

Every entity and view model needs fixtures covering four states, because these are what the design and the E2E tests actually exercise:

| State | Purpose |
|---|---|
| empty | the screen with no rows — the state most often forgotten and most often broken |
| filled | realistic row counts, not one row; tables need enough rows to show scrolling and truncation |
| disabled | the mode where controls are locked (edit mode, gated role/level, no selection) |
| error | a failed load or failed action, using a verbatim message from the requirement docs |

Fixtures are hand-written, deterministic, and checked in. No random generation — a flaky fixture makes a flaky gate.

For screens whose behaviour depends on the logged-in user/session, the fixtures come from the shared dummy session in `src/lib/session/user-session.ts` (see `references/boilerplate-patterns.md` → Session): the `disabled` fixture above is exercised by logging in as the dummy user whose role/level locks the controls, and branch/unit-scoped fixtures by choosing that branch/unit in the session. The concrete dummy users and values come from the requirement docs' session semantics, recorded in the decision ledger. Features consume the session through `useSessionUser()`; a screen never ships its own role or branch fixture constants.

## Contract gate

Run before Stage 2. All four must hold:

1. Every column in every screen's data-display table maps to a field in that screen's view model.
2. Every `pilihan tunggal` in the semantic inventory appears as a union member, verbatim.
3. Typecheck passes in strict mode with no `any` anywhere in the contract or fixtures.
4. Every view model has at least the empty and filled fixtures.

A missing column is a defect in the contract, not a detail to fix later. It surfaces in final verification as a table with a blank column nobody can explain.
