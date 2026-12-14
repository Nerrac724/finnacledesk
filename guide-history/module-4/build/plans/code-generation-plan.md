# Module 4: Code Generation Plan

## Implementation steps for `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Parse the expense date from string to `datetime.date` object using `date.fromisoformat(claim["expense_date"])`

- [x] **Step 2:** Build the duplicate detection set by iterating through `earlier_claims` and creating a set of (normalized_vendor, expense_date) tuples, where normalized_vendor is `" ".join(vendor.upper().split())` to collapse whitespace and convert to uppercase

- [x] **Step 3:** Run FIN-001 meal limit check
  - Get the employee's grade from `claim["grade"]`
  - Look up the limit in `rules["meal_limit"].get(grade)`
  - If grade not found or limit is None, mark as failed and prepare for manager_review
  - If found, compare `claim["amount"] <= limit`
  - Create check dict with rule_id="FIN-001", name="Meal expense within limit for grade", checked string showing amount vs limit and grade, and passed boolean

- [x] **Step 4:** Run FIN-003 deadline check
  - Calculate age in days: `(today - expense_date).days`
  - Check if age <= `rules["max_age_days"]` (30)
  - Create check dict with rule_id="FIN-003", name="Expense within 30-day deadline", checked string showing expense date, today, and age, and passed boolean

- [x] **Step 5:** Run FIN-008 duplicate check
  - Normalize the claim's vendor: `" ".join(claim["vendor"].upper().split())`
  - Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
  - Create check dict with rule_id="FIN-008", name="Not a duplicate claim", checked string showing what vendor and date were compared, and passed boolean (True if NOT in set)

- [x] **Step 6:** Determine the decision based on check results
  - If FIN-008 failed (duplicate found): decision="refused", decided_by="FIN-008"
  - Else if FIN-003 failed (past deadline): decision="refused", decided_by="FIN-003"
  - Else if all three checks passed: decision="approved", decided_by="AUTO-001"
  - Else (FIN-001 failed or any unclear case): decision="manager_review", decided_by=""

- [x] **Step 7:** Return the result dict with keys: decision, decided_by, checks (list of three check dicts)

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 9:** Run `uv run pytest` to confirm all earlier module tests still pass

- [x] **Step 10:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"

- [x] **Step 11:** Run `uv run check.py` and verify all code quality checks pass
