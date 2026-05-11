---
name: openspec-sync-tasks-ai-kit
description: Sync OpenSpec tasks.md from Jira as source of truth. Use when Jira stories have been updated and the local tasks, design, or proposal need to reflect those changes.
license: MIT
compatibility: Requires openspec CLI, Jira MCP (mcp_atlassian), and Azure DevOps MCP (mcp_ado_repo).
metadata:
  author: openspec
  version: "1.0"
---

Sync local OpenSpec artifacts from Jira. Jira is the source of truth — detect drift, validate against design decisions, resolve violations with the user, and update tasks.md accordingly.

**Input**: Optionally specify a change name. If omitted, infer from conversation context or prompt the user.

---

## Steps

### 1. Select the change

If a name is provided, use it. Otherwise:
- Infer from conversation context
- Auto-select if only one active change exists
- If ambiguous, run `openspec list --json` and prompt the user to select

Announce: "Using change: <name>"

### 2. Read local artifacts

Read all OpenSpec artifacts for the change:
- `openspec/changes/<name>/tasks.md`
- `openspec/changes/<name>/design.md`
- `openspec/changes/<name>/proposal.md`
- All spec files under `openspec/changes/<name>/specs/`

Extract from `tasks.md`:
- Each task heading with its Jira issue key (e.g., `[ITDEV-153389]`)
- Story points, dependencies, dev assignments, sub-tasks, code-to-change, feasibility
- Completion status of each sub-task checkbox

### 3. Fetch current state from Jira

For each Jira issue key found in `tasks.md`, fetch the live issue:

```
mcp_atlassian_getJiraIssue(issueIdOrKey, fields: ["summary", "description", "status", "story_points", "labels", "comment"])
```

Ask the user for the **epic key** (e.g., `ITDEV-12345`). Then search for any **new stories** linked to that epic not yet in `tasks.md`:

```
mcp_atlassian_searchJiraIssuesUsingJql(jql: "parent = <epic-key> AND key NOT IN (<existing-keys>)")
```

> "What is the parent epic key for this change? (e.g., ITDEV-12345)"

Collect for each issue:
- Summary and description (the full task content)
- Status (To Do, In Progress, Done, etc.)
- Story points
- Comments — flag only those containing scope keywords: `scope`, `change`, `add`, `remove`, `drop`, `replace`, `out of scope`, `descope`, `new requirement`
- Labels

### 4. Check PRs for completed tasks

For every task where Jira status is **Done** or **In Progress**, search Azure DevOps for pull requests referencing that Jira key.

**Search strategy (in order, stop when results found):**
1. Search PR titles and descriptions for the Jira key: `mcp_ado_repo_list_pull_requests_by_repo_or_project` — filter results where title or description contains the Jira key
2. Search commits: `mcp_ado_repo_search_commits` using the Jira key as the search term
3. Search linked PRs on the Jira issue: `mcp_atlassian_getJiraIssueRemoteIssueLinks`

Produce a **PR Coverage Report** for all Done/In Progress tasks:

```markdown
## PR Coverage Report: <change-name>

| Task | Jira Key | PR # | PR Title | PR Status | Merged | Coverage |
|------|----------|------|----------|-----------|--------|----------|
| N. Title | ITDEV-XXXX | #123 | feat: ... | Completed | 2026-03-10 | ✓ Found |
| N. Title | ITDEV-XXXX | — | — | — | — | ⚠ No PR found |
```

**Coverage rules:**
- `✓ Found` — at least one merged or active PR references this Jira key
- `⚠ No PR found` — Done in Jira but no linked PR discovered; flag to user
- `⏳ PR open` — PR exists but is not yet merged (Active/Draft); note if Jira is already Done

For each PR found, also retrieve the list of changed files (`mcp_ado_repo_get_pull_request_by_id`) and summarise in one line below the table row:
> Files: `src/foo.py`, `src/bar.py`, `tests/test_foo.py`

Present the coverage report to the user **before** continuing with the discrepancy report. Ask:
> "Here's the PR coverage for completed tasks. Any tasks flagged ⚠ or ⏳ need attention — should I note these in the final summary?"

---

### 5. Produce a discrepancy report

Compare Jira state against local `tasks.md` and produce a structured report:

```markdown
## Sync Report: <change-name>

### Modified Tasks
| Task | Jira Key | What Changed | Jira Value | Local Value |
|------|----------|--------------|------------|-------------|
| ...  | ...      | ...          | ...        | ...         |

### New Jira Stories (not in tasks.md)
| Jira Key | Summary | SP | Status |
|----------|---------|-----|--------|
| ...      | ...     | ... | ...    |

### Removed / Closed in Jira (still open locally)
| Task | Jira Key | Jira Status | Local Status |
|------|----------|-------------|--------------|
| ...  | ...      | ...         | ...          |

### Status Drift
| Task | Jira Key | Jira Status | Local Checkbox |
|------|----------|-------------|----------------|
| ...  | ...      | ...         | ...            |

### No Changes
N tasks are in sync.
```

**Detectable changes include:**
- Summary or description edits (scope changes)
- Story point changes
- Status transitions (Done in Jira but unchecked locally, or vice versa)
- New stories added to the epic
- Stories closed/removed in Jira but still listed locally
- New comments with scope-impacting content

Present the report and **ask the user to confirm** which changes to accept before proceeding.

> "Here's what changed in Jira since the last sync. Which changes should I apply? Reply with task numbers, 'all', or ask me about specific items."

### 6. Validate changes against design and proposal

For every accepted change from Step 4, check whether it **violates or contradicts** the design decisions or proposal:

**Check against `design.md`:**
- Does a scope change conflict with a recorded Decision? (e.g., adding multi-repo support when Decision 6 explicitly scopes to one repo)
- Does a new story introduce a capability not listed in the proposal's Capabilities section?
- Does a story point increase push total effort beyond original estimates without justification?
- Does a removed task break a dependency chain defined in the design?

**Check against `proposal.md`:**
- Does a change fall outside the stated Goals?
- Does a change conflict with a Non-Goal?
- Does a change introduce impact not covered in the Impact section?

**Check against spec files:**
- Does a modified task invalidate a scenario or requirement in an existing spec?

For each violation found, produce:

```markdown
### Violations Found

#### Violation 1: <short title>
- **Task:** <Task N> — <Jira key>
- **Change:** <what changed>
- **Conflicts with:** <artifact> — <specific section or decision>
- **Detail:** <explanation of the conflict>
- **Options:**
  1. Reject the Jira change (keep local version)
  2. Update <artifact> to accommodate the change
  3. Other (discuss)
```

If no violations are found, announce: "All accepted changes are consistent with the design and proposal."

### 7. Resolve violations with the user

For each violation, present the options and **wait for the user's decision**. Do not proceed until every violation is resolved.

**If the user chooses to update an artifact:**
- Edit `design.md` — add/amend the relevant Decision, Risk, or Trade-off section
- Edit spec files — add/amend scenario or requirement blocks
- **Never modify `proposal.md`** — it is intentionally stable after acceptance (consistent with enrich-tasks guardrail)

**If the change conflicts with `proposal.md` Goals or Non-Goals:**
- Flag it as **unresolvable within this skill** — do not offer to rewrite the proposal
- Announce: "This Jira change conflicts with a proposal Goal/Non-Goal. The proposal is locked. Please resolve this outside the sync workflow (e.g., create a new proposal or update the Jira issue)."
- Skip this change and move on

**If the user rejects the Jira change:**
- Note it in the report as "Rejected — local version kept"
- Optionally suggest the user update the Jira issue to match local

### 8. Update tasks.md

Apply all accepted (and violation-resolved) changes to `tasks.md`:

**For modified tasks:**
- Update sub-task descriptions, story points, dependencies, or code-to-change sections to match Jira
- Preserve the heading format: `## N. Task Title — N SP | Dependencies: X | DevN | [ITDEV-XXXXX](...)`

**For new Jira stories:**
- Append as new task sections at the end of `tasks.md`
- Assign the next sequential task number
- Include all standard fields: SP, dependencies, dev assignment, code-to-change, feasibility
- If code-to-change or feasibility cannot be determined from Jira alone, mark as `TBD — requires enrichment`

**For closed/removed stories:**
- Mark all sub-tasks as complete: `- [ ]` → `- [x]`
- Add a note: `> Closed in Jira (<status>) — synced on <date>`

**For status drift:**
- If Jira status is "Done" and local checkbox is unchecked → mark `- [x]`
- If local checkbox is checked but Jira is not "Done" → flag to user (do not auto-uncheck)

**For PR coverage gaps (from Step 4):**
- For tasks flagged ⚠ No PR found, append a note under the task: `> ⚠ No linked PR found — implementation unverified`
- For tasks flagged ⏳ PR open, append: `> ⏳ PR #<number> open — not yet merged`

### 9. Update supporting artifacts (if violations required changes)

If Step 6 resulted in design or spec updates, briefly summarise what was changed:

```markdown
## Artifacts Updated
- **design.md**: Added Decision 8 — <title>; updated Risk section with <risk>
- **specs/<spec-name>/spec.md**: Added scenario for <new requirement>
```

### 10. Show final summary

```markdown
## Sync Complete: <change-name>

### Applied
- N tasks updated
- N new tasks added
- N tasks marked complete (closed in Jira)

### Rejected
- N changes rejected (local version kept)

### Artifacts Modified
- tasks.md ✓
- design.md (if changed)
- specs/<name>/spec.md (if changed)

### PR Coverage
- N tasks with linked PRs
- N tasks with no PR found (⚠)
- N tasks with open PRs (⏳)

### Action Items
- [ ] Update Jira for rejected changes (if any)
- [ ] Run enrich-tasks on new tasks marked TBD
- [ ] Review updated design decisions with team
- [ ] Raise or link PRs for tasks flagged ⚠ No PR found
```

---

## Guardrails

- **Jira is source of truth** — when in doubt, Jira wins (unless it violates a design decision)
- **Never modify `proposal.md`** — it is locked after acceptance
- **Never auto-apply changes without user confirmation** — always show the discrepancy report first
- **Never silently skip violations** — every conflict must be surfaced and resolved
- **Preserve task numbering continuity** — new tasks get the next sequential number, never reuse deleted numbers
- **Preserve heading format** — task headings must keep the `SP | Dependencies | Dev | [Jira link]` format
- **Flag ambiguous status drift** — if local says done but Jira says not done, ask the user rather than unchecking
- **Never fail on missing PRs** — ADO search may return no results if the repo name is unknown; ask the user for the repo name if needed before skipping PR coverage
- **PR coverage is informational only** — missing PRs do not block the sync; they are flagged, not errors
