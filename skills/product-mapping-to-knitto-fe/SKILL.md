---
name: product-mapping-to-knitto-fe
description: Implement product mapping breakdowns (including `product-mapping/output/` from delphi-product-mapping, PRD/BRD, user stories, or specs) into the existing Knitto frontend boilerplate (`knitto-react-template`), one feature at a time. Requirement docs are the inventory of what must exist — elements, labels, states, messages, rules, data — while the boilerplate plus `@knittotextile/react-ui` are the source of truth for behaviour, navigation, layout and interaction. Use ONLY for the Knitto React boilerplate (product shell `/` login + `/admin/*`, four-section sidebar, `@knittotextile/react-ui`, shared dummy session); do NOT use for generic React/frontend projects outside this boilerplate. Use when the user says "port fitur", "lanjut fitur berikutnya", "sesuaikan ke boilerplate", "kerjakan halaman X dari requirement/mapping", or points at requirement docs and a feature to build. Not for producing requirements or mapping (use delphi-product-mapping), and not for designing in a canvas tool.
disable-model-invocation: true
---

# Product Mapping → Knitto FE

Implement one feature at a time from requirement documents into the existing internal web frontend boilerplate. The requirement docs say **what must exist**; the boilerplate + `@knittotextile/react-ui` decide **how it looks, moves, and is built**. Never reproduce the legacy desktop UI structure (Delphi or any other source) in the browser.

## Batasan eksplisit

Skill ini **hanya** berlaku untuk boilerplate frontend Knitto (`knitto-react-template`): shell produk `/` (login) + `/admin/*`, sidebar empat section, `@knittotextile/react-ui`, RTK Query, dan session dummy bersama. Jika repo target bukan boilerplate tersebut (mis. aplikasi React umum, project lain, atau stack berbeda), **jangan terapkan skill ini** — berhenti dan tanyakan dulu ke pengguna.

Jangan pakai skill ini untuk:
- project React/frontend umum di luar boilerplate Knitto;
- membuat requirement atau product mapping — itu tugas `delphi-product-mapping`;
- mendesain di canvas tool (Figma/pen.dev);
- menyalin ulang UI Delphi/desktop apa adanya ke browser.

Ketentuan boilerplate (shell produk, sidebar empat section, komponen `@knittotextile/react-ui`, pola halaman, session dummy) bersifat wajib dan mengalahkan kebiasaan project lain.

## Requirement root

Resolve the root **once** at session start and use it everywhere below:

1. The folder the user points to (e.g. `product-mapping/output/`).
2. `product-mapping/output/` — output of `delphi-product-mapping`.
3. `docs/migration/` — older mapping layout, still valid when it is the only one.
4. `docs/requirements/` — plain requirement docs.

Never move, copy or merge them. If more than one exists and the user did not name one, ask which is the source of record. The requirement root is **read-only** in every layout (rule 1).

Requirement inputs may vary: mapping-output structure (`forms/*.md`, `semantik-ui-mapping.md`, `access-matrix.md`, `feature-map.md`, `open-questions.md`) or ordinary requirement docs (PRD/BRD, US/PB, screen specs, API spec). Read what exists, extract the same inventory (elements, labels, types, states, messages, rules, data columns, roles/session, navigation targets, open questions), and note missing pieces in the feature doc / decision ledger rather than inventing them.

## Navigation, layout and UI follow the boilerplate

Legacy apps (especially desktop apps) often express navigation and layout very differently: a hub page crowded with buttons to every other screen, modal vs non-modal windows, fixed pixel panels, absolute positions, tab order, desktop fonts. **None of that is a requirement.**

- Requirement docs define **capabilities and elements** — which screen/feature, which fields, actions, states, messages, validations, roles, data. They do not dictate placement.
- The boilerplate decides **where each capability lives and how it moves**: sidebar navigation, route layout, page/panel arrangement, modal/dropdown/toggle vs page, table/form pattern.
- A legacy hub page whose buttons only open other screens becomes **sidebar entries grouped by feature area**; the page keeps only actions bound to its own data/selection. A long master-data flow (list + CRUD form + history) becomes a sidebar group with boilerplate list/detail/form/history pages — not a replica of the legacy hub.
- Every required capability/element must still exist somewhere in the product experience (page, sidebar entry, dropdown, modal). Record where it landed in the feature doc; moving an opener to the sidebar is not dropping it.
- Never copy legacy geometry, UI toolkit widgets, panel order, or navigation chrome. Copy the **boilerplate's closest existing page/template** instead.

## The division of labour

| Source | Decides | Never decides |
|---|---|---|
| Requirement root | **what exists**: inputs, buttons, choices, lists, messages, states, rules, data | layout, spacing, navigation placement, component choice, interaction pattern |
| Boilerplate repo | **how it works**: components, navigation/sidebar, page patterns, form handling, feedback, data fetching, layout *within the shell decisions below* | whether an element/capability should exist; product routing, dummy session, one-screen fit |
| `@knittotextile/react-ui` + local `src/components/ui/**` | **the rendering vocabulary**: available components and props | meaning |

**Product shell decisions override boilerplate demo defaults.** The boilerplate ships demo routes, stacked full-height pages, and demo login variants. The product keeps none of those: routing is `/` for login and `/admin/*` for content, login context is the shared dummy session, and every page fits one screen. Inside those constraints layout arrangement is free — columns, areas and grouping follow task flow. The component vocabulary is not free: compose only from `@knittotextile/react-ui` and existing local components; never add a component or fall back to a native control to make a layout work.

## Hard rules

1. **The requirement root is read-only.** Never edit it. Decisions live in `web/docs/features/<slug>.md` (per feature) and the cross-feature ledger in `product-mapping/porting-decisions/` (or the project's configured ledger folder; see `references/decision-ledger.md`).
2. **The boilerplate wins on rendering and interaction** — components, navigation, page pattern, form handling, feedback. Exceptions are the confirmed product shell decisions in rules 8–10, which override boilerplate demo defaults.
3. **Never use a native control where the library has one.** `@knittotextile/react-ui` + local components first; ESLint enforces `<select>` and `<table>`. **Single choice:** when a field has more than 2 options, use lib `Select`; use `RadioGroup`/`Radio` only for 2 options or fewer.
4. **Elements are mandatory, placement/layout is not.** Every required element/capability must exist in the product experience; where and how it is laid out (page, sidebar, dropdown, modal, panel) follows the boilerplate. Never silently drop an element because the legacy screen arranged it differently.
5. **Verbatim means verbatim.** Labels and messages come from the requirement docs character for character, including typos and raw field names, unless the requirement explicitly says otherwise.
6. **Read the repo before writing.** Find the closest existing page/template and follow it. Guessing the house style is the single most expensive mistake in this workflow.
7. **Stop and report after each feature.** Do not chain features without the user's go-ahead.
8. **Clean product routing.** `/` is the login page and nothing else; all product content lives under `/admin/*`. Never register boilerplate demo routes (`web/src/pages/example/**`, template login variants) in the product app — they are pattern sources to copy, not pages to ship. Unknown paths redirect to `/`. The sidebar is the product navigation; **use only four sections in this order: `Dashboard`, `Master`, `Report`, `Lain-lain`** (do not create a section per requirement area). **Sidebar menu inventory comes from the features/action buttons actually visible on the main page(s) of the legacy app — never from every row of `feature-map.md`** (that file is a mapping work queue, not a navigation list). **Menu labels use the captions visible in the legacy project verbatim** (the button/label/page caption on the main page — e.g. `Tambah katalog`, `Master Kategori Berat`, `Data Yang Belum Terpasang`, `Preview`, `Report Master`, `Import Data`, `Tambah Harga Pabrik`), never the feature-map `Fitur/Area`, UI-doc name, or source file name. A feature that is opened from inside another feature page (e.g. `Jenis Warna` inside `Warna`, the Master Lelang sub-masters inside `Master Lelang`, history/add/detail inside their master) stays inside that parent feature, not a separate sidebar entry. Inside a section, keep **one sidebar entry per feature/entity page** (e.g. `Master Satuan Jual`) — never separate sidebar entries for add/edit/detail/history of the same feature. Those related screens are actions inside the feature page: add/edit form in the left panel and master data in the right panel (`template-master-and-detail`), and history behind a toggle button opening a drawer/modal or redirecting to a history page (`template-master-and-detail/history.tsx`); use nested routes under that one menu (`url` ending `/*`) when needed. A contextual route that is only reached from an in-page action (e.g. `Update Warna ke Semua Data` from edit mode) may exist as a route without a sidebar entry. **Operational data pages** where legacy opens a top add/edit card/panel as a mode (e.g. Data Kain) use a lib `Modal` popup opened by the action button instead — never show an add/edit form card on first load. If a requirement labels those same fields (`Group Kain`, `Jenis Kain`, `Pilihan`) as "Filter"/"panel filter", treat them as the add/edit form fields only: render them inside the modal, never as an always-visible filter card/row; main-table filtering uses `KnittoTable` header filters (and disable/hide the recorded column filters for roles that cannot filter). A feature page not yet built keeps its single sidebar entry and route rendered as the not-ported placeholder (queue status stays `belum`). Openers to other screens belong in that sidebar, not in an on-page button wall; actions tied to the current page's data stay on the page.
9. **Login/session-context logic runs on the boilerplate session fixture.** Anything derived from login/session — user display name, access level/role, branch/tenant/unit — is read through the boilerplate session contract (`useSessionUser()` backed by `src/lib/session/user-session.ts`), never hardcoded inside a feature. Populate/adjust the shared dummy session fixtures to cover the roles/branches/context values recorded in the requirement docs; with no stored session the boilerplate default user applies so gated logic still runs. Do not invent roles not in the requirement docs/access matrix. Record which dummy user exercised each gated state in the feature doc.
10. **One screen, no page scroll.** A feature page fits the viewport below the app header on desktop: full-height flex/grid root with `min-h-0`, panels sharing the height, tables scrolling inside their own panels. Page scroll only below `lg` or when content truly cannot fit — record that as a deviation. Arrangement inside the viewport is creative freedom; components are not (see `references/boilerplate-patterns.md` → Sizing & density). **Action placement:** place each action in the panel whose data it belongs to and requires selection from — an action needing a parent row stays in the parent table's panel (`Tambah`, `Edit`, `Hapus`, `Tambah Harga`, `Tambah Harga Pabrik`, `Tambah Warna`, `Tambah Aksesoris`, `Export Data` on `Data kain` when that is the related parent data); an action that operates on or displays a child table stays in that child panel (`Hapus Harga` + `Export Harga` on `Data Harga`, `Edit/Hapus Warna` on `Warna`, aksesoris row actions on `Data Aksesoris`, `Tampilkan Stok` on `Saldo Stok`). Do not dump all actions in a top toolbar/filter card or in the wrong panel. **Action grouping is space-aware:** allow up to **2 action buttons/toggles** inline when the panel header/toolbar has enough room without wrapping or overflowing; if there are more actions or the space is tight, keep only the inline buttons that fit (≤2) and put the remaining action choices in one lib `Dropdown` menu (trigger `Aksi`). Do not use a blind “more than 2 → dropdown” rule regardless of width — inspect the actual space; collapse when it does not fit. Modal footers keep standard cancel + primary. Openers to other screens are sidebar navigation (rule 8), so a page keeps only actions bound to its own data. **All buttons and toggles use rounded corners** (lib `Button rounded` prop; rounded selection controls). Density is part of fit: compact filter strip/filter row only for genuinely independent main-view filters (never as a separate add/edit card; form fields stay in the modal, list filtering may use `KnittoTable` header filters), compact heights allowed on dense pages (body rows ~24px, header ~26px, compact 28px/`h-7` buttons and filter controls, 12px button labels), hairline `border-black-20` cards, symmetric equal-track panel grids where several panels share the screen (see `references/boilerplate-patterns.md` → Sizing & density). Every button's composition — text, glyph, or icon+text — is centered and proportional at its final size, verified by measurement, not by reading classes (see `references/verification.md`). Do not repeat the layout header's title/user as an in-page strip — the shell header renders both; keep any remaining always-visible header-band element in a persistent strip — except documentation-code links (e.g. `KN UI …`), which are rendered with the local `KNUI` component at the very bottom of the page, hidden by default and toggled with F9 when that local component exists in the boilerplate.
11. **Queue stays current.** Every finished feature updates its row in `web/docs/features/_queue.md` (`belum` → `draft` → `terverifikasi`) in the same change. That queue is the only progress artefact — statuses only, no per-task checkboxes, no separate task files.
12. **Cross-feature decisions go to the ledger folder, once.** Anything that would otherwise be re-litigated per feature — screen scope (`port` / `port sebagian` / `drop`), bug policy (`reproduce` / `fix`), assumptions from unresolved questions, session semantics, navigation relocation policy — is written to the ledger folder (`product-mapping/porting-decisions/`, one file per batch) before the feature is built. Per-feature choices stay in that feature's doc. Never answer the same cross-feature question twice in two different feature docs.

## Before writing any feature

Read these, in this order, and stop when the questions for this feature are answered:

1. `web/AGENTS.md` — toolchain, commands, and which rule files to read.
2. `web/docs/rules/react-ui.md` — which components exist in the library, and which local components are still local.
3. `web/docs/rules/feature-pages.md` — the folder shape for a feature.
4. `web/docs/features/_queue.md` — where this feature sits in the build queue — and, when the feature depends on who is logged in, `web/src/lib/session/user-session.ts` and `useSessionUser()`.
5. **The ledger for this batch** — `product-mapping/porting-decisions/` in this repo. Scope, bug policy, assumptions, navigation/session semantics are decided there, not in the feature doc.
6. **The closest existing page.** Built pages under `web/src/pages/app/**` first; then login work → `web/src/pages/login/login-master-product.tsx` (mounted at `/`), list + form work → `web/src/pages/example/templates/template-master-and-detail/` (a pattern source, never routed). This is the pattern to copy, and it outranks any general advice here.
7. `web/src/components/ui/**` — the local components that are not in the library yet.

Only then read the feature's requirement docs (e.g. `forms/*.md`, `semantik-ui-mapping.md`, PRD/user story).

## The port procedure

### 1. Extract the element inventory

From the requirement docs, list every element: id, verbatim label, semantic type, allowed states, verbatim messages, and the data columns/rules it needs. This is the checklist the port must satisfy. Place requirement-side navigation targets into the plan too (which target becomes a sidebar route, which action stays on the page).

### 2. Classify the feature

Pick the boilerplate pattern that matches the feature's shape, not the legacy form's shape:

| Feature shape | Boilerplate pattern |
|---|---|
| entry / auth | `web/src/pages/login/login-master-product.tsx` at `/` — centred card, `InputwithLabel`, `InputWithSuffix`, `Select`, full-width `Button`, `useToast` for failure, dummy-session store + navigate to `/admin/*` on success |
| list + detail, master/detail | `template-master-and-detail` — `management-master-and-detail` grid, `Card` + `CardContent` sidebar form, `KnittoTable` + `Pagination` |
| master with inline CRUD | same grid, form in the sidebar, table in the main area |
| data-table page with add/edit mode (no persistent form) | table panels + filter/action toolbar; `Tambah`/`Edit` opens a lib `Modal` popup form (not an always-visible card); `Kembali`/cancel closes it |
| read-only history | `template-master-and-detail/history.tsx` — table plus filters, no write actions |
| report with export | table plus `exportDataToExcel` from `web/src/lib/utils/utils` |
| picker / modal | `Modal` + `Modal.Backdrop` + `Modal.Container`, `useOverlayState` |

If a feature fits no pattern, say so and propose one before writing code. If a legacy flow is a hub page with opener buttons, do not create a hub pattern: dissolve openers into the sidebar and keep data-bound actions on the page.

### 3. Map elements to components and placements

For each inventory element, choose the component the boilerplate would use and where it lives (page panel, sidebar entry, dropdown item, modal). Record both in the feature doc. Where the requirement says "single choice": **more than 2 options → `Select`; 2 options or fewer → `RadioGroup`/`Radio`**. Where it says "list", it decides `KnittoTable`. Related add/edit/detail/history screens of one feature are actions inside that feature's single sidebar entry, not extra sidebar entries. Requirement geometry/modal-vs-page choices are hints at most; the boilerplate wins.

### 4. Build the feature

Follow the folder shape from `feature-pages.md`. Data access goes through RTK Query; with no backend in scope, use a mock or a local hook and say which. Register the route under `/admin/*` in `web/src/pages/app/index.tsx` (sidebar entry and route side by side, menu label verbatim). Login/session context comes from `useSessionUser()`, never from a feature-local constant. Arrange panels creatively to fit one screen (rule 10) using only existing components.

### 5. Verify

Run `pnpm lint`, `npx tsc --noEmit`, `pnpm build`. Then open the page at its `/admin/*` route and confirm the element inventory is satisfied — every element present (including those relocated into sidebar/dropdown/modal per the feature doc), every verbatim message reachable, session/role-gated states reached with the relevant dummy user, and no page scroll at desktop size (tables may scroll inside their panels). Update the feature's row in `web/docs/features/_queue.md` in the same change.

## Feature doc

One short file per built feature in `web/docs/features/<slug>.md`, plus the queue row update (rule 11):

```
# <feature>
Source: <requirement root>/forms/<file>.md · semantik: ### <section> (or: <PRD/spec section>)
Route: /admin/<...>
Pattern: <which boilerplate page was copied>
Session: dummy user(s) exercised — <username · level · branch>, or —
Layout: one-screen arrangement <sketch>; page scroll: none (desktop)

## Element inventory → component
| id | verbatim label | type | component used | placement (page/sidebar/modal/dropdown) |

## Navigation adaptation
- <legacy opener/hub/modals vs what the boilerplate uses (sidebar, page, dropdown, modal)>

## Decisions
- <what the boilerplate decided that the requirement docs left open>

## Deviations
- <element present in the requirement docs but not built, with the reason>

## Verified
- lint / tsc / build / manual check
```

## What not to do

- Do not build a canvas design first. The component library is code; the design step adds a translation layer that loses fidelity.
- Do not copy pixel geometry, panel order, fonts or colours from a legacy source (`.dfm` or any desktop UI).
- Do not replicate legacy navigation (hub page button walls, desktop window/modal structure) when the boilerplate has sidebar/page/dropdown patterns.
- Do not create a new local component when the library has one.
- Do not write a second feedback pattern when the repo already uses toast.
- Do not port many screens in one pass. One feature, one review.
- Do not register boilerplate demo routes in the product app, and do not leave old prefixes (`/app/*`, `/example/*`, template logins) reachable.
- Do not hardcode a user, role or branch inside a feature — login context comes from the shared dummy session.
- Do not stack full-height panels until the page scrolls. Arrange panels creatively inside the viewport, with existing components only.
- Do not track progress anywhere except `web/docs/features/_queue.md` and the feature doc. No checkbox task files.

## References

- `references/boilerplate-patterns.md` — boilerplate patterns, routing/sidebar grouping, components (including single-choice >2 options → `Select`), master/detail/history actions, layout, utilities, session
- `references/element-inventory.md` — requirement-to-checklist extraction and verification
- `references/data-contract.md` — view models, enums, fixtures
- `references/decision-ledger.md` — scope, bug policy, assumptions, session semantics
- `references/verification.md` — commands and manual checks
