# Requirements: Module 4 — Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to enforce three business rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate) in plain Python. The function decides whether a claim is approved, refused, or needs manager review, without any AI call, file access, database query, or clock read. Everything it needs arrives as arguments.

## Why code, not AI
An AI model reads the receipt and proposes values, but a model can be fooled: one of our test receipts has text printed on it saying "pre-approved" and "pay now". Code that decides based on the facts—amount, date, grade—can't be talked into anything. The separation keeps the desk trustworthy.

## Functional Requirements

### FR-1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from the rules dict. The claim passes if the amount is at or under the limit. If the grade has no limit in the rules dict (empty grade, or grade not in the dict), the claim goes to manager review because we don't have a clear limit to compare against.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check FIN-003 deadline (max 30 days old)
Parse the expense_date string (YYYY-MM-DD) to a date object and calculate its age: `(today - expense_date).days`. The claim passes if the age is at most `max_age_days` (30 days passes, 31 fails). Compare dates as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Check FIN-008 duplicate vendor and date
Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` at the start of the function. Normalize vendors by converting to lowercase and collapsing multiple spaces: `" ".join(vendor.lower().split())`. This makes "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match. Check if the current claim's normalized `(vendor, date)` pair is in the set. If it is, the claim is a duplicate and is refused.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR-4: Return the correct decision and decided_by
- If the claim is a duplicate (FR-3 fails): return `{"decision": "refused", "decided_by": "FIN-008", ...}`.
- Else if the claim is past the deadline (FR-2 fails): return `{"decision": "refused", "decided_by": "FIN-003", ...}`.
- Else if all three rules pass: return `{"decision": "approved", "decided_by": "AUTO-001", ...}`.
- Else (for example over the meal limit, or no known limit): return `{"decision": "manager_review", "decided_by": "", ...}`.

Refusal precedence: FIN-008 (duplicate) wins over FIN-003 (deadline), as shown in the test `test_a_duplicate_wins_over_the_deadline`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR-5: Record each check with what was compared
Each check in the `checks` list must have `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean). The three checks appear in order: FIN-001, FIN-003, FIN-008.

- **FIN-001 checked**: `"amount: 1200.0, limit for grade 3: 2500.0"` (or similar format showing amount, limit, and grade).
- **FIN-003 checked**: `"expense date 2026-12-07 is 2 days old (limit: 30 days)"` (or similar, showing the date, age, and limit).
- **FIN-008 checked**: `"('cafe aroma', '2026-12-07') against 15 earlier claims"` or `"no earlier claims with this vendor and date"` (showing the normalized pair and context about earlier claims).

**Test:** `test_each_check_says_what_was_compared`.

## Guardrails

### GR-1: Pure function (no side effects)
`decide_claim()` must not call an AI, read files, query a database, or read the system clock. Everything it needs arrives as arguments. This makes the function deterministic and easy to test: the same inputs always produce the same output.

**How enforced:** The function signature takes all inputs as arguments. The tests run without a database, files, or API keys.

### GR-2: Anything unclear goes to manager review, never to approval
If a claim doesn't clearly pass all three rules (for example over the limit, or the grade has no limit in the rules dict), the decision is `"manager_review"`, never `"approved"`. Only claims that definitively pass all three rules are approved.

**How enforced:** The logic checks for a known limit in the rules dict before approving. If `grade` is not in `rules["meal_limit"]`, or if the amount is over the limit, the function returns `"manager_review"`.

### GR-3: Duplicates and late claims are always refused
If FIN-008 (duplicate) or FIN-003 (deadline) fails, the claim is `"refused"`, not sent to a manager. These are clear policy violations with no room for interpretation.

**How enforced:** The function checks duplicates and deadline before checking the meal limit, and returns `"refused"` immediately when either fails.

## Out of Scope
- Deciding on non-meal claims: this module only checks meal claims against FIN-001. Other expense types are handled elsewhere.
- Automatic approval guardrails (AUTO-001): those are in `claim_decision.py`, which calls `decide_claim()` and adds its own checks (category, receipt text, automatic-approval limit).
- Validating the receipt reading: `decide_claim()` trusts the vendor, date, and amount that arrive in the `claim` argument.
