# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (CHANGE)

**What:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are declared with the `@mcp.tool()` decorator. Following the pattern of `search_handbook`, I'll add the new tool here.

**What specifically:**
- Create an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields to enforce zero inputs
- Define the tool function `get_my_expense_claims` with:
  - The `@mcp.tool()` decorator to register it
  - A `ctx: Context` parameter to access request metadata
  - A docstring describing what the tool returns for the AI model
- Inside the function:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raise an error if `asker_id` is None
  - Read and parse `data/expense_claims.csv`
  - Filter claims where `employee_id` matches `asker_id`
  - Sort by `submitted_on` descending, then `claim_id` descending
  - Return as JSON string
  - Log the call to stderr using `logger.info()`

## Tests to Write

No new test files. The existing `tests/test_module3a.py` is locked and contains all required tests:
- `test_the_tool_exists`: Verifies the tool is registered
- `test_an_employee_sees_only_their_own_claims`: Security - E017 sees only EXP-0033
- `test_claims_come_newest_first`: Sort order - E012 sees [EXP-0031, EXP-0027]
- `test_each_claim_has_the_described_fields`: All CSV fields present, correct format
- `test_the_tool_takes_no_inputs`: Input schema has no properties
- `test_a_call_with_no_asker_is_refused`: Error when meta has no asker_id
- `test_an_unknown_employee_gets_no_claims`: E999 returns empty list

## What This Plan Will NOT Do

1. **Not building the agent:** Part 3b will add the agent that decides when to call this tool. This module only builds the tool itself.

2. **Not modifying the chat page:** The chat page in `main.py` or `handler.py` doesn't change. Testing happens through `tools_check.py` and pytest, not through the web UI.

3. **Not changing given files:** These files stay as-is:
   - `mcp_runtime.py` (already handles meta passing)
   - `tests/test_module3a.py` (locked)
   - `data/expense_claims.csv` and `data/employees.csv` (test data)
   - Any other existing files

4. **Not adding authentication:** The asker identity comes from the desk's existing authentication system through `mcp_runtime.py`. This tool trusts that the `asker_id` in meta is correct.

5. **Not adding data validation beyond the input model:** The tool assumes the CSV has the expected structure. If the CSV is missing or malformed, the tool will raise a natural Python exception (FileNotFoundError or CSV parsing error).

6. **Not caching or optimizing:** Each call reads the CSV fresh. This is fine for a laptop tool with small data files.

## Estimated Size

This is one small piece of work: approximately 40-50 lines of code added to one file. The structure follows the existing `search_handbook` pattern, so it's straightforward.
