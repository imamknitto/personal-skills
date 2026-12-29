# Decision ledger

The one place where a human decision overrides or fills gaps in the requirement docs. Without it, every feature re-litigates the same questions.

## Why it exists

The requirement root records what the old application does or what the product asks for. It does not record every decision about what the web application should do. Those are different questions, and the gap is where ports stall. The ledger closes the gap once, in writing, before features are built.

## Format

One file per batch, in the project's ledger folder — a **sibling of the requirement root**, so input and decisions stay apart: the requirement root (e.g. `product-mapping/output/`) holds the requirement facts, while `product-mapping/porting-decisions/` holds what the web will do. Keep one folder for all batches; do not scatter ledger files into `web/docs/features/`, which holds per-feature artefacts only. Example file names: `00-pilot.md`, `01-batch-2.md`. Create the folder on the first cross-feature decision; per-feature decisions stay in that feature's doc. Five tables, each row traceable to a source line/section in the requirement docs.

### 1. Scope per screen

Derive the row set from the requirement docs' screen/semantic list (for mapping output: sections in `semantik-ui-mapping.md`, or the feature/screen list described in the docs). Not from a count quoted in a report, and not from `feature-map.md` (that is the requirement mapping work queue, not necessarily the build queue).

| Screen | Source section | Decision | Dropped modes | Reason |
|---|---|---|---|---|
| `LOGIN` | `### LOGIN` | port | — | entry screen |
| `Some screen` | `### Some screen` | drop | all | no opener exists anywhere in the requirement docs |

Vocabulary, and nothing else: `port`, `port sebagian`, `drop`.

`drop` is not free — record the capability the web loses. Dropping a screen removes its capability entirely, and that belongs in the row so nobody rediscovers it at feature thirty.

### 2. Bug policy

Pull every finding from the requirement docs / feature docs' findings (for mapping output: `progress.md` if present). Two outcomes only:

| Finding | Source | Policy | Reason |
|---|---|---|---|
| `Export Data` shifts values one column off their headers | requirement finding | reproduce | export still works; changing it hides a real bug from comparison |
| `Edit` in a form adds a row instead of overwriting | requirement finding | fix | the flow is unusable as-is |

`fix` is reserved for findings that block a flow. Everything else is `reproduce`, because a faithful port is the only way to compare old and new side by side.

### 3. Assumptions

Every unresolved question from the requirement docs' open questions (e.g. `open-questions.md`) becomes exactly one row. Never leave a question unanswered here, and never answer it in the requirement root.

| ID | Question (source) | Assumption | Impact |
|---|---|---|---|
| `ASUMSI-01` | how does a user log out? no control found | session ends by closing the tab | no logout UI is built |

Rules: prefix `ASUMSI-` so they are greppable; state the assumption as a fact the mock implements, not as a maybe; implement it in the mock so it surfaces in the UI instead of hiding in a doc; when it proves wrong, update the row, never delete it.

Triage the open questions before writing rows: already answered inline, moot because the screen was dropped, internal to the legacy system with no web effect, and genuinely open. Only the last category produces rows.

### 4. Session semantics

Login/session context is not decoration — it changes behaviour per screen. Record here the session dimensions coming from the requirement docs, whatever they are for this product (role/level, branch/tenant/unit, user display name, etc.).

| Concept | Values | Where it changes behaviour |
|---|---|---|
| role | roles listed in the requirement docs / access matrix | gated controls per requirement docs |
| branch / unit | values listed in the requirement docs | titles/scopes per requirement docs |

If `access-matrix.md` (or the requirement docs' permission section) is thin, say so and gate only what it records. Do not invent roles or context values.

Implementation contract (until a backend exists): use the boilerplate's shared dummy session in `web/src/lib/session/user-session.ts` / `useSessionUser()` (see `references/boilerplate-patterns.md` → Session), filling `MOCK_USERS` with dummy users for the values recorded in this table following the boilerplate dummy-credential convention. The login stores the chosen session fields, and features read them through `useSessionUser()`. The rows above are the contract that directory must satisfy — when a row changes, change the directory and the gating together.

### 5. Navigation/placement policy

When the legacy app's navigation/layout differs from the boilerplate (e.g. legacy hub pages full of opener buttons vs the boilerplate sidebar, desktop modal flows vs boilerplate page/modal patterns), record the cross-feature mapping policy here once: sidebar sections are only `Dashboard` / `Master` / `Report` / `Lain-lain`; sidebar menu inventory follows features/action buttons visible on the legacy main page (not every `feature-map.md` row — sub-features stay inside their parent feature); menu labels use the caption visible in the legacy project verbatim (button/label/page caption), not feature-map/UI-doc/file names; one sidebar entry per feature/entity page (add/edit/history are actions inside that page — form left panel + master data right panel, history via toggle/drawer or redirect page, not separate sidebar menus); openers to other feature screens go to the sidebar; page-kept actions are data/selection-bound — each action lives in the panel of its related data (parent data vs child/detail panel; e.g. `Tampilkan Stok` on `Saldo Stok`, `Export Harga` on `Data Harga`, `Export Data` on `Data kain`); action grouping is space-aware with up to 2 inline action toggles when they fit and the rest in a `Dropdown` (`Aksi`); all buttons/toggles rounded; operational data-page add/edit uses a `Modal` popup (no add/edit card on first load) while master CRUD may use form-left/master-right; modal vs page follows the boilerplate pattern. Per-feature relocations are recorded in each feature doc's Navigation adaptation section.

## Approval

Get explicit approval on tables 1 and 2 before building, because they decide the screen count and which bugs ship. Tables 3–5 can be refined later, but every change is an edit to the row, never a silent reinterpretation.
