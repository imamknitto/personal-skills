# FastReport (VCL)

A report lives in a form's DFM (child objects of `TfrxReport`), in a `.fr3` XML file, or is loaded at runtime. `raw/formmap.json` > `reports` covers the first two. An embedded report with no objects is loaded elsewhere: find `LoadFromFile` / `LoadFromStream`. A layout loaded from the database is `DATA`: record it as not available.

## For each report, write reports/<id>.md
- Trigger: form, button/menu, allowed roles, preview / print / export.
- Parameters: filter inputs, `frxReport.Variables[...]`, `OnGetValue`.
- Datasets: `TfrxDBDataset` > Delphi dataset > SQL in code.
- Layout: page size, orientation, bands, grouping, sorting, columns in order with their source field.
- Calculations: aggregates (SUM, COUNT), expressions in `[...]`, display formats.
- Conditions: script events (`OnBeforePrint`), hidden objects, highlights, code that changes objects via `FindObject`.
- Fokus UI: parameter/filter yang dipilih pengguna, kolom & urutan, grouping/sorting yang terlihat, tombol preview/print/export, dan kondisi tampil.
- Sertakan bagian `Query & Data` seperti dokumen form: query sumber data (template bila dinamis), bentuk data (kolom + tipe), dan 2–5 contoh data.

React has no .fr3 renderer to assume. In Phase 6, list options per report (server keeps generating it, or rebuild as HTML/PDF) and let the user choose.
