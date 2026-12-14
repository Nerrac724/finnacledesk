# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim should be approved, refused, or sent to a manager. The decision must be made in pure Python code with no AI call, so it cannot be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. If the grade is empty or not in the rules, the check fails.

**Test:** Compare the claim amount to `rules["meal_limit"][claim["grade"]]`. Record what was compared (amount, limit, grade) and whether it passed.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 days old. An expense exactly 30 days old passes; 31 days old fails. Dates are compared as `datetime.date` objects, not text.

**Test:** Calculate `(today - expense_date).days` and check if it is ≤ 30. Record the expense date, today's date, the age in days, and whether it passed.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendor names match ignoring case and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Build a set of normalized (vendor, date) pairs once from `earlier_claims`, so each lookup is fast.

**Test:** Normalize the claim's vendor (uppercase, collapse whitespace), then check if `(normalized_vendor, expense_date)` is in the set. Record what was compared and whether it passed.

### FR4: Decide based on the three checks
The function runs all three checks and records each one, then decides:
- **Refused (FIN-008)** if the duplicate check fails
- **Refused (FIN-003)** if not a duplicate but the deadline check fails
- **Approved (AUTO-001)** if all three checks pass
- **Manager review (no decided_by)** if the meal limit check fails, or any other unclear case

Refused claims take precedence: a duplicate that is also late is refused as FIN-008, not FIN-003.

**Test:** Run all test cases in `tests/test_module4.py` and verify the decision and decided_by match expectations.

## Guardrails

**G1: No side effects in decide_claim**
The function is pure: it reads only its arguments and returns a result. No AI call, no file read, no database query, no clock. This makes it easy to test and impossible for external data to influence the decision.

**How enforced:** The function signature takes all inputs as arguments. The code uses only Python's standard library for date parsing and string operations.

**G2: Anything unclear goes to manager review**
If the grade has no known limit, or any unexpected condition arises, the decision is "manager_review", never "approved". Money is not approved unless the code is certain.

**How enforced:** Check if `claim["grade"]` is in `rules["meal_limit"]` before using it. If not found or empty, mark the FIN-001 check as failed and decide "manager_review".

**G3: Dates are compared as dates, not text**
Comparing date strings like "2026-11-08" and "2026-12-09" as text would give wrong results. Parse them to `datetime.date` objects first.

**How enforced:** Parse `claim["expense_date"]` with `date.fromisoformat()` before calculating the age. The `today` argument is already a `date` object.

## How each requirement will be tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

- **FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

- **FR4 (decision priority):** `test_a_duplicate_wins_over_the_deadline` (both fail, duplicate wins)

- **All requirements:** `test_a_claim_that_passes_all_three_rules_is_approved` (all pass, approved), `test_each_check_says_what_was_compared` (audit trail)

The integration test (`uv run ask.py` with RC-14.png) confirms the whole flow works end-to-end, and `uv run check.py` verifies code quality.
