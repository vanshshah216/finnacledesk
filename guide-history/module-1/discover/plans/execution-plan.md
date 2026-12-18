# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only empty piece. The imports, constants, error class, and `@traceable` decorator are already in place and working.

**Changes in order:**
1. Add a helper function `_make_api_call()` decorated with `@retry` from tenacity to handle the actual Gemini API call with automatic retries
2. Implement the main `call_gemini()` body that tracks timing, calls the helper, and formats the return dictionary

## Tests to Run

### Unit Tests
1. `uv run pytest tests/test_module1.py` - all existing tests must pass (7 tests, live test skipped by default)

### Integration Tests
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - verify real Gemini response with token counts
3. `uv run check.py` - all 7 checks must pass

### Manual Verification
4. Key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` - must return nothing

## What We Will NOT Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` remain unchanged
- **Not adding** new dependencies to `pyproject.toml` - all required libraries are already listed
- **Not modifying** the `@traceable` decorator or its parameters
- **Not implementing** conversation history handling (that's Module 3)
- **Not adding** image support (already handled in `handler.py`)
- **Not creating** custom logging beyond what's already configured

## Implementation Approach

The retry logic will use tenacity's decorators (`@retry`, `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`) applied to a helper function. The main function will wrap this helper with timing measurement using `time.time()` to capture the full duration including retries.
