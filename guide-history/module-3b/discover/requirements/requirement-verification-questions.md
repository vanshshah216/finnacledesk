# Requirement Verification Questions for Module 3b

Please answer each question below. Mark your chosen option (A-D or Other) and fill in the `[Answer]:` line.

---

## Question 1: Staff ID pattern matching
The guard needs to detect staff IDs like E012 or e012 in a message. Should it match only complete IDs (whole words), or any occurrence including partial matches like "E0123" or "FEE012"?

**Options:**
- A. Match only whole words (using word boundaries), so "E012" matches but "FEE012" does not. **(Recommended)** — This prevents false positives from invoice numbers or other codes.
- B. Match any occurrence, even if part of a longer string.
- C. Match only uppercase (E012), not lowercase (e012).
- D. Other (please describe)

**Why I recommend A:** Staff IDs in the data files follow the pattern E### exactly, and matching whole words avoids blocking legitimate messages that mention invoice numbers or other codes that happen to contain the pattern.

[Answer]:

A

## Question 2: What if a message mentions multiple employee IDs?
For example: "Compare E012's claims with E014's claims." Should the guard refuse if *any* ID is not the asker's, or only if *all* IDs are different?

**Options:**
- A. Refuse if any ID in the message is not the asker's own. **(Recommended)** — Simplest and most secure: if you name someone else's ID at all, the message is refused.
- B. Refuse only if all IDs mentioned are different from the asker's (allow messages that include the asker's own ID among others).
- C. Count how many different IDs appear and refuse if more than one employee is mentioned.
- D. Other (please describe)

**Why I recommend A:** The guard's job is to block questions about other employees' claims entirely. If someone mentions another employee's ID, even alongside their own, the question likely involves private data we shouldn't process.

[Answer]:

A

## Question 3: Agent loop termination
The agent stops after 4 AI calls. When it hits this limit mid-loop (the model just asked for more tools), should it return an empty reply or try to get a final answer from the model?

**Options:**
- A. Stop immediately and return an empty reply (""). The handler will replace it with "I couldn't answer that here. Please contact the Finance team." **(Recommended)** — Simplest and matches the success criteria's wording.
- B. Make one final AI call without tools enabled, asking the model to answer from what it already has.
- C. Return a custom message like "I ran out of thinking steps. Please rephrase or contact Finance."
- D. Other (please describe)

**Why I recommend A:** The success criteria say the reply can be "" if stopped at the limit, and the handler already has fallback logic to show a sensible message to the user.

[Answer]:

A

## Question 4: Steps tracking order
The agent returns steps in the order they happened. Should tool calls that happen in parallel (if LangGraph ever calls multiple tools at once) be shown in any particular order, or just as they complete?

**Options:**
- A. Show steps strictly in the order they complete. **(Recommended)** — LangGraph in this module will call tools one at a time, so they naturally happen in sequence.
- B. Sort tool calls alphabetically by name when they happen in the same batch.
- C. Preserve the order from the model's tool_calls list.
- D. Other (please describe)

**Why I recommend A:** For this module, the agent will process one tool call at a time, so they complete in a clear sequence. This is the simplest approach.

[Answer]:

A

## Question 5: Tool call errors
If a tool call fails (for example, the MCP server raises an error), should the agent pass the error back to the model so it can try a different approach, or stop immediately?

**Options:**
- A. Pass the error back to the model in the tool result, let it see what went wrong and potentially try again (up to the 4-call limit). **(Recommended)** — Gives the model a chance to recover or try a different tool.
- B. Stop the loop immediately and return an empty reply.
- C. Log the error and pretend the tool returned an empty result.
- D. Other (please describe)

**Why I recommend A:** The model_tools.py file already has logic to put errors in the tool result, and the model can often recover by trying a different query or tool.

[Answer]:

A

## Question 6: LangGraph state structure
The agent's state needs to track the conversation (list of Content objects), AI call count, tokens, steps, and tool results. Should we use a TypedDict with explicit fields, or a plain dict?

**Options:**
- A. TypedDict with explicit fields (conversation, ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results, reply, session, asker_id). **(Recommended)** — Type-safe and self-documenting.
- B. Plain dict — Simpler but less type-safe.
- C. Pydantic BaseModel — Strongest validation but maybe overkill for internal state.
- D. Other (please describe)

**Why I recommend A:** TypedDict gives type hints for IDE support and clarity, without the overhead of Pydantic validation for every state update. LangGraph works well with TypedDict.

[Answer]:

A

## Assumptions

I am assuming:

1. **Staff ID format:** Staff IDs in messages will follow the pattern E### (three digits), case-insensitive, as seen in the data files and test cases.

2. **Agent state management:** The LangGraph graph will pass the MCP session and asker_id through the state so both steps can access them.

3. **Tool results for citations:** The agent returns tool_results as a list of `{"name": tool_name, "data": result}` so the handler can extract handbook citations (Module 2 logic).

4. **Stop condition priority:** The routing edge checks the AI call count *first*, then whether tools were requested. This ensures we never exceed 4 AI calls even if the 4th call requested tools.

5. **Empty message start:** The conversation starts with one Content object: the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.

Please review these assumptions and let me know if any need adjustment.
