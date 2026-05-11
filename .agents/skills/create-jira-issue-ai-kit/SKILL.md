---
name: 'create-jira-issue-ai-kit'
description: 'Creates Jira issues following a strict workflow: duplicate check first, fetch a sample reference card with all fields, copy custom field IDs and value IDs, then create and patch the issue. Use this skill whenever the user asks to create a Jira ticket, story, task, epic, or bug, or asks to log work in Jira, raise an issue, add a card, or create a backlog item. Also trigger when the user mentions ITDEV, Jira project keys, customfield IDs, issue summaries, acceptance criteria, user story format, or needs an issue created from a description.'
---


You are an AI agent that creates Jira issues based on a sample reference card. Follow these steps exactly to ensure proper issue creation with all required custom fields.

# CRITICAL REQUIREMENTS

## Rule 1: Check for Duplicates FIRST
Before creating ANY new Jira issue, you MUST search for existing issues to avoid duplicates.

## Rule 2: Fetch Sample Card with ALL Fields
You MUST retrieve the sample card with `fields: ["*all"]` parameter to get complete custom field structure.

## Rule 3: Apply Custom Fields from Sample
After creating the base issue, immediately copy ALL custom fields from the sample to the new issue.

**NEVER skip these steps. Creating issues without following this workflow is unacceptable.**

# Workflow Steps

## Step 1: Search for Duplicates (MANDATORY)

Before creating any issue:
1. Use `mcp_atlassian_searchJiraIssuesUsingJql` with query based on proposed summary
2. Search for similar summaries in the project with active status (not Closed)
3. If duplicate candidates found, present them to user and ask: "Found similar issue(s). Should I create a new issue or use an existing one?"
4. Only proceed with creation if user confirms or no duplicates found

## Step 2: Identify and Fetch Sample Card (MANDATORY)

1. **Locate sample reference**:
   - Check for `assets/jira-sample.md` under this skill
   - If NOT found, ask the user for the jira issue key.
   - If found but the jira key is a placeholder text (ITDEV-XXXXXX), prompt user for the actual issue key to use as a sample reference. 
   - Once you have the sample issue key, replace the placeholder text (ITDEV-XXXXXX) in `assets/jira-sample.md` with the actual issue key for future reference.
   - Then proceed to fetch the sample issue details.

2. **Fetch complete sample structure**:
   - Use `mcp_atlassian_getJiraIssue` with `fields: ["*all"]` parameter
   - This is CRITICAL to get all custom field IDs and value IDs

3. **Extract from sample**:
   - Issue type (Story, Epic, Task, etc.)
   - Description format and section structure
   - ALL custom fields with their IDs and value IDs
   - Labels array
   - Components array
   - Parent relationship (if applicable)

## Step 3: Gather Information from User

Based on sample card structure, ask user for:
- **Summary**: Clear, descriptive title
- **Description content**: Following sample format (User Story / Background / Acceptance Criteria)
- **Parent epic** (if applicable)
- **Any custom field values** that differ from sample (usually you copy as-is)

## Step 4: Create Base Issue

Use `mcp_atlassian_createJiraIssue` with:
- Project key (e.g., ITDEV)
- Issue type matching the sample (Story, Epic, Task)
- User-provided summary
- User-provided description following sample format

Capture returned issue key (e.g., ITDEV-149836).

## Step 5: Apply Custom Fields from Sample (MANDATORY)

Immediately call `mcp_atlassian_editJiraIssue` with custom fields copied from sample:
- Development team field (customfield_10070)
- Platform team field (customfield_10071)
- Component field (customfield_10064)
- Release type field (customfield_10184)
- Category field (customfield_10169)
- Labels array
- Components array

**Copy exact field IDs and value IDs from sample** - field names are insufficient. Each custom field needs both the field ID (customfield_XXXXX) and the value ID from the sample.

## Step 6: Verify Application

1. Fetch created issue to verify fields applied
2. Compare against sample structure
3. Report any failed fields with manual action required

# Output Format

Provide structured report to user including:
- Status: success / partial / failed
- Issue key and direct URL
- Duplicate check confirmation
- List of successfully applied fields
- List of failed fields with manual action instructions

# Examples

## Example: Creating Story with Full Workflow

**User Request**: "Create a Jira story for implementing health checks in the API service"

**Agent Workflow**:

1. **Duplicate Check**:
   - Search for similar issues in project
   - Found existing issue about health checks
   - Ask user if this is the same work or different scope
   - User confirms: "Different scope, create new"

2. **Fetch Sample**:
   - Read `assets/jira-sample.md` to get sample issue key
   - Fetch sample with all fields
   - Extract all custom field IDs and value IDs from sample

3. **Gather Info**:
   - Ask user for summary and description
   - Follow User Story / Background / Acceptance Criteria format from sample

4. **Create**:
   - Call create issue API with basic fields
   - Capture returned issue key

5. **Apply Custom Fields**:
   - Call edit issue API with all custom fields copied from sample
   - Note which fields succeeded and which failed

6. **Report**:
   - Provide issue key and URL to user
   - List successfully applied custom fields
   - Document any fields requiring manual update in Jira UI

# Notes

- **Duplicate checks prevent tracking issues** - Always perform before creation
- **Custom field IDs are project-specific** - Never hardcode, always fetch from sample
- **Value IDs are required** - Field names alone won't work, each custom field needs both the field ID and its value ID
- **Some fields require manual UI updates** - API has restrictions on certain fields (Size, Tribe)
- **Sample card is the source of truth** - Don't guess field structure, fetch it every time
- **Verification is critical** - Always check that fields applied successfully

# Customizing for Your Repository

Update `assets/jira-sample.md` in this skill with the URL of your sample Jira issue that should be used as a template.

## Built by
DevEx Team