# Execution Plan for Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in the `refusal_for(text, asker_id)` function.

**Why:** This function implements the first guardrail: checking for other employees' staff IDs before any AI processing happens.

**How:** Use a regular expression with word boundaries to find staff IDs in the pattern E### (case-insensitive). Extract all matches, check if any are different from the asker's ID, and return a refusal dict or None.

### 2. `agent.py`
**What:** Fill in the `answer(session, text, asker_id)` function.

**Why:** This function implements the agent loop that coordinates the AI model and tools.

**How:** Build a LangGraph `StateGraph` with:
- A `TypedDict` state holding the conversation, counters, steps, results, and identifiers
- A `model_step` node that calls the AI and updates state
- A `tool_step` node that runs requested tools and updates state
- A `route_after_model` edge that checks the call count and tool requests
- Compile the graph, run it with the initial state, and return the final result

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has:
- Unit tests for the guard (refuses other IDs, allows own ID or none)
- Integration test for guard (refused message makes no AI or tool call)
- Agent loop tests (calls tool then answers, correct step order, token aggregation)
- Call limit test (stops after 4 AI calls)
- End-to-end test (two messages through the chat page route)

## What We Will Not Do

**Conversation memory:** The agent starts each message with a fresh conversation containing only the current user message. Multi-turn memory is in the full build, not this module.

**Questions back to the user:** If the agent can't answer, it returns an empty reply. The handler turns that into "I couldn't answer that here. Please contact the Finance team." No follow-up questions are asked.

**Allow-list for tools:** The agent offers all MCP tools to the model on every call. A YAML file that restricts which tools the model can use is in the full build, not this module.

**Error handling beyond basics:** Tool errors are passed back to the model in the tool result. We don't add retry logic or fallback strategies beyond what `model_tools.py` already has.

**Streaming or async UI updates:** The agent runs synchronously from the handler's perspective (async inside `mcp_runtime.run_with_mcp`). No progress updates are sent to the chat page while the agent is thinking.

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py` (state type, model step, tool step, routing edge, graph compilation and execution)
3. Run the tests: `uv run pytest tests/test_module3b.py`
4. Run the manual checks from success criteria with `ask.py`
5. Run `uv run check.py`

This is one unit of work: two functions that work together to guard and coordinate the desk's AI processing.
