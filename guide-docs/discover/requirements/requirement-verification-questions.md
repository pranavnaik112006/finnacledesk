# Requirement Verification Questions - Module 5

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token at exactly the expiry time (now == expires_at) be considered expired or valid?

A. Expired (at or after means expired) **[RECOMMENDED]**
B. Valid (only after means expired)

Recommendation: Option A matches the test expectations and is clearer: a link expires at a specific second, not after it.

[Answer]: A. Expired (at or after means expired)

---

## Question 2: Invalid token behavior for claim_id and decision
When a token is invalid (wrong form, bad signature, etc.), what should check_token() return for claim_id and decision?

A. Empty strings ("", "") **[RECOMMENDED]**
B. The parsed values even though the token is invalid
C. None values (None, None)

Recommendation: Option A matches the test file's expectations: `check_token(bad, KEY, NOW) == ("invalid", "", "")`.

[Answer]: A. Empty strings ("", "")

---

## Question 3: Expired token behavior for claim_id and decision
When a token is expired (but otherwise valid), should check_token() return the claim_id and decision, or empty strings?

A. Return the parsed claim_id and decision **[RECOMMENDED]**
B. Return empty strings like invalid tokens

Recommendation: Option A is useful for logging and matches the test: `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`.

[Answer]: A. Return the parsed claim_id and decision

---

## Assumptions

1. **Token format validation:** Claim IDs must match the pattern EXP-\d+ (EXP- followed by digits), decision must be exactly "approve" or "reject", expiry must be digits only, and signature must be exactly 64 hexadecimal characters.

2. **Signature encoding:** The payload for signing is UTF-8 encoded text in the form "claim_id.decision.expires_at" (the first three parts joined with dots).

3. **Database transaction handling:** The record_decision() function does not commit or rollback; the caller (approvals.py) manages the transaction completely.

4. **Case sensitivity:** Decision values "approve" and "reject" are case-sensitive (lowercase only).

5. **Timing comparison:** For expiry checks, we compare integers directly (now >= expires_at means expired).

6. **Row count interpretation:** If the UPDATE query returns rowcount == 1, the decision was recorded (first click). If rowcount == 0, the claim was already decided or not waiting.
