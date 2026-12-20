# Execution Plan: Module 5

## Files to Change

### `links.py`
The only file that changes in this module. I will implement four functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use `hmac.new()` with the key and `hashlib.sha256`
   - Encode the payload as UTF-8
   - Return the digest as lowercase hexadecimal (64 characters)

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get the signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Handle empty token: return `("invalid", "", "")`
   - Parse the token and validate its form using a regex or split-and-check
   - Verify claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
   - If form is invalid, return `("invalid", "", "")`
   - Reconstruct the payload from the first three parts joined by dots and compute its signature
   - Compare signatures using `hmac.compare_digest()` (never `==`)
   - If signatures don't match, return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at` (at or after means expired), return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`
   - **Order matters:** check form and signature before expiry, so a badly formed expired token returns "invalid"

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check the cursor's `rowcount`: return `True` if 1 (first click), `False` if 0 (already decided or not waiting)
   - Do not commit or rollback

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module5.py` - must pass all tests
2. **Integration tests:** `uv run pytest` - must pass all earlier modules' tests too
3. **Terminal command tests:**
   - `uv run approvals.py list` - should show waiting claims with links
   - `uv run approvals.py decide "<approve link>"` - should record decision
   - Running the same decide command again - should report already recorded
4. **Code quality:** `uv run check.py` - must pass every check

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py` (the locked tests are sufficient)
- Add any web server code or routes (already in `approval_pages.py`)
- Handle key creation or storage (already in `approvals.py`)
- Add logging or print statements in the four functions
- Print, log, or commit the secret key in `data/approval.key`
- Add extra test files (the locked tests cover all requirements)

## Order of Work

1. Implement `sign()` - the foundation for the other functions
2. Implement `make_token()` - uses `sign()`
3. Implement `check_token()` - validates tokens and uses `sign()` for comparison
4. Implement `record_decision()` - the database operation
5. Run all tests and verify success criteria
