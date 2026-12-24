---
name: delphi-to-product-mapping
description: Map a Delphi (VCL/FMX) application for a frontend rebuild - per-feature UI mapping and user flows (controls, visibility/enabled states, validations, messages, navigation, layout modes) so the new web UI logic matches. Triggers when asked to analyze, document, map, break down or migrate a Delphi/Pascal project (.pas, .dfm, .fmx, .dpr) for frontend work.
---

# Delphi to Product Mapping

Goal: a simple, frontend-ready map of the current application: **what the user sees, what they can do, and what the UI logic does** — extracted from the finished Delphi project. Write in product language (fitur, halaman, tombol, field, alur, pesan). Keep it short and practical for frontend developers. Do not write React code. Do not fix or "improve" behavior; record oddities/bugs as findings.

No traceability appendix, no signal coverage tables, no component list, no SQL dumps, no `path:line` evidence in the documents. Read the source to be accurate; the documents only carry what frontend needs.

## Rules
1. Read the actual files (.dfm + .pas) for every feature. `scripts/formmap.py scan` is only an optional helper to list forms; never rely on search snippets alone.
2. Write in product language: "pengguna", "sistem", "halaman Data Kain", "tombol 'Insert'", "field Nama Kain". Do not put component names, handler names, Pascal syntax, SQL, table names or Delphi types in the documents.
3. Copy captions, labels and user messages verbatim (in backticks).
4. Record only what affects the UI and user flow: visible controls, layout modes, enabled/disabled/visible conditions, steps, validations and messages, navigation targets, and unusual behavior. Backend/data details only when they change what the UI shows (e.g. filter, sort, status text).
5. Never copy secrets/credentials anywhere; write `[REDACTED]`.
6. When something cannot be decided from source, add a short question in `open-questions.md`. Never fill gaps with assumptions.
7. Write results to disk after each feature and update `progress.md`.
8. Write documents in Indonesian unless told otherwise.
9. Keep source code and generated documents separate: source lives in `repo/`, docs go to `product-mapping/output/`. Never write docs inside `repo/`. Sole exception: the user explicitly chose docs inside the Delphi root in Phase 0 case 2 — record the warning in `progress.md`.
10. Never read a whole large unit into context. Use the reading strategy in Phase 3 (`formmap.py outline` + targeted slices).
11. Machine artefacts (`formmap.json`, `signals.json`, `ui-queries.json`, `atlas-ui.json`, `ui-doc.md`, `context.md`) live in `product-mapping/output/raw/`. Readable docs stay directly in `product-mapping/output/` — never mix the two.
11a. **Active-feature scope = Knitto Atlas Dokumentasi UI.** Before Phase 2.5, read Dokumentasi UI for the target app via knitto MCP (`search_tools` app `knitto-atlas` → `atlas_search`, `atlas_get_ui_screen`) and record the screen/feature list in `product-mapping/output/raw/ui-doc.md` (see Phase 1). Every form/report from the Delphi project still appears in `feature-map.md`; a feature absent from Dokumentasi UI is marked Status `TIDAK AKTIF` with a note in Notes and is **not documented** (no `forms/<FormName>.md` / `reports/<id>.md`, excluded from `navigation.md` / `access-matrix.md` / batch work). Never mark a feature inactive when the match is ambiguous or Dokumentasi UI is unavailable for the target — put it in `open-questions.md` and keep it as a normal `TODO` until the user confirms.
12. Never full-write an existing global doc (`app-flow.md`, `access-matrix.md`, `navigation.md`, `open-questions.md`, `feature-map.md`, `progress.md`, `semantik-ui-mapping.md`). Update them only by anchored `edit` at the tail or by `formmap.py append`. Run `formmap.py snapshot product-mapping/output` before a batch and `formmap.py verify product-mapping/output` after it; a shrink or a lost `##` section fails verification. When a full file genuinely must be rewritten, back it up first and re-verify line/section counts after.

## Expected Output

All generated documents live under `product-mapping/output/` (see Phase 0 for variants where the Delphi project itself is the cwd). Delphi source stays in `repo/` — never mixed with docs.

```
product-mapping/output/
├── app-flow.md            # big picture: startup, login, main page, how pages open
├── access-matrix.md       # role → what they can see/use
├── navigation.md          # control/label → action → target page → mode (MODAL / NON-MODAL / pindah halaman)
├── feature-map.md         # work queue: batch, priority, status per form/report
├── progress.md            # per-batch status, findings register, low-coverage register, Phase 6 status
├── open-questions.md      # things the source does not settle; never guess
├── semantik-ui-mapping.md # OPTIONAL (Phase 6): per-screen semantics, no visual/web layout decisions
├── forms/
│   └── <FormName>.md      # one doc per form; filename = .dfm object name, never unit filename
├── reports/
│   └── <id>.md            # one doc per report page (.fr3 / embedded report); id from raw/formmap.json
└── raw/                   # machine artefacts only — never mixed with readable docs
    ├── formmap.json       # forms + components + reports inventory (Phase 1 helper)
    ├── signals.json       # user-visible strings/signals inventory (Phase 1 helper)
    ├── context.md         # Batch 0: login/data-module globals + cross-form touchpoints (Phase 2.5)
    └── ui-doc.md          # Dokumentasi UI reference list: screens/features that are active (Phase 1)
```

| File / folder | Function | Created / updated |
|---|---|---|
| `app-flow.md` | Global overview: startup, login, main page, how pages are opened (fitur aktif saja) | Phase 2 skeleton; appended per batch (Phase 3 hybrid rule) |
| `access-matrix.md` | Role → visible/usable features (fitur aktif saja) | Phase 2 skeleton; appended per batch |
| `navigation.md` | Every opener-side navigation row: control → action → target → mode (fitur aktif saja) | Phase 2 skeleton; appended per batch |
| `feature-map.md` | Work queue: all Delphi forms/reports + active flag (`TODO` / `TIDAK AKTIF`), batch, priority, status — never scope | Phase 2.5 (`formmap.py plan`); status updated per feature |
| `progress.md` | Batch log, decision/mode register, findings, low-coverage notes, Phase 6 status row | Updated after every batch (Rule 7) |
| `open-questions.md` | Unsettled items from source — questions only, no invented answers | Appended whenever a gap is found (Rule 6) |
| `forms/<FormName>.md` | Per-form UI map + flows (elements, states, validations, messages, navigation) — only for features active in Dokumentasi UI | Phase 3, one file per active form |
| `reports/<id>.md` | Per-report UI map + flows — only for reports active in Dokumentasi UI | Phase 3, one file per active report (`references/fastreport.md`) |
| `semantik-ui-mapping.md` | Per-screen semantics for the later design-system/canvas step: elements, state rules, interactions, messages, relations, logical grouping/order — no routes, no modal/drawer/page/tab choices, no web component names | Phase 6 only, if the user agrees; status always recorded in `progress.md` |
| `raw/formmap.json`, `raw/signals.json` | Machine-readable reading aids for `plan`/`status`, not deliverables | Phase 1 (`formmap.py scan`) |
| `raw/ui-doc.md` | Reference list of Knitto Atlas Dokumentasi UI screens/features that are active (with screen name/id and short note) | Phase 1 |
| `raw/context.md` | Batch 0 context: session/level/branch globals (writers/readers) and per-form cross-form touchpoints from `xtouch` — evidence register, not a deliverable | Phase 2.5 (Batch 0); appended per batch |

Global docs (`app-flow.md`, `access-matrix.md`, `navigation.md`, `open-questions.md`, `feature-map.md`, `progress.md`, `semantik-ui-mapping.md`) are never full-written once they exist — update by anchored tail `edit` or `formmap.py append` (Rule 12).

## Phase 0 - Repo setup + Preflight
**Entry check (before anything else):** if the invocation has no clear instruction or target — no repo name, no local path, no indication whether the Delphi project is in Knitto Atlas or already on this machine — stop and ask the user once, then wait:
- Cek proyek Delphi di Knitto Atlas (sebutkan nama repo yang dimaksud), atau
- Proyek sudah ada di lokal (di folder ini / path yang user berikan), atau
- Cara lain yang user tentukan.
Never default to Atlas, never clone, and never scan blindly when the source is ambiguous.

**Local detection (before Atlas, in this order):**
1. `<cwd>/repo/` contains a `.dpr`/`.dproj` → `DELPHI_ROOT` = `repo/`, `PROJECT_DIR` = cwd (existing layout). Docs go to `<cwd>/product-mapping/output/`. Continue to the branch check below.
2. `<cwd>` itself contains a `.dpr`/`.dproj` → the user opened the skill directly inside the Delphi project. `DELPHI_ROOT` = cwd. **Do not clone a duplicate.** Ask the user once where the mapping docs should live, and wait for the answer before writing anything (including scan output):
   - `<DELPHI_ROOT>/product-mapping/output/` — inside the Delphi root. Warn: this mixes docs into the source repo and dirties its git status; only do this if the user explicitly chooses it.
   - Sibling mapping folder outside the source (recommended), e.g. `<parent>/<project>-mapping/` with `product-mapping/output/` inside it.
   - A custom path the user specifies.
   Record the chosen location in `progress.md` before Phase 1.
3. Neither case above → Atlas flow below.

**Branch check for an existing local project (cases 1–2):** if it is a git repo, show the active branch and cross-check it against Atlas when Atlas is reachable; if they differ, ask the user which branch is production before proceeding. If it is not a git repo, note "branch tidak terverifikasi" in `progress.md` — never re-clone as a substitute.

**Atlas flow (case 3, or to verify the branch in cases 1–2):** check Knitto Atlas via the knitto MCP (`search_tools` app `knitto-atlas`, then `atlas_list_sources`) for the repo name and its indexed branches.
- If a git URL is known (or derivable from the repo name, e.g. `git@github.com:<org>/<repo>.git`) → clone it into a `repo/` subfolder of `PROJECT_DIR` (e.g. `<project>/repo`), and checkout the branch that matches Atlas. Source stays in `repo/`; all generated docs go to `product-mapping/output/` — never mix them.
- If Atlas indexes **more than one branch** for that repo → list the branches to the user and ask which one to use before checkout. Never pick a branch yourself.
- If a local clone already exists and matches the Atlas branch, reuse it (pull to update) instead of re-cloning.
- If no git URL is available, fall back to reading the code through Atlas MCP tools (slower) and note this limitation in `open-questions.md`.

Then run the preflight report and ask ONCE for what is missing:
- Binary DFMs (must be converted to text first).
- Referenced units/forms not in the repo.
- Which .dpr/.dproj is production if there are several.

Optional safety net: offer once to `git init` inside `product-mapping/output` so an accidental overwrite is recoverable with `git checkout`. Ask once, never assume.

## Phase 1 - Form scan (optional helper)
    python <skill_dir>/scripts/formmap.py scan <delphi_root> -o product-mapping/output
Writes `product-mapping/output/raw/formmap.json` (forms + components + reports) and `product-mapping/output/raw/signals.json`. These are machine artefacts / reading aids, not a checklist — `plan` and `status` read them from `raw/`.

**Dokumentasi UI lookup (active-feature baseline, mandatory):** before Phase 2.5, query Knitto Atlas Dokumentasi UI for the target application/feature area (use the knitto MCP as in Phase 0: `search_tools` app `knitto-atlas` → `atlas_search` across Dokumentasi UI, then `atlas_get_ui_screen` for each screen's balloons/description). Record the result in `product-mapping/output/raw/ui-doc.md`: one row per UI-doc screen (screen name/id + short feature note + how it maps to a Delphi form/report, or `tidak cocok`). Dokumentasi UI lists what is actually used — treat it as the active-feature baseline. If no Dokumentasi UI exists for the target, write `tidak ada Dokumentasi UI untuk proyek ini` in `raw/ui-doc.md`, add one question in `open-questions.md`, and mark nothing `TIDAK AKTIF`.

Helper flow (per form/report, avoids the 50-result cap and long-query 0 hits):
1. `python <skill_dir>/scripts/formmap.py queries product-mapping/output` → writes `raw/ui-queries.json` (short candidate queries per form/report from Caption/title/label/object name). Inspect and adjust any weak query.
2. For each query (or several per feature) call `atlas_search` with `types: ["ui"]`, `limit: 50`, short keyword (1–3 words). Save all returned items (JSON array or `{"items": [...]}`) into `raw/atlas-ui.json` — concatenating multiple result sets is fine; duplicates are removed.
3. `python <skill_dir>/scripts/formmap.py ui-doc-check product-mapping/output --program "<program_name>" --apply` → writes `raw/ui-doc.md` (Dokumentasi UI screen list; screens marked "UI sudah tidak digunakan" are `TIDAK DIPAKAI`) and classifies each feature: `COCOK` (UI ref added to feature-map Notes), `MIRIP` (notes `Cek manual`, stays `TODO`, add to `open-questions.md` until confirmed), `TIDAK KETEMU` (marked `TIDAK AKTIF` + query note, Batch/Priority `-`).
4. Before trusting `TIDAK KETEMU`, retry with another short keyword/synonym for that feature; if still absent, keep it `TIDAK AKTIF`. Do not mark nonaktif from one failed query alone.

## Phase 2 - Global overview (thin skeleton first, appended per batch)
Read `references/delphi-patterns.md` if needed. Write three short global docs as a **skeleton only**, from the project file, the form list and who opens whom:
- `app-flow.md` — big picture: startup, login, main page, how pages are opened.
- `access-matrix.md` — simple table: role → what they can see/use.
- `navigation.md` — simple table: control/label → action → target page → mode.

Do not read handler bodies for this. Whatever the source does not settle yet stays `menyusul` or becomes a line in `open-questions.md`. Role/level visibility claims in particular stay `menyusul` until Batch 0 (Phase 2.5) and the per-form `xtouch` check (Phase 3) provide evidence — never asserted from the skeleton alone.

**Hybrid rule:** after each batch in Phase 3, append what that batch revealed — new navigation rows, new roles, new questions — before starting the next batch. Never rewrite the global docs from scratch at the end, and never postpone them to the end either. Append via `formmap.py append <doc> --header "## ..." --from <fragment.md>` (idempotent: same header replaces, never duplicates) or an anchored tail `edit`; close the batch with `formmap.py verify`.

## Phase 2.5 - Feature map
    python <skill_dir>/scripts/formmap.py plan product-mapping/output
Generates `feature-map.md` as the work queue (batch, priority, status). Read `references/feature-map.md`. Order: login, main page, shared pages, then by area. Every form/report gets a row; only features confirmed active in Dokumentasi UI get a doc.

**Active check against `raw/ui-doc.md`:** use the Phase 1 helper (or check manually) — `queries` → gather `atlas_search` results in `raw/atlas-ui.json` → `ui-doc-check ... --apply` (or apply the same statuses by hand) so every row is compared with the Dokumentasi UI screen list:
- Match found (`COCOK`) → keep as normal (`TODO`, batch/priority filled, will be documented); Notes carries the UI ref.
- Clearly absent from Dokumentasi UI → set Status `TIDAK AKTIF`, write the reason in Notes (e.g. `Tidak ada di Dokumentasi UI; tidak didokumentasikan`), leave Batch/Priority `-`, and never create `forms/<FormName>.md` / `reports/<id>.md` for it.
- Ambiguous match (`MIRIP`: UI doc has a similar screen, unclear whether same feature) → do not guess: add a row to `open-questions.md` and keep it `TODO` until the user confirms.
- Record in `progress.md`: total rows, count of `TIDAK AKTIF`, and list of skipped forms/reports.
- **Physical order (wajib sebelum Phase 3):** fill Batch + Priority for every active row, then run `python <skill_dir>/scripts/formmap.py sortmap product-mapping/output` so `feature-map.md` is physically sorted by Batch then Priority (active rows in work order; `TIDAK AKTIF` rows at the bottom). Re-run it whenever Batch/Priority changes. Execution order in Phase 3 follows the physical row order.

**Batch 0 — context (mandatory before Phase 3, cheap by design):** UI state is often decided outside the form that shows it (globals set at login, components manipulated by an opener before `Show`, `FormShow` initialization). Before Phase 3, spend one small pass on the login form/unit and the data-module unit — even when their Status is `TIDAK AKTIF` (they are context, not features):
- `formmap.py refs <global> <delphi_root>` for each session/level/branch/mode global declared in the data module: who writes it, who reads it.
- `formmap.py xtouch <mainForm> <delphi_root>` for the main page (and any form opened from login): cross-form `Visible/Enabled/Caption/Align` assignments plus the form's own lifecycle assignments.

Record the result in `product-mapping/output/raw/context.md`: globals with writers/readers, and per-form touchpoint lists (file:line evidence lives here only — readable docs stay product language, no `path:line`). Any role/level visibility claim that cannot cite a touchpoint or a form-local handler stays out of `access-matrix.md` as fact: put it in `open-questions.md` or register it in `raw/context.md` as unverified (count noted in `progress.md`). Downstream porting must clear unverified claims before the affected feature is marked done.

**Confirm generation mode before Phase 3:** after the feature map is ready, give the user feedback on the mapped features — state how many are active vs `TIDAK AKTIF` (with the skipped ones called out) — and ask/confirm whether to generate all active feature docs at once or one by one first (per batch / per form). State which option you will take and wait for the user's answer before generating, unless the user already specified it.

## Phase 3 - Per feature
Read `references/output-format.md`. Only for forms/reports whose feature-map Status is not `TIDAK AKTIF`: skip rows marked `TIDAK AKTIF` (they stay mapped in `feature-map.md` with their note, no doc file). For each active feature/form read its .dfm, its .pas, and called units/DataModules that affect its UI, and cross-check with the matching Dokumentasi UI screen (balloons/features) so only features that are actually used get detailed flows. Write `forms/<FormName>.md` (simple UI map + flows) and update `feature-map.md` + `progress.md`. A sub-feature (button/flow/screen part) present in Delphi source but absent from Dokumentasi UI: do not write it as a flow — note it in the form's `Temuan & Pertanyaan` as `Tidak ada di Dokumentasi UI` (and repeat it in `progress.md` findings), unless the user confirms it should be included.
The doc filename is the form **object name inside the .dfm** (`object fmaster_satuan_history:`), never the unit filename — unit and object names often differ. `formmap.py status` must show every form documented before a batch is closed, not discovered afterwards.
For report pages (embedded report or `.fr3`) read `references/fastreport.md` and write `reports/<id>.md` instead of `forms/<FormName>.md`; report ids come from `raw/formmap.json` > `reports`.
Follow the generation mode the user chose (all at once, or one by one per batch/form); stop and report after each batch. If the mode is one-by-one, wait for the user's go-ahead before the next feature.
Never summarize several forms from snippets.

Per-form reading checklist (all of it, every form):
- Record **both** titles: the form `Caption` and the in-page panel/header title — they often differ, and the panel header is usually the real page title.
- Grid/table columns: a column without `Caption` displays its raw field name verbatim (flag it as a finding; do not invent a friendly label).
- Window mode is decided on the **opener side** (how the caller opens it), not inside the target form. The same form can be opened modal from one place and non-modal from another — record per opener.
- Excel export: verify the header→column mapping cell by cell, including loop offsets (a loop that writes its row number into column 1 before the first field shifts every exported value one column away from its header — record as a finding).
- Dynamic messages built by concatenation are templates: record with a placeholder (e.g. `'Yakin restore kain <nama kain> ?'`), never a guessed runtime value.
- Hidden in the DFM means hidden: a control/grid/panel with `Visible=False` (or `Enabled=False` at design time) is **not** a visible element. Map it as UI only if an `xtouch` touchpoint or a lifecycle/handler assignment in its own unit shows it being made visible/enabled at runtime; otherwise record it as a finding (dead / export-only / hidden helper), never as a visible panel or column set. Captions of layout spacer panels are not page titles.
- Level/role states need cross-form evidence: run `formmap.py xtouch <form> <delphi_root>` and `refs` for the relevant globals before writing any role-based visible/enabled/hidden claim or opener-button condition. Remember openers can manipulate the target before `Show`, and the target's `FormShow` can override design-time state per level/branch. A claim with no touchpoint or form-local handler evidence goes to `open-questions.md` / the unverified register in `raw/context.md`, not into the doc as fact.
- Hub pages opened right after login: if the user can supply screenshots per level, reconcile visible-button differences against the touchpoint list before finalizing that form's doc. Screenshots corroborate; they never replace code evidence (unknown level, window size, and layout clipping can mislead).

### Reading large units (token control)
A form's `.pas` can be thousands of lines; reading it whole burns the context and drops earlier features.
1. Start from the `.dfm`: it already lists every control and its `On*` events. That list is the reading plan — do not guess what to read.
2. Read only what the plan names: the handler bodies for those events, plus lifecycle (`FormCreate`, `FormShow`, `OnActivate`, `FormCloseQuery`) and `ActionList.OnUpdate`.
3. Jump, do not scroll:
       python <skill_dir>/scripts/formmap.py outline <unit.pas>
   prints every procedure/function with its start line and length. Read that slice only (usually 20-200 lines).
4. Follow one level of indirection: if a handler calls a shared unit/DataModule method that changes what the UI shows, open that method the same way. Do not trace further into data access.
5. Only when one routine is itself huge (e.g. a 1500-line `FormCreate`) read it in ~400-500 line slices; record in the doc when a slice was skipped as non-UI.
6. Never paste source or code into the docs; docs stay in product language.
7. Token-saving extractors (use before reading bodies; stdlib-only, additive):
   - `formmap.py controls <form.dfm>` — compact control list (caption, hidden/disabled flags, `On*` events, grid columns). A grid column without `Caption` displays its raw field name — record that verbatim and flag it. Geometry/style noise is dropped, so this usually replaces most of the `.dfm` read.
   - `formmap.py strings <unit.pas>` — user-visible literals (messages/dialogs, Excel header cells, caption assignments) with line numbers. Dynamic messages built by concatenation are templates: record them with a placeholder (e.g. `'Yakin restore kain <nama kain> ?'`), never guess the runtime value.
   - `formmap.py dupes <unit.pas>` — groups near-identical handlers by skeleton (literals/numbers normalized). Read one exemplar fully; for the rest read only the differing literals from `strings`. A handler inside a duplicate group whose behavior differs (different write target, extra relation insert) is its own flow — differences are findings, not noise.
   - `formmap.py refs <symbol> <delphi_root>` — declaration and every use of a global variable across units. Mode flags set by the opener (e.g. a picker-mode variable) are invisible from the target form alone; trace them before deciding behavior.
   - `formmap.py xtouch <formObjectName> <delphi_root>` — every `Visible/Enabled/Caption/Align/Width/Height` assignment to this form's components from other units (opener/login pre-show manipulation), plus this form's own-unit assignments grouped by procedure. Run it for every form before writing visibility/level claims; read only the listed slices (usually a handful of lines).

## Phase 4 - Cross-cutting (only if relevant to UI)
Only when a feature's UI depends on it: shared dialogs, Excel export/import behavior, print preview, file/photo paths, timers/auto-refresh. Put a short note in the affected feature doc instead of a separate technical doc unless asked.

## Phase 5 - Self-check + coverage hint
Before marking a feature DONE, re-open the source and check: every button/field on the page is described, every message/validation is listed, every navigation target is listed, and visibility/enabled rules are covered. Fix gaps by editing the doc.

Then run the coverage hint:

    python <skill_dir>/scripts/formmap.py status product-mapping/output

It prints, per doc, the percentage of user-visible labels (captions) and validation messages found in the doc, plus docs done vs total. `status` reads `feature-map.md` and skips rows whose Status is `TIDAK AKTIF` (they are expected to have no doc and are excluded from the total). Low numbers mean "re-read the source", not "edit the numbers". This is a hint, never a gate: never add text to a doc just to raise the percentage, and never block a batch on it.
Known low-coverage register: when a low score has a verified structural reason (e.g. messages composed dynamically, labels that are raw field names), record it once in `progress.md` so the next agent does not chase it or pad text to raise the number. `status` must also show all forms documented (e.g. `56/56`) before a batch is marked closed — a missing doc is a naming/queue bug, not a coverage hint.

## Phase 6 - Semantic UI mapping (last step, optional — offer it, record it, never assume)
Only after every batch is finished. This phase is **optional, but its status is mandatory to record**: ask the user once whether they want `semantik-ui-mapping.md`, wait for the answer, and report the outcome back to the user (dibuat / ditunda / ditolak) in the final batch report **and** in `progress.md`. Do not start it silently and never fold it into a batch.

If the answer is yes: read `references/semantik-ui-mapping.md` and produce `semantik-ui-mapping.md` next to the other global docs: record, per screen, the semantics already recorded in the feature docs (elements, state rules, interactions, messages, relations, logical grouping/order). Make **no visual layout decisions** — no routes, no modal/drawer/page/tab/panel choices, no web design-system component names. Rendering decisions belong to the later design-system/canvas step that consumes this file. Never invent behavior the feature docs do not record. Keep it separate from the feature docs.

Until the user decides, `progress.md` keeps its last row `semantik-ui-mapping.md — opsional, belum dibuat`. If the user declines, replace that row with `semantik-ui-mapping.md — ditolak pengguna (<date>)` and say so in the final report; never leave the status unrecorded.
