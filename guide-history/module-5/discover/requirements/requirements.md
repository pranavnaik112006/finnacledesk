# Requirements: Signed Links and First Click Wins (Module 5)

## Goal
Implement four functions in `links.py` that enable secure manager approval links with HMAC-SHA256 signatures and enforce "first click wins" for concurrent decisions.

## Functional Requirements

### R1: Cryptographic Signature
Create HMAC-SHA256 signatures for approval tokens using Python's `hmac` and `hashlib` modules.

**What it means:** The `sign()` function takes a payload string and a secret key, and produces a 64-character lowercase hexadecimal signature. This prevents anyone from forging or altering approval links without the secret key.

**How it's tested:** The test `test_the_signature_is_hmac_sha256_in_hex()` verifies that signing "EXP-0035.approve.1800172800" with a known key produces the expected hash, and that different inputs or keys produce different signatures.

### R2: Token Generation
Build tokens in the exact format: `claim_id.decision.expires_at.signature`

**What it means:** The `make_token()` function assembles the four parts with dots, where the signature is computed over the first three parts joined together.

**How it's tested:** The test `test_a_good_link_works()` checks that a token starts with "EXP-0035.approve." and has exactly three dots, and that `check_token()` accepts it.

### R3: Token Validation
Verify tokens by checking form, signature, and expiry, using constant-time comparison for signatures.

**What it means:** The `check_token()` function validates that:
- The token matches the pattern: `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`
- The signature matches the first three parts (using `hmac.compare_digest`, never `==`)
- The current time is before the expiry

It returns a tuple: `("ok"|"invalid"|"expired", claim_id, decision)`. For invalid tokens, claim_id and decision are empty strings. For expired tokens, the parsed values are returned.

**How it's tested:**
- `test_a_changed_letter_is_refused()` changes one character in the signature, decision, claim_id, or expiry, and expects "invalid"
- `test_a_link_signed_with_another_key_is_refused()` uses a different key and expects "invalid"
- `test_a_badly_formed_token_is_refused()` tries malformed tokens and expects "invalid"
- `test_an_expired_link_is_refused()` uses a past expiry and expects "expired" with parsed claim_id and decision

### R4: First Click Wins
Record a manager's decision only if the claim is still waiting, using one atomic database UPDATE.

**What it means:** The `record_decision()` function executes a single UPDATE query with `WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this was the first click (1) or whether someone already decided (0). No separate read-then-write, so two clicks at the same moment cannot both succeed.

**How it's tested:**
- `test_the_first_click_records_the_decision()` checks that the first call returns True and updates the status
- `test_a_second_click_changes_nothing()` checks that a second call returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` checks that claims with other statuses are not changed

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared with `hmac.compare_digest()`, never with `==`.

**Why:** The `==` operator returns as soon as it finds a mismatch. An attacker could measure how long comparison takes and learn which characters of a forged signature are correct. `hmac.compare_digest()` takes the same time regardless of where the mismatch is.

**How it's enforced:** Code review will verify that `check_token()` uses `hmac.compare_digest()` for signature validation.

### G2: Race-Condition-Free Decision Recording
The decision must be recorded with one guarded UPDATE, not read-then-write.

**Why:** If we read the status first and then write, two clicks at the same moment could both see `status = 'manager_review'` and both write, allowing a double decision. A single UPDATE with `WHERE status = 'manager_review'` lets the database enforce atomicity: only one will change the row.

**How it's enforced:** Code review will verify that `record_decision()` uses a single UPDATE with the status check in the WHERE clause, and that it checks `cursor.rowcount` to determine if the update succeeded.

### G3: No Premature Commit
The `record_decision()` function must not commit or rollback.

**Why:** The caller (`approvals.py`) manages a transaction that includes both the claims table update and the approval_requests table update. If `record_decision()` committed, it would break the transaction boundary.

**How it's enforced:** Code review will verify that `record_decision()` contains no `conn.commit()` or `conn.rollback()` calls.

## Scope
This module changes only `links.py`. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) are not modified.
