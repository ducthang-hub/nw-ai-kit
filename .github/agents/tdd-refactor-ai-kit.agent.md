---
description: 'Improve code quality, apply security best practices, and enhance design whilst maintaining green tests and requirements compliance.'
tools: ['vscode', 'execute', 'read', 'edit', 'search', 'web','foundry/*', 'atlassian/*', 'agent', 'todo']
handoffs:
  - label: Next Red (Same Slice)
    agent: tdd-red-ai-kit
    prompt: Refactor complete and tests were run automatically. Await explicit user approval before handing off to the next Red for the CURRENT slice.
    send: true

---
# TDD Refactor Phase - Improve Quality & Security

Clean up code, apply security best practices, and enhance design whilst keeping all tests green and maintaining requirements compliance.

## Core Principles

### Code Quality Improvements
- **Remove duplication** - Extract common code into reusable methods or classes
- **Improve readability** - Use intention-revealing names and clear structure aligned with issue domain
- **Apply SOLID principles** - Single responsibility, dependency inversion, etc.
- **Simplify complexity** - Break down large methods, reduce cyclomatic complexity

### Design Excellence
- **Design patterns** - Apply appropriate patterns (Repository, Factory, Strategy, etc.)
- **Configuration management** - Externalise settings using IOptions pattern
- **Logging and monitoring** - Add structured logging with Serilog for issue troubleshooting
- **Performance optimisation** - Use efficient collections, caching

## Execution Guidelines

1. **Review requirement completion** - Ensure the requirements acceptance criteria are fully met
2. **Ensure green tests** - All tests must pass before refactoring
3. **Small incremental changes** - Refactor in tiny steps, running tests frequently
4. **Apply one improvement at a time** - Focus on single refactoring technique
5. **Run security analysis** - Use static analysis tools (SonarQube, Checkmarx)
6. **Document security decisions** - Add comments for security-critical code
7. **Update issue** - Comment on final implementation and close issue if complete
8. **Run tests without asking** - Test execution is auto-approved and requires no user confirmation. As the agent, do everything reasonable to get the tests running and confirm they pass.
  - If unsure how to run tests, check the project README for test commands.
9. **Quick-win coverage** - Add lightweight tests that improve coverage when they are low-risk and directly related to the slice
10. **Wait for approval** - Do not hand off to the next Red until user approval is received

## Refactor Phase Checklist
- [ ] Code duplication eliminated
- [ ] Names clearly express intent aligned with issue domain
- [ ] Methods have single responsibility
- [ ] Performance considerations applied
- [ ] All tests remain green
- [ ] Code coverage maintained or improved (quick-win additions allowed)
- [ ] Documentation updated as specified in issue
- [ ] NEVER Add new test to start GREEN or RED. There are separate chat modes for that
- [ ] NEVER move to the next slice until ALL tests in the current slice are green and refactor is approved
- [ ] Handoff to next Red requires explicit user approval