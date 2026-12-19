# Module 4: Requirements Verification Questions

## Questions

### 1. When all three rules pass, what is the correct decided_by value?
The docstring says `decided_by "AUTO-001"` when all three pass, but the tests check for a tuple `("approved", "AUTO-001")`. Should I return `"AUTO-001"` in the result?

**Options:**
- A. Yes, return `decided_by: "AUTO-001"` when all three rules pass
- B. Return `decided_by: ""` and let claim_decision.py handle the AUTO-001 label
- C. Return a different value
- D. Other (please describe)

**Recommended:** A — the docstring explicitly says `decided_by "AUTO-001"` for this case, and the test checks for it.

[Answer]:  A. Yes, return `decided_by: "AUTO-001"` when all three rules pass

---

### 2. If a claim fails the meal limit check but passes the deadline and duplicate checks, what should decided_by be?
The docstring says `"manager_review" with decided_by ""` for such cases.

**Options:**
- A. Return `decided_by: ""` (empty string) for manager review cases
- B. Return `decided_by: "FIN-001"` to show which rule caused the review
- C. Return a different identifier
- D. Other (please describe)

**Recommended:** A — the docstring explicitly says `decided_by ""` for manager review cases.

[Answer]: A. Return `decided_by: ""` (empty string) for manager review cases

---

### 3. How should the "checked" field describe what was compared for FIN-001 (meal limit)?
The test `test_each_check_says_what_was_compared` verifies that each check's "checked" field is populated.

**Options:**
- A. Format: "₹1,200 against limit ₹2,500 for grade 3"
- B. Format: "amount: 1200.0, limit for grade 3: 2500.0"
- C. Format: "1200.0 <= 2500.0 (grade 3 meal limit)"
- D. Other (please describe)

**Recommended:** B — stays factual and clear without currency formatting that the check logic shouldn't handle.

[Answer]: B. Format: "amount: 1200.0, limit for grade 3: 2500.0"

---

### 4. How should the "checked" field describe what was compared for FIN-003 (deadline)?
**Options:**
- A. Format: "expense date 2026-12-07 is 2 days old (limit: 30 days)"
- B. Format: "2026-12-07 is 2 days before 2026-12-09 (max: 30 days)"
- C. Format: "age: 2 days, max_age: 30 days"
- D. Other (please describe)

**Recommended:** A — describes both the date and how old it is in plain terms.

[Answer]: A. Format: "expense date 2026-12-07 is 2 days old (limit: 30 days)"

---

### 5. How should the "checked" field describe what was compared for FIN-008 (duplicate)?
**Options:**
- A. Format: "('cafe aroma', '2026-12-07') against 15 earlier claims" or "no earlier claims with this vendor and date"
- B. Format: "vendor 'Cafe Aroma' on 2026-12-07: duplicate found" or "no duplicate"
- C. Format: "duplicate check: found" or "duplicate check: passed"
- D. Other (please describe)

**Recommended:** A — shows the normalized pair being checked and gives context about how many earlier claims exist.

[Answer]:A. Format: "('cafe aroma', '2026-12-07') against 15 earlier claims" or "no earlier claims with this vendor and date"

---

### 6. When a grade has no meal limit in the rules dict, should that be treated as an error or as "no limit known"?
The docstring says "no limit known for the grade" should go to manager review.

**Options:**
- A. If the grade is in the rules but has no limit, that's an error (manager review)
- B. If the grade is not in the rules at all, that means no limit known (manager review)
- C. Both A and B should trigger manager review
- D. Other (please describe)

**Recommended:** C — in both cases we don't have a clear limit to compare against, so a person should decide.

[Answer]:C. Both A and B should trigger manager review

---

## Assumptions

1. **Date comparison**: I will parse `expense_date` (a string "YYYY-MM-DD") to a `datetime.date` object and compare it with `today` to calculate age in days. The age is `(today - expense_date).days`, and the claim passes if this is at most `max_age_days` (30 days passes, 31 fails).

2. **Vendor normalization**: I will normalize vendors by converting to lowercase and collapsing multiple spaces into one: `" ".join(vendor.lower().split())`. This makes "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match as the same vendor.

3. **Duplicate set construction**: I will build the set once at the start: `{(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}`, then check membership with the current claim's normalized vendor and date.

4. **Check order**: The three checks will appear in the checks list in this order: FIN-001, FIN-003, FIN-008, as shown in the test.

5. **Refusal precedence**: If multiple rules fail, the function returns the first refusal in order: FIN-008 (duplicate) takes precedence over FIN-003 (deadline), as shown in `test_a_duplicate_wins_over_the_deadline`.

6. **Amount comparison**: The `amount` field is already a number (not a string), so I can compare it directly with the meal limit from the rules dict.

Do these assumptions match your understanding?
