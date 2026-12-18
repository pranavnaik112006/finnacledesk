# Code Generation Plan - Module 3a

## Step 1: Add import statements
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

**Why:** `csv.DictReader` reads the CSV file, and `Path` constructs the file path relative to the server's location.

## Step 2: Create the empty input model
- [x] Add class `GetMyExpenseClaimsInput(BaseModel)` with `pass` as its body
- [x] Place it after `SearchHandbookInput` and before the tool function

**Why:** The Pydantic model enforces that the tool accepts no input fields. Even though it's empty, declaring it makes the "no inputs" rule explicit in the code.

## Step 3: Write the tool's docstring
- [x] Write a docstring that describes what the tool returns: a JSON list of the calling employee's expense claims
- [x] List each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (whole numbers, no currency symbol), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State explicitly that the tool takes no input
- [x] State that claims are sorted by expense_date, newest first

**Why:** The AI model reads this docstring to understand when to use the tool and what it returns. Clear field descriptions help the model explain the results to users.

## Step 4: Define the tool function signature
- [x] Decorate with `@mcp.tool()`
- [x] Name: `get_my_expense_claims`
- [x] Parameters: `ctx: Context` only (no other parameters)
- [x] Return type: `-> str` (JSON string)

**Why:** Following the pattern of `search_handbook`, the Context parameter gives access to request metadata. No other parameters means no model-controlled inputs.

## Step 5: Get and validate the asker
- [x] Call `asker_id = asker_id_from(ctx)` using the existing helper function
- [x] If `asker_id is None`, raise `ValueError("No asker_id in request metadata")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker must be verified before reading any data. The error message contains "asker" to pass the test. Logging to stderr (via logger) records who accessed the data without breaking the MCP protocol.

## Step 6: Construct the CSV file path
- [x] Get the server's directory: `server_dir = Path(__file__).parent`
- [x] Build the path: `csv_path = server_dir / ".." / "data" / "expense_claims.csv"`
- [x] Resolve it: `csv_path = csv_path.resolve()`

**Why:** The MCP server runs from `finnacle_mcp_server/`, so the data folder is one level up. Using `Path` and `resolve()` handles relative paths correctly on all platforms.

## Step 7: Read and filter the CSV
- [x] Open the file: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Create reader: `reader = csv.DictReader(f)`
- [x] Filter: `claims = [row for row in reader if row["employee_id"] == asker_id]`

**Why:** `DictReader` automatically creates dictionaries with column names as keys. Filtering in a list comprehension is clear and efficient for small files. Using `encoding="utf-8"` handles any special characters in vendor names.

## Step 8: Sort by expense_date descending
- [x] Sort: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** `reverse=True` puts the newest (latest date) first. The dates are YYYY-MM-DD strings, which sort correctly as text.

## Step 9: Return as JSON
- [x] Return: `return json.dumps(claims, ensure_ascii=False)`

**Why:** Following the pattern of `search_handbook`, we return a JSON string. `ensure_ascii=False` preserves any Unicode characters in vendor names or other text fields.

## Verification After Implementation
- [x] Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and confirm it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and confirm it lists only E012's claims
- [x] Run `uv run check.py` and confirm all checks pass
