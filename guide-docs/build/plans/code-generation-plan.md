# Code Generation Plan: Fill in links.py (Module 5)

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` 
- [x] Add `import re`

These are needed for HMAC-SHA256 signatures, and regex pattern matching for claim ID validation.

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload as UTF-8: `payload.encode('utf-8')`
- [x] Create HMAC: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return hex digest: `.hexdigest()` (automatically lowercase)

This creates the 64-character hex signature that makes links unforgeable.

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

This assembles the four-part token with its signature at the end.

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Split token on dots: `parts = token.split(".")`
- [x] Check structure: exactly 4 parts, claim ID matches `^EXP-\d+$`, decision is "approve" or "reject", expiry is all digits, signature is exactly 64 hex characters (use `re.fullmatch(r'[0-9a-f]{64}', sig)`)
- [x] If any structural check fails, return `("invalid", "", "")`
- [x] Reconstruct payload from first three parts: `f"{parts[0]}.{parts[1]}.{parts[2]}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare with `hmac.compare_digest(parts[3], expected)` (timing-safe)
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Parse expiry: `expires_at = int(parts[2])`
- [x] Check if expired: `if now >= expires_at: return ("expired", parts[0], parts[1])`
- [x] Otherwise return `("ok", parts[0], parts[1])`

This validates every part of the token without revealing timing information about signature mismatches.

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the row count: `return cursor.rowcount == 1`

This ensures only one click records a decision, even if two clicks happen simultaneously, because only one UPDATE will find `status = 'manager_review'`.

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
- [x] Run `uv run check.py` and confirm all checks pass
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same decide command again and verify it prints "Decision already recorded"
