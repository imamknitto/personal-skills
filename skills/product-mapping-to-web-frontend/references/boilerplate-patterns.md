# Boilerplate patterns

The repo is the source of truth for how things are built. This file records the patterns that exist today, so a port can copy one instead of inventing a new shape. Re-verify against the repo before relying on a line here — the repo moves.

## Where the patterns live

| Pattern | File to copy |
|---|---|
| Auth / entry (product login at `/`) | `src/pages/login/login-master-product.tsx` |
| Auth with a single choice | `src/pages/login/login-cabang.tsx` |
| Master + detail grid | `src/pages/example/templates/template-master-and-detail/index.tsx` |
| Read-only history | `src/pages/example/templates/template-master-and-detail/history.tsx` |
| History detail | `src/pages/example/templates/template-master-and-detail/history-detail.tsx` |
| Component showcase | `src/pages/example/**` (demo only — never copy into a feature page, never route) |

The `src/pages/example/**` templates are copy sources for shape and wiring only. They are not part of the product app and must not be registered as routes (see Routing).

## Product routing (overrides the boilerplate's demo routing)

| Path | What |
|---|---|
| `/` | the Master Product login (`login-master-product.tsx`) — and nothing else |
| `/admin/*` | the ported app shell and every feature (`src/pages/app/**`) |
| `*` | redirect to `/` |

Register each feature in `src/pages/app/index.tsx` with its sidebar entry and route side by side, menu label verbatim from the mapping; menu `url`s are segments relative to `/admin`. Do not reintroduce `/app/*`, `/example/*`, `/master-kain/*` or the template login paths.

The sidebar is grouped by the `Fitur/Area` names in the mapping root's `feature-map.md`. Move every action whose only job is opening another screen (master data, reports, utilities) from the host page's button area into this sidebar; keep on the page only actions bound to its own data and selection (exports of the current list, row actions, create/edit openers that carry the current selection as context). A screen that is not ported yet still gets its sidebar entry and route, rendered with `NotPortedPage` (`src/pages/app/components/not-ported-page.tsx`) until the real page replaces the element — the entry is navigation structure, not a claim of completion, so the queue status stays `belum`.

## Components: library first

From `@knittotextile/react-ui`:

`Button`, `Typography`, `Select`, `DatePicker`, `DateTimePicker`, `DateRangePicker`, `MonthYearPicker`, `Pagination`, `KnittoTable`, `BigCalendar`, `Modal`, `Dropdown`, `Radio`, `RadioGroup`, `Toast` / `useToast`, `KnittoProvider`, `ThemeToggle`, `useOverlayState`.

Local, because the library does not have them yet — `src/components/ui/**`:

`Card` / `CardContent`, `CardDataTableContainer`, `CardFormContainer`, `ContainerInput`, `ContainerPrint`, `EmptyDataTable`, `FormWrapper`, `FeedbackError`, `Input`, `InputwithLabel`, `InputWithSuffix`, `InputDebounce`, `InputSearch`, `Textarea`, `TextareaWithLabel`, `Shimmer`, `ShimmerTable`, icons, `Portal`, `Knui`.

Never add a local component for something the library ships.

## Native controls are forbidden in feature pages

| Never | Use |
|---|---|
| `<select>` | `Select` or `RadioGroup` |
| `<input type="checkbox">` | `Radio` / the existing local checkbox |
| `<input type="radio">` | `RadioGroup` |
| `<table>` | `KnittoTable` |
| bare `<input>` | `Input`, `InputwithLabel`, or `InputWithSuffix` |

ESLint enforces `<select>` and `<table>` in `src/pages/**`. The rest is convention, and it matters for the same reason: native controls ignore the theme, the accessibility setup, and the form state.

## Forms

`react-hook-form` + `zod` through `zodResolver`. One `Controller` per field, wrapped in `ContainerInput` when the field has a label and an error slot. Errors render through `FeedbackError`; whole-action failures go through `useToast`, which is what the login pages do.

```tsx
const form = useForm<Schema>({ resolver: zodResolver(schema), defaultValues: { … } });
<Controller control={form.control} name="field" render={({ field }) => (
  <InputwithLabel label="Label" {...field} />
)} />
```

## Layout

**One screen first.** A feature page fits the viewport below the fixed app header (3.25rem) on desktop with no page scroll, so the user sees the working data of the screen at once. Scrolling belongs inside panels and tables (`KnittoTable` virtualizes internally), never on the page. Below `lg` the panels may stack and the page scrolls — that is the forced case; record it in the feature doc when a screen only works that way.

The arrangement inside the viewport is creative freedom — columns, grid areas, master/detail groupings that follow the task flow; the mapping's panel order is a hint, not a layout. The component vocabulary is fixed: achieve any arrangement with `Card`, `KnittoTable`, `Select`, `Button`, `Typography`, `Modal` and the existing local components. Never add a component, a native control, or copied legacy `.dfm` geometry to make a layout fit.

Mechanics that make it fit:

- page root: `flex h-full min-h-0 flex-col overflow-hidden` at `lg` (the shell's content area is already offset by the fixed header); header/identity/footer strips are `shrink-0`;
- main area: `grid/flex flex-1 min-h-0` with `min-w-0`/`min-h-0` on every panel that holds a table;
- panel: `flex min-h-0 flex-col`, panel header `shrink-0`, table wrapper `min-h-0 flex-1` (a fixed pixel height on the wrapper is what pushed stacked pages into page scroll);
- on narrow screens let the same tree stack (`grid-cols-1`, natural heights, page scrolls).

### Sizing & density

Dense operational screens (the existing project screens are the reference: compact filter bar, small controls, many small rows per table, thin-bordered panels in aligned grids) win over airy ones. Apply, in order:

- **Filter section first, compact, labels on the left.** Filters/identity fields sit in one slim strip at the top: tight padding (`p-2`/`p-2.5`), and each field is a horizontal unit — its verbatim label on the **left** of the control, never above it. Keep the label close to its own control (natural label width, `gap-1.5` — no fixed-width label column pushing the control away) and spend the whitespace between field blocks instead (`gap-x-6` on the strip). Controls are 32px high in the strip (`h-8`; the lib `Select` boxes at 40px by default, so wrap it in a fixed-width div with `[&_.selection-box]:h-8` in filter strips). No filter control stretches full section width: give each a max width (selects ~170px, text/search ~190–220px) and let leftover space stay empty or carry the strip's actions. Export/import buttons belong at the right end of this same filter strip — not in a page footer — so one strip carries filtering and file actions.
- **Button groups that wrap get shrunk, then toggled.** Panel-header actions at `h-8` **with `size="sm"`** — the lib's small size carries the vertical padding designed for 32px, so text stays centered; forcing `h-8` on a default-size button leaves its 8px vertical padding + 21px line-height overflowing the box and the caption sits off-center. Icon-only/glyph buttons (e.g. a `+` create button) must not rely on the bare glyph at button font-size (14px looks lost in a 32px box and renders off-center): wrap the glyph in a full-size centered span (`flex h-full w-full items-center justify-center text-[20px] leading-none`). Icon+text buttons: the icon is sized proportionally to the button (16–20px in a 32px-tall button, never the inherited ~14px), sits `gap-1.5`–`gap-2` from the caption, and the combined icon+caption content is centered as one block — when composing manually, wrap icon+caption in `inline-flex h-full items-center gap-1.5` instead of dropping an icon next to loose text; with the lib's `LeftIcon`/`RightIcon` props, pass icons at that same 16–20px size. If the group still wraps past two rows or eats the table's height, collapse the secondary actions behind one trigger (lib `Dropdown`, or a single toggle button revealing the rest) instead of letting the header grow; primary/row actions that the current selection enables may stay visible.
- **Tables sized to the screen's job.** `rowHeight="small"` (29px) whenever the screen must show many rows at once — the default on one-screen pages with several tables. Keep `headerHeight`/`filterHeight` at their compact defaults (32/28) unless a verbatim caption demonstrably needs more. Density never changes captions or content.
- **Cards: shadow + hairline border.** `border-black-20 dark:border-black-60` with the `Card` default shadow; no thick borders, no heavy panel colours for structure.
- **Symmetric panel grids.** When many panels share one screen, prefer equal tracks with aligned edges (`grid-template-areas` with `repeat(n, minmax(0,1fr))` rows/columns) over free-floating flex proportions; asymmetry only when the task flow demands it (a master clearly taller than its detail), recorded in the feature doc.

Long secondary actions that genuinely belong to the current panel and exceed a short toolbar go into a lib `Dropdown` menu (`Dropdown` + `Trigger` + `Popover` + `Menu onAction` + `Item`, trigger `Button` carrying the group caption) instead of a wall of buttons on first paint; keep the popover opening upward (`placement="top"`) when the trigger sits in a footer, and cap the menu height with internal scroll. But openers to other screens do not belong on the page at all — they are sidebar navigation (see Routing), so a hub page keeps only its own data-bound actions (exports, row actions). Actions tied to the selected row or the current mode stay visible as buttons in their panel header, with the mapping's disabled/hidden states applied to the trigger and items alike.

Do not repeat the layout header inside the page content. The shell header already renders the page title (the sidebar menu label, verbatim) and the session user (from `useSessionUser()`), which satisfies the mapping's title and employee-name elements on most screens — a page-level `<h4>` title strip duplicating them is removed, not ported. Any other always-visible element from the source's header band still must exist unless the user explicitly defers it: place it in a persistent strip that is already on the page (filter strip, panel header, footer bar), and record where it landed — or its deferral — in the feature doc. **Documentation-code links (e.g. `KN UI 001.5`) are the exception:** render them with the local `KNUI` component (`src/components/ui/knui`, an absolute bottom bar linked to `VITE_DOCUMENTATION_URL`) at the very bottom of the page, hidden by default and toggled on each F9 press via `useSensorKeyboard(['F9'], …)` from `src/lib/hooks/hooks`. The page root needs `relative` positioning for the absolute bar. They must exist and be reachable, but they are not always-visible chrome.

| Screen shape | Container |
|---|---|
| auth (at `/`) | `section.h-screen` centred, `bg-knitto-blue-100`, logo `absolute left-5 top-5`, card `w-[400px] p-[48px] rounded-[8px] shadow-md` |
| feature page (one screen) | full-height flex/grid as above; identity strip and action footer `shrink-0`, panels `flex-1 min-h-0`, tables scroll internally |
| list page | `section.px-4 py-5 bg-white h-full`, `Typography as="global-strong"` title, table, `Pagination` right-aligned |
| master + detail | `section.management-master-and-detail` grid — sidebar form, master table, detail table (already `h-full`; keep tables in `min-h-0 flex-1` wrappers) |
| form panel | `CardFormContainer` (`w-[22.25rem]`, sticky, scrollable) |
| table panel | `CardDataTableContainer` (`min-h-[calc(100vh-3.25rem)]`) |

## Tables

`KnittoTable` takes `headers`, `data`, `rowKey`, and optional `onClickRow`, `renderCell` per column, `classNameCell`. Selection styling is done with `classNameCell` and the `opts` flags (`isFirstIndex`, `isLastIndex`, `isRowHighlighted`), as the master/detail template shows.

`Pagination` sits below, wired to `useParams()` from `src/lib/hooks/hooks`.

In a one-screen page the table's wrapper must be `min-h-0 flex-1 min-w-0` so the table's own virtualized scroll (and horizontal overflow on narrow panels) stays inside the panel instead of stretching the page.

## Data access

RTK Query only, under `src/redux/api/`. No `fetch` or `axios` in components. When a port has no backend, use a mock handler or a local hook, and record which in the feature doc.

## Session: dummy login context (until a backend exists)

Login-derived context — employee name, access level (`PURCHASING` / `SUPERVISOR` / default `LAINNYA`), and the login branch (`Koneksi`) — is shared dummy data, so level/branch-gated logic runs in every feature before any backend exists:

- one directory in `src/lib/session/user-session.ts`: `MOCK_USERS` = `admin` (LAINNYA), `supervisor` (SUPERVISOR), `purchasing` (PURCHASING), password `admin` for all three, mirroring the boilerplate MSW auth mock;
- the product login resolves credentials against that directory: a match stores `{ username, fullname, level, branch }` in `sessionStorage` and navigates to `/admin/master-kain/data-kain`; a mismatch shows the verbatim failure message and stays;
- features read it only through `useSessionUser()` (`src/lib/hooks/use-session-user.ts`); gate with `isSupervisor` / `isPurchasing` / `branchLabel` from the same session module. Never define a role, branch or user constant inside a feature;
- no stored session (direct `/admin/*` access) falls back to `DEFAULT_SESSION_USER` (`admin`, LAINNYA, BANDUNG), so every gated state stays reachable by logging in as the matching dummy user;
- `useUserLogin` (RTK `auth/me`) is boilerplate backend wiring for the demo shell; ported features use the session hook until the real API lands, at which point only the session module changes.

## Utilities to reuse instead of writing

| Need | Use |
|---|---|
| Excel export | `exportDataToExcel`, `generateColumnWidths` from `src/lib/utils/utils` |
| Rupiah formatting | `formatRupiah` |
| Select options from an object or array | `convertObjectToDataOptions`, `convertArrayObjToDataOptions`, `convertIndexArrayToDataOptions` |
| Debounce | `debounce` |
| Excel file upload | `readUploadFileExcel` |
| Pagination state | `usePagination`, `useParams` |
| Sorting | `useSortData` |
| Modal state | `useModal` or `useOverlayState` |
| Keyboard shortcuts | `useSensorKeyboard` |
| Logged-in user | `useSessionUser` (shared dummy session) for ported features; `useUserLogin` is the boilerplate's backend `auth/me` wiring |

## Naming and formatting

kebab-case files and folders, camelCase variables, `UPPER_CASE` global constants, `@/` import alias, Prettier `printWidth` 150, single quotes, 2 spaces, TypeScript strict with no `any`.
