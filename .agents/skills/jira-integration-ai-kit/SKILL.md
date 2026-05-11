---
name: 'jira-integration-ai-kit'
description: 'Jira Issue Integration Guidelines for reading, fetching, and applying Jira issue context when working on development tasks. Use this skill whenever the user asks about reading a Jira card, fetching Jira issue details from a branch name, extracting issue numbers from branch patterns like feature/ITDEV-12345, looking up story requirements or acceptance criteria, using mcp_atlassian_getJiraIssue or mcp_atlassian_searchJiraIssuesUsingJql, applying ticket context to implementation work, or linking pull requests to Jira issues. Also trigger when the user wants to understand what a branch is for, what requirements a ticket describes, or needs to reference a Jira card before writing or reviewing code.'
---


# Jira Card Integration

## Reading Existing Jira Issues

When working with branches or pull requests that reference Jira issue numbers:

1. **Extract issue number** from branch name pattern: `*{number}*` (e.g., `feature/ITDEV-12345` → `ITDEV-12345`)
2. **Fetch issue details** using `mcp_atlassian_getJiraIssue` or search with `mcp_atlassian_searchJiraIssuesUsingJql`
3. **Understand full context** from issue description, comments, labels, linked pull requests, and custom fields
4. **Apply requirements** from the Jira issue to your work

## Creating New Jira Issues

**For creating new Jira issues, use the dedicated prompt:**

📋 **See:** [create-jira-issue-ai-kit](.agents/skills/create-jira-issue-ai-kit/SKILL.md)

**Do not create Jira issues without following the workflow defined in that prompt.**

## Built by
DevEx Team