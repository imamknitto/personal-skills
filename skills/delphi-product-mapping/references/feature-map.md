# Feature map

`product-mapping/output/feature-map.md` is the work queue for Phase 3/4. Generate the skeleton with:

    python <skill_dir>/scripts/formmap.py plan product-mapping/output

## Format
| ID | Fitur/Area | Form/Report | File | Batch | Priority | Status | Notes |
|----|------------|-------------|------|-------|----------|--------|-------|

No component/signal columns: those numbers come from `raw/formmap.json` as reading aids, nobody fills them by hand.

- **Fitur/Area**: business area, e.g. `Login & cabang`, `Master kain`, `Lelang`.
- **Batch**: group id (`B1`, `B2`, ...). Start with login and the main hub, then related forms per area. 3-8 forms per batch is a good size; big forms can stand alone.
- **Priority**: 1 highest.
- **Status**: `TODO` | `IN PROGRESS` | `DONE` | `BLOCKED` (+ short reason) | `TIDAK AKTIF`
- **Notes**: open questions / dependency; for `TIDAK AKTIF` write the reason, e.g. `<form> tidak ada di Dokumentasi UI — tidak didokumentasikan`.

## Rules
1. Every form/report from `raw/formmap.json` appears in the map so nothing is forgotten. (No CLI gate required.)
1a. Dokumentasi UI (`raw/ui-doc.md`) is the source of truth for active features. `TIDAK AKTIF` needs proof: the screen is marked "tidak digunakan" in Atlas, or it is absent from Atlas **and** no code opens it, or it is a data module; then Batch/Priority `-`, a note, and no `forms/<NAMA_FITUR>.md` / `reports/<id>.md` doc. Absent from Atlas but still opened by code (`PERLU CEK`) or only similar (`MIRIP`) → stays `TODO`, check by hand, unresolved → `open-questions.md`. Steps and result labels: SKILL.md Phase 1. `ui-doc-check --apply` never changes a row that is already `IN PROGRESS`/`DONE` to `TIDAK AKTIF`; it only adds a note.
2. Do not overwrite after editing: `plan` refuses to regenerate an existing file; use `--force` only to reset.
3. Update Status right after writing `forms/<NAMA_FITUR>.md` / `reports/<id>.md`, in the same step as the batch row in `progress.md`. Never mark `TIDAK AKTIF` as `DONE` and never write a doc for it. Form doc filename = natural Indonesian feature name in uppercase with underscores (e.g. `fhargapabrik` → `HARGA_PABRIK.md`), linked to the row through a `**Form sumber:**` line with the form object name in backticks in the doc header.
4. Execution: one batch at a time, continuously (no confirmation per form). Stop and report at the end of each batch; continue only if the user says so or asked for full-auto mode.
5. Re-sort/regroup when Phase 3 reveals missed dependencies; keep all rows.
6. **Physical order is mandatory before Phase 3:** after Batch + Priority are filled, run `python <skill_dir>/scripts/formmap.py sortmap product-mapping/output` (sorts rows by Batch, then Priority; `TIDAK AKTIF` rows go to the bottom). Phase 3 executes rows top-to-bottom. Re-run `sortmap` whenever Batch/Priority changes; run `snapshot` before and `verify` after it.
