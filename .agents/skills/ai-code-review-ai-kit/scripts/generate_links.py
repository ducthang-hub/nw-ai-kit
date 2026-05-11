#!/usr/bin/env python3
"""Generate Azure DevOps PR diff links for code review findings.

Usage:
    python generate_links.py --org netwealth --project Nuget-Library --repo Netwealth.Templates.Prompts \
        --pr 120863 --branch ITDEV-146703-fix-auth-bypass --iteration 2 \
        --file src/Services/AuthService.cs --line 42 --line-end 47 --end-col 84

    # Tier 2 fallback (no PR context):
    python generate_links.py --file src/Services/AuthService.cs --line 42 --line-end 47

Output is a markdown link ready to paste into a review.
"""

import argparse
import sys
from urllib.parse import quote


def build_tier1_link(
    org: str,
    project: str,
    repo: str,
    pr_id: int,
    branch: str,
    iteration: int,
    file_path: str,
    line: int,
    line_end: int,
    start_col: int = 1,
    end_col: int = 200,
) -> str:
    path = file_path if file_path.startswith("/") else f"/{file_path}"
    gb_branch = branch if branch.startswith("GB") else f"GB{branch}"

    url = (
        f"https://dev.azure.com/{quote(org, safe='')}/{quote(project, safe='')}"
        f"/_git/{quote(repo, safe='')}/pullrequest/{pr_id}"
        f"?path={quote(path, safe='/')}"
        f"&version={quote(gb_branch, safe='')}"
        f"&line={line}&lineEnd={line_end}"
        f"&lineStartColumn={start_col}&lineEndColumn={end_col}"
        f"&type=2&lineStyle=plain&_a=files"
        f"&iteration={iteration}&base=0"
    )
    return url


def build_markdown_link(file_path: str, line: int, line_end: int, url: str) -> str:
    display = file_path.lstrip("/")
    if line == line_end:
        return f"[{display}:{line}]({url})"
    return f"[{display}:{line}-{line_end}]({url})"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Azure DevOps PR diff links")
    parser.add_argument("--org", help="Azure DevOps organization (e.g. netwealth)")
    parser.add_argument("--project", help="Project name (e.g. Nuget-Library)")
    parser.add_argument("--repo", help="Repository name")
    parser.add_argument("--pr", type=int, help="Pull request ID")
    parser.add_argument("--branch", help="Source branch name (GB prefix added automatically)")
    parser.add_argument("--iteration", type=int, help="PR iteration number")
    parser.add_argument("--file", required=True, help="File path relative to repo root")
    parser.add_argument("--line", type=int, required=True, help="Start line number")
    parser.add_argument("--line-end", type=int, help="End line number (defaults to --line)")
    parser.add_argument("--start-col", type=int, default=1, help="Start column (default: 1)")
    parser.add_argument("--end-col", type=int, default=200, help="End column (default: 200)")

    args = parser.parse_args()
    line_end = args.line_end or args.line

    tier1_params = [args.org, args.project, args.repo, args.pr, args.branch, args.iteration]
    can_tier1 = all(p is not None for p in tier1_params)

    if can_tier1:
        url = build_tier1_link(
            org=args.org,
            project=args.project,
            repo=args.repo,
            pr_id=args.pr,
            branch=args.branch,
            iteration=args.iteration,
            file_path=args.file,
            line=args.line,
            line_end=line_end,
            start_col=args.start_col,
            end_col=args.end_col,
        )
    else:
        url = args.file

    print(build_markdown_link(args.file, args.line, line_end, url))


if __name__ == "__main__":
    main()
