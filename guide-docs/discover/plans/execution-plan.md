# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes in this module.

**Changes:**
- Add an empty Pydantic input model class `GetMyExpenseClaimsInput(BaseModel)` with no fields to enforce zero inputs
- Add the `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str`
- Inside the function:
  1. Read `asker_id` from `ctx` using the existing `asker_id_from()` helper
  2. If `asker_id` is `None`, raise an error: "No asker_id in request metadata"
  3. Open and read `data/expense_claims.csv` using Python's `csv.DictReader`
  4. Filter rows where `employee_id == asker_id`
  5. Sort the filtered claims by `expense_date` descending (newest first)
  6. Return the claims as JSON using `json.dumps()`

**Why this file:** The MCP server is where tools are registered. Following the pattern of `search_handbook`, the new tool is added in the same file.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has 7 tests that will verify the implementation:
1. Tool exists in the MCP server
2. Employee sees only their own claims
3. Claims sorted newest first
4. Each claim has all described fields
5. Tool takes no inputs
6. Call without asker is refused
7. Unknown employee gets empty list

## Tests to Run

After implementing the tool:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list only EXP-0031 and EXP-0027
4. `uv run check.py` - all checks must pass

## What We Will Not Do

- **Not changing** `mcp_runtime.py` - it already passes `asker_id` in meta correctly
- **Not changing** `tests/test_module3a.py` - it's locked and complete
- **Not changing** `data/expense_claims.csv` or `data/employees.csv` - they're given data
- **Not adding** caching or optimization - the file is small and reading on every call keeps data current
- **Not adding** pagination, filtering, or search parameters - the tool returns all claims for one employee only
- **Not adding** data validation beyond what CSV parsing provides - malformed data will raise errors naturally
- **Not creating** a separate claims module - following the pattern of `search_handbook`, the tool logic stays in `server.py`

## Import Statements Needed

The file already has these imports:
- `json` - for JSON serialization
- `logging` - for logging to stderr
- `Context` from `mcp.server.fastmcp` - for reading request metadata
- `BaseModel`, `Field` from `pydantic` - for input validation

New imports needed:
- `csv` - for reading the CSV file
- `Path` from `pathlib` - for constructing the file path relative to the server's location

## Summary

One file changes (`finnacle_mcp_server/server.py`), adding approximately 40 lines of code for the tool function, its input model, and its docstring. The implementation reads the CSV on every call, filters by the system-provided asker_id, sorts by expense_date descending, and returns JSON. This is a single, focused unit of work.
