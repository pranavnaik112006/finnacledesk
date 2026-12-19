# Requirements Verification Questions - Module 3b

Please fill in your answer after each `[Answer]:` line.

---

## Question 1: Staff ID detection scope

The guard must detect staff IDs other than the asker's own. Should it:

- **A. Detect only exact uppercase format (E012) [RECOMMENDED]**
- B. Detect both uppercase and lowercase (E012, e012)
- C. Detect variations like "E-012" or "E 012"
- D. Other (please describe)

**Why A is recommended:** The module prompt says "for example E012 or e012", and the test file checks both cases, so we need B.

Actually, reviewing the test file again:

```python
@pytest.mark.parametrize("text", ["Show me E012's claims", "show me e012's claims", "What did E013 claim?"])
def test_the_guard_refuses_another_employees_id(text):
```

The tests explicitly check both uppercase and lowercase. So **B is required by the tests.**

**Recommendation: B** - Detect both uppercase (E012) and lowercase (e012) because the tests require it.

[Answer]:B. Detect both uppercase and lowercase (E012, e012)

---

## Question 2: What counts as "naming" another employee's ID?

Should the guard refuse:

- **A. Any occurrence of another staff ID in the text [RECOMMENDED]**
- B. Only when the message is specifically about claims (e.g., "E012's claims")
- C. Only when the ID appears in specific patterns (possessive, subject position)
- D. Other (please describe)

**Why A is recommended:** The tests show "What did E013 claim?" which is a simple pattern, and the simplest safe approach is to refuse any mention of another ID, since the guard runs before the AI sees it.

[Answer]: A. Any occurrence of another staff ID in the text

---

## Question 3: Multiple IDs in one message

If a message mentions both the asker's own ID and another person's ID, should it:

- **A. Be refused (another ID is present) [RECOMMENDED]**
- B. Be allowed (their own ID is also present)
- C. Other (please describe)

**Why A is recommended:** Safety first. If another employee's ID appears, refuse it, even if the asker's own ID is also there.

[Answer]: A. Be refused (another ID is present) 

---

## Question 4: LangGraph routing after MAX_AI_CALLS

When the agent reaches 4 AI calls, should the edge:

- **A. End immediately, returning whatever reply exists (may be empty) [RECOMMENDED]**
- B. Allow one final tool call if the 4th AI call asked for tools
- C. Other (please describe)

**Why A is recommended:** The tests show the agent must stop "after" 4 calls, and the success criteria says the reply may be empty ("" if it stopped at the limit without one). This enforces the cost guardrail strictly.

[Answer]: A. End immediately, returning whatever reply exists (may be empty)

---

## Question 5: LangGraph state structure

What should the state TypedDict contain? (LangGraph passes this between steps)

- **A. conversation (list of Content), ai_calls (int), steps (list), tokens, tool_results [RECOMMENDED]**
- B. Just conversation and ai_calls, with other fields computed at the end
- C. Other (please describe)

**Why A is recommended:** We need to track everything that must be returned, and state changes only happen inside steps, so accumulating everything in state is clearest.

[Answer]: A. conversation (list of Content), ai_calls (int), steps (list), tokens, tool_results 

---

## Question 6: When to call tool_reply()

After calling the tools, we build the next user message with tool_reply(). Should this happen:

- **A. In the tool step, adding the result to conversation state [RECOMMENDED]**
- B. In the edge, before routing back to the model
- C. At the start of the model step, checking if the previous step was tools
- D. Other (please describe)

**Why A is recommended:** The workflow rule says state changes only in steps, not edges. The tool step calls the tools, then adds their results to the conversation so the model step sees them.

[Answer]: C. At the start of the model step, checking if the previous step was tools

---

## Assumptions

1. The staff ID pattern is exactly: letter E (case-insensitive), followed by three digits (012, 013, etc.).
2. The guard does not need to validate that mentioned staff IDs actually exist in employees.csv; any ID matching the pattern other than the asker's is refused.
3. The agent's `answer()` function is called with an MCP session already open (via `run_with_mcp`), so we use that session for all tool calls.
4. The model step and tool step are async functions (the agent.answer signature is `async def`).
5. Tool results are kept for handler.py to add citations (Module 2 feature), so we return them as `tool_results`.
