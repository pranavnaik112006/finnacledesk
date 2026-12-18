# Execution Plan - Module 3b

## Files to change (in order)

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**How:** Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs in the text. Compare each match to `asker_id` (case-insensitive). If any match is not the asker's own ID, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. Otherwise return `None`.

**Why this order:** The guard runs before the agent, and handler.py already calls it first. This is the simpler of the two functions.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.

**How:**
- Define a `State` TypedDict with: `conversation` (list of Content), `ai_calls` (int), `reply` (str), `steps` (list), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `session` (ClientSession), `asker_id` (str).
- Define `model_step(state)`: Get tools from session with `list_tools()`. Call `call_model(state["conversation"], tools)`. Increment `ai_calls`. Append the model's Content to conversation. If the model gave text, store it in `reply`. Record the step with `ai_step()`. Update token counts. Return the updated state.
- Define `tool_step(state)`: For each tool call in the last message, call `call_tool(session, name, args, asker_id)`, catching exceptions. Record each with `tool_step()`. Build the tool reply message with `tool_reply()` and append it to conversation. Store results in `tool_results`. Return the updated state.
- Define `route_after_model(state)`: If `ai_calls >= MAX_AI_CALLS`, return END. If the last message has tool calls, return "tools". Otherwise return END.
- Build the graph: START -> model -> (route_after_model) -> tools or END. tools -> model.
- Compile and invoke with initial state: conversation = `[Content(role="user", parts=[Part(text=text)])]`, counters at 0, empty lists, session and asker_id passed through.
- Return the final state's reply, steps, counters, and tool_results.

**Why this order:** The agent depends on the guard not raising NotImplementedError, so we implement the guard first. The agent is more complex and uses LangGraph.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module3b.py` - all 12 tests must pass.
2. **Manual test 1:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from the handbook.
3. **Manual test 2:** `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only (E017's last claim).
4. **Manual test 3:** `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI call and no tool call.
5. **Quality check:** `uv run check.py` - all lines must pass.

## What we will not do

- Add conversation memory across messages (the full build has this; this module starts each message fresh).
- Add a feature to ask the user clarifying questions.
- Add an allow-list of staff IDs (for managers checking their team).
- Change the given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`).
- Change how the MCP server works or add new tools.
- Add logging beyond what the given files already do.
