---
name: openspec-enrich-tasks-ai-kit
description: Enrich an OpenSpec tasks.md with feasibility scores, code-to-change analysis, dependencies, dev assignments, spike identification, and Jira story creation. Use after tasks.md is created and before implementation begins.
license: MIT
compatibility: Requires openspec CLI and Jira MCP (mcp_atlassian).
metadata:
  author: openspec
  version: "1.0"
---

Enrich an OpenSpec `tasks.md` with implementation intelligence, then create Jira stories for each task.

**Input**: Optionally specify a change name. If omitted, infer from conversation context or prompt the user.

---

## Steps

### 1. Select the change

If a name is provided, use it. Otherwise:
- Infer from conversation context
- Auto-select if only one active change exists
- If ambiguous, run `openspec list --json` and prompt the user to select

Announce: "Using change: <name>"

### 2. Read the tasks file

```bash
openspec status --change "<name>" --json
```

Locate and read `openspec/changes/<name>/tasks.md` and all spec files under `openspec/changes/<name>/specs/`.

Read the design and proposal artifacts too for architectural context.

### 3. Analyse the codebase for each task

For every task group in `tasks.md`, explore the relevant repositories in the workspace to determine:

**Code to change:**
- Which existing files need to be edited (with a one-line description of what changes)
- Which new files need to be created (with purpose)
- Which scripts, configs, pipelines, or test files are affected

**Feasibility score (1–10):**
- 10 = straightforward, all dependencies exist, well-understood pattern
- 7–9 = minor unknowns, mostly established patterns
- 4–6 = meaningful unknowns, new patterns or external dependencies
- 1–3 = high risk, requires research or spike before committing

Include a brief justification for each score.

**Spike identification:**
- If any task scores ≤ 5 AND the unknown cannot be resolved by reading existing code, flag it as a spike candidate
- A spike is a timeboxed research task (typically 2 SP) with a go/no-go output
- Create a dedicated spike task immediately before the dependent task

### 4. Add story point estimates

Assign story points to each task group using the Fibonacci scale (1, 2, 3, 5, 8):
- 1–2 SP: config/scaffold changes, markdown files
- 3 SP: new service or module with tests
- 5 SP: complex integration, multiple files, coordination needed
- 8 SP: architectural change or high uncertainty (consider splitting)

Total the SP across all tasks and note them at the top or bottom.

### 5. Identify dependencies

For each task, identify which other tasks must complete first:
- Infrastructure tasks (pipeline setup, config, scaffolding) are usually first
- Service tasks depend on config and container infrastructure
- Orchestration wiring depends on individual services
- Testing depends on all functional tasks

Express dependencies as: `Dependencies: 1, 3` (task numbers).

### 6. Assign developers

Split tasks between Dev1 and Dev2 to maximise parallel work:

**Rules:**
- Tasks on the infra/pipeline/Git path → Dev1
- Tasks on the business logic/integration/testing path → Dev2
- Spike tasks → typically Dev2 (research-focused)
- Testing and validation → Dev2

Label each task heading: `— N SP | Dependencies: X | DevN`

**Identify conflicts:**
- A conflict occurs when two tasks from different developers edit the same file
- Under the conflict task, add a warning: `⚠ DevN: watch for conflict with Task X on <filename> — <brief coordination note>`
- List all conflict files in a summary table at the bottom

### 7. Write enriched tasks back to file

Rewrite `tasks.md` with all enrichments added:

**Per task:**
```markdown
## N. Task Title — N SP | Dependencies: X | DevN

⚠ DevN: watch for conflict with Task X on `filename` — coordination note (if applicable)

- [ ] N.1 Sub-task
- [ ] N.2 Sub-task

### Code to change
- **Edit:** `path/to/file` — what changes and why
- **New file:** `path/to/file` — purpose

### Feasibility: N/10
Justification sentence.
```

**At the bottom of the file, add:**
- A Developer Assignment Summary table (Task | Dev | SP | Parallel timeline)
- An Expected Conflict Files table (File | Tasks that edit it | Resolution approach)
- An ASCII timeline diagram showing parallel tracks

### 8. Create Jira stories (via subagent)

After enriching `tasks.md`, create a Jira story for each task. Follow the create-jira-issue workflow:

**Duplicate check first:**
- Search Jira for existing issues with summaries matching the change name
- Report any found duplicates and ask the user to confirm before proceeding

**For each task, create a story with:**
- **Summary format:** `[<ChangeName>] Task N | Deps: X | DevN — <Task Title>`
  - Keep this exact format — do NOT simplify or rephrase the title
  - The task number and dependencies must stay in the title for traceability
- **Description:** Copy the full task content from `tasks.md` exactly as-is — sub-tasks, Code to change, Feasibility score, conflict warnings, everything
  - Do NOT use the Jira template description format (User Story / Background / Acceptance Criteria)
  - The tasks.md content IS the description
- **Story points:** Match the SP from `tasks.md`
- **Parent epic, sprint, team, and component:** Copy from the sample Jira card (fetch with `fields: ["*all"]` from `.github/jira-sample.md`)
- **Custom fields:** Apply all custom fields from the sample card immediately after creation

Run all MCP calls inside a subagent invocation.

**Report back:**
- A table of all created issue keys and URLs
- Any failed custom field applications with manual steps

### 9. Write Jira URLs back to tasks.md

After all stories are created, update every task heading in `tasks.md` to append the Jira issue URL:

```markdown
## N. Task Title — N SP | Dependencies: X | DevN | [ITDEV-XXXXX](https://netwealth.atlassian.net/browse/ITDEV-XXXXX)
```

This keeps `tasks.md` as the single source of truth — readable locally and directly linked to the live Jira board.

### 10. Update specs based on enriched tasks

After enriching `tasks.md`, review each spec file under `openspec/changes/<name>/specs/` and update any that are now out of sync with the enriched tasks. Only update specs where the tasks introduced new or changed requirements — do not touch specs that are already aligned.

Common gaps to look for:
- A sub-task added a new behaviour not captured in any spec scenario (e.g., "format as structured prompt context" added a new requirement)
- A config field or mode introduced in tasks (e.g., `implementation_mode`) that has no corresponding spec requirement
- A spike task that gates a downstream task — the downstream spec should note the spike dependency

For each spec that needs updating, add or amend requirement/scenario blocks. Do not rewrite existing spec content — append only.

### 11. Update design.md based on enriched tasks

After reviewing specs, check whether `design.md` needs updates. Only update if enrichment introduced materially new information not already covered. Common gaps:

- **New spike gate**: If a spike task was added that gates the full-implementation phase, update the relevant phased-delivery decision to name the spike and its go/no-go condition
- **New infrastructure risk**: If a "Code to change" analysis uncovered a non-obvious constraint (e.g., Docker volume mount must change from `:ro` to read-write), add it as a risk/trade-off with a mitigation note
- **New alternative considered**: If the spike evaluation approach was a deliberate choice over "build speculatively", record it as an alternative considered

Do NOT update `proposal.md` — it is intentionally high-level and should remain stable after the initial proposal is accepted.

---

## Quality Checklist

Before finishing, verify:
- [ ] Every task has: SP, dependencies, dev assignment, code-to-change, feasibility
- [ ] Spike tasks exist for any feasibility score ≤ 5 with unresolvable unknowns
- [ ] Spike tasks are hard dependencies of their downstream implementation tasks
- [ ] Conflict warnings are present wherever two devs edit the same file
- [ ] Developer Assignment Summary table is complete
- [ ] Jira titles preserve the exact `Task N | Deps: X | DevN` format
- [ ] All stories were created under the correct epic
- [ ] Every task heading in `tasks.md` has the Jira issue URL appended
- [ ] Specs updated for any new requirements discovered during task enrichment
- [ ] design.md updated for spike gates, new risks, and infrastructure constraints uncovered during codebase analysis
- [ ] proposal.md left unchanged
