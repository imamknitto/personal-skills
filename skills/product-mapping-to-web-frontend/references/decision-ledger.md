# Decision ledger

The one place where a human decision overrides the mapping. Without it, every feature re-litigates the same questions.

## Why it exists

The mapping root records what the old application does. It does not record what the web application should do. Those are different questions, and the gap is where ports stall. The ledger closes the gap once, in writing, before features are built.

## Format

One file per batch, in the project's ledger folder — a **sibling of the mapping root**, so input and decisions stay apart: `product-mapping/output/` holds what the old app does, `product-mapping/porting-decisions/` holds what the web will do. This repo's files: `00-pilot.md` for the pilot batch, `01-b2-master-kain.md` for the next one. Create the folder on the first cross-feature decision; per-feature decisions stay in that feature's doc. Four tables, each row traceable to a source line in the mapping root.

> The ledger folder is a **project decision**, recorded in the first ledger file. Keep one
> folder for all batches; do not scatter ledger files into `web/docs/features/`, which
> holds per-feature artefacts only.

### 1. Scope per screen

Derive the row set from `semantik-ui-mapping.md` sections. Not from a count quoted in a report, and not from `feature-map.md` (that is the mapping work queue, not a build queue).

| Screen | Source section | Decision | Dropped modes | Reason |
|---|---|---|---|---|
| `LOGIN` | `### LOGIN` | port | — | entry screen |
| `Data Status kain` | `### Data Status kain` | drop | all | no opener exists anywhere in the source |

Vocabulary, and nothing else: `port`, `port sebagian`, `drop`.

`drop` is not free — record the capability the web loses. Dropping the three status screens removes per-colour fabric status management entirely, and that belongs in the row so nobody rediscovers it at feature thirty.

### 2. Bug policy

Pull every finding from `progress.md`. Two outcomes only:

| Finding | Source | Policy | Reason |
|---|---|---|---|
| `Export Data` shifts values one column off their headers | B1 | reproduce | export still works; changing it hides a real bug from comparison |
| `Edit` in Input Harga adds a row instead of overwriting | B3 | fix | the flow is unusable as-is |

`fix` is reserved for findings that block a flow. Everything else is `reproduce`, because a faithful port is the only way to compare old and new side by side.

### 3. Assumptions

Every unresolved question from `open-questions.md` becomes exactly one row. Never leave a question unanswered here, and never answer it in the mapping.

| ID | Question (source) | Assumption | Impact |
|---|---|---|---|
| `ASUMSI-01` | how does a user log out? no control found | session ends by closing the tab | no logout UI is built |

Rules: prefix `ASUMSI-` so they are greppable; state the assumption as a fact the mock implements, not as a maybe; implement it in the mock so it surfaces in the UI instead of hiding in a doc; when it proves wrong, update the row, never delete it.

Triage the open questions before writing rows: already answered inline, moot because the screen was dropped, internal to the legacy system with no web effect, and genuinely open. Only the last category produces rows.

### 4. Session semantics

Branch and role are not decoration — they change behaviour per screen.

| Concept | Values | Where it changes behaviour |
|---|---|---|
| branch | the six branch names | price writes go to the login branch only; master writes go to all branches |
| role | `PURCHASING`, `SUPERVISOR`, default | `PURCHASING` hides layout spacers; `SUPERVISOR` disables the group/type selectors on first display |

If `access-matrix.md` is thin, say so and gate only what it records. Do not invent roles.

Implemented (until a backend exists) as the shared dummy directory in `web/src/lib/session/user-session.ts`: `admin` (default), `supervisor` and `purchasing`, all with dummy password `admin`; the login stores the chosen session (name, level, `Koneksi` branch) and features read it via `useSessionUser()`. The rows above are the contract that directory must satisfy — when a row changes, change the directory and the gating together.

## Approval

Get explicit approval on tables 1 and 2 before building, because they decide the screen count and which bugs ship. Tables 3 and 4 can be refined later, but every change is an edit to the row, never a silent reinterpretation.
