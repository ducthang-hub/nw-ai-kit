---
name: 'find-tech-debt-ai-kit'
description: 'Analyze a codebase to identify the top 5 widespread coding standard violations and produce Jira-ready remediation tasks grouped by file or area to prevent merge conflicts. Use this skill whenever the user asks to find tech debt, identify code quality issues, scan for standard violations, audit the codebase, list anti-patterns, or produce cleanup tasks. Also trigger when the user asks to review skill files for violations, use grep or semantic search to find bad patterns, prioritise fixes by frequency or impact, generate Jira cards for tech debt, or organise coding standard fixes so multiple developers can work simultaneously without conflicts.'
---


# Find Tech Debt

This prompt analyzes the codebase to identify the top 5 widespread coding standard violations, then organises remediation tasks **by area/file** (not by violation type) to avoid merge conflicts when multiple developers work on fixes simultaneously.

## Task Description

You are tasked with:
1. Analyzing the codebase against skill files to identify coding standard violations
2. **Grouping fixes by area/file** so each task can become a separate Jira card without merge conflicts

## What You Should Do

1. **Identify Skill Files**
   - Examine `.agents/skills/*/SKILL.md` files
   - Extract specific rules and requirements

2. **Search for Violations** systematically by:
   - Reading each skill file to understand the specific rules and patterns it enforces
   - Extracting searchable patterns from the rules (regex patterns, code smells, anti-patterns)
   - Using grep_search for exact pattern matching (e.g., specific syntax violations)
   - Using semantic_search for conceptual violations (e.g., architectural issues)
   - Using file_search to identify files that should follow specific patterns
 
3. **Map to Skill Violations**
   For each violation found:
   - **Identify the specific skill file**
   - **Quote the exact line/rule being violated**
   - **Provide concrete examples from the codebase** - **CRITICAL: ALWAYS use forward slashes (/) for ALL file paths, relative to repo root (e.g., src/Foundry/File.cs NOT c:\projects\...\File.cs)**
   - **⚠️ MANDATORY: ALWAYS INCLUDE LINE NUMBERS** - Every violation MUST include the exact line number(s) where it occurs (e.g., `[File.cs:42](path#L42)`). NEVER report a violation without its line number.
   - **Show the correct implementation**

4. **Prioritize by Impact**
   Rank violations by:
   - **Frequency** (how many files affected)
   - **Ease of fix** (automated vs manual)
   - **Standards compliance** (direct instruction violations)
   - **Code quality impact** (maintainability, readability)

5. **Group Tasks by Area (Critical for Merge Conflict Prevention)**
   After identifying violations, reorganise into tasks grouped by:
   - **File or folder** (e.g., "Fix all issues in LogTool.cs")
   - **Component/layer** (e.g., "Fix all issues in Api/ folder")
   - Each task should be independently assignable as a Jira card
   - No two tasks should modify the same file

## Expected Output Format

### Top 5 Violations Summary
| Priority | Violation | Files Affected | Effort | Impact | Instruction Reference |
|----------|-----------|----------------|--------|--------|----------------------|
| ⭐⭐⭐⭐⭐ | Description | ~X files | Low/Med/High | Low/Med/High | [instruction-file.md:27](../../.agents/skills/instruction-file/SKILL.md#L27) |

**⚠️ CRITICAL: Every violation MUST include LINE NUMBERS. See Location column in task tables below.**

### Violations Detail
For each violation type, document the rule and examples (this informs the area-based tasks below).

---

## Jira-Ready Tasks (Grouped by Area)

**CRITICAL**: Tasks are organised by file/area, NOT by violation type. This prevents merge conflicts when multiple developers work simultaneously.

### Task Template

#### TASK-X: Fix tech debt in [Area/File Name]
**Suggested Jira Title**: `Tech Debt: [Area/File Name] - Code Standards Cleanup`

**Scope**: [File path or folder]

**Violations to Fix**:
| Violation | Location | Instruction Reference |
|-----------|----------|----------------------|
| Missing CancellationToken | [FileName.cs:45](../../Path/To/FileName.cs#L45), [FileName.cs:67](../../Path/To/FileName.cs#L67) | [cancellation-tokens.md:27](../../.agents/skills/cancellation-tokens-ai-kit/SKILL.md#L27) |
| Non-structured logging | [FileName.cs:52](../../Path/To/FileName.cs#L52) | [logging-standards.md:42](../../.agents/skills/logging-standards-ai-kit/SKILL.md#L42) |

**Acceptance Criteria**:
- [ ] All listed violations in this file/area are resolved
- [ ] Unit tests pass
- [ ] No new violations introduced

**Estimated Effort**: X hours

**Dependencies**: None (can be worked independently)

---

### Example Task Structure

#### TASK-1: Fix tech debt in Services/UserService.cs
**Suggested Jira Title**: `Tech Debt: UserService.cs - Code Standards Cleanup`

**Scope**: [UserService.cs](../../src/Services/UserService.cs)

**Violations to Fix**:
| Violation | Location | Fix Required |
|-----------|----------|--------------|
| Missing namespace | [UserService.cs:1-7](../../src/Services/UserService.cs#L1-L7) | Add `namespace [ProjectName].Services;` |
| Non-structured logging | [UserService.cs:83](../../src/Services/UserService.cs#L83) | Add structured properties to Logger.Error |
| Generic exception catch | [UserService.cs:81](../../src/Services/UserService.cs#L81) | Add specific exception handlers before generic |

**Acceptance Criteria**:
- [ ] File has proper namespace declaration
- [ ] All Logger calls use structured properties
- [ ] Specific exceptions handled before generic Exception
- [ ] Unit tests pass

**Estimated Effort**: 30 minutes

**Dependencies**: None

---

#### TASK-2: Fix tech debt in Api/ExternalApiClient.cs
**Suggested Jira Title**: `Tech Debt: ExternalApiClient.cs - CancellationToken Propagation`

**Scope**: [ExternalApiClient.cs](../../src/Api/ExternalApiClient.cs)

**Violations to Fix**:
| Violation | Location | Fix Required |
|-----------|----------|--------------|
| CancellationToken not propagated | [ExternalApiClient.cs:99](../../src/Api/ExternalApiClient.cs#L99), [ExternalApiClient.cs:104](../../src/Api/ExternalApiClient.cs#L104), [ExternalApiClient.cs:119](../../src/Api/ExternalApiClient.cs#L119) | Pass cancellationToken to all async calls |

**Acceptance Criteria**:
- [ ] All async methods pass CancellationToken to downstream calls
- [ ] Integration tests pass
- [ ] No breaking changes to public API

**Estimated Effort**: 45 minutes

**Dependencies**: May require interface update first

---

### Task Dependency Graph
```
TASK-0: Update IExternalApi interface (if needed)
    ↓
TASK-1: UserService.cs ──────┐
TASK-2: ExternalApiClient.cs ──┼── Can run in parallel
TASK-3: OrderService.cs ─────┤
TASK-4: PaymentHandler.cs ───┤
TASK-5: NotificationService.cs ─┘
```

---

### Implementation Recommendations

> **🚨 LINE NUMBERS ARE MANDATORY 🚨**
> Every single violation MUST include the exact line number where it occurs.
> Format: `[FileName.cs:42](../../Path/To/FileName.cs#L42)` - the `:42` and `#L42` are REQUIRED.
> A violation report WITHOUT line numbers is INCOMPLETE and UNACCEPTABLE.

- **Each task = One Jira card** - Tasks are scoped to avoid merge conflicts
- **Parallel execution** - Independent tasks can be assigned to different developers
- **Clear acceptance criteria** - Each task has testable completion criteria
- ✅ **CRITICAL: All violations MUST be clickable markdown links WITH LINE NUMBERS - NEVER omit line numbers, NEVER use plain "L45" or "L81"**
- ✅ **MANDATORY: File paths MUST be relative markdown links from output file location**
  - Output file is in `.github/plans/`, so use `../../` to reach source files
  - ✅ CORRECT Format: `[FileName.cs:42](../../Path/To/FileName.cs#L42)` - clickable!
  - ❌ WRONG Format: `L42` or `Line 42` - not clickable!
  - Never use absolute paths (file:/// or c:\projects\...)
  - Never use backslashes (\) - always forward slashes (/)
- ✅ **Tables must use "Location" column (not "Line(s)") with clickable links**
- ✅ Each task must list ALL violations in that file/area
- ✅ Tasks must be independently completable (no hidden dependencies)
- ✅ Effort estimates should be realistic for sprint planning

## Expected Outcome

After running this prompt, you should have:

- ✅ **Prioritized list** of violations (for context)
- ✅ **Area-based tasks** ready to become Jira cards
- ✅ **No overlapping file changes** between tasks
- ✅ **Clear acceptance criteria** per task
- ✅ **Dependency graph** showing task relationships
- ✅ **Effort estimates** for sprint planning
- ✅ **Saved plan file** - The complete analysis MUST be saved to `.github/plans/tech-debt-analysis-[YYYY-MM-DD].md`

## Usage Instructions

To run this prompt:

1. Open the Chat view in VS Code (Ctrl+Alt+I)
2. Type: `/find-tech-debt`
3. Review the violations summary and area-based tasks
4. **Save the complete analysis** to `.github/plans/tech-debt-analysis-[YYYY-MM-DD].md`
5. Create Jira cards from each TASK section
6. Assign tasks to developers (tasks can run in parallel)

## Success Criteria

- ✅ Violations are identified with skill file references
- ✅ **Tasks are grouped by file/area** (not by violation type)
- ✅ **No two tasks modify the same file** (merge conflict prevention)
- ✅ Each task has clear acceptance criteria
- ✅ Each task has effort estimate for sprint planning
- ✅ Dependency graph shows which tasks can run in parallel
- ✅ File paths use forward slashes and relative links

## Quality Checklist
- [ ] **🚨 EVERY VIOLATION HAS A LINE NUMBER** - No exceptions. Every single violation must specify which line(s) it occurs on.
- [ ] **All violations are clickable markdown links (NO plain line numbers like L45)**
- [ ] **Line numbers are consistent** - Link text line number matches URL line number (e.g., `[File.cs:42](path#L42)` not `[File.cs:95](path#L95) - Line 100:`)
- [ ] All file paths are relative links from `.github/plans/` directory
- [ ] All links use forward slashes (/) and are clickable in VS Code markdown preview
- [ ] Tables use "Location" column header, NOT "Line(s)"
- [ ] **Tasks are grouped by file/area, not by violation type**
- [ ] **No two tasks touch the same file** (merge conflict prevention)
- [ ] Each task has a suggested Jira title
- [ ] Each task lists ALL violations in that scope
- [ ] Each task has acceptance criteria
- [ ] Each task has effort estimate
- [ ] Dependency graph is included
- [ ] Skill file references are clickable links with line numbers (e.g., `[SKILL.md:27](path#L27)`)
- [ ] **The complete analysis is saved to `.github/plans/tech-debt-analysis-[YYYY-MM-DD].md`**

## Notes

> **🚨 ABSOLUTE REQUIREMENT: LINE NUMBERS ARE MANDATORY FOR ALL VIOLATIONS 🚨**
> - Every violation MUST specify the exact line number(s) where it occurs
> - A violation without a line number is INCOMPLETE - go back and find the line number
> - Use grep_search or read_file to confirm exact line numbers before reporting

- **NEVER use plain line numbers** - Always use clickable markdown links like `[File.cs:42](path#L42)`, never `L42` or `Line 42`
- **Line numbers MUST be consistent** - The line number in the link text MUST match the line number in the URL (e.g., `[File.cs:42](path#L42)` - both say 42). Never write `[File.cs:95](path#L95) - Line 100:` with mismatched numbers
- **Group by area, not violation** - This is the key differentiator to prevent merge conflicts
- **One file = One task** - Never split a file across multiple tasks
- **Dependencies first** - If interface changes are needed, create a separate task that others depend on
- **Parallel-friendly** - Design tasks so multiple developers can work simultaneously
- **Sprint-ready** - Effort estimates and acceptance criteria enable immediate sprint planning
- **Be comprehensive in discovery** - Read ALL skill files to understand the complete set of standards
- **Prioritize easy wins** - Violations that can be fixed quickly get priority within each task
- **Consider automated tooling** - Suggest Roslyn analyzers or EditorConfig rules where applicable