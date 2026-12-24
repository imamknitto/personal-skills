---
name: product-mapping-to-web-frontend
description: Port the output of a product mapping (the `product-mapping/output/` docs produced by delphi-to-product-mapping) into an existing web frontend boilerplate, one feature at a time. Treats the mapping as an inventory of elements (what must exist) and the boilerplate plus its component library as the source of truth for behaviour, layout and interaction (how it must work). Use when the user says "port fitur", "lanjut fitur berikutnya", "sesuaikan ke boilerplate", "kerjakan halaman X dari mapping", or points at a mapping output folder and a feature to build. Not for producing the mapping (use delphi-to-product-mapping) and not for designing in a canvas tool.
disable-model-invocation: true
---

# Product Mapping → Web Frontend Port

Ports one feature at a time from the mapping output folder into a real frontend repo.

## Mapping root

The mapping skill writes to `product-mapping/output/`. Resolve the root **once** at the
start of a session and use it everywhere below:

1. `product-mapping/output/` — the current convention, produced by
   `delphi-to-product-mapping`.
2. `docs/migration/` — the older layout, still valid for projects mapped before the
   rename. Use it only when the first path does not exist.

Never move, copy or merge the two. If both exist, stop and ask which one is the mapping
of record before reading either. The mapping root is read-only in both layouts (rule 1).

## The division of labour

| Source | Decides | Never decides |
|---|---|---|
| The mapping root (`product-mapping/output/`) | **what exists**: which inputs, buttons, choices, lists, messages, states | layout, spacing, component choice, interaction pattern |
| The boilerplate repo | **how it works**: components, form handling, feedback, data fetching, and layout *within the product shell decisions below* | whether an element should exist; the product's routing, dummy session, or one-screen fit |
| The component library | **the rendering vocabulary**: available components and their props | meaning |

This is the whole point. The mapping answers "does this screen need a branch selector?"; the boilerplate answers "it is a `Select`, here is how `Select` is used here". Copying legacy desktop geometry into the web produces a desktop app rendered in a browser, which is a failed port even when every element is present.

**Never copy from the legacy source (`.dfm` / `.pas`):** absolute coordinates, pixel sizes, desktop fonts, panel colours, tab order. Those describe one implementation of the elements, not the elements themselves. The mapping root is normally the only input; if the legacy source is still reachable and a mapping line is ambiguous about whether something is a button or a label, read it only to settle that — never as a second source of truth, and never when the mapping already records the answer.

**Product shell decisions override boilerplate demo defaults.** The boilerplate ships demo routes, stacked full-height pages, and no carried login context. The product keeps none of those: routing is `/` for login and `/admin/*` for content, login context is the shared dummy session, and every page fits one screen. Within those constraints the layout arrangement is free — be creative with columns, areas and grouping by task flow. The component vocabulary is not free: compose only from `@knittotextile/react-ui` and the existing local components; never add a component (or fall back to a native control) to make a layout work.

## Hard rules

1. **The mapping root is read-only.** Never edit it. Decisions live in `web/docs/features/<slug>.md` (per feature) and the cross-feature ledger in `product-mapping/porting-decisions/` (see `references/decision-ledger.md`).
2. **The boilerplate wins on rendering** — components, form handling, feedback. Exceptions are the confirmed product shell decisions in rules 8–10, which override boilerplate demo defaults.
3. **Never use a native control where the library has one.** The repo's ESLint enforces `<select>` and `<table>`; the same spirit applies to every control.
4. **Elements are mandatory, layout is not.** Every element in the mapping must exist. Its position, size, and component are the boilerplate's decision.
5. **Verbatim means verbatim.** Labels and messages come from the mapping character for character, including typos and raw field names.
6. **Read the repo before writing.** Find the closest existing page and follow it. Guessing the house style is the single most expensive mistake in this workflow.
7. **Stop and report after each feature.** Do not chain features without the user's go-ahead.
8. **Clean product routing.** `/` is the login page and nothing else; all ported content lives under `/admin/*`. Never register boilerplate demo routes (`web/src/pages/example/**`, the template login variants) in the product app — they are pattern sources to copy, not pages to ship. Unknown paths redirect to `/`. The sidebar is the product navigation, grouped by the mapping root's `feature-map.md` area with page-title labels verbatim; a screen not yet ported keeps its sidebar entry and route rendered as the not-ported placeholder (its queue status stays `belum`). Openers to other screens belong in that sidebar, not in an on-page button wall; actions tied to the current page's data stay on the page.
9. **Login-context logic runs on dummy data.** Anything the mapping derives from login — employee name, access level (`PURCHASING` / `SUPERVISOR` / default), login branch — is read through `useSessionUser()` backed by the shared dummy directory in `web/src/lib/session/user-session.ts`. Never hardcode a role, branch or user inside a feature. With no stored session, the default dummy user applies so the logic still runs. Record which dummy user exercised level/branch-gated states in the feature doc.
10. **One screen, no page scroll.** A feature page fits the viewport below the app header on desktop: full-height flex/grid root with `min-h-0`, panels sharing the height, tables scrolling inside their own panels. Page scroll only below `lg` or when content truly cannot fit — record that as a deviation. Arrangement inside the viewport is creative freedom; components are not (see the shell-decisions note above). Long secondary action lists (page openers, exports) belong in a lib `Dropdown` menu rather than a wall of buttons; row- and mode-tied actions stay visible in their panel. Openers to other screens are sidebar navigation (rule 8), so a page keeps only actions bound to its own data. Density is part of fit: compact filter strip (export/import inside it), shrunk or toggled button groups, `rowHeight="small"` tables, hairline `border-black-20` cards, and symmetric equal-track panel grids where several panels share the screen (see `references/boilerplate-patterns.md` → Sizing & density). Every button's composition — text, glyph, or icon+text — is centered and proportional at its final size, and verified by measurement, not by reading classes (see `references/verification.md`). Do not repeat the layout header's title/user as an in-page strip — the shell header renders both; keep any remaining always-visible header-band element in a persistent strip — except documentation-code links (KN UI …), which are rendered with the local `KNUI` component at the very bottom of the page, hidden by default and toggled with F9.
11. **Queue stays current.** Every finished feature updates its row in `web/docs/features/_queue.md` (`belum` → `draft` → `terverifikasi`) in the same change. That queue is the only progress artefact — statuses only, no per-task checkboxes, no separate task files.
12. **Cross-feature decisions go to the ledger folder, once.** Anything that would otherwise be re-litigated per feature — screen scope (`port` / `port sebagian` / `drop`), bug policy (`reproduce` / `fix`), assumptions from unresolved questions, session semantics — is written to the ledger folder chosen for the project (this repo: `product-mapping/porting-decisions/`, one file per batch) before the feature is built. Per-feature choices stay in that feature's doc. Never answer the same cross-feature question twice in two different feature docs.

## Before writing any feature

Read these, in this order, and stop when the questions for this feature are answered:

1. `web/AGENTS.md` — toolchain, commands, and which rule files to read.
2. `web/docs/rules/react-ui.md` — which components exist in the library, and which local components are still local.
3. `web/docs/rules/feature-pages.md` — the folder shape for a feature.
4. `web/docs/features/_queue.md` — where this feature sits in the build queue — and, when the feature depends on who is logged in, `web/src/lib/session/user-session.ts`.
5. **The ledger for this batch** — `product-mapping/porting-decisions/` in this repo, e.g. `00-pilot.md` and `01-b2-master-kain.md`. Scope, bug policy, assumptions and session semantics are decided there, not in the feature doc.
6. **The closest existing page.** Ported pages under `web/src/pages/app/**` first; then login work → `web/src/pages/login/login-master-product.tsx` (mounted at `/`), list + form work → `web/src/pages/example/templates/template-master-and-detail/` (a pattern source, never routed). This is the pattern to copy, and it outranks any general advice here.
7. `web/src/components/ui/**` — the local components that are not in the library yet.

Only then read the feature's `forms/*.md` in the mapping root and its section in `semantik-ui-mapping.md`.

## The port procedure

### 1. Extract the element inventory

From `semantik-ui-mapping.md`, list every element: id, verbatim label, semantic type, allowed states, verbatim messages. This is the checklist the port must satisfy. Nothing more.

### 2. Classify the feature

Pick the boilerplate pattern that matches the feature's shape, not the legacy form's shape:

| Feature shape | Boilerplate pattern |
|---|---|
| entry / auth | `web/src/pages/login/login-master-product.tsx` at `/` — centred card, `InputwithLabel`, `InputWithSuffix`, `Select`, full-width `Button`, `useToast` for failure, dummy-session store + navigate to `/admin/*` on success |
| list + detail, master/detail | `template-master-and-detail` — `management-master-and-detail` grid, `Card` + `CardContent` sidebar form, `KnittoTable` + `Pagination` |
| master with inline CRUD | same grid, form in the sidebar, table in the main area |
| read-only history | `template-master-and-detail/history.tsx` — table plus filters, no write actions |
| report with export | table plus `exportDataToExcel` from `web/src/lib/utils/utils` |
| picker / modal | `Modal` + `Modal.Backdrop` + `Modal.Container`, `useOverlayState` |

If a feature fits no pattern, say so and propose one before writing code.

### 3. Map elements to components

For each inventory element, choose the component the boilerplate would use. Record it in the feature doc. Where the mapping says "single choice", the boilerplate decides `Select` or `RadioGroup`; where it says "list", it decides `KnittoTable`.

### 4. Build the feature

Follow the folder shape from `feature-pages.md`. Data access goes through RTK Query; with no backend in scope, use a mock or a local hook and say which. Register the route under `/admin/*` in `web/src/pages/app/index.tsx` (sidebar entry and route side by side, menu label verbatim). Login context comes from `useSessionUser()`, never from a feature-local constant. Arrange the panels creatively to fit one screen (rule 10) using only existing components.

### 5. Verify

Run `pnpm lint`, `npx tsc --noEmit`, `pnpm build`. Then open the page at its `/admin/*` route and confirm the element inventory is satisfied — every element present, every verbatim message reachable, level/branch-gated states reached with the relevant dummy user, and no page scroll at desktop size (tables may scroll inside their panels). Update the feature's row in `web/docs/features/_queue.md` in the same change.

## Feature doc

One short file per ported feature in `web/docs/features/<slug>.md`, plus the queue row update (rule 11):

```
# <feature>
Source: <mapping root>/forms/<file>.md · semantik: ### <screen>
Route: /admin/<...>
Pattern: <which boilerplate page was copied>
Session: dummy user(s) exercised — <username · level · branch>, or —
Layout: one-screen arrangement <sketch>; page scroll: none (desktop)

## Element inventory → component
| id | verbatim label | type | component used |

## Decisions
- <what the boilerplate decided that the mapping left open>

## Deviations
- <element present in the mapping but not built, with the reason>

## Verified
- lint / tsc / build / manual check
```

## What not to do

- Do not build a canvas design first. The component library is code; the design step adds a translation layer that loses fidelity.
- Do not copy pixel geometry from the legacy source (`.dfm`).
- Do not create a new local component when the library has one.
- Do not write a second feedback pattern when the repo already uses toast.
- Do not port 55 screens in one pass. One feature, one review.
- Do not register boilerplate demo routes in the product app, and do not leave old prefixes (`/app/*`, `/example/*`, template logins) reachable.
- Do not hardcode a user, role or branch inside a feature — login context comes from the shared dummy session.
- Do not stack full-height panels until the page scrolls. Arrange panels creatively inside the viewport, with existing components only.
- Do not track progress anywhere except `web/docs/features/_queue.md` and the feature doc. No checkbox task files.
