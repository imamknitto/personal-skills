# Element inventory

How to turn a mapping document into a checklist, and where to stop reading.

## What to take

From the mapping root's `semantik-ui-mapping.md`, per screen, take exactly four things:

| Column | Becomes |
|---|---|
| `ID` | the checklist row identifier |
| `Elemen (label verbatim)` | the literal label to render |
| `Tipe semantik` | what kind of control is needed |
| `Wajib & validasi` | which verbatim messages must be reachable |

Plus, from the prose under the table, the state rules that change what a user can do — including session-driven state: wherever the mapping says behaviour depends on who is logged in (employee name shown, access level hiding or disabling controls, login branch titling or scoping a list), that context is part of the inventory even when no row names it as an element.

From the mapping root's `forms/*.md`, take the `Data yang Ditampilkan` table: it lists the columns each list shows. That is the data inventory.

## What not to take

- Absolute positions, sizes, fonts, colours — implementation detail of one desktop toolkit.
- Panel and fieldset structure — the web pattern decides grouping.
- Tab order — web tab order follows DOM order, which follows the layout you build.
- Control types as literal names — "radio group" in the mapping means "one choice out of several", and the boilerplate decides `Select` or `RadioGroup`.

## Why the legacy source is still worth opening

Not for geometry. For two reasons only:

1. **Catching what the mapping summarised.** A mapping line that says "six branch choices" hides whether it was a dropdown or a radio group; if that distinction affects the web decision, check the source.
2. **Confirming an element exists.** When a mapping line is ambiguous about whether something is a button or a label, the source settles it.

This is optional: it applies only while the legacy source is reachable and only when the mapping does not already settle the question. The mapping root is the default and primary input.

If the legacy source and the mapping disagree, the mapping wins — it is the reviewed artefact — and the disagreement becomes a note in the feature doc.

## Checklist shape

One row per element, filled in as you build:

| id | verbatim label | type | component used | state handled | done |
|---|---|---|---|---|---|
| `user-name` | `User Name` | input teks | `InputwithLabel` | — | ✓ |
| `koneksi-cabang` | `Koneksi ` | pilihan tunggal | `Select` | default `Bandung` | ✓ |
| `masuk` | `Masuk` | aksi | `Button` | toast on failure | ✓ |

An element is done when it renders, carries its verbatim label, reaches every state the mapping records for it, sits on its `/admin/*` route, and is visible without page scroll at desktop size (scrolling inside its table or panel does not count against it).

## Session-driven states

Level, branch and employee name come from the shared dummy session (`src/lib/session/user-session.ts`, read via `useSessionUser()`) until a backend exists. Consequences for the checklist:

- a level-gated element (hidden or disabled for `PURCHASING`/`SUPERVISOR`) is done only when it was actually reached under the dummy user with that level (`supervisor` / `purchasing` / `admin`, password `admin`);
- a branch-derived label or scope (e.g. `Data Harga <Cabang>`) is verified under the branch chosen at login;
- with no stored session the default dummy user applies — that fallback is what makes direct `/admin/*` links work in development, not a reason to skip the level checks;
- record the dummy user(s) exercised in the feature doc's Session line.

## Reporting the inventory in the feature doc

Keep the table in the doc, not only in the chat. It is the artefact that proves nothing was dropped, and it is what a reviewer checks against the mapping. The same change updates the feature's status row in `web/docs/features/_queue.md` — that queue (statuses only: `belum` / `draft` / `terverifikasi`) is the progress record; do not add per-task checkboxes or a second tracking file.

## Elements with no boilerplate equivalent

If an element's type has no component in the library or the local set, say so before building. Options, in order:

1. Compose it from existing components.
2. Add a local component under `src/components/ui/`, following the existing local components' shape.
3. Record it as a deviation with the reason.

Never fall back to a native control, and never silently drop the element.
