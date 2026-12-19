# Code Generation Plan - Module 3a

This plan lists the steps to add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. Each step gets a checkbox that I'll tick as I complete it.

## Steps

### 1. Create the input model
- [x] Add `GetMyExpenseClaimsInput` class after the existing `SearchHandbookInput` class
- [x] Make it a Pydantic `BaseModel` with no fields (empty class body or just `pass`)
- [x] Add a docstring: "The checked input of get_my_expense_claims. No fields: the model cannot name an employee."

**Why:** Pydantic validates inputs. An empty model enforces that the tool accepts no arguments, preventing the AI model from specifying an employee ID.

### 2. Add the tool function signature
- [x] Define `get_my_expense_claims(ctx: Context) -> str:` after the `search_handbook` tool
- [x] Add the `@mcp.tool()` decorator above it
- [x] No other parameters beyond `ctx` - the tool takes no inputs

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The `ctx: Context` parameter gives access to request metadata where the asker ID lives.

### 3. Write the tool's docstring
- [x] Write a docstring for the AI model describing what the tool returns
- [x] State: "Returns the expense claims of the employee who is asking"
- [x] List each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State: "Takes no input"
- [x] State: "Returns newest claims first, sorted by submission date"

**Why:** The AI model reads this description to understand when to use the tool and what data format to expect. Clear field descriptions help the model interpret the results correctly.

### 4. Read and validate the asker ID
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking (using the existing helper function)
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request metadata. Cannot determine who is asking.")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker ID is essential for security. Without it, we can't filter claims. The error message must mention "asker" to pass the test. Logging to stderr helps with debugging without breaking the MCP protocol.

### 5. Read the CSV file
- [x] Import `csv` at the top of the file if not already imported
- [x] Import `Path` from `pathlib` at the top if not already imported
- [x] Define the CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the file: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Use `csv.DictReader(f)` to parse it into dictionaries

**Why:** DictReader gives us each row as a dictionary with column names as keys, making it easy to access fields. The path is relative to the server file, so it works from any working directory.

### 6. Filter and collect claims
- [x] Convert the DictReader to a list: `all_claims = list(reader)`
- [x] Filter for the asker: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]`

**Why:** We need to filter to only the employee's own claims for security. Converting to a list first lets us sort it in the next step.

### 7. Sort claims newest first
- [x] Sort by `submitted_on` descending, then `claim_id` descending
- [x] Use: `my_claims.sort(key=lambda c: (c["submitted_on"], c["claim_id"]), reverse=True)`

**Why:** "Newest first" means most recent submission dates come first. The secondary sort by claim_id ensures predictable ordering when dates are identical.

### 8. Return as JSON
- [x] Return `json.dumps(my_claims, ensure_ascii=False)`
- [x] The `ensure_ascii=False` matches the pattern used in `search_handbook`

**Why:** The tool must return a JSON string. The ensure_ascii=False preserves Unicode characters in vendor names or other text fields.

## Implementation Notes

**Existing imports to verify:** The file already has `import json`, `import logging`, `from pathlib import Path`, and `from mcp.server.fastmcp import Context, FastMCP`. I'll add `import csv` if it's not there.

**Pattern to follow:** The `search_handbook` tool shows the complete pattern: input model, decorator, docstring, logging, helper function usage, JSON return.

**Error handling:** If the CSV file is missing, Python will raise `FileNotFoundError` naturally. That's acceptable - it indicates a deployment problem that should stop the tool call.

**Testing strategy:** After writing the code, I'll run pytest first to catch any bugs, then run tools_check.py to see the actual output for E017 and E012.
