# Verification

Cheap checks, in order. Every feature runs all of them before it is reported done.

## Commands

```sh
pnpm lint            # ESLint, also enforces the native-control ban
npx tsc --noEmit     # strict typecheck
pnpm build           # production build
```

All three must be clean. A warning that was already there before your change is not your problem; a new one is.

## Element inventory check

Open the page and walk the checklist from `references/element-inventory.md`:

- every element present
- every label verbatim, including typos and raw field names
- every state the mapping records reachable (disabled, hidden by role, empty list)
- every verbatim message reachable through the action that triggers it
- the KN UI documentation link (if the mapping has one) is hidden by default and revealed by F9 at the very bottom of the page (`KNUI` component); F9 again hides it — it is not part of the always-visible chrome
- the page opens at its product route (`/` for login, `/admin/...` for content) — boilerplate demo routes are not registered, so nothing under `/example` or an old prefix should render the app
- level/branch-gated states reached under the matching dummy user from `src/lib/session/user-session.ts` (`supervisor` disables what the mapping disables, `purchasing` hides what it hides, the chosen `Koneksi` branch titles and scopes what it should)
- one screen at desktop size: the document does not scroll (`document.documentElement.scrollHeight <= window.innerHeight`); panels and tables may scroll internally. Page scroll below `lg` is the forced case and is recorded as a deviation when it happens
- density per `boilerplate-patterns.md` → Sizing & density: filter strip compact with export/import inside it, wrapping button groups shrunk (`h-8`) or behind one toggle, `rowHeight="small"` where many rows must show, hairline `border-black-20` cards, and symmetric equal-track panel grids when several panels share the screen
- button composition centered and proportional, checked in the browser at final size — not by eyeballing the code: text-only buttons use `size="sm"` at `h-8` (never a forced height on a default-size button); icon/glyph buttons carry a glyph sized 16–20px in a full-size centered wrapper; icon+text buttons keep the icon at 16–20px with a consistent `gap-1.5`/`gap-2` to the caption. For each shape, measure the content box (text range or icon wrapper) against the button box and confirm both centers coincide (dx/dy = 0); a glyph at the inherited 14px button font-size fails this check even when its line box measures centered

This is a manual check by design. It is fast — a screen has tens of elements, not hundreds — and it is the only check that actually proves the port is faithful.

## What "verbatim" covers

Labels, button captions, dialog text, error messages, table column headers. Where the mapping records a raw field name as a column header, the web shows the raw field name. Where the mapping records a typo, the web keeps the typo. Note it as a finding rather than fixing it: a fixed typo hides a real defect from comparison.

## Accessibility sanity

The library components carry their own semantics, so the check is narrow:

- the page has one heading, and it is the page title
- every form control has an accessible name (a `label`, or the library's own labelling)
- the snapshot reads sensibly: textbox, combobox, button, heading

## What not to verify by hand

Do not assert library component internals — the repo explicitly says not to write isolated tests for `@knittotextile/react-ui` components. A smoke test of the page that uses them is enough.

## Reporting

State the three commands' outcomes, the inventory result (including which dummy session user exercised level/branch states, and the no-page-scroll check), and anything the manual walk found. If a check could not run — missing browser for the test suite, no backend — say so explicitly instead of implying it passed. Update the feature's row in `web/docs/features/_queue.md` in the same change; an unverified feature stays `draft` there.
