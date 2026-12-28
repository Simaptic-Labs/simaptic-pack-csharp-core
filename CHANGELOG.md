# Changelog

All notable changes to `simaptic-pack-csharp-core` are documented here, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format. Versions follow
[semver](https://semver.org): patch for a module fix, minor for a new module or
option, major for a removed or renamed module or a removed option.

## [1.3.0]

### Changed

- `SharpHound`: the module now ships SharpHound's component libraries
  (`SharpHoundCommonLib` + `SharpHoundRPC`) as vendored source compiled inline,
  in place of the copy the compiler engine used to bundle. The source is
  `SpecterOps/SharpHoundCommon` v4.6.0 (`cf999d6`), vendored under
  `module_source/csharp/SharpHoundCommon/`. The libraries' dependency DLLs are
  declared as NuGet references on the module (fetched in CI, not
  committed), and `csharp.UnsafeCompile` is now `true` (the libraries use
  `Span`/`ref struct` code). No behavior change to the collector itself.
- `SharpHound`: now requires .NET Framework 4.8 (`CompatibleDotNetVersions`
  is `[Net48]`, was `[Net47]`). The vendored `SharpHoundCommon` libraries pull
  in the `netstandard` facade, which ships with the framework only on 4.7.2 and
  later; the compiler schema cannot express a 4.7.2 floor, so 4.8 is the safe
  one it can.

## [1.2.2]

### Fixed

- Rename all `from empire` imports to `from simaptic` so modules load
  correctly on Simaptic CE without the compat shim.

## [1.2.1]

### Changed

- `ProcessInjection` description refers to the `multi_payload` stager instead of `multi_launcher`, following the core rename. Documentation only; no behavior change.

## [1.2.0]

### Changed

- `RunCoff`: BOFs can now return files. CS_COFFLoader is updated to Simaptic-Labs/CS_COFFLoader@baacc6b, whose managed `BeaconOutput` hook collects `CALLBACK_FILE*`/`CALLBACK_SCREENSHOT` callbacks (previously cut off at their first zero byte), and the wrapper appends them to the task output as `[EMPIRE-BOF-FILE v1]` frames that Empire saves as task downloads. Returned files are capped at 16 MiB per task. Needs an Empire v8 server with BOF file-frame extraction (Simaptic-Labs/simaptic-ce#1831); on an older server the frames show as base64 text in the task output, up to ~21 MiB per task.

## [1.1.1]

### Fixed

- `StratumMiner` is now marked `opsec_safe: false`, since running a cryptominer spikes resource use on the host.

## [1.1.0]

### Changed

- `RunCoff`: the module now carries its wrapper source (`csharp.Code`) and a CI-built prebuilt `RunCoff.exe` (`csharp.Prebuilt`) in place of the copy the Empire-Compiler engine used to hold.

## [1.0.0]

### Added

- Initial release: 15 `csharp-core` modules, split from Empire core.
  Library source ships in the pack under `pack/module_source/csharp/`
  (CS_COFFLoader, DotNetStratumMiner, Moriarty, NVNC, ProcessInjection, SharpHound, SharpSC, SharpSploit, SharpWMI, ThreadlessInject), pinned to the commits Empire-Compiler
  v3.0.0-beta.1 uses, and is compiled against in CI.
