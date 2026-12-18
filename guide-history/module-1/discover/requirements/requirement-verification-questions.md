# Requirement Verification Questions - Module 1

## Question 1: Response handling when Gemini returns no text
If Gemini's response has no text content (the `text` attribute is empty or None), what should `call_gemini()` return?

**Options:**
- A. Return an empty string `""` for the reply field ✓ **Recommended**
- B. Raise a GeminiAPIError
- C. Retry the call as if it failed
- D. Other (please describe)

**Reason:** The docstring says "reply: the answer's text ("" if there is none)", and an empty response isn't necessarily an error—it's valid data to return.

[Answer]: 

A

## Question 2: What exceptions should trigger a retry?
Which types of exceptions from Gemini should cause a retry attempt?

**Options:**
- A. All exceptions (RuntimeError, network errors, API errors, etc.) ✓ **Recommended**
- B. Only specific API-related exceptions (e.g., 503, rate limit)
- C. Only network/connection errors
- D. Other (please describe)

**Reason:** The test file shows `RuntimeError("503 The model is overloaded")` being retried, suggesting we should retry broadly and let tenacity handle transient issues.

[Answer]: 

A

## Question 3: Duration measurement with retries
When measuring duration, should we include the time spent waiting between retry attempts?

**Options:**
- A. Yes, include all retry waits in the total duration ✓ **Recommended**
- B. No, only count the actual API call time
- C. Count only the successful call's duration
- D. Other (please describe)

**Reason:** From the user's perspective, the full time they wait matters, including retries, so duration should reflect the complete operation.

[Answer]: 

A

## Question 4: GeminiAPIError message after exhausting retries
What message should we include when raising GeminiAPIError after 3 failed attempts?

**Options:**
- A. Include the last exception's message (e.g., "Failed after 3 attempts: 503 The model is overloaded") ✓ **Recommended**
- B. A generic message like "Gemini API unavailable"
- C. Include all attempt details
- D. Other (please describe)

**Reason:** The last error gives context for debugging while keeping the message short, as the rules require.

[Answer]: 

A

## Assumptions

1. **API key validation**: We assume `os.getenv("GEMINI_API_KEY")` will return a valid key; we don't validate it in `call_gemini()`.

2. **Response structure**: We assume Gemini's response always has `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes when the call succeeds.

3. **Tenacity decorator placement**: We'll apply `@retry` decorator to an internal helper function that makes the actual API call, so we can track the total duration including retries from outside the decorator.

4. **Model name**: We'll use the given `MODEL_NAME = "gemini-3.5-flash-lite"` without changing it.

5. **Time precision**: Duration will be measured in seconds as a float (using `time.time()` or similar).
