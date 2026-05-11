---
name: 'raise-pull-request-ai-kit'
description: 'Create or update pull requests in Azure DevOps following Netwealth standards. Use this skill whenever the user wants to raise a PR, open a pull request, push a branch and create a PR, update an existing PR description, or submit changes for review in Azure DevOps. Also trigger when the user asks how to push commits to a remote branch before creating a PR, how to write a PR title or description from commit history, how to use mcp_ado_repo tools to get repository IDs or create pull requests, how to check for uncommitted changes before raising a PR, or how to handle branch naming conventions when targeting master or main.'
---

# Raise Pull Request Prompt

Create or update a pull request for the current branch following Azure DevOps standards.

## Overview

This prompt handles two scenarios:
1. **Creating a new PR** - When no PR exists for the current branch
2. **Updating an existing PR** - When a PR already exists, push new commits and update the description

## Prerequisites

Before creating/updating a PR, ensure:
1. Changes are committed to the current branch
2. Branch name follows pattern: `JIRA-NUMBER-description`

## Steps

### Step 1: Check for Uncommitted Changes

**CRITICAL**: Check if there are any uncommitted changes before proceeding:

```powershell
git status
```

**If there are uncommitted changes**:
1. Inform the user there are uncommitted changes
2. Ask if they want to commit them now
3. If yes, use the draft-commit-message prompt to create the commit
4. If no, ask if they want to proceed with just the existing commits

**If there are no changes and no commits to push**:
1. Check if there are any commits ahead of the remote: `git log --oneline origin/master..HEAD` (or origin/main)
2. If no commits to push, inform the user there's nothing to create/update a PR with
3. Stop - do not proceed to create or update a PR

**Only proceed to Step 2 if**:
- All changes are committed, OR
- User confirmed to proceed with existing commits only

### Step 2: Extract Context and Verify Commits

Get required information:
```powershell
# Get current branch name (contains Jira issue number)
git branch --show-current

# Get remote repository URL
git remote get-url origin

# CRITICAL: Check ALL commits that will be in the PR
git log --oneline origin/master..HEAD
# OR if default branch is main:
git log --oneline origin/main..HEAD

# CRITICAL: Review the actual final changes (net diff)
git diff origin/master...HEAD
# OR if default branch is main:
git diff origin/main...HEAD
```

**Important**: 
- The PR will include ALL commits from the target branch to HEAD, not just the last commit
- Review commit messages to understand the development history
- **Use `git diff` to see the ACTUAL final changes** - this shows what's really different, ignoring intermediate changes that were reversed

**Example**: If commits added PowerShell files then later removed them, `git log` shows both commits, but `git diff` shows no PowerShell changes. Only describe what's in the final diff.

### Step 3: Transition Jira Issue and Retrieve Final Status

Extract the Jira issue number from the branch name (e.g., `ITDEV-12345`) and transition to development state, then retrieve the final confirmed status for the PR description.

**If no Jira issue number can be extracted from the branch name**:
- Proceed to Step 4 (no Jira operations required)
- In Step 7/8, use `**Card Status**: Not tracked (branch does not follow JIRA-NUMBER pattern)` in the PR description
- Continue normally with PR creation/update

**If Jira issue number IS extracted from the branch name**:

1. **CRITICAL: Fetch the current issue status** (this is MANDATORY - do NOT skip):
```
mcp_atlassian_getJiraIssue
- issueIdOrKey: ITDEV-12345
```

2. **Extract `fields.status.name`** from the response. This is the ACTUAL current status. Check it:
   - **If the status is "In Progress" OR "In Development"**: You are done. Record this final status for Step 7/8, then continue to Step 4.
   - **If the status is terminal/exceptional** (e.g., "Done", "Closed", "Cancelled", "Blocked", "On Hold"): Record this final status for Step 7/8. Inform the user these states cannot be transitioned. Continue to Step 4 WITHOUT attempting transition.
   - **If the status is any other state** (e.g., "To Do", "Backlog", "In Refinement", "Ready for Development"): Proceed to step 3 to transition forward.

3. **Fetch available transitions**:
```
mcp_atlassian_getTransitionsForJiraIssue
- issueIdOrKey: ITDEV-12345
```

4. **Search for transition to "In Development"**:
   - Look through the transitions list for one that leads to "In Development"
   - The transition name often contains "In Dev" or "In Development"
   - Extract the `id` field from that transition
   - **If "In Development" transition exists**: Use it. Apply the transition:
     ```
     mcp_atlassian_transitionJiraIssue
     - issueIdOrKey: ITDEV-12345
     - transition: { "id": "<the-id-you-found>" }
     ```
   - **If "In Development" transition does NOT exist**: Search for "In Progress" transition instead and apply that
   - **If NEITHER "In Development" NOR "In Progress" exists**: Inform user, record current status for Step 7/8, and continue to Step 4

5. **After transitioning (if you applied a transition in step 4)**, IMMEDIATELY fetch the issue again to confirm the final status:
```
mcp_atlassian_getJiraIssue
- issueIdOrKey: ITDEV-12345
```

6. **Extract `fields.status.name` from the updated response**. This is your FINAL status. Use this value (and ONLY this value) for Step 7/8. Record it now before proceeding.

7. Continue to Step 4 with the final confirmed status stored.

### Step 4: Push Branch to Remote

**CRITICAL**: Always push commits before creating or updating a PR. This ensures all local commits are visible in the PR.

```powershell
# For new branches or first push
git push -u origin <branch-name>

# For updating existing remote branch with new commits
git push
```

Verify the push was successful and all commits are on the remote.

### Step 5: Get Repository Information

**CRITICAL**: Azure DevOps requires the repository ID (GUID), not the repository name.

Use MCP tool to get repository details:
```
mcp_ado_repo_get_repo_by_name_or_id
- project: Extract from remote URL (e.g., "Nuget-Library")
- repositoryNameOrId: Extract from remote URL (e.g., "Netwealth.Templates.Prompts")
```

This returns:
- Repository ID (GUID format) - needed for all PR operations
- Default branch (e.g., "refs/heads/master" or "refs/heads/main")

**DO NOT assume** the target branch - always use the `defaultBranch` value from the response.

### Step 6: Check for Existing PR

Before creating a new PR, check if one already exists for this branch:

```
mcp_ado_repo_list_pull_requests_by_repo_or_project
- repositoryId: Use the GUID from Step 4
- sourceRefName: refs/heads/<current-branch-name>
- status: Active
```

**If PR exists**: Skip to Step 8 to update the PR description  
**If no PR exists**: Continue to Step 7 to create a new PR

### Step 7: Create New Pull Request

**Only if no PR exists from Step 5**

Use MCP tool with **repository ID** (not name):
```
mcp_ado_repo_create_pull_request
- repositoryId: Use the GUID from Step 4 (e.g., "7c464d5f-fece-4eca-9dbe-c1aa132c161b")
- sourceRefName: refs/heads/<current-branch-name>
- targetRefName: Use defaultBranch from Step 4 (e.g., "refs/heads/master")
- title: Use same format as commit messages: "JIRA-NUMBER - type: Brief description" (max 72 chars)
  See draft-commit-message prompt for format details and conventional commit types
- description: Brief summary, card status, and changes list (see template below)
- workItems: Extract Jira issue number from branch name (numeric only)
```

**IMPORTANT**: The description MUST include the card status retrieved in Step 3 (use the `status.name` field from the Jira issue).

Skip to Step 9.

### Step 8: Update Existing Pull Request

**Only if PR already exists from Step 5**

Before updating, review the actual changes. Use the default branch retrieved in Step 5 (do NOT hard-code master or main):
```powershell
# Retrieve from Step 5 response: targetBranch = defaultBranch (e.g., "refs/heads/master" or "refs/heads/main")
# Extract branch name: $branchName = $targetBranch -replace 'refs/heads/', ''

# See what actually changed (net diff) - use the ACTUAL default branch, not assumed
git diff origin/$branchName...HEAD
```

Use MCP tool to update the PR description with latest information:
```
mcp_ado_repo_update_pull_request
- repositoryId: Use the GUID from Step 4
- pullRequestId: From Step 5 response
- description: Brief summary, card status, and updated changes list (see template below)
```

**CRITICAL**: Base the description on `git diff` output (actual final changes), NOT on commit messages. Intermediate changes that were reversed should not appear in the PR description. Always include the current card status from Step 3.

**Note**: The new commits are already visible in the PR after Step 3 (push). This step only updates the description to reflect the latest changes.

### Step 9: Confirm Success

Provide user with:
- ✅ PR number (and whether it was created or updated)
- 🔗 Direct link to PR: `https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequest/{prId}`
- Associated work item number
- Card status (e.g., "🟦 Backlog (To Do)") - retrieved from Step 3
- Number of commits in the PR

## PR Title Format

**CRITICAL**: Use the exact same format as commit messages defined in `draft-commit-message.prompt.md`:

```
JIRA-NUMBER - type: Brief description (max 72 characters)
```

**Conventional commit types**: build, ci, docs, feat, fix, perf, refactor, test, deps

**Examples**:
- `ITDEV-12345 - feat: Add user authentication with JWT tokens`
- `ITDEV-67890 - fix: Fix null reference in payment processor`
- `ITDEV-11111 - refactor: Update health check endpoints`

## PR Description Template

```markdown
Brief one-sentence summary of what this PR does.

**Card Status**: [Status name from Jira] (e.g., "Backlog", "In Progress")

## Changes
- [Most significant functional change]
- [Second most important change]
- [Third important change]
- [Documentation updates or typo fixes - at the end]

---
Generated by Netwealth AI Kit
```

**CRITICAL Ordering Rules**:
1. **Order by significance and impact** - Most important functional changes first
2. **Group by category**: New features → Bug fixes → Refactoring → Documentation
3. **Documentation and typo fixes always at the end** - These are least critical
4. **Use `git diff` to determine actual changes** - Don't list intermediate changes that were reversed

**Good example**:
```
## Changes
- Add sync-ai-config.sh with secure mktemp implementation
- Add instrument-ai-kit scripts for repository setup
- Standardize file naming with -ai-kit suffix
- Update README.md branding
- Fix typos in documentation
```

**Bad example**:
```
## Changes
- Fix typo in README
- Update documentation
- Add major new sync script
- Rename some files
```

**Note**: Keep it concise - just a brief intro sentence and the changes list. No Benefits or Technical Details sections. Always include the "Generated by Netwealth AI Kit" footer.

## Common Errors and Solutions

### ❌ PR description shows wrong card status or unconfirmed status
**Cause**: Using an assumed, guessed, or unverified status instead of fetching the actual status from Jira API  
**Solution**: ALWAYS call `mcp_atlassian_getJiraIssue` to fetch the real status before using it. ALWAYS confirm the final status again after transitioning with another `mcp_atlassian_getJiraIssue` call. Never assume or make up a status.

### ❌ PR description shows intermediate state (Ready for Development) instead of target state (In Development)
**Cause**: Stopped transitioning at an intermediate state instead of continuing to the target "In Development" or "In Progress" state  
**Solution**: After each transition, fetch the status again. If the status is not yet "In Development" or "In Progress", fetch transitions again and continue transitioning. Do not stop at intermediate states.

### ❌ "A project name is required"
**Cause**: Using repository name instead of repository ID  
**Solution**: Always call `mcp_ado_repo_get_repo_by_name_or_id` first to get the repository GUID

### ❌ Target branch not found
**Cause**: Assuming target branch is "main" when it's actually "master" (or vice versa)  
**Solution**: Always use the `defaultBranch` field from repository details

### ❌ Azure CLI fails with ImportError
**Cause**: Azure CLI (az repos) has DLL loading issues on some Windows environments  
**Solution**: Use MCP tools instead of Azure CLI commands

### ❌ Branch not found on remote
**Cause**: Branch hasn't been pushed yet  
**Solution**: Push branch with `git push -u origin <branch-name>` before creating PR

### ❌ Trying to create PR with no commits
**Cause**: No commits exist ahead of the target branch, or all changes are uncommitted  
**Solution**: Check `git status` first. If uncommitted changes exist, ask user to commit. If no commits exist, don't create a PR

### ❌ PR only shows last commit instead of all commits
**Cause**: Creating PR before pushing all local commits to remote  
**Solution**: Always verify all commits with `git log --oneline origin/<target>..HEAD` and push before creating PR

### ❌ New commits not appearing in existing PR
**Cause**: Forgot to push after making new commits  
**Solution**: Always push with `git push` before checking or updating the PR

### ❌ PR description doesn't reflect latest changes
**Cause**: PR was created earlier with different changes, and description wasn't updated  
**Solution**: Use `mcp_ado_repo_update_pull_request` to rewrite the description when adding new commits

### ❌ Jira issue is in a terminal state (Done, Closed, Cancelled, Blocked, etc.)
**Cause**: The issue cannot be transitioned forward because it's in a terminal or exceptional state  
**Solution**: Inform the user of the card status and proceed with PR creation without transitioning. The issue status will be reported in the PR description for transparency.

## Tools Reference

### Required MCP Tools
1. `mcp_ado_repo_get_repo_by_name_or_id` - Get repository ID and default branch
2. `mcp_ado_repo_list_pull_requests_by_repo_or_project` - Check if PR already exists
3. `mcp_ado_repo_create_pull_request` - Create a new PR
4. `mcp_ado_repo_update_pull_request` - Update existing PR description

### Alternative: Azure CLI (Not Recommended)
The `az repos pr create` command may fail on Windows with DLL errors. Always prefer MCP tools.

## Example Workflows

### Example 1: Creating a New PR

```
1. User: "raise a pr"
2. Agent: Check git status → no uncommitted changes
3. Agent: Get branch name → "ITDEV-142609-fix-prompts"
4. Agent: Check commit history → 3 commits to be included
5. Agent: Extract project and repo from git remote URL
6. Agent: Call mcp_ado_repo_get_repo_by_name_or_id
   - Returns: id = "7c464d5f-fece-4eca-9dbe-c1aa132c161b"
   - Returns: defaultBranch = "refs/heads/master"
7. Agent: Push all commits → git push
8. Agent: Check for existing PR → mcp_ado_repo_list_pull_requests_by_repo_or_project
   - Returns: No active PR found
9. Agent: Call mcp_ado_repo_create_pull_request with:
   - repositoryId = "7c464d5f-fece-4eca-9dbe-c1aa132c161b" (GUID, not name!)
   - targetRefName = "refs/heads/master" (from defaultBranch, not assumed!)
   - sourceRefName = "refs/heads/ITDEV-142609-fix-prompts"
   - description = "Brief summary.\n\n**Card Status**: To Do\n\n## Changes\n- Change 1\n- Change 2\n- Change 3"
   - workItems = "142609"
10. Agent: Confirm with PR link and commit count
```

### Example 2: Updating an Existing PR

```
1. User: "raise a pr" (after making more commits)
2. Agent: Check git status → no uncommitted changes
3. Agent: Get branch name → "ITDEV-142609-fix-prompts"
4. Agent: Check commit history → 5 commits (2 new since PR was created)
5. Agent: Review actual changes → git diff origin/master...HEAD
6. Agent: Extract project and repo from git remote URL
7. Agent: Call mcp_ado_repo_get_repo_by_name_or_id
   - Returns: id = "7c464d5f-fece-4eca-9dbe-c1aa132c161b"
   - Returns: defaultBranch = "refs/heads/master"
8. Agent: Push new commits → git push
9. Agent: Check for existing PR → mcp_ado_repo_list_pull_requests_by_repo_or_project
   - Returns: PR #108342 exists for this branch
10. Agent: Call mcp_ado_repo_update_pull_request with:
   - repositoryId = "7c464d5f-fece-4eca-9dbe-c1aa132c161b"
   - pullRequestId = 108342
   - description = "Brief summary.\n\n**Card Status**: In Progress\n\n## Changes\n..." (based on git diff output with current card status)
11. Agent: Confirm PR was updated with link and new commit count
```

## Key Learnings

1. **Check for uncommitted changes first** - use `git status` before proceeding
2. **Don't create PR with no commits** - verify there are commits to push with `git log --oneline origin/<target>..HEAD`
3. **Ask user about uncommitted changes** - offer to commit them or proceed without them
4. **Always use repository ID (GUID)**, never the repository name in PR creation
5. **Never assume the target branch** - always get it from repository details
6. **Azure CLI is unreliable** on Windows - use MCP tools instead
7. **Extract numeric Jira ID** from branch name for workItems parameter
8. **Get repository details first** before attempting to create PR
9. **Verify ALL commits are pushed** to remote before creating/updating PR
10. **The PR includes ALL commits** from target branch to HEAD, not just the last commit
11. **Check for existing PR** before creating a new one - use `mcp_ado_repo_list_pull_requests_by_repo_or_project`
12. **Update PR description** when adding new commits to keep it current with `mcp_ado_repo_update_pull_request`
13. **Push commits first** - new commits appear automatically in the PR after pushing, only description needs updating
14. **Keep PR descriptions concise** - brief summary and changes list only, no Benefits or Technical Details sections
15. **Use `git diff` to determine actual changes** - base PR description on final diff, not commit history, to avoid listing intermediate changes that were reversed
16. **Include card status in PR summary** - fetch issue status in Step 3 and report it in the PR description for transparency on card state
17. **NEVER assume or fabricate Jira status** - ALWAYS call `mcp_atlassian_getJiraIssue` to fetch the actual current status first
18. **ALWAYS confirm final status AFTER transitioning** - call `mcp_atlassian_getJiraIssue` again immediately after applying a transition to verify it succeeded
19. **Use ONLY the fetched final status in PR description** - never use an intermediate or assumed status; the status in the PR must be confirmed from Jira
20. **Target "In Development" or "In Progress" explicitly** - do not stop at intermediate states like "Ready for Development"; keep transitioning until reaching one of the two target states or hitting a terminal state
21. **If a transition fails or intermediate state is reached, fetch status again** - do not assume the transition worked; always verify with a fresh API call

---
Generated by Netwealth AI Kit