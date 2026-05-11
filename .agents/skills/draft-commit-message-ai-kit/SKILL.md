---
name: 'draft-commit-message-ai-kit'
description: 'Generate properly formatted Git commit messages following Netwealth standards. Use this skill whenever the user asks to write a commit message, create a git commit, format a commit, or stage and commit changes. Also trigger when the user mentions conventional commits, Jira issue numbers in commits, commit format, commit subject line length, imperative mood in commits, or supported commit types such as feat, fix, refactor, perf, docs, ci, build, test, or deps. Trigger also when the user asks how to summarise their staged changes, wants to know what to write in a commit, or needs help structuring a multi-line commit body with bullet points.'
---


# Draft Commit Message Prompt

Generate a concise commit message following these rules:

## Format Requirements
- **Maximum 5 lines total**
- **First line**: `JIRA-NUMBER - type: Brief description (max 72 characters)`
- **Blank line**
- **Body**: 1-3 lines describing what changed (bullet points if multiple items)

## Guidelines
1. Start with Jira issue number followed by dash and conventional commit type (build, ci, docs, feat, fix, perf, refactor, test, deps)
2. Use imperative mood ("Add" not "Added", "Fix" not "Fixed")
3. Be concise - focus on WHAT changed and WHY if not obvious
4. Use bullet points for multiple changes
5. No period at end of subject line
6. Keep subject line under 72 characters
7. Supported conventional commit types: build (build system), ci (CI/CD), docs (documentation), feat (new features), fix (bug fixes), perf (performance), refactor (code restructuring), test (testing), deps (dependencies)

## Examples

### Good Examples
```
ITDEV-12345 - feat: Add user authentication with JWT tokens

- Implement JWT token generation and validation
- Add authentication middleware to API pipeline
```

```
ITDEV-67890 - fix: Fix null reference in payment processor

Handle null customer scenario in ProcessPayment method
```

```
ITDEV-11111 - refactor: Update health check endpoints

Add /health/ready endpoint for load balancer readiness checks
```

### Bad Examples
```
Fixed bug
```
❌ No Jira number, too vague

```
ITDEV-12345 - Added new feature that allows users to authenticate using JWT tokens and also refactored the authentication service and updated documentation

- Implemented JWT token generation
- Implemented JWT token validation  
- Added authentication middleware
- Refactored AuthService class
- Updated API documentation
- Added unit tests
```
❌ Too long, too many details

```
ITDEV-99999 - chore: Update package dependencies
```
❌ "chore" is not a supported commit type

## Usage

When you need a commit message:
1. Review the changes made (git diff of staged files only)
2. Extract the Jira issue number from branch name using `git branch --show-current`
3. Draft a message following the format above
4. Keep it under 5 lines
5. Focus on the key changes only

## Template

```
JIRA-NUMBER - type: Brief description of change

- Key change 1
- Key change 2 (if needed)
- Key change 3 (if needed)
```