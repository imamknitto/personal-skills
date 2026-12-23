# Data contract

The frontend ships without a backend, so the contract is the backend. It is derived from the mapping, never from SQL, table names, or legacy field types.

## What to read

Per screen, from `semantik-ui-mapping.md`:
- the `Tipe semantik` column — tells you input, select, table, action, date, link, number
- the "Asal nilai / pilihan" column — tells you where values come from and, for selects, the exact enum members
- the `Data yang Ditampilkan` table in the matching `forms/*.md` — tells you every visible column

Ignore entirely: anything about connections, queries, tables, or legacy field types. The web contract describes what the screen shows, not how the old system fetched it.

## Shape

Two layers, kept apart:

**Shared entities** — one type per real-world thing, used by many screens. Fabric, colour, price category, accessory, stock balance, group/type/size, auction entities, unit, employee, branch. Give each a stable id field and nothing speculative.

**View models** — one type per screen, holding exactly the columns that screen displays plus the state fields it needs (selected row, current mode, loading, error). A view model may compose entities, but never exposes a field the screen does not show.

Keep view models flat where the screen is flat. Deep nesting makes fixtures harder to write and hides which column feeds which cell.

## Enums

Every `pilihan tunggal` becomes a union type whose members are the literal strings from the mapping, character for character. Case matters, spacing matters, typos matter.

If the mapping records a value with a raw field name or an odd spelling, the enum keeps it. Note it as a finding rather than normalising it — normalising breaks the verbatim rule and hides a real defect from the old system.

## Fixtures

Every entity and view model needs fixtures covering four states, because these are what the design and the E2E tests actually exercise:

| State | Purpose |
|---|---|
| empty | the screen with no rows — the state most often forgotten and most often broken |
| filled | realistic row counts, not one row; tables need enough rows to show scrolling and truncation |
| disabled | the mode where controls are locked (edit mode, supervisor role, no selection) |
| error | a failed load or failed action, using a verbatim message from the mapping |

Fixtures are hand-written, deterministic, and checked in. No random generation — a flaky fixture makes a flaky gate.

For screens whose behaviour depends on the logged-in user, the session fixtures are the shared dummy directory in `src/lib/session/user-session.ts` (`admin` / `supervisor` / `purchasing`): the `disabled` fixture above is exercised by logging in as the dummy user whose level locks the controls, and branch-scoped fixtures by choosing that branch in `Koneksi`. Features consume it through `useSessionUser()`; a screen never ships its own role or branch fixture constants.

## Contract gate

Run before Stage 2. All four must hold:

1. Every column in every screen's `Data yang Ditampilkan` table maps to a field in that screen's view model.
2. Every `pilihan tunggal` in the semantic table appears as a union member, verbatim.
3. Typecheck passes in strict mode with no `any` anywhere in the contract or fixtures.
4. Every view model has at least the empty and filled fixtures.

A missing column is a defect in the contract, not a detail to fix later. It surfaces in Stage 7 as a table with a blank column nobody can explain.
