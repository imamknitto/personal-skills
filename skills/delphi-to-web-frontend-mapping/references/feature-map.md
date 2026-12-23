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
- **Status**: `TODO` | `IN PROGRESS` | `DONE` | `BLOCKED` (+ short reason).
- **Notes**: open questions / dependency.

## Rules
1. Every form/report from `raw/formmap.json` should appear in the map so nothing is forgotten. (No CLI gate required.)
2. Do not overwrite after editing: `plan` refuses to regenerate an existing file; use `--force` only to reset.
3. Update Status right after writing `forms/<FormName>.md` / `reports/<id>.md`, in the same step as `progress.md`.
4. Execution: one batch at a time, continuously (no confirmation per form). Stop and report at the end of each batch; continue only if the user says so or asked for full-auto mode.
5. Re-sort/regroup when Phase 3 reveals missed dependencies; keep all rows.
