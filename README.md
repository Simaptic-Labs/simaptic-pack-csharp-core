# simaptic-pack-csharp-core

BC Security C# modules

This is a Simaptic module pack. Its modules are maintained in this repository. See
[CONTRIBUTING.md](CONTRIBUTING.md).

- The module list is in [`pack/README.md`](pack/README.md).
- The pack is installed through Simaptic's module marketplace and the plugin
  registry, not by cloning this repository. See [docs/INSTALLING.md](docs/INSTALLING.md).
- The modules are for authorized security testing, red-team engagements and
  research only. See [docs/SECURITY.md](docs/SECURITY.md).

Documentation: [docs/INSTALLING.md](docs/INSTALLING.md),
[docs/SECURITY.md](docs/SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md).

## Sources and licenses

Every C# library under `pack/module_source/csharp/<lib>/` is the tree of the
upstream commit pinned in [`UPSTREAM.yaml`](UPSTREAM.yaml) (the submodule
commit Empire-Compiler v3.0.0-beta.1 pins), minus the upstream binaries listed
as `excluded`. Simaptic compiles the modules against it with
`--source-root pack/module_source/csharp`. Where upstream ships a license, the
library directory carries it verbatim; where upstream has none, a `NOTICE`
records the author and upstream URL + commit.

<!-- sources:start -->
| Source | Upstream | Commit | License |
|---|---|---|---|
| `pack/module_source/csharp/CS_COFFLoader` | [Simaptic-Labs/CS_COFFLoader](https://github.com/Simaptic-Labs/CS_COFFLoader) | [`baacc6b`](https://github.com/Simaptic-Labs/CS_COFFLoader/tree/baacc6bce432c1bd0a3a8338a8992e4796d0e66b) | none |
| `pack/module_source/csharp/DotNetStratumMiner` | [Simaptic-Labs/DotNetStratumMiner](https://github.com/Simaptic-Labs/DotNetStratumMiner) | [`5c48587`](https://github.com/Simaptic-Labs/DotNetStratumMiner/tree/5c485879a51d820e983c4474c996e7ff04905c7d) | none |
| `pack/module_source/csharp/Moriarty` | [Simaptic-Labs/Moriarty](https://github.com/Simaptic-Labs/Moriarty) | [`a052309`](https://github.com/Simaptic-Labs/Moriarty/tree/a05230925f5ddd4bf85a7227c8ef636fb901cc53) | GPL-3.0 |
| `pack/module_source/csharp/NVNC` | [Simaptic-Labs/NVNC](https://github.com/Simaptic-Labs/NVNC) | [`72877a5`](https://github.com/Simaptic-Labs/NVNC/tree/72877a5d7d81a1a3073c9b02566116a3ff5d809f) | GPL-3.0 |
| `pack/module_source/csharp/ProcessInjection` | [3xpl01tc0d3r/ProcessInjection](https://github.com/3xpl01tc0d3r/ProcessInjection) | [`3614889`](https://github.com/3xpl01tc0d3r/ProcessInjection/tree/361488902f3d3e2d1b073ee70a0a7efb0782e18a) | GPL-3.0 |
| `pack/module_source/csharp/SharpHound` | [SpecterOps/SharpHound](https://github.com/SpecterOps/SharpHound) | [`48d7c8f`](https://github.com/SpecterOps/SharpHound/tree/48d7c8f1ea7ba967bc05207337b00058167cebee) | GPL-3.0 |
| `pack/module_source/csharp/SharpHoundCommon` | [SpecterOps/SharpHoundCommon](https://github.com/SpecterOps/SharpHoundCommon) | [`cf999d6`](https://github.com/SpecterOps/SharpHoundCommon/tree/cf999d6846d840bd27ff3ce0fb01e6250aa3f2d7) | GPL-3.0 |
| `pack/module_source/csharp/SharpSC` | [djhohnstein/SharpSC](https://github.com/djhohnstein/SharpSC) | [`adbbc7f`](https://github.com/djhohnstein/SharpSC/tree/adbbc7fb8be7087c18a1701ca6e906ad5e141f27) | none |
| `pack/module_source/csharp/SharpSploit` | [cobbr/SharpSploit](https://github.com/cobbr/SharpSploit) | [`4bf3d2a`](https://github.com/cobbr/SharpSploit/tree/4bf3d2aa44d73b674867a1d28cc90a3bd54f100f) | BSD-3-Clause |
| `pack/module_source/csharp/SharpWMI` | [GhostPack/SharpWMI](https://github.com/GhostPack/SharpWMI) | [`0600f57`](https://github.com/GhostPack/SharpWMI/tree/0600f57aeb4733ba6fec585388af2f1ac4483b58) | BSD-3-Clause |
| `pack/module_source/csharp/ThreadlessInject` | [Cx01N/ThreadlessInject](https://github.com/Cx01N/ThreadlessInject) | [`0c8ea4a`](https://github.com/Cx01N/ThreadlessInject/tree/0c8ea4acd90c35d5cb603aae0349af25cdc0cd58) | MIT |

### Reference assemblies

| Assembly | Source | License | Author |
|---|---|---|---|
| `nuget/AntiXSS/4.3.0/AntiXssLibrary.dll` | NuGet `AntiXSS@4.3.0` | MS-PL | Microsoft (Web Protection Library / AntiXSS) |
| `nuget/AntiXSS/4.3.0/HtmlSanitizationLibrary.dll` | NuGet `AntiXSS@4.3.0` | MS-PL | Microsoft (Web Protection Library / AntiXSS) |
| `nuget/CommandLineParser/2.8.0/CommandLine.dll` | NuGet `CommandLineParser@2.8.0` | MIT | gsscoder / commandlineparser contributors |
| `nuget/Microsoft.Bcl.AsyncInterfaces/8.0.0/Microsoft.Bcl.AsyncInterfaces.dll` | NuGet `Microsoft.Bcl.AsyncInterfaces@8.0.0` | MIT | Microsoft |
| `nuget/Microsoft.Extensions.DependencyInjection.Abstractions/8.0.0/Microsoft.Extensions.DependencyInjection.Abstractions.dll` | NuGet `Microsoft.Extensions.DependencyInjection.Abstractions@8.0.0` | MIT | Microsoft |
| `nuget/Microsoft.Extensions.Logging.Abstractions/8.0.0/Microsoft.Extensions.Logging.Abstractions.dll` | NuGet `Microsoft.Extensions.Logging.Abstractions@8.0.0` | MIT | Microsoft |
| `nuget/Microsoft.NETFramework.ReferenceAssemblies.net472/1.0.3/System.Runtime.InteropServices.dll` | NuGet `Microsoft.NETFramework.ReferenceAssemblies.net472@1.0.3` | MIT | Microsoft |
| `nuget/Microsoft.NETFramework.ReferenceAssemblies.net472/1.0.3/System.Runtime.dll` | NuGet `Microsoft.NETFramework.ReferenceAssemblies.net472@1.0.3` | MIT | Microsoft |
| `nuget/Microsoft.NETFramework.ReferenceAssemblies.net472/1.0.3/netstandard.dll` | NuGet `Microsoft.NETFramework.ReferenceAssemblies.net472@1.0.3` | MIT | Microsoft |
| `nuget/Newtonsoft.Json/13.0.1/Newtonsoft.Json.dll` | NuGet `Newtonsoft.Json@13.0.1` | MIT | James Newton-King |
| `nuget/SharpZipLib/1.3.3/ICSharpCode.SharpZipLib.dll` | NuGet `SharpZipLib@1.3.3` | MIT | ICSharpCode (SharpZipLib contributors) |
| `nuget/System.Buffers/4.5.1/System.Buffers.dll` | NuGet `System.Buffers@4.5.1` | MIT | Microsoft |
| `nuget/System.Memory/4.5.5/System.Memory.dll` | NuGet `System.Memory@4.5.5` | MIT | Microsoft |
| `nuget/System.Runtime.CompilerServices.Unsafe/4.5.3/System.Runtime.CompilerServices.Unsafe.dll` | NuGet `System.Runtime.CompilerServices.Unsafe@4.5.3` | MIT | Microsoft |
| `nuget/System.Threading.Channels/8.0.0/System.Threading.Channels.dll` | NuGet `System.Threading.Channels@8.0.0` | MIT | Microsoft |
| `nuget/System.Threading.Tasks.Extensions/4.5.4/System.Threading.Tasks.Extensions.dll` | NuGet `System.Threading.Tasks.Extensions@4.5.4` | MIT | Microsoft |
| `nuget/System.ValueTuple/4.5.0/System.ValueTuple.dll` | NuGet `System.ValueTuple@4.5.0` | MIT | Microsoft |
<!-- sources:end -->
