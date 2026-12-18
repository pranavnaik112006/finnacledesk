# Requirements Verification Questions - Module 3a

## Question 1: Handling claims for employees with no data
If an employee exists in `employees.csv` but has no entries in `expense_claims.csv`, what should the tool return?

**Options:**
A. Return an empty list `[]`  
B. Return an error message stating "No claims found"  
C. Return `null`  
D. Other (please describe)

**Recommended:** A - An empty list is the standard JSON way to represent "no items," and the test file shows this pattern with `claims_for("E999")` expecting `[]`.

**Why:** It's simpler for the AI model to handle (no special error case), matches REST API conventions, and the test already validates this behavior.

[Answer]: B. Return an error message stating "No claims found" 

---

## Question 2: Sorting "newest first" - which date field?
The claims have both `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which date should determine "newest first"?

**Options:**
A. `expense_date` - when the money was spent  
B. `submitted_on` - when the claim was filed  
C. The later of the two dates  
D. Other (please describe)

**Recommended:** B - `submitted_on` represents when the claim entered the system. This is what an employee checking "my recent claims" would expect to see.

**Why:** From a user's perspective, "newest claims" means "claims I filed recently," not "expenses that happened recently." A claim for an old receipt filed today should appear at the top.

[Answer]:B. `submitted_on` - when the claim was filed 

---

## Question 3: Return format - nested object or flat list?
Should the tool return a plain list of claims, or should it be wrapped in an object with metadata?

**Options:**
A. Plain list: `[{claim_id: "EXP-0033", ...}, ...]`  
B. Wrapped with metadata: `{claims: [...], count: 1, employee_id: "E017"}`  
C. Wrapped with just the list: `{data: [...]}`  
D. Other (please describe)

**Recommended:** A - A plain list of claim objects.

**Why:** The test file expects `claims` to be a list directly (`claims = claims_for("E017")` then `claims[0]`). The asker's ID is already in each claim object, so repeating it in a wrapper adds no value.

[Answer]:A. Plain list: `[{claim_id: "EXP-0033", ...}, ...]`  

---

## Question 4: Error message when asker_id is missing
What should the exact error message be when `asker_id` is not in the request meta?

**Options:**
A. "Missing asker_id in request metadata"  
B. "No asker specified"  
C. "Unauthorized: asker identity required"  
D. Other (please describe)

**Recommended:** A - "Missing asker_id in request metadata"

**Why:** It's specific and technical, appropriate for a system error that should never happen in normal operation. The test only checks that "asker" appears in the message (lowercase), so any of these would pass, but A is clearest for debugging.

[Answer]: A. "Missing asker_id in request metadata"  

---

## Question 5: Handling malformed CSV data
If a row in `expense_claims.csv` is missing a required field (like `claim_id` or `amount`), should the tool:

**Options:**
A. Skip that row silently and return the valid claims  
B. Raise an error and refuse to return any claims  
C. Include the row with `null` for the missing field  
D. Other (please describe)

**Recommended:** B - Raise an error immediately.

**Why:** This is test/development data that we control. A malformed CSV indicates a data setup problem that should be fixed, not hidden. In production this might be different, but for a learning module, fail fast is better.

[Answer]: B. Raise an error and refuse to return any claims 

---

## Question 6: CSV file not found
If `data/expense_claims.csv` doesn't exist when the tool is called, should it:

**Options:**
A. Return an empty list for all employees  
B. Raise an error immediately  
C. Create an empty CSV file  
D. Other (please describe)

**Recommended:** B - Raise an error with a clear message.

**Why:** Same reasoning as Q5 - the CSV is part of the project setup. If it's missing, something is wrong with the environment and the tool can't work correctly. The error should surface immediately.

[Answer]: B. Raise an error immediately  

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **CSV structure is fixed:** The columns in `expense_claims.csv` match exactly what the test expects (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on). No extra columns need to be handled.

2. **Date format in CSV:** Dates in the CSV are already in YYYY-MM-DD format and don't need parsing or conversion.

3. **Amount is numeric:** The `amount` field in the CSV contains valid numbers (possibly with decimals) that can be read as-is. No currency symbol stripping or conversion is needed.

4. **Employee ID is the only filter:** The tool filters claims by exact match on `employee_id` field. No fuzzy matching or case-insensitive comparison is needed.

5. **All claims in CSV are relevant:** There are no "deleted" or "archived" claims that should be hidden. If a claim is in the CSV, it should be returned (if it matches the asker's employee_id).

6. **Path to CSV is relative to project root:** The tool will read `data/expense_claims.csv` relative to the directory where the MCP server runs (which `mcp_runtime.py` sets to PROJECT_FOLDER).

7. **No pagination needed:** The tool returns all claims for an employee, regardless of how many there are. No limit/offset parameters.

8. **Status field is returned as-is:** Values like "approved", "pending" are returned exactly as they appear in the CSV, with no transformation.
