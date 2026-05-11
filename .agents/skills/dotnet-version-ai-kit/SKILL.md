---
name: 'dotnet-version-ai-kit'
description: '.NET version standards and guidelines for Netwealth projects. Use this skill whenever the user asks which .NET version to target, whether to use LTS or STS, what the current recommended .NET version is, when to upgrade .NET, how long .NET versions are supported, NuGet package compatibility with .NET versions, or planning a .NET upgrade roadmap. Also trigger when the user asks about .NET 8, .NET 9, .NET 10, long-term support, standard-term support, support lifecycle, or creating a new .NET project and needs to know which framework version to choose.'
---


# .NET Version Standards

## Recommendation: Develop with LTS releases (i.e. .NET 10) unless compelling reasons otherwise

* **Current Long Term Support release (LTS) is .NET 10**
* LTS has support and patches for 3 years; STS has support and patches for 2 years
* Our recommendation is that we stick with LTS releases, unless there is a compelling reason to develop with an STS. This maintains compatibility across NuGet packages and gives a longer support cycle before needing to upgrade.
* Teams are free to develop/upgrade their applications on an STS release, however little support will be available and templates will not be updated.

## Reference
- [.NET Support Policy](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core)

## Guidelines

1. **Target .NET 10 for new projects** - Use the current LTS version for all new development
2. **Upgrade existing projects gradually** - Plan upgrades to coincide with LTS releases
3. **Maintain compatibility** - Ensure NuGet packages support the target .NET version
4. **Consider support lifecycle** - Factor in 3-year support cycle for planning
5. **Document version requirements** - Clearly specify .NET version in project documentation

## Built from

https://netwealth.atlassian.net/wiki/spaces/BS/pages/64560118/.NET+Version