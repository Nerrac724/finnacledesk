# Requirement Verification Questions (Module 5)

## Question 1: Token validation order
When `check_token()` finds multiple problems (e.g., the token is both badly formed AND expired), which outcome should it return?

A. Return "invalid" for any structural problem first, before checking expiry  
B. Check expiry first, then structure  
C. Return whichever problem is detected first  
D. Other (please describe)

**Recommended:** A. This matches the test pattern: validate structure and signature before checking time-based expiry, since an invalid token shouldn't be trusted enough to parse its expiry value.

[Answer]: A

---

## Question 2: Claim ID pattern strictness
The docstring says claim IDs "look like EXP-0035". Should `check_token()` enforce the exact pattern `EXP-` followed by digits?

A. Yes, reject anything that doesn't match the pattern exactly (e.g., "CLAIM-001" is invalid)  
B. No, accept any non-empty claim_id as long as the other parts are valid  
C. Accept EXP-digits but also allow other patterns the desk might use later  
D. Other (please describe)

**Recommended:** A. The tests use `EXP-\d+` and the docstring says "look like EXP-0035", so enforcing this pattern keeps tokens predictable and prevents misuse.

[Answer]: A

---

## Question 3: Decision value validation
Should `check_token()` accept only "approve" and "reject", or should it accept any string in the decision field?

A. Accept only "approve" and "reject" exactly (case-sensitive)  
B. Accept any non-empty string  
C. Accept approve/reject case-insensitively  
D. Other (please describe)

**Recommended:** A. The docstring says "the decision is approve or reject" and `approvals.py` only generates these two values, so strict validation prevents misuse.

[Answer]: A

---

## Question 4: Empty signature handling
If the signature part is missing or empty (e.g., "EXP-0035.approve.1800000000."), what should happen?

A. Return "invalid" because the signature is not 64 hex characters  
B. Treat it as an empty signature and compare it (it will fail)  
C. Return "invalid" only if the dot count is wrong  
D. Other (please describe)

**Recommended:** A. The docstring requires "64 hex characters", so an empty or missing signature is structurally invalid.

[Answer]: D - The signature covers the first three parts joined by dots (claim ID, decision and expiry), so changing any of them breaks it.

---

## Question 5: Expiry edge case (now equals expiry)
The docstring says "expired" when "now is at or after the expiry". Should the token be considered expired at the exact moment of expiry, or only after?

A. Expired at the exact moment (now >= expiry)  
B. Expired only after the moment (now > expiry)  
C. Other (please describe)

**Recommended:** A. "At or after" means `>=`, which is safer: a link expires at its expiry timestamp, not one second later. The test confirms this: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A

---

## Question 6: Database transaction in record_decision
The function doesn't commit. Should it handle any errors or rollback, or leave that entirely to the caller?

A. Leave all error handling and rollback to the caller (`approvals.py`)  
B. Catch database errors and return False  
C. Use a savepoint for safety  
D. Other (please describe)

**Recommended:** A. The docstring says "Don't commit: approvals.py runs this inside its own transaction", and the test just calls the function directly, so the caller owns the transaction lifecycle.

[Answer]: A

---

## Assumptions

1. **Timing-safe comparison is mandatory:** We'll use `hmac.compare_digest()` for all signature comparisons to prevent timing attacks, as required by the rules.

2. **UTF-8 encoding for HMAC:** The `sign()` function will encode the payload as UTF-8 before hashing, as stated in its docstring.

3. **Lowercase hex only:** The signature will be lowercase hex (as the docstring says "lower-case hexadecimal characters" and the test checks for characters in "0123456789abcdef").

4. **Atomic UPDATE:** `record_decision()` will use a single UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`, and the row count (0 or 1) determines the return value.

5. **No logging or validation beyond the contract:** These functions are low-level building blocks; `approvals.py` handles logging, database connection, and higher-level validation (like checking the expiry matches the stored value).
