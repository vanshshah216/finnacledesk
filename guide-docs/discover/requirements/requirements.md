# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI model and return responses with accurate token usage data. The function must handle transient failures with automatic retries and report timing information.

## Functional Requirements

### FR1: Successful API Call
`call_gemini()` creates a Gemini client using the API key from environment variables, calls `generate_content()` with the message text and system instruction, and returns a dictionary containing:
- `reply`: the response text from Gemini (empty string if no text returned)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: total seconds elapsed for the operation (float), including any retry waits

**Test:** Unit test `test_it_returns_the_answer()` checks that the reply field contains Gemini's text.

### FR2: Accurate Token Reporting
Token counts must come directly from Gemini's response `usage_metadata`, never estimated or invented. These numbers are sent to LangSmith for cost tracking via the existing `@traceable` decorator.

**Test:** Unit test `test_it_returns_the_real_token_counts()` verifies that `usage_metadata` contains the exact counts from the response object.

### FR3: Automatic Retry on Failure
When a call to Gemini fails with any exception (network error, 503 overload, etc.), retry automatically with exponential backoff. Allow at most 3 attempts total, with waits of approximately 1s, 2s, 4s between attempts. After 3 failures, raise `GeminiAPIError` with a message including the last exception's details.

**Test:** Unit test `test_a_failure_is_retried()` verifies one failure followed by a successful retry. Unit test `test_it_gives_up_after_three_attempts()` confirms exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Configuration via Environment
The API key is read from the `GEMINI_API_KEY` environment variable (loaded from `.env`). The model name uses the existing `MODEL_NAME` constant. The `@traceable` decorator remains unchanged.

**Test:** All unit tests run with a fake client and test key. Live test `test_live_gemini_answers()` (skipped by default) uses the real API key and verifies positive token counts.

## Guardrails

### GR1: API Key Confidentiality
The API key must never be printed to logs, console output, error messages, or written to any file. It is read once from the environment via `os.getenv()`.

**Enforcement:** No print, log, or string formatting statements include the API key variable. The key check script searches staged files for key patterns before commit.

**Test:** Manual inspection of code and git staged files using the key check command: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` returns nothing.

### GR2: Library Versions Unchanged
The given library versions in `pyproject.toml` and the `@traceable` decorator line must remain exactly as provided.

**Enforcement:** Code review confirms no changes to `pyproject.toml` dependencies or the decorator.

**Test:** Visual inspection of `gemini_client.py` confirms `@traceable` line is intact; `pyproject.toml` diff is empty.

### GR3: Limited Scope
Only `gemini_client.py` changes. The locked test file `tests/test_module1.py` and all given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) remain unchanged.

**Enforcement:** File change tracking and code review.

**Test:** Git status shows modifications only to `gemini_client.py` (and optional new test files).

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
