# Azure DevOps PR Diff Link Reference

Construct Tier 1 links using this URL template and parameter reference. Only use Tier 1 when ALL parameters are available from the review request context. If any are missing, use Tier 2 fallback (`[path/file.md:LINE](path/file.md)`) instead.

## URL Template

```
https://dev.azure.com/ORG/PROJECT/_git/REPO/pullrequest/PRID?path=/PATH/TO/FILE&version=GBRANCHNAME&line=STARTLINE&lineEnd=ENDLINE&lineStartColumn=STARTCOL&lineEndColumn=ENDCOL&type=2&lineStyle=plain&_a=files&iteration=ITERATION&base=0
```

## Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `ORG` | Azure DevOps organization | `netwealth` |
| `PROJECT` | Project name | `Nuget-Library` |
| `REPO` | Repository name | `Netwealth.Templates.Prompts` |
| `PRID` | Pull request ID number | `120863` |
| `PATH` | File path from repo root (prefix with `/`) | `/src/Services/AuthService.cs` |
| `GBRANCHNAME` | Branch name with `GB` prefix | `GBITDEV-146703-fix-create-jira` |
| `STARTLINE` | Starting line number | `33` |
| `ENDLINE` | Ending line number (same as start for single line) | `34` |
| `STARTCOL` | Starting column (typically `1`) | `1` |
| `ENDCOL` | Ending column (character position) | `97` |
| `ITERATION` | PR iteration number | `4` |

## Markdown Format

```
[path/file.cs:33-34](https://dev.azure.com/netwealth/Nuget-Library/_git/Netwealth.Templates.Prompts/pullrequest/120863?path=/path/file.cs&version=GBITDEV-146703-fix-create-jira&line=33&lineEnd=34&lineStartColumn=1&lineEndColumn=97&type=2&lineStyle=plain&_a=files&iteration=4&base=0)
```

## Common Mistake: Base-Only PR URLs

A URL like `https://dev.azure.com/netwealth/Nuget-Library/_git/Netwealth.Templates.Prompts/pullrequest/120912` is NOT a valid Tier 1 link. It navigates to the PR overview page, not to any file or line. The query parameters (`?path=...&line=...&lineEnd=...`) are what make the link jump to the specific code location in the diff viewer. Without them, the link is useless for code review navigation.

If you cannot populate ALL query parameters, use Tier 2 instead.

## Validation Checklist

Before emitting a Tier 1 link, verify ALL of these query parameters are present:

1. URL includes `/pullrequest/PRID` (not just a repo URL)
2. `&version=GBRANCHNAME` — branch name with `GB` prefix
3. `&line=N&lineEnd=N` — both present even if same number
4. `&lineStartColumn=1&lineEndColumn=N` — column positions
5. `&type=2&lineStyle=plain` — file type and display style
6. `&_a=files` — action flag
7. `&iteration=N` — PR iteration
8. `&base=0` — baseline flag

If any check fails, fall back to Tier 2: `[path/file.md:LINE](path/file.md)`
