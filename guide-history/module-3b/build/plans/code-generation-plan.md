# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regular expressions
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall(r'\b[Ee]\d{3,4}\b', text)` to find all staff IDs in the text
  - [x] Convert `asker_id` to uppercase for comparison
  - [x] Loop through each found ID and check if it's different from the asker's ID (case-insensitive)
  - [x] If any ID is different, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - [x] If no other IDs found, return `None`

## agent.py

- [x] Import required types: `TypedDict` from `typing`, `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `Content`, `Part` from `google.genai.types`
- [x] Import the helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from `model_tools`
- [x] Import `ClientSession` from `mcp`
- [x] Import `time` for timing tool calls

- [x] Define `State` TypedDict with these fields:
  - [x] `conversation: list` (list of Content objects)
  - [x] `ai_calls: int`
  - [x] `reply: str`
  - [x] `steps: list` (list of step dicts)
  - [x] `input_tokens: int`
  - [x] `output_tokens: int`
  - [x] `total_tokens: int`
  - [x] `tool_results: list` (list of dicts with "name" and "data")
  - [x] `session: ClientSession`
  - [x] `asker_id: str`

- [x] Define `async def model_step(state: State) -> State`:
  - [x] Get tools with `await list_tools(state["session"])`
  - [x] Call the model with `await call_model(state["conversation"], tools)`
  - [x] Increment `state["ai_calls"]` by 1
  - [x] Append the model's `content` to `state["conversation"]`
  - [x] If `result["text"]` is not empty, store it in `state["reply"]`
  - [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`
  - [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`
  - [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`
  - [x] Return the updated state

- [x] Define `async def tool_step(state: State) -> State`:
  - [x] Get the last message from `state["conversation"][-1]`
  - [x] Get the tool calls from `last_message.parts` (filter for `function_call`)
  - [x] Create an empty list `calls_and_results` for tool_reply()
  - [x] For each tool call:
    - [x] Record the start time with `time.time()`
    - [x] Try to call `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
    - [x] If it succeeds, store the result; if it fails, catch the exception and store it
    - [x] Calculate elapsed time
    - [x] Append `tool_step(call.name, result_or_exception, elapsed)` to `state["steps"]`
    - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]` (only if successful)
    - [x] Append `(call, result_or_exception)` to `calls_and_results`
  - [x] Build the tool reply message with `tool_reply(calls_and_results)`
  - [x] Append it to `state["conversation"]`
  - [x] Return the updated state

- [x] Define `def route_after_model(state: State) -> str`:
  - [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
  - [x] Get the last message from `state["conversation"][-1]`
  - [x] Check if any part has a `function_call`
  - [x] If yes, return `"tools"`
  - [x] Otherwise, return `END`

- [x] In `async def answer(session, text, asker_id)`:
  - [x] Create the StateGraph with `StateGraph(State)`
  - [x] Add node `"model"` with `model_step`
  - [x] Add node `"tools"` with `tool_step`
  - [x] Add edge from `START` to `"model"`
  - [x] Add conditional edge from `"model"` with `route_after_model`
  - [x] Add edge from `"tools"` to `"model"`
  - [x] Compile the graph with `graph.compile()`
  - [x] Create initial state with:
    - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] All counters (`ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`) = 0
    - [x] `reply` = `""`
    - [x] `steps` = `[]`
    - [x] `tool_results` = `[]`
    - [x] `session` = the passed `session`
    - [x] `asker_id` = the passed `asker_id`
  - [x] Invoke the graph with `await app.ainvoke(initial_state)`
  - [x] Return a dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
