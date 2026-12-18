# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Write `_make_api_call(message_text, system_instruction)` helper function inside `gemini_client.py`
- [x] Apply `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] Inside the helper: create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the raw response object

**Why this step:** The `@retry` decorator from tenacity handles the automatic retry logic with exponential backoff. By putting it on a helper function, we can wrap it with timing measurement from the outer function.

### Step 2: Implement the main call_gemini() function body
- [x] Record start time with `start_time = time.time()`
- [x] Try to call `_make_api_call(message_text, system_instruction)` and capture the response
- [x] If all retries fail, catch the final exception and raise `GeminiAPIError` with a message including the exception details
- [x] Extract the reply text from `response.text`, using `""` if empty or None
- [x] Read token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dictionary with keys: `reply`, `usage_metadata` (dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`

**Why this step:** This wraps the retry helper with timing and formats the response according to the function's contract. The duration includes all retry attempts, giving the user the full picture of how long they waited.

### Step 3: Verify implementation matches requirements
- [x] Confirm `@traceable` decorator line above `call_gemini()` is unchanged
- [x] Confirm no API key is printed, logged, or written anywhere
- [x] Confirm using exact API call format from the rules: `genai.Client(...).models.generate_content(...)`
- [x] Confirm token counts come from `response.usage_metadata`, not invented

**Why this step:** Final verification ensures we followed the given constraints and didn't accidentally introduce issues.
