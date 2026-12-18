# Audit Trail - Module 3a

## Start, 2026-12-18T09:20:46Z

**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the given files and existing code
**Decision:** Starting Module 3a fresh; created guide-docs structure and moving to Requirements stage

## Requirements, 2026-12-18T09:23:47Z

**Student said:** "I've answered all the questions. Please continue."

**Done:** Wrote requirements.md with 6 functional requirements, 3 guardrails, and test methods for each

**Decision:** Requirements approved, moving to Execution plan stage

## Requirements corrections, 2026-12-18T09:26:09Z

**Student said:** "1. What should each claim contain? Suggested answer: 'Every column in data/expense_claims.csv.'

2. How are dates written? Suggested answer: 'YYYY-MM-DD, as in the file.'

3. 'Newest first' by which date? Suggested answer: 'The expense date, so 'my last claim' is the first one.' Kiro may recommend the date submitted and say the test requires it. The test doesn't require it. Keep the expense date.

4. What about an empty 'decided by' for a pending claim? Suggested answer: 'Keep it as an empty value. The tests check that every field is there.'

5. What does the error say when there is no asker? Suggested answer: the option that says the asker is missing, such as 'No asker_id in request metadata'. Why: the regression test looks for the word 'asker' in the error. Kiro has recommended 'Authentication required: unable to determine who is asking', which fails that test.

6. Read the file on every call, or keep it in memory? Suggested answer: 'Read it on every call. The file is small, and the answer is always current.'"

**Done:** Corrected requirements: sort by expense_date (not submitted_on), error message says "No asker_id in request metadata", include all fields even when empty, read CSV on every call

**Decision:** Requirements corrected and approved, moving to Execution plan stage

## Requirements final clarifications, 2026-12-18T09:26:44Z

**Student said:** "7. Should the tool take inputs, such as an employee ID or a date range? Suggested answer: 'No inputs at all. The tool reads who is asking from _meta and returns only that person's claims.'

8. What should the tool return for an employee who has no claims, or who isn't in the file? Suggested answer: 'An empty list, as the test expects.'

9. How should the amounts be written? Suggested answer: 'As whole numbers, as they are in the file, with no ₹ sign.'"

**Done:** Clarified FR4 to specify amounts as whole numbers without ₹ symbol; points 7 and 8 were already correctly covered

**Decision:** All requirements finalized and approved

## Execution Plan, 2026-12-18T09:30:21Z

**Student said:** "proceed"

**Done:** Writing execution plan
**Decision:** Waiting for approval before moving to Code Generation Plan

## Execution Plan approval, 2026-12-18T09:31:04Z

**Student said:** "proceed"

**Done:** Execution plan approved, writing code generation plan with 9 implementation steps
**Decision:** Waiting for approval before implementing code

## Code Generation Plan approval, 2026-12-18T09:32:06Z

**Student said:** "proceed"

**Done:** Code generation plan approved, implemented all 9 steps and ran tests
**Decision:** All tests pass, ready for student's done checks

## Finish, 2026-12-18T09:37:15Z

**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3a: the claims tool\"."

**Done:** Updated guide-state.md and audit.md, preparing to stage files and check for keys
**Decision:** Proceeding to stage, check for keys, and commit
