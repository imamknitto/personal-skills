# Element inventory

How to turn requirement documents into a checklist, and where to stop reading.

## What to take

From the requirement docs (for mapping output: `semantik-ui-mapping.md` and the matching `forms/*.md`; for other inputs: PRD/BRD, user stories, screen specs), per screen take:

| Item | Becomes |
|---|---|
| element id | the checklist row identifier |
| verbatim label | the literal label to render |
| semantic type | what kind of control/capability is needed |
| validation & messages | which verbatim messages must be reachable |
| data display columns | the data inventory the screen must show |
| state rules | which states/modes/roles must be handled |

Plus, from the prose/rules, the state rules that change what a user can do — including session-driven state: wherever behaviour depends on who is logged in (user name shown, access level/role hiding or disabling controls, branch/unit titling or scoping a list), that context is part of the inventory even when no row names it as an element.

Also inventory **navigation targets**: every action that opens another screen or history view. They are capabilities that must exist, but their placement follows the boilerplate (sidebar vs page action), not the legacy screen.

## What not to take

- Absolute positions, sizes, fonts, colours — implementation detail of one desktop toolkit.
- Panel and fieldset structure — the web pattern decides grouping.
- Tab order — web tab order follows DOM order, which follows the layout you build.
- Control types as literal names — "radio group" in the requirement means "one choice out of several"; the boilerplate decides the component: more than 2 options → `Select`, 2 options or fewer → `RadioGroup`/`Radio`.
- Legacy navigation arrangement — a hub page with buttons to other screens, modal vs non-modal choices, desktop window behavior. These become sidebar entries/routes or boilerplate page/modal patterns as appropriate; record where each target landed.

## Why the legacy source is still worth opening

Not for geometry or navigation. For two reasons only, when the legacy source is reachable and the requirement docs are ambiguous:

1. **Catching what the requirement summarised.** A line that says "six choices" may hide whether it was a dropdown or a radio group; if that distinction affects the web decision, check the source.
2. **Confirming an element exists.** When a line is ambiguous about whether something is a button or a label, the source settles it.

The requirement root is the default and primary input. If the legacy source and the requirement docs disagree, the requirement docs win — they are the reviewed artefact — and the disagreement becomes a note in the feature doc.

## Checklist shape

One row per element, filled in as you build:

| id | verbatim label | type | component used | placement (page/sidebar/modal/dropdown) | state handled | done |
|---|---|---|---|---|---|---|
| `user-name` | `User Name` | input teks | `InputwithLabel` | page | — | ✓ |
| `branch-choice` | e.g. branch label | pilihan tunggal | `Select` | page (login) | default from requirement | ✓ |
| `submit` | e.g. `Masuk` | aksi | `Button` | page | toast on failure | ✓ |
| `open-history` | e.g. `History` | navigasi | sidebar entry | sidebar | route under `/admin/*` | ✓ |

An element is done when it renders, carries its verbatim label, reaches every state the requirement records for it, sits on its `/admin/*` route (or the designated sidebar/modal/dropdown placement), and is visible without page scroll at desktop size (scrolling inside its table or panel does not count against it).

## Session-driven states

Session-derived values (role/level, branch/unit, employee name, etc.) come from the shared dummy session contract in the boilerplate (`src/lib/session/user-session.ts`, read via `useSessionUser()`) until a backend exists. The values/dummy users are defined from the requirement docs and recorded in the decision ledger's session semantics. Consequences for the checklist:

- a role/level-gated element (hidden or disabled for a role) is done only when it was actually reached under the dummy user with that role/level (record which dummy users were exercised in the feature doc);
- a branch/unit-derived label or scope is verified under the branch/unit chosen at login/session;
- with no stored session the boilerplate default user applies — that fallback is what makes direct `/admin/*` links work in development, not a reason to skip role checks;
- record the dummy user(s) exercised in the feature doc's Session line.

## Reporting the inventory in the feature doc

Keep the table in the doc, not only in the chat. It is the artefact that proves nothing was dropped, and it is what a reviewer checks against the requirement docs. The same change updates the feature's status row in `web/docs/features/_queue.md` — that queue (statuses only: `belum` / `draft` / `terverifikasi`) is the progress record; do not add per-task checkboxes or a second tracking file.

## Elements with no boilerplate equivalent

If an element's type has no component in the library or the local set, say so before building. Options, in order:

1. Compose it from existing components.
2. Add a local component under `src/components/ui/`, following the existing local components' shape.
3. Record it as a deviation with the reason.

Never fall back to a native control, and never silently drop the element.
