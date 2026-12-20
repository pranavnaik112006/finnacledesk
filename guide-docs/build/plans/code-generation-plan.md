# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, and `import re`

### Step 2: Implement `sign()` function
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest: `h.hexdigest()` (automatically lowercase)

### Step 3: Implement `make_token()` function
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

### Step 4: Implement `check_token()` function - form validation
- [x] Handle empty or whitespace-only tokens: return `("invalid", "", "")`
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, provided_sig = parts`

### Step 5: Implement `check_token()` function - pattern validation
- [x] Validate claim_id matches `EXP-\d+` using regex or string checks
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str contains only digits (1 to 12 digits)
- [x] Validate provided_sig is exactly 64 hexadecimal characters (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`

### Step 6: Implement `check_token()` function - signature verification
- [x] Parse expiry as integer: `expires_at = int(expiry_str)`
- [x] Reconstruct the payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(provided_sig, expected_sig)` (never `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

### Step 7: Implement `check_token()` function - expiry check
- [x] Check if `now >= expires_at` (at or after means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 8: Implement `record_decision()` function
- [x] Execute one UPDATE query with parameters: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check `cursor.rowcount`: return `True` if `== 1`, `False` if `== 0`
- [x] Do NOT call `conn.commit()` or `conn.rollback()`

### Step 9: Run all tests
- [ ] Run `uv run pytest tests/test_module5.py` and verify all pass
- [ ] Run `uv run pytest` and verify all earlier tests still pass
- [ ] Run `uv run check.py` and verify all checks pass

### Step 10: Integration testing
- [ ] Run `uv run approvals.py list` to verify it shows waiting claims with links
- [ ] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [ ] Run the same decide command again and verify it prints "Decision already recorded"
