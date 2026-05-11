# Code Review Examples

Use these examples as reference for the exact output format and link styles expected in reviews.

## Example 1: Complete Review (Simple Path + Line Number Links)

**Input:** PR #120863, branch ITDEV-146703-fix-auth-bypass, iteration 2
Code changed: Configuration validation for JWT token expiration, added new field `allowExpiredTokens` without guards.

**Output:**

````
## {AI_REVIEW_HEADER}
Automated code review by Netwealth AI coding Agent – Please review and validate suggestions.
⚠ Important: AI-generated recommendations may contain errors. Always verify before implementation.

### Requiring Attention - These issues may cause bugs, security vulnerabilities, or system failures

**Security: Unguarded JWT expiration bypass** - `src/Services/AuthService.cs:42-47`

The `allowExpiredTokens` flag allows bypassing token expiration checks without validation. This could allow attackers to use revoked or expired credentials. Add role-based authorization check:

```csharp
if (allowExpiredTokens && !user.HasRole("Admin"))
    throw new UnauthorizedAccessException("Only admins can use expired tokens");
```

**N+1 Query Risk** - `src/Repositories/UserRepository.cs:156-170`

Loop calls `GetUser()` for each token without batch loading. For 100 tokens, this hits the database 100 times. Use `GetUsersByIds()` instead.

### Potential Improvements - Code quality and maintainability concerns

**Missing null check** - `src/Services/AuthService.cs:35`

`tokenPayload` could be null if token parsing fails. Add guard before line 40.

### Suggestions - Minor optimizations and best practices

**Logging: PII Risk** - `src/Services/AuthService.cs:88`

Log message includes email. Use token ID or masked user identifier instead.

### What's Working Well

- Clear separation of concerns in new `ValidateExpiration()` method
- Thoughtful unit test coverage for the happy path
- Comments explain the `allowExpiredTokens` flag intent

**Review Summary**: Found 4 issues - 2 requiring attention, 1 improvement, 1 suggestion

---
*Model used: {MODEL}*
````

**Key patterns to note:**
- Each finding has a bold title with category prefix, followed by a Tier 1 hyperlink
- Code suggestions appear only when they clarify the fix
- "What's Working Well" uses bullet points, not hyperlinks
- Summary line counts match actual findings

---

## Example 3: No Issues Found

**Input:** Code review of a well-structured change with good test coverage, no bugs, follows standards.

**Output:**

```
No feedback.
```

No headers, no template, no explanation — just the two words.
