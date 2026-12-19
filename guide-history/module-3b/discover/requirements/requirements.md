# Module 3b Requirements: The Guard and the Agent

## Goal
Add two functions to FinnacleDesk: a guard that blocks questions about other employees' claims before they reach the AI, and an agent that coordinates the AI model and tools in a controlled loop. The agent lets the model choose which tool to call, runs the tool, and feeds the result back until the model has an answer or reaches the safety limit.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The `guard.refusal_for(text, asker_id)` function checks whether the message names any staff ID other than the asker's own. Staff IDs follow the pattern E### (three digits), case-insensitive (E012 or e012). The guard matches only whole words, so "E012" triggers a refusal but "FEE012" does not. If any staff ID in the message is not the asker's, return `{"title": "...", "reason": "..."}` with plain English the employee will read. Otherwise return `None`.

**Test:** Messages "Show me E012's claims" and "What did E013 claim?" asked by E017 are refused. Messages "What is my last claim?" and "Show me E017's claims" asked by E017 are not refused.

### FR2: Agent coordinates AI and tools in a loop
The `agent.answer(session, text, asker_id)` function implements a LangGraph `StateGraph` with three parts:

- **Model step:** calls the AI model with the conversation so far and the available tools. Appends the model's reply to the conversation and records the AI call in the steps.
- **Tool step:** calls each tool the model requested, appends the results to the conversation, and records each tool call in the steps.
- **Routing edge:** after the model step, goes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise ends. After the tool step, goes back to the model step.

The conversation starts with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`. The agent returns a dict with the reply text, the steps in order, the AI call and token counts, and the tool results for the handler's citation logic.

**Test:** A question that needs one tool call makes 2 AI calls (ask for tool, then answer) and returns the reply with steps in order: AI, tool, AI.

### FR3: Agent stops after 4 AI calls
The routing edge checks the AI call count before sending the work to another step. If the count has reached 4, the edge ends the graph even if the model just asked for more tools. The agent returns an empty reply (""), which the handler replaces with "I couldn't answer that here. Please contact the Finance team."

**Test:** A fake model that never stops asking for tools is stopped after 4 AI calls, and the agent returns ai_calls <= 4.

### FR4: Steps are returned in order
The agent records each AI call and each tool call as it happens, so the returned steps list shows the work in the order it was done: AI call 1, tool call, AI call 2, tool call, AI call 3, etc.

**Test:** An answer that uses one tool returns steps with kinds `["ai", "tool", "ai"]`.

## Guardrails

### GR1: Staff ID check happens in code before any AI call
The guard runs in `handler.py` before `agent.answer()` is called. If the guard returns a refusal, the handler returns immediately with a refusal step and no AI call. This guardrail is enforced in code: a prompt can be manipulated, but the execution order in `handler.py` cannot.

**Enforcement:** The handler calls `guard.refusal_for()` first; if it returns a dict, the handler returns a refusal response without calling the agent. The agent never sees the message.

**Test:** A message "Show me E012's claims" asked by E017 returns a refusal response, and the test confirms the fake model's call count is 0.

### GR2: AI call limit is enforced in the routing edge
The agent's routing edge checks `state["ai_calls"] >= 4` before deciding where to go next. If true, the edge returns `END` even if the model's last reply requested tools. This guardrail is enforced in code: the model cannot increment its own call count or bypass the edge's logic.

**Enforcement:** The routing edge's condition is `if state["ai_calls"] >= MAX_AI_CALLS: return END`. The model step increments `ai_calls` after each call, so the edge always has the current count.

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls, confirmed by checking the returned `ai_calls` value and the fake model's internal call counter.

## How Requirements Will Be Tested

1. **Guard unit tests:** `test_the_guard_refuses_another_employees_id` checks that messages with E012, e012, and E013 asked by E017 are refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that messages with no ID or the asker's own ID return None.

2. **Guard integration test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" through the full handler and confirms the response has a refusal, the fake model was never called, and the steps list has only one "refusal" step.

3. **Agent loop test:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for tools once, then answers. Confirms the reply is correct, 2 AI calls were made, and the tool returned the right claims.

4. **Step order test:** `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` after one tool call.

5. **Token aggregation test:** `test_the_tokens_are_added_up` confirms input, output, and total tokens are summed across all AI calls.

6. **Call limit test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools and confirms it's called at most 4 times.

7. **End-to-end test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages via the FastAPI test client to confirm each gets its own MCP connection and both work correctly.

8. **Manual checks (success criteria):** Run `ask.py` with specific questions to confirm handbook search, claims search, and refusal all work through the real MCP server and AI model.
