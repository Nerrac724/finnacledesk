# Execution Plan: Signed approval links (Module 5)

## Files to change

### `links.py` (modify)
Fill in four functions that were left as `NotImplementedError`:

1. **`sign(payload, key)`** - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to create a 64-character lowercase hex signature.

2. **`make_token(claim_id, decision, expires_at, key)`** - Join the first three parts with dots, call `sign()` on that string, and append the signature as the fourth part.

3. **`check_token(token, key, now)`** - Validate structure first (split on dots, check claim ID pattern `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars), then verify the signature with `hmac.compare_digest()`, then check expiry with `now >= expires_at`. Return the appropriate tuple for each outcome.

4. **`record_decision(conn, claim_id, new_status)`** - Execute one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, check `conn.total_changes` before and after (or use cursor.rowcount) to return True if one row changed, False otherwise.

Add imports at the top: `import hmac`, `import hashlib`, and `import re` (for the claim ID pattern).

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - The locked tests for this module, covering all four functions.

2. **`uv run pytest`** - All tests including earlier modules, to ensure nothing broke.

3. **`uv run approvals.py list`** - Show a waiting claim with its links (file RC-10 as E013 first if none exists).

4. **`uv run approvals.py decide "<approve link>"`** - Record the decision, then run again to confirm it prints "Decision already recorded".

5. **`uv run check.py`** - Lint and type check every line.

## What we will not do

- Change any other file (the given files `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` stay as they are)
- Add logging, error messages, or transaction management (that's `approvals.py`'s job)
- Validate that the token's expiry matches the stored expiry (that's `approvals.py`'s job, in its `check_token()` wrapper)
- Create the web pages or routes (already in `approval_pages.py`)
- Manage the secret key (already in `approvals.py`)
