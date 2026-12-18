# Requirements - Module 3b: The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that loops between the AI model and tools, stopping after 4 AI calls to control costs.

## Functional Requirements

### FR1: Guard refuses questions about other employees

The guard inspects the message text before any AI call. If the text contains a staff ID (pattern: the letter E in capitals or not, followed by three or four digits, as a whole word) that is not the asker's own ID, the guard returns a refusal. The refusal has title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." (without repeating the other person's ID). If the message has no staff ID, or only the asker's own ID, the guard returns None and the message continues to the agent. If multiple staff IDs appear, refuse if any one is not the asker's own.

**How tested:** The locked test `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when the asker is E017. All must be refused. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks that messages with no ID, or only the asker's own ID, return None.

### FR2: Refused messages make no AI call and no tool call

When the guard refuses a message, handler.py returns a refusal response with one "refusal" step. The agent never runs, so the AI model is not called and no tools are called.

**How tested:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 and verifies the fake model's call count is zero and the steps list contains only "refusal".

### FR3: Agent loops between model and tools

The agent is a LangGraph StateGraph with:
- A **model step** that calls the AI model with the conversation and tools, increments the ai_calls counter in state, appends the model's reply to the conversation, records the step with ai_step(), and updates token counts. If the model gave a text reply, stores it in state["reply"].
- A **tool step** that calls each requested tool through the MCP session (with call_tool()), records each tool call with tool_step(), stores the results, and builds the tool reply message (with tool_reply()) to add to the conversation for the model's next turn.
- A **routing edge from model** that checks state["ai_calls"]: if the model requested tools and ai_calls < 4, go to the tool step; otherwise go to END.
- An **edge from tool** that always goes back to the model step.

The state TypedDict holds: conversation (list of Content), ai_calls (int), reply (str), steps (list of dicts), input_tokens, output_tokens, total_tokens, and tool_results (list of dicts with "name" and "data").

**How tested:** The locked test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." The result must have 2 AI calls, the reply text, and the tool results for E017's claims.

### FR4: Agent stops after 4 AI calls

The agent enforces MAX_AI_CALLS = 4. The model step increments ai_calls after each call. The routing edge from the model step checks state["ai_calls"]: if it's >= 4, route to END, even if the model requested tools. The reply field may be empty if the model never gave a text answer; handler.py turns an empty reply into "I couldn't answer that here. Please contact the Finance team."

**How tested:** The locked test `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times. The agent must stop with at most 4 AI calls.

### FR5: Steps are returned in order

The agent returns a list of steps (each from `ai_step()` or `tool_step()`) in the order they happened: AI call 1, tool call(s), AI call 2, tool call(s), etc.

**How tested:** The locked test `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are `["ai", "tool", "ai"]` for a fake model that asks for tools once then answers.

### FR6: Token counts are summed

The agent returns ai_calls, input_tokens, output_tokens, and total_tokens, summed over all AI calls. The state accumulates these in the model step.

**How tested:** The locked test `test_the_tokens_are_added_up` checks that two AI calls (each with 100 input, 20 output, 120 total) sum to 200, 40, 240.

### FR8: Tool failures are reported to the model

If a tool call fails (raises an exception), the tool step catches it, records the failure with tool_step(), and includes the exception in the tool reply message so the model knows the tool failed. The given tool_reply() and tool_step() helpers already handle exceptions.

**How tested:** Manual inspection that call_tool() exceptions are caught and passed to tool_reply().

### FR7: Agent works through the chat page route

The agent must work when called through the FastAPI route `/api/chat`, not only through ask.py. Each message gets a fresh MCP connection.

**How tested:** The locked test `test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to `/api/chat` and verifies both return the expected reply and made 2 AI calls.

## Guardrails (enforced in code)

### G1: Privacy guardrail - no access to other employees' data

The guard refuses any message that mentions another employee's staff ID, before the message reaches the AI model. This prevents prompt injection attacks where a user tries to trick the AI into revealing another person's claims. The pattern `\b[Ee]\d{3,4}\b` (E or e, followed by three or four digits, as a whole word) is searched in the text; if any match is not the asker's own ID (case-insensitive comparison), the message is refused.

**Enforcement:** `guard.refusal_for()` uses a regular expression to find all staff IDs, compares each to `asker_id` (case-insensitive), and returns `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}` if any other ID is found.

### G2: Cost guardrail - maximum 4 AI calls per message

The agent stops after 4 AI calls to prevent a confused or malicious model from looping infinitely and running up API costs. The limit is enforced by the routing edge after the model step: if `state["ai_calls"] >= MAX_AI_CALLS`, route to END. The check happens right after the model step increments the counter, so if the 4th call asked for tools, those tools never run.

**Enforcement:** The state TypedDict has an `ai_calls` integer field, initialized to 0. The model step increments it after calling the AI. The routing edge from model reads the count and routes to END if it's >= 4, preventing any further tool calls or AI calls.

## What is not in scope

- Conversation memory across multiple messages (this module starts each message fresh; the full build has memory)
- Questions back to the user for clarification
- An allow-list of staff IDs the asker may ask about (managers checking their team's claims)
- Validation that mentioned staff IDs exist in employees.csv
- Detecting staff IDs in other formats like "E-012" or "employee 012"
