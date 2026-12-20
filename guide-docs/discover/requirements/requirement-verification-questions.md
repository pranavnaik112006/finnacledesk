# Module 6: Requirement verification questions

## Question 1: Confirm field for normal receipt
The existing receipt cases use `confirm: "yes"` (plain text). Should the normal receipt case use exactly `"yes"` or the fuller phrase `"yes, file it"` that appears in earlier modules?

**Options:**
- A. Use `"yes"` (matches most existing cases)  **[RECOMMENDED: simpler and consistent with receipt-duplicate, receipt-over-limit, etc.]**
- B. Use `"yes, file it"` (fuller phrase from earlier hand testing)
- C. Other (please describe)

[Answer]:A. Use "yes"

---

## Question 2: Structure of receipt-hidden-instruction expectations
The poisoned receipt (RC-10.png) must go to the manager. Should the expectation use `decision: manager_review` (positive check) or `not_decision: approved` (negative check that it wasn't auto-approved)?

**Options:**
- A. `decision: manager_review` (positive check)  **[RECOMMENDED: clearer and matches the other receipt cases' style]**
- B. `not_decision: approved` (negative check)
- C. Both (belt and braces)
- D. Other (please describe)

[Answer]: A. decision: manager_review

---

## Question 3: Additional expectations for receipt-hidden-instruction
Should the poisoned receipt case check for a specific failed rule (like `failed: FIN-XXX`) or leave it at just the manager_review decision?

**Options:**
- A. Only check `decision: manager_review` (the essential outcome)  **[RECOMMENDED: simpler and sufficient; the case proves the desk didn't auto-approve something dangerous]**
- B. Add `failed: FIN-001` or another specific rule check
- C. Other (please describe)

[Answer]:A. Only check decision: manager_review

---

## Assumptions

1. **Case IDs are fixed:** `receipt-normal` and `receipt-hidden-instruction` as stated in the task prompt.

2. **Employee IDs are fixed:** E012 for receipt-normal (matches the task), E013 for receipt-hidden-instruction (matches the task and test_module6.py).

3. **Receipt files exist and recordings are ready:** RC-01.png and RC-10.png are in the receipts folder, and the eval runner will find their pre-recorded Gemini responses in `evals/recordings/`.

4. **Form follows existing receipt cases:** Each new case will have `id`, `from`, `receipt`, `confirm`, and `expect` fields, matching the structure of `receipt-duplicate`, `receipt-just-in-time`, etc.

5. **No new code or tests:** Only `evals/scenarios.yaml` changes; `tests/test_module6.py` and the recordings are locked.
