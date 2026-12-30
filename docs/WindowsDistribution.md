# Windows distribution

OpenSpine ships as a per-user Windows x64 setup executable built with
`wang-pc-installer/setup` (`wang-pc-setup-recipe/1`). No MSI, administrator
rights, code signature, or system-wide install is required.

## Current release payload

- `openspine.exe` — native Wang `wang-gui` editor app-mode executable.
- `openspine-cli.exe` — native Wang Core CLI (`src/Main.wang`).
- `LICENSE`, `README.md`, and the three synthetic `examples\ClockworkBird*.spx`.
- `uninstall.exe` and `uninstall.wpc` added by the installer at install time.

The installer registers a Start Menu shortcut, `.spx` file association,
App Paths, and an Add/Remove Programs entry under HKCU. Uninstall removes the
install directory, shortcut, and HKCU entries.

## Build (Windows x64)

Use the stock compiler with explicit `CWANG=0`:

```powershell
$env:CWANG = '0'
$wang = "$env:LOCALAPPDATA\wang\current\wang.exe"

# Editor app-mode (from a lock-staged workspace with src/ and runtime/)
& $wang build . --mode app -o build

# Core CLI
& $wang build src\Main.wang --mode server -o build\cli

# Native setup engine (from wang-pc-installer/setup)
& $wang build-bin src\Main.wang --backend native --no-plugins -o build
```

Pack and verify from the OpenSpine repository root:

```powershell
& $wang run tools\PackageWindows.wang -- `
  --setup-engine D:\Code\neko233-Projects\wang-pc-installer\setup\build\wang-pc-installer-setup.exe
& $wang run tools\VerifyWindowsSetup.wang -- --setup build\package\OpenSpine-0.1.0-setup.exe
```

`PackageWindows.wang` writes `build\package\OpenSpine.recipe`, invokes
`setup pack`, and checks `setup inspect` plus the setup SHA-256.
`VerifyWindowsSetup.wang` performs an isolated silent install under
`build\package\smoke-install`, checks installed files, bundled CLI validation,
shortcut and HKCU registry entries, then runs `uninstall.exe --silent` and
verifies every installed path and registry key is removed.

## Compatibility notes

- Native AOT builds require atomic writes via `Sys.FsWriteByteBufAtomic` /
  `Sys.FsWriteTextAtomic` (new-entry existence checked before replacing);
  `Sys.FsWriteByteBufNewAtomic` is still rejected by the AOT backend.
- The checked-in `wang.lock` pins older `wang-gui` / `wang-gui-style-apple`
  commits than the current remote branches. Local release staging therefore
  checks out those exact lock commits and points temporary build-only path
  dependencies at them; do not commit those staging paths.
- Receipt (2026-12-30 F11/F13/F14 increment): editor 2,631,168 bytes (45
  modules), CLI 1,928,192 bytes (29 modules), setup 1,917,627 bytes for 0.1.0;
  inspect reports 7 files, payload 1,651,843 bytes and payload SHA-256
  `250a06979ce36267861eb6cb2e4d3115a888cf258888a7e212d0bdb52d05362e`,
  setup SHA-256
  `fb5d1d22742f836692e6bd2a4e081bfee5c85145e5c79599de032d31cb568e24`.
  Real silent install → CLI validate → uninstall smoke passed all 26 checks.