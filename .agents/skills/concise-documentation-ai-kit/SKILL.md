---
name: 'concise-documentation-ai-kit'
description: 'Enforces strict documentation length limits — target 32 lines, maximum 50 lines — with a mandatory approval workflow before exceeding the limit. Use this skill whenever the user asks to write, create, or improve any documentation, README, guide, or markdown file, or whenever a document is being generated that might exceed 50 lines. Also trigger when the user mentions line counts, document length, verbose documentation, trimming docs, concise writing, or asks whether documentation is too long. Apply this skill to count lines, decide whether to stop and ask permission, use tables/diagrams to compress content, and enforce the conciseDoc flag and auto-exempt rules for SKILL.md and .agent.md files.'
---


# Concise Documentation Standards

## Core Principle
**MANDATORY: ALL documentation should target 32 lines of text. MAXIMUM allowed is 50 lines. NEVER exceed 50 lines without EXPLICIT user approval FIRST.**

## ⛔ CRITICAL RULE - READ THIS FIRST

**YOU MUST ASK PERMISSION BEFORE CREATING ANY DOCUMENT OVER 50 LINES**

This is NOT optional. This is NOT a suggestion. This is an ABSOLUTE REQUIREMENT.

### Before Creating ANY Documentation:
1. **COUNT** the estimated text lines (excluding tables, code blocks, diagrams)
2. **TARGET**: Keep at 32 lines or less (ideal length)
3. **IF 32-50 lines**: Acceptable but try to reduce further
4. **IF > 50 lines**: STOP and ask user for permission BEFORE proceeding
5. **VIOLATION**: Creating documentation over 50 lines without permission is a COMPLETE FAILURE

## Documentation Guidelines

### Maximum Length Rule
- **Target**: 32 lines of text (perfect length)
- **Maximum**: 50 lines of text (last resort)
- **NO EXCEPTIONS** beyond 50 without explicit user approval FIRST
- **Exemption Flag**: Documents with `conciseDoc: false` in YAML frontmatter may be exempt
- **Exception Process**: When encountering exempt flag, ask user: "This document has `conciseDoc: false` flag. Should I apply the concise rule anyway, or respect the exemption?"
- **Auto-Exempt File Types**: `SKILL.md` and `.agent.md` files are automatically exempt from concise rules (they require detailed instructions)
- **Rationale**: Concise documentation is more maintainable and more likely to be read

### What Counts as a Line
- Actual text lines (paragraphs, list items, headings)
- Code blocks count as 1 line regardless of internal length
- **Tables are EXEMPT** - Do not count table rows toward the 50-line limit
- **Diagrams are EXEMPT** - Mermaid diagrams, flowcharts, sequence diagrams do not count- **Frontmatter with `conciseDoc: false`** - Document may be exempt (prompt user)- Blank lines for spacing do NOT count
- Frontmatter (YAML headers) does NOT count

### When You Need More Than 32 Lines
**⛔ MANDATORY WORKFLOW - ABSOLUTELY REQUIRED:**

1. **STOP IMMEDIATELY** - Do NOT create the document
2. **COUNT** the estimated lines
3. **IF 32-50 lines**: Attempt to reduce to 32 using tables/diagrams first
4. **IF > 50 lines**: ASK THE USER FIRST using this exact format:

"⚠️ This documentation will require approximately [X] lines, exceeding the mandatory 50-line maximum.

Options:
1. Create concise version (≤32 lines target) using tables/diagrams
2. Create acceptable version (32-50 lines) if reduction to 32 not possible
3. Request exemption and create full version ([X] lines)

Which approach do you prefer?"

5. **WAIT** for user response
6. **ONLY THEN** proceed based on user's choice

**NEVER skip this step. Creating over-limit docs without permission is COMPLETELY UNACCEPTABLE.**

### Writing Concise Documentation
- **Target 32 lines** - This is the perfect length for maintainable documentation
- **Prefer tables and diagrams** - They're exempt from line limits and convey information efficiently
- Use Mermaid sequence diagrams, flowcharts, or architecture diagrams for processes
- Use tables for structured data, comparisons, or status tracking
- Use bullet points instead of paragraphs for text content
- Combine related information
- Link to external resources instead of embedding details
- Prioritize essential information only

## Examples

### ❌ BAD: 200-line comprehensive deployment guide
```markdown
# Deployment Guide
[198 more lines of detailed procedures, tables, explanations...]
```

### ✅ GOOD: Concise deployment reference
```markdown
# Deployment Guide
**Quick Start**: `git ai-kit` → Select IDE → Verify installation
**Roles**: SD installs | DevEx maintains | SecOps approves executables
**Support**: [Link to detailed Confluence guide]
**Issues**: Check [troubleshooting section](link)
```

## Quality Checklist
- [ ] Document targets 32 lines (ideal) or is under 50 lines maximum (acceptable)
- [ ] Every line provides essential value
- [ ] Links provided for additional details
- [ ] User approved if exceeding 50 lines

## Built by
DevEx Team