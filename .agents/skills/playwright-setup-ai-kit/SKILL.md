---
name: 'playwright-setup-ai-kit'
description: 'Playwright MCP setup and configuration guide for .NET/TypeScript projects. Use this skill whenever the user needs to install Playwright, configure the Playwright MCP server, set up .vscode/mcp.json with a playwright-test server entry, install @playwright/test as a dev dependency, run npx playwright install, create playwright.config.ts, create a tests/seed.spec.ts seed file, or verify that Playwright MCP tools are working. Also trigger when the user asks why Playwright MCP tools are unavailable, how to reload VS Code to activate the MCP server, how to set baseURL or cwd in Playwright config, or why browser navigation is failing in tests.'
---


# Playwright MCP Setup Instructions

Before creating test plans with Playwright, ensure the following setup is complete:

1. **Check if Playwright is installed**
   - Search for `@playwright/test` in the project's `package.json`
   - If missing, add it to `devDependencies` with version `^1.50.1` or latest

2. **Install dependencies**
   ```bash
   cd <project-directory>
   npm install
   npx playwright install
   ```

3. **Configure MCP**
   - **Verify** `.vscode/mcp.json` exists and contains playwright-test server configuration
   - **If already configured correctly**, skip this step
   - **If missing**, create `.vscode/mcp.json` with:
   ```json
   {
     "servers": {
       "playwright-test": {
         "type": "stdio",
         "command": "node",
         "args": [
           "node_modules/@playwright/test/cli.js",
           "run-test-mcp-server"
         ],
         "cwd": "./app-directory"
       }
     }
   }
   ```
   - **If playwright-test server exists but has wrong cwd**, only update the cwd field
   - **IMPORTANT**: Use relative path (e.g., `./app-template`) NOT absolute paths

4. **Create Playwright configuration files (with error handling)**
   - **Check if `playwright.config.ts` already exists** - if yes, skip initial creation
   - **Check if `tests/seed.spec.ts` already exists** - if yes, skip initial creation
   - **If errors occur during setup**, check existing config files for issues
   
   **playwright.config.ts** (create only if missing OR if errors indicate config issues):
   - Include `baseURL: 'http://localhost:4200'` in use config
   - Comment out webServer if app runs manually
   
   **tests/seed.spec.ts** (create only if missing OR if errors occur):
   - **CRITICAL**: Use full URLs (`http://localhost:4200/`) NOT relative paths (`/`)
   - If existing seed file uses relative paths and causes errors, fix it to use full URLs
   - **BEST PRACTICE**: Call `mcp_playwright-te_planner_setup_page()` without parameters - it uses defaults and works reliably
   - **Only if parameters needed**: Check `.vscode/mcp.json` for `cwd` setting
     - If `cwd` is set (e.g., `"cwd": "./app-template"`), use `seedFile: "tests/seed.spec.ts"`
     - If `cwd` is NOT set, use full workspace-relative path: `seedFile: "app-template/tests/seed.spec.ts"`

5. **Ensure the application is running**
   - Before using Playwright MCP tools, the app MUST be running on localhost:4200
   - If not running, start it: `cd <project-dir>; npm start` (background process)
   - Wait for "Application bundle generation complete" message

6. **Developer's responsibility**: Reload VS Code window to activate MCP server
   - Press `Ctrl+Shift+P` → "Developer: Reload Window"
   - After reload, Playwright MCP tools will be available

7. **MANDATORY: Verify setup with 3 MCP tool calls**
   
   You MUST successfully execute these 3 Playwright MCP calls to confirm setup is working:
   
   **Call 1: Setup the page (using defaults)**
   ```typescript
   mcp_playwright-te_planner_setup_page()
   ```
   **Note**: Parameters are optional. Calling without parameters uses defaults and works reliably.
   - If you need to specify parameters, `seedFile` should match the path in `.vscode/mcp.json` cwd setting
   - If `cwd` is set to `"./app-template"`, use `seedFile: "tests/seed.spec.ts"`
   - If `cwd` is NOT set, use full workspace-relative path
   
   Expected: Should successfully initialize the browser and load the seed page
   
   **Call 2: Navigate to verify browser**
   ```typescript
   mcp_playwright-te_browser_navigate({
     url: "http://localhost:4200/",
     intent: "Verify browser navigation"
   })
   ```
   Expected: Should successfully navigate and show page state
   
   **Call 3: Run code to interact with page**
   ```typescript
   mcp_playwright-te_browser_run_code({
     code: "await page.title();",
     intent: "Verify page interaction"
   })
   ```
   Expected: Should execute code and return page title
   
   **⚠️ CRITICAL: browser_run_code LIMITATION**
   - **NEVER use `return` statements in browser_run_code** - they cause infinite timeout
   - **ALWAYS use `console.log()` to output results** instead of `return`
   - ✅ CORRECT: `console.log({ isVisible, count });`
   - ❌ WRONG: `return { isVisible, count };` (will hang forever)
   - This is a known tool bug - code executes but return values never come back
   
   **If any call fails**:
   - Check error message for specific issue (invalid URL, module not found, etc.)
   - Review steps 1-6 above to fix configuration
   - Retry the failing call after fixes
   
   **Setup is NOT complete until all 3 calls succeed**

**Common Errors**:
- **"Cannot navigate to invalid URL"**: Use full URLs not relative paths
- **"Cannot find module"**: Run `npm install` in the project directory
- **"planner_setup_page tool does not exist"**: Reload VS Code window
- **Path issues**: Use relative paths in mcp.json for portability

# Core Principles

1. **Verify before modifying**: Check if files exist and contain correct configuration before creating or updating
2. **Respect tool schemas**: Use only parameters defined in tool schemas - never add extra fields
3. **Honor user-provided paths**: Use exact paths specified by the user without modification
4. **Skip unnecessary operations**: If configuration is already correct, do nothing

# Validation Process

**Before file operations:**
- Check if `.vscode/mcp.json` exists and contains correct Playwright configuration
- If correct → Skip all mcp.json operations
- If missing → Create with required configuration
- If incorrect → Update only necessary parts

**Before tool calls:**
- Verify tool schema for valid parameters
- Use exact seed file path provided by user
- Remove any parameters not in schema

# Common Mistakes to Avoid

**❌ Adding unsupported parameters**
```typescript
// WRONG - 'plan' parameter doesn't exist in schema
mcp_playwright-te_planner_setup_page({
  plan: "Create tests...",
  seedFile: "tests/seed.spec.ts"
})

// BEST - Use without parameters (works reliably)
mcp_playwright-te_planner_setup_page()
```

**❌ Creating files without verification**
```typescript
// WRONG - file might already exist with correct config
create_file({ filePath: ".vscode/mcp.json", content: "..." })
```

**❌ Modifying user-provided paths**
```typescript
// User provides: "app-template/tests/seed.spec.ts"
// WRONG: Changing to "tests/seed.spec.ts"
// CORRECT: Use "app-template/tests/seed.spec.ts" exactly
```

# Decision Framework

| Situation | Action |
|-----------|--------|
| mcp.json exists with correct config | Skip all mcp.json operations |
| mcp.json exists with wrong config | Update only incorrect parts |
| mcp.json missing | Create with required config |
| Tool parameter not in schema | Remove the parameter |
| User provides specific path | Use that exact path |

## Built by
DevEx Team