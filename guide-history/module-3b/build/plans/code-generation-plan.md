# Code Generation Plan for Module 3b

## Step 1: Implement the guard function
- [x] Import `re` module for regular expression matching
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3}\b'` (word boundary, E or e, three digits, word boundary)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Convert all found IDs to uppercase for comparison
- [x] Check if any found ID is different from the asker's ID (also uppercase)
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}` (or similar clear message)
- [x] If no other IDs found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing` for the state type
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai` (already imported as shown in model_tools.py)
- [x] Import helper functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the `MAX_AI_CALLS = 4` constant

## Step 3: Define the state TypedDict
- [x] Create `AgentState` TypedDict with fields:
  - `conversation: list[types.Content]` - the messages back and forth
  - `tools: list[dict]` - the available tools (from list_tools)
  - `session: ClientSession` - the MCP session
  - `asker_id: str` - who is asking
  - `ai_calls: int` - count of AI calls made
  - `input_tokens: int` - cumulative input tokens
  - `output_tokens: int` - cumulative output tokens
  - `total_tokens: int` - cumulative total tokens
  - `steps: list[dict]` - the "What I did" lines
  - `tool_results: list[dict]` - tool results for citation logic
  - `reply: str` - the final text reply

## Step 4: Implement the model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]` tokens to the state's token counters
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Return the updated state

## Step 5: Implement the tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the tool calls from the last message in the conversation (the model's last reply)
- [x] For each tool call, call `call_tool()` with error handling (wrap in try/except)
- [x] Collect `(tool_call, result_or_exception)` pairs
- [x] For each result, append `{"name": call.name, "data": result}` to `state["tool_results"]` (not exceptions)
- [x] Append `tool_step(call.name, result_or_exception, seconds)` to `state["steps"]` for each tool
- [x] Create the tool reply message with `tool_reply(calls_and_results)` and append to conversation
- [x] Return the updated state

## Step 6: Implement the routing edge
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last message from the conversation (should be the model's reply)
- [x] Check if it has any tool calls (look for parts with function_call)
- [x] If tool calls exist, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build and run the graph
- [x] In the `answer()` function, call `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - `conversation: [types.Content(role="user", parts=[types.Part(text=text)])]`
  - `tools: tools`
  - `session: session`
  - `asker_id: asker_id`
  - All counters at 0, empty lists for steps and tool_results, empty string for reply
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return the result dict from final_state

## Step 8: Verify the implementation
- [x] Check that state changes only happen in model_step and tool_step, not in route_after_model
- [x] Check that all calls to the model use `call_model()` from model_tools
- [x] Check that all tool calls use `call_tool()` from model_tools
- [x] Verify the graph structure matches the requirements: model -> (route) -> tools or END, tools -> model
