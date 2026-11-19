# Changelog

All notable changes to `empire-pack-csharp-core` are documented here, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format. Versions follow
[semver](https://semver.org): patch for a module fix, minor for a new module or
option, major for a removed or renamed module or a removed option.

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
