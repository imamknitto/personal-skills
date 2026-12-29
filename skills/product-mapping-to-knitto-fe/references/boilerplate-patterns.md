# Boilerplate patterns

The repo is the source of truth for how things are built. This file records the patterns that exist today, so a feature can copy one instead of inventing a new shape. Re-verify against the repo before relying on a line here — the repo moves.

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
| `/` | the product login (`login-master-product.tsx`) — and nothing else |
| `/admin/*` | the product app shell and every feature (`src/pages/app/**`) |
| `*` | redirect to `/` |

Register each feature in `src/pages/app/index.tsx` with its sidebar entry and route side by side, menu label verbatim from the requirement docs; menu `url`s are segments relative to `/admin`. Do not reintroduce `/app/*`, `/example/*`, or the template login paths; do not carry over legacy route names from the old application.

The sidebar is the product navigation with **only four sections in this order**:

| Section | Holds |
|---|---|
| `Dashboard` | the main/home working page (e.g. `Data Kain`) |
| `Master` | master-data features (masters + their add/edit/history actions) |
| `Report` | reports, previews, read-only stock/report views |
| `Lain-lain` | utilities, imports, restore/maintenance, cross-data updates |

**Menu inventory source:** derive sidebar entries only from the features and visible action buttons present on the legacy app's main/entry page(s) (plus the main page itself) — **not** by turning every row of `feature-map.md` into a menu; `feature-map.md` is the mapping queue and may list sub-screens that actually live inside another feature. **Menu labels follow the caption visible in the legacy project verbatim** (button/label/page caption on the main page, preserving case/text such as `Tambah katalog`, `Master Kategori Berat`, `Data Yang Belum Terpasang`, `Preview`, `Report Master`, `Import Data`, `Tambah Harga Pabrik`) — never the feature-map area name, UI-doc name, or `.pas`/`.dfm` file name. Sub-features opened from inside a parent feature (e.g. `Jenis Warna`/`Jenis Warna ke-2` inside `Warna`; `Master Range Berat Netto`, `Master Kondisi Kain`, `Master Kategori Kain Lelang`, `Master Kategori Group Warna`, add/edit/history inside `Master Lelang`; `Histori Stok Lot Kain` inside `Stok Lot Kain`) stay inside that parent feature page, not as extra sidebar menus. A route reached only from a contextual in-page action (e.g. `Update Warna ke Semua Data` from Data Kain edit mode) may exist without a sidebar entry.

Inside a section keep **one sidebar entry per feature/entity page** (e.g. `Master Satuan Jual`, `Master Lelang`, `Master Kategori Berat Kain`). Do **not** create separate sidebar entries for add/edit/detail/history of the same feature — `Tambah Master Satuan Jual` and `History Master Satuan Jual` are actions inside `Master Satuan Jual`, not menus. Model a master feature as the boilerplate master/detail page: add/edit form in the left panel (`CardFormContainer` / `management-master-and-detail` sidebar) and master table in the right panel; history is reached from a toggle/button that opens a drawer/modal or redirects to the history page (`template-master-and-detail/history.tsx`). When the feature has nested routes, give its one sidebar `url` the `/*` suffix (`src/pages/{modul}/{feature}/route.tsx`). A feature not yet built keeps its **single** sidebar entry and route rendered with `NotPortedPage` (`src/pages/app/components/not-ported-page.tsx`) until the real page replaces the element — the entry is navigation structure, not a claim of completion, so the queue status stays `belum`.

**Operational data pages vs master CRUD:** when the legacy screen is an existing data page whose add/edit mode opens a top card/panel, the web opens a lib `Modal` popup form from the `Tambah`/`Edit` action and **never** shows the add/edit form card on first load. If the legacy page/requirement labels the same fields (`Group Kain`, `Jenis Kain`, `Pilihan`) as "Filter"/"panel filter", do **not** leave them as an always-visible filter card or filter row — they belong inside the add/edit modal only. Main-table filtering is done by `KnittoTable` column header filters (hide/disable the recorded columns' filters for roles that cannot filter, e.g. `SUPERVISOR` on `Group Kain`/`Jenis Kain`). Master CRUD features still use the perpetual left form panel + right master table pattern; independent main-view filters that are genuinely separate from add/edit fields may stay as a compact filter row inside the related panel.

Move every action whose only job is opening another **feature** screen (master data, reports, utilities) from the host page's button area into this sidebar; keep on the page only actions bound to its own data and selection (exports of the current list, row actions, create/edit openers that carry the current selection as context — those navigate to the target feature's single route with the context). A screen that is not built yet still gets its single sidebar entry and route, rendered with `NotPortedPage` until the real page replaces the element.

Legacy hubs that pack buttons to every other screen should dissolve into this sidebar/route structure. A long flow such as master data with list + CRUD form + history becomes one sidebar entry whose page uses the boilerplate's form-left/master-right/history-action patterns; do not reconstruct the legacy hub screen as a wall of opener buttons or a wall of sub-screen menus.

## Components: library first

From `@knittotextile/react-ui`:

`Button`, `Typography`, `Select`, `DatePicker`, `DateTimePicker`, `DateRangePicker`, `MonthYearPicker`, `Pagination`, `KnittoTable`, `BigCalendar`, `Modal`, `Dropdown`, `Radio`, `RadioGroup`, `Toast` / `useToast`, `KnittoProvider`, `ThemeToggle`, `useOverlayState`.

Local, because the library does not have them yet — `src/components/ui/**`:

`Card` / `CardContent`, `CardDataTableContainer`, `CardFormContainer`, `ContainerInput`, `ContainerPrint`, `EmptyDataTable`, `FormWrapper`, `FeedbackError`, `Input`, `InputwithLabel`, `InputWithSuffix`, `InputDebounce`, `InputSearch`, `Textarea`, `TextareaWithLabel`, `Shimmer`, `ShimmerTable`, icons, `Portal`, `Knui`.

Never add a local component for something the library ships.

## Single-choice rule (Select vs RadioGroup)

When a requirement says "single choice / pilihan tunggal" and its option list has **more than 2 options**, use `Select` from `@knittotextile/react-ui` (e.g. 6 branch choices → `Select`, not a radio grid). Use `RadioGroup` + `Radio` only when there are **2 options or fewer** (e.g. Ya/Tidak, Aktif/Tidak aktif). `Select` carries search, reset, disabled, and overflow behaviour that a wrapped radio group does not.

## Native controls are forbidden in feature pages

| Never | Use |
|---|---|
| `<select>` | `Select` (more than 2 options) or `RadioGroup` (2 options or fewer) |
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

The arrangement inside the viewport is creative freedom — columns, grid areas, master/detail groupings that follow the task flow; the requirement doc's panel order is a hint, not a layout. The component vocabulary is fixed: achieve any arrangement with `Card`, `KnittoTable`, `Select`, `Button`, `Typography`, `Modal` and the existing local components. Never add a component, a native control, or copied legacy `.dfm`/desktop geometry to make a layout fit.

Mechanics that make it fit:

- page root: `flex h-full min-h-0 flex-col overflow-hidden` at `lg` (the shell's content area is already offset by the fixed header); header/identity/footer strips are `shrink-0`;
- main area: `grid/flex flex-1 min-h-0` with `min-w-0`/`min-h-0` on every panel that holds a table;
- panel: `flex min-h-0 flex-col`, panel header `shrink-0`, table wrapper `min-h-0 flex-1` (a fixed pixel height on the wrapper is what pushed stacked pages into page scroll);
- on narrow screens let the same tree stack (`grid-cols-1`, natural heights, page scrolls).

### Sizing & density

Dense operational screens (the existing boilerplate product screens are the reference: compact filter bar, small controls, many small rows per table, thin-bordered panels in aligned grids) win over airy ones. Apply, in order:

- **Filter section first, compact, labels on the left.** Filters/identity fields sit in one slim strip at the top: tight padding (`p-2`/`p-2.5`), and each field is a horizontal unit — its verbatim label on the **left** of the control, never above it. Keep the label close to its own control (natural label width, `gap-1.5` — no fixed-width label column pushing the control away) and spend the whitespace between field blocks instead (`gap-x-6` on the strip). Controls are 32px high in the strip (`h-8`; the lib `Select` boxes at 40px by default, so wrap it in a fixed-width div with `[&_.selection-box]:h-8` in filter strips). No filter control stretches full section width: give each a max width (selects ~170px, text/search ~190–220px) and let leftover space stay empty or carry the strip's actions. Export/import buttons belong at the right end of this same filter strip — not in a page footer — so one strip carries filtering and file actions.
- **Action placement:** put each action in the panel whose data it belongs to and requires selection from. Parent-row actions live in the parent table's panel (`Tambah`, `Edit`, `Hapus`, `Tambah Harga`, `Tambah Harga Pabrik`, `Tambah Warna`, `Tambah Aksesoris`, `Export Data` on `Data kain`); child/detail actions live in the child panel (`Hapus Harga` + `Export Harga` on `Data Harga`, `Edit/Hapus Warna` on `Warna`, aksesoris row actions on `Data Aksesoris`, `Tampilkan Stok` on `Saldo Stok`). No top toolbar/filter card holding unrelated actions.
- **Button groups are space-aware (not a blind count rule).** Keep up to **2 action buttons/toggles inline** when they fit the panel header/toolbar width without wrapping or overflowing. When there are more actions than fit (or the panel is narrow), keep only the inline buttons that fit (≤2) and collapse the rest into one lib `Dropdown` (`Dropdown.Trigger` + `Dropdown.Popover` + `Dropdown.Menu onAction` + `Dropdown.Item`, trigger `Button` `Aksi`). A primary action (e.g. `Tambah`) may stay inline beside it. Measure/observe the available width and verify in the browser that no action wraps or overflows; modal footers keep standard cancel + primary.
- **Button sizing / density.** Panel action buttons are compact at `h-7` (28px) with `size="sm"`, `rounded`, `px-2 py-0`, `text-xs`/`leading-4` and a flex-centered label; if the page is not dense use `h-8`. **All buttons and toggles use rounded corners** (`rounded` prop on lib `Button`; rounded selection controls). Icon-only/glyph buttons carry a glyph sized 16–20px in a full-size centered wrapper (`flex h-full w-full items-center justify-center text-[20px] leading-none`); icon+text buttons keep the icon 16–20px with `gap-1.5`–`gap-2` and center the combined block (`inline-flex h-full items-center gap-1.5`). Verify every button's content box center against the button box center in the browser at final size.
- **Tables sized to the screen's job.** `rowHeight="small"` (29px) when the screen shows many rows; **dense operational pages may shrink further** — body rows ~24px (`rowHeight={24}`), `headerHeight={26}`, `filterHeight={24}`, compact `h-7` filter controls — when the layout is crowded. Density never changes captions or content; verify no page scroll and internal table scroll still works.
- **Cards: shadow + hairline border.** `border-black-20 dark:border-black-60` with the `Card` default shadow; no thick borders, no heavy panel colours for structure.
- **Symmetric panel grids.** When many panels share one screen, prefer equal tracks with aligned edges (`grid-template-areas` with `repeat(n, minmax(0,1fr))` rows/columns) over free-floating flex proportions; asymmetry only when the task flow demands it (a master clearly taller than its detail), recorded in the feature doc.

Long secondary actions that genuinely belong to the current panel and exceed a short toolbar go into a lib `Dropdown` menu (`Dropdown` + `Trigger` + `Popover` + `Menu onAction` + `Item`, trigger `Button` carrying the group caption) instead of a wall of buttons on first paint; keep the popover opening upward (`placement="top"`) when the trigger sits in a footer, and cap the menu height with internal scroll. **Dropdown hover contrast:** the lib `Dropdown.Item` carries an inline fallback `color`, which overrides its own `:hover`/`:focus-visible` white text; add `hover:text-white! focus-visible:text-white!` on item `className` (and an explicit `!` text color for danger items) so labels stay readable on the hover background. **Rule of thumb:** action grouping is space-aware — show up to 2 inline action toggles if they fit without wrapping; when they do not fit or there are more actions, collapse the remainder into one `Dropdown` with an `Aksi` trigger (do not blindly force dropdown solely on count). Openers to other screens do not belong on the page at all — they are sidebar navigation (see Routing), so a hub page keeps only its own data-bound actions (exports, row actions). Actions tied to the parent table's data belong in the parent panel header; actions tied to a child table's data stay in the child panel header (`Tampilkan Stok` on `Saldo Stok`, `Export Harga` on `Data Harga`, `Export Data` on `Data kain`), with the requirement's disabled/hidden states applied to the trigger and items alike.

Do not repeat the layout header inside the page content. The shell header already renders the page title (the sidebar menu label, verbatim) and the session user (from `useSessionUser()`), which satisfies the requirement's title and user-name elements on most screens — a page-level `<h4>` title strip duplicating them is removed, not built. Any other always-visible element from the requirement's header band still must exist unless the user explicitly defers it: place it in a persistent strip that is already on the page (filter strip, panel header, footer bar), and record where it landed — or its deferral — in the feature doc. **Documentation-code links (e.g. `KN UI …`) are the exception:** render them with the local `KNUI` component (`src/components/ui/knui`, an absolute bottom bar linked to `VITE_DOCUMENTATION_URL`) at the very bottom of the page, hidden by default and toggled on each F9 press via `useSensorKeyboard(['F9'], …)` from `src/lib/hooks/hooks`. The page root needs `relative` positioning for the absolute bar. They must exist and be reachable, but they are not always-visible chrome.

| Screen shape | Container |
|---|---|
| auth (at `/`) | `section.h-screen` centred, `bg-knitto-blue-100`, logo `absolute left-5 top-5`, card `w-[400px] p-[48px] rounded-[8px] shadow-md` |
| feature page (one screen) | full-height flex/grid as above; identity strip and action footer `shrink-0`, panels `flex-1 min-h-0`, tables scroll internally |
| list page | `section.px-4 py-5 bg-white h-full`, `Typography as="global-strong"` title, table, `Pagination` right-aligned |
| master + detail | `section.management-master-and-detail` grid — sidebar form (add/edit in left panel), master table in right panel, detail table; history is an action button on the master page opening a drawer/modal or redirecting to `template-master-and-detail/history.tsx` (already `h-full`; keep tables in `min-h-0 flex-1` wrappers) |
| form panel | `CardFormContainer` (`w-[22.25rem]`, sticky, scrollable) |
| table panel | `CardDataTableContainer` (`min-h-[calc(100vh-3.25rem)]`) |

## Tables

`KnittoTable` takes `headers`, `data`, `rowKey`, and optional `onClickRow`, `renderCell` per column, `classNameCell`. Selection styling is done with `classNameCell` and the `opts` flags (`isFirstIndex`, `isLastIndex`, `isRowHighlighted`), as the master/detail template shows.

`Pagination` sits below, wired to `useParams()` from `src/lib/hooks/hooks`.

In a one-screen page the table's wrapper must be `min-h-0 flex-1 min-w-0` so the table's own virtualized scroll (and horizontal overflow on narrow panels) stays inside the panel instead of stretching the page.

## Data access

RTK Query only, under `src/redux/api/`. No `fetch` or `axios` in components. When a feature has no backend, use a mock handler or a local hook, and record which in the feature doc.

## Session: dummy login context (until a backend exists)

Login/session-derived context — display name, access level/role, branch/tenant/unit, or other login-scoped values recorded in the requirement docs — is shared dummy data, so role/branch-gated logic runs in every feature before any backend exists. The concrete values come from the requirement docs' access matrix/session semantics, not from this skill:

- one directory in `src/lib/session/user-session.ts`: `MOCK_USERS` (or the boilerplate's equivalent) with one dummy user per session context the requirement docs need (e.g. default user + role users + branch/unit variants), following the boilerplate dummy credential convention and mirroring the boilerplate MSW auth mock;
- the product login resolves credentials against that directory: a match stores the session fields (e.g. `{ username, fullname, level, branch }`) in `sessionStorage` and navigates to the first `/admin/*` product route; a mismatch shows the verbatim failure message and stays;
- features read it only through `useSessionUser()` (`src/lib/hooks/use-session-user.ts`) and the session module's helper selectors. Never define a role, branch or user constant inside a feature;
- no stored session (direct `/admin/*` access) falls back to `DEFAULT_SESSION_USER`, so every gated state stays reachable by logging in as the matching dummy user;
- `useUserLogin` (RTK `auth/me`) is boilerplate backend wiring for the demo shell; built features use the session hook until the real API lands, at which point only the session module changes.

Record the chosen dummy users and their values in the batch decision ledger's session table and in each feature doc's Session line.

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
| Logged-in user | `useSessionUser` (shared dummy session) for built features; `useUserLogin` is the boilerplate's backend `auth/me` wiring |

## Naming and formatting

kebab-case files and folders, camelCase variables, `UPPER_CASE` global constants, `@/` import alias, Prettier `printWidth` 150, single quotes, 2 spaces, TypeScript strict with no `any`.
