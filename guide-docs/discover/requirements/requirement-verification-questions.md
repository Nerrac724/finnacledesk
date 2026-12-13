# Module 4: Requirements Verification Questions

## Question 1: Date comparison boundary
When comparing the expense date to today for the 30-day rule, should we count the expense date itself as day zero or day one?

For example, if today is 2026-12-09 and the expense is dated 2026-11-09, is that 30 days old (passes) or 31 days old (fails)?

**Options:**
- A. Day zero: 2026-11-09 to 2026-12-09 is 30 days, passes (recommended)
- B. Day one: 2026-11-09 to 2026-12-09 is 31 days, fails
- C. Other (please describe)

**Why I recommend A:** The test `test_thirty_days_old_passes()` uses expense_date="2026-11-09" with TODAY = date(2026, 12, 9), and expects it to pass. The difference is exactly 30 days.

[Answer]: A

---

## Question 2: Vendor normalization details
When normalizing vendor names to find duplicates, should I:

**Options:**
- A. Convert to uppercase and collapse all whitespace to single spaces (recommended)
- B. Convert to lowercase and collapse all whitespace to single spaces
- C. Remove all whitespace entirely
- D. Other (please describe)

**Why I recommend A:** The test shows "CAFE AROMA" in earlier_claims matching "Cafe  Aroma " (with extra spaces). Converting both to uppercase and collapsing spaces makes them both "CAFE AROMA".

[Answer]: A

---

## Question 3: Empty or missing grade handling
When an employee's grade is empty ("") or not found in the meal_limit dictionary, should I:

**Options:**
- A. Send to manager_review with the check marked as failed (recommended)
- B. Refuse the claim
- C. Use a default limit
- D. Other (please describe)

**Why I recommend A:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` expects decision "manager_review" for grade="". The rule says "anything not clearly fine goes to manager_review, never to approved."

[Answer]: A

---

## Question 4: Check order and early exit
If a claim is a duplicate (FIN-008), should I:

**Options:**
- A. Still run all three checks and record their results, then decide based on priority (recommended)
- B. Stop checking after finding the duplicate and only record that one check
- C. Other (please describe)

**Why I recommend A:** The test `test_a_duplicate_wins_over_the_deadline()` suggests both rules are evaluated, but FIN-008 takes precedence in the decision. Recording all checks gives complete audit information.

[Answer]: A

---

## Question 5: "checked" field format
For the "checked" field in each check result, what level of detail should I include?

**Options:**
- A. Clear comparison showing both values: "₹2600 against limit ₹2500 for grade 3" (recommended)
- B. Just the values: "2600, 2500"
- C. Minimal: "amount vs limit"
- D. Other (please describe)

**Why I recommend A:** The test `test_each_check_says_what_was_compared()` requires that check["checked"] is truthy and meaningful. Clear English helps anyone reading the audit trail understand what was compared.

[Answer]: A

---

## Assumptions I'm making

1. **Date format:** The expense_date in the claim dict arrives as a string in "YYYY-MM-DD" format (as shown in tests), and I'll parse it to datetime.date for comparison.

2. **Amount type:** The amount in the claim dict is already a number (int or float), not a string.

3. **Earlier claims format:** Each item in earlier_claims has at least "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

4. **Rule priority:** When multiple rules fail, refused claims take precedence (FIN-008 > FIN-003), and approved only happens if all pass.

5. **Leading/trailing spaces:** Vendor normalization should handle leading and trailing spaces as well as internal extra spaces.

Please fill in your answers above, and let me know if any of these assumptions are incorrect.
