# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a secure tool to the FinnacleDesk MCP server that returns an employee's own expense claims. The tool must enforce a critical security boundary: an employee can only see their own claims, never anyone else's, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who is asking, identified by `asker_id` from the request metadata. Claims are filtered by matching `employee_id` in the CSV to the `asker_id`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033.

### FR2: Sort claims newest first
Claims are returned in descending order by `submitted_on` date. Newest claims appear first in the list. For claims with the same submission date, sort by `claim_id` descending as a secondary sort.

**Test:** `test_claims_come_newest_first` verifies that E012's claims appear as [EXP-0031, EXP-0027], which is newest to oldest.

### FR3: Include all claim fields
Each claim in the returned JSON list contains these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numeric values in rupees.

**Test:** `test_each_claim_has_the_described_fields` verifies that all required fields are present and `expense_date` is in the correct format.

### FR4: No tool inputs
The tool accepts no input parameters. The Pydantic input model has no fields, preventing the AI model from specifying an employee ID or any other filter.

**Test:** `test_the_tool_takes_no_inputs` verifies the input schema has no properties.

### FR5: Handle missing asker
If the request metadata contains no `asker_id`, the tool raises an error with a message indicating the asker is missing.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails with an error mentioning "asker".

### FR6: Handle unknown employees
If the `asker_id` does not match any `employee_id` in the claims CSV (or the employee has no claims), return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies that E999 returns an empty list.

## Guardrails (Security Requirements)

### GR1: Asker identity from system only
The `asker_id` MUST come from `ctx.request_context.meta`, which is set by the desk's `mcp_runtime.py`. It is never read from tool inputs or the AI model's arguments.

**How enforced:** The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` to read the asker. The Pydantic input model has zero fields. The AI model has no way to influence who the asker is.

**Test:** `test_the_tool_takes_no_inputs` confirms no inputs exist.

### GR2: No cross-employee data access
An employee can never see another employee's expense claims through this tool. The filter `employee_id == asker_id` is applied before returning any data.

**How enforced:** The code filters the claims list to include only rows where `employee_id` matches the `asker_id` from meta.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify that employees see only their own claim IDs.

### GR3: Error on missing asker
A call without an `asker_id` in metadata must fail immediately. This prevents accidental or malicious calls that bypass identity checks.

**How enforced:** After reading `asker_id` with `getattr()`, if the value is `None`, the tool raises an exception with a message about the missing asker.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error response.

### GR4: No output to stdout
The MCP server communicates over standard output. Any print statement would corrupt the protocol. All logging goes to standard error only.

**How enforced:** Use `logger.info()` or `logger.error()` for logging, never `print()`. The logger is already configured in `server.py` to write to stderr.

**Test:** Manual verification during testing. The MCP connection must not break.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Only asker's claims | `pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` |
| FR2: Newest first | `pytest tests/test_module3a.py::test_claims_come_newest_first` |
| FR3: All fields present | `pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` |
| FR4: No inputs | `pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` |
| FR5: Missing asker fails | `pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` |
| FR6: Unknown employee → empty | `pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` |
| GR1-3: Security enforced | All pytest tests above |
| GR4: No stdout | Manual: `uv run tools_check.py --as E017` completes without protocol errors |
| Integration | `uv run check.py` runs all checks |

Success is achieved when `uv run pytest tests/test_module3a.py` shows all tests passed, and the tools_check.py script correctly returns claims for E017 and E012 as specified in the success criteria.
