# Where Delphi hides behavior

## UI
- DFM holds design-time state only. Code overrides it: `FormCreate`, `FormShow`, `OnActivate`, `OnChange`, `OnDataChange`, `OnStateChange`.
- Absent property = component default (usually Visible/Enabled = True). Third-party defaults: mark UNKNOWN unless verified.
- `inherited` / `inline`: merge base form or frame with local overrides.
- `TActionList`: `Action.Visible/Enabled` and `OnUpdate` control many buttons and menus at once.
- Loops over `Components[i]`, `FindComponent`, `Tag` checks: resolve which components are affected.
- Controls created at runtime, `{$IFDEF}` variants, INI/registry flags.

## Access control
- Global vars/singletons set at login; menu `Tag`, `Name` or `Caption` matched against a permission table.
- Checks inside button handlers, not only menu visibility.
- Hardcoded usernames, levels or backdoor passwords (record location, do not copy secrets).
- **Opaque-panel masking (common Delphi role/permission trick):** a blank `TPanel`/opaque control with no child controls is placed over buttons/menus; the login/role code hides or resizes the panel (`Visible`, `Align`, `Width/Height`, `Top/Left`, `BringToFront`) so it covers controls for some roles and reveals them for others. Covered buttons are effectively hidden/blocked for that role — record them as a role access rule (`access-matrix.md` + form Akses Pengguna), **not** as a layout/spacer finding. Do not call a blank panel a spacer without checking overlap.
- Detection recipe: take the panel rect from the DFM, apply runtime overrides from `xtouch` (`Align=alBottom/alTop` spans parent width; `alClient` fills parent; `alLeft/alRight` spans parent height; explicit `Width/Height/Left/Top` changes), then intersect with sibling controls. Z-order: controls listed **after** the panel in the DFM sit in front of it; controls listed **before** it sit behind and can be covered. Check `BringToFront`/`SendToBack`/`ControlIndex` too. `formmap.py overlays <form.dfm>` lists overlapping blank-panel candidates; confirm whether the role branch shows/enlarges the panel over a target button.
- Pure layout only when nothing interactive is covered (gap/alignment/spacing) or clipping is not role-driven; then record it as a layout finding, not a role rule. When unsure, use `open-questions.md`.

## Validation
- Button handlers: `if ... then begin ShowMessage; SetFocus; Exit; end`.
- Field/control events: `OnExit`, `OnKeyPress` (`Key := #0`), `OnValidate`, `BeforePost`, `BeforeDelete`, `FormCloseQuery`.
- Properties: `Required`, `MaxLength`, `EditMask`, `CharCase`, `ReadOnly`, `MinValue/MaxValue`, persistent TField settings.
- Database errors caught or translated in code (they reveal constraints without opening the database).
- Silent rules: `try..except` that swallows errors, default values, auto-numbering, rounding.

## Data
- SQL built by concatenation (note injection risk and every conditional branch).
- Master-detail links, lookup fields, cached updates, explicit transactions, record locking.
