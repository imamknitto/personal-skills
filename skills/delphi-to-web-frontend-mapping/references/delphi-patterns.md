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

## Validation
- Button handlers: `if ... then begin ShowMessage; SetFocus; Exit; end`.
- Field/control events: `OnExit`, `OnKeyPress` (`Key := #0`), `OnValidate`, `BeforePost`, `BeforeDelete`, `FormCloseQuery`.
- Properties: `Required`, `MaxLength`, `EditMask`, `CharCase`, `ReadOnly`, `MinValue/MaxValue`, persistent TField settings.
- Database errors caught or translated in code (they reveal constraints without opening the database).
- Silent rules: `try..except` that swallows errors, default values, auto-numbering, rounding.

## Data
- SQL built by concatenation (note injection risk and every conditional branch).
- Master-detail links, lookup fields, cached updates, explicit transactions, record locking.
