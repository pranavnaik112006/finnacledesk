# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, filtered by their identity, sorted newest first. This tool enforces data privacy: an employee can only see their own claims, never another employee's data.

## Functional Requirements

### FR1: Identity-based filtering
The tool returns only the expense claims belonging to the employee whose ID is in the request's `_meta.asker_id`. The employee ID comes from the system (the desk's `mcp_runtime.py`), never from the AI model's arguments.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that employee E017 sees only claim EXP-0033. `test_claims_come_newest_first` verifies E012 sees only their two claims (EXP-0031, EXP-0027).

### FR2: No model-controlled inputs
The tool accepts zero input parameters. The AI model cannot specify an employee ID, date range, or any filter. This prevents the model from requesting another employee's data, no matter how the user words their question.

**Test:** `test_the_tool_takes_no_inputs` checks that the tool's input schema has no properties.

### FR3: Sort order - newest first by expense date
Claims are sorted by `expense_date` in descending order (most recent expense first). This means "my last claim" is the first one shown.

**Test:** `test_claims_come_newest_first` verifies that E012's claims appear as [EXP-0031, EXP-0027], matching their expense date order (2026-12-02 before 2026-11-20).

### FR4: Complete claim data
Each claim includes every column from `data/expense_claims.csv`: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on. All fields are present even when empty (like decided_by for pending claims). Dates are in YYYY-MM-DD format as they appear in the file; amounts are whole numbers as they appear in the file, with no ₹ symbol.

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields are present and that expense_date is formatted as YYYY-MM-DD.

### FR5: Return format
The tool returns a JSON array of claim objects. An employee with no claims gets an empty array `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` expects `[]` for employee E999 (not in the data).

### FR6: Missing asker rejection
If the request has no `asker_id` in its `_meta`, the tool raises an error with a message containing the word "asker."

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without meta and checks for an error result with "asker" in the message.

## Guardrails

**Guardrail 1: Identity from system only**
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, the tool raises an error immediately: "No asker_id in request metadata." This prevents any call without a verified identity.

**How enforced:** The tool function's first action is to call `asker_id_from(ctx)`. If it returns `None`, the tool raises an error with a message containing "asker" before reading the CSV. The Pydantic input model has no fields, so the model cannot pass an employee ID as an argument.

**Guardrail 2: CSV data isolation**
The tool filters claims by exact match on `employee_id` field. Only rows where `employee_id == asker_id` are returned. Even if the CSV contains all employees' data, each call sees only the data for one employee. The CSV is read fresh on every call, so the answer is always current.

**How enforced:** The tool reads `data/expense_claims.csv` on every call. After reading, the code filters the list with `[claim for claim in all_claims if claim["employee_id"] == asker_id]`. This happens in the tool's Python code, not in the model's control.

**Guardrail 3: Data setup errors fail immediately**
If `data/expense_claims.csv` is missing or malformed (missing required columns), the tool raises an error rather than returning incorrect or partial data. This ensures that data problems are noticed and fixed, not silently ignored.

**How enforced:** If the CSV file is missing, the file open operation raises `FileNotFoundError`. If a row is missing a required field, the dictionary access raises `KeyError`. Both errors stop the tool immediately.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Identity filtering | Run `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` | PASS: E017 sees only EXP-0033 |
| FR2: No inputs | Run `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` | PASS: input schema has no properties |
| FR3: Sort order | Run `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` | PASS: E012's claims in order [EXP-0031, EXP-0027] |
| FR4: Complete data | Run `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` | PASS: All 8 fields present, date format YYYY-MM-DD |
| FR5: Return format | Run `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` | PASS: Empty list for E999 |
| FR6: Missing asker | Run `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` | PASS: Error with "asker" in message |
| All requirements | Run `uv run pytest tests/test_module3a.py` | All 7 tests pass |
| Integration check | Run `uv run tools_check.py --as E017` | Lists EXP-0033 only |
| Integration check | Run `uv run tools_check.py --as E012` | Lists EXP-0031 and EXP-0027 only |
| Code quality | Run `uv run check.py` | All checks PASS |

## Note on Question 1 Answer

You selected option B ("Return an error message stating 'No claims found'") for employees with no claims, but the locked test `test_an_unknown_employee_gets_no_claims` requires an empty list `[]`. Since the test file cannot be changed, the implementation will return an empty list to pass the test. This is standard REST API behavior: a successful query with zero results returns an empty array, not an error.
