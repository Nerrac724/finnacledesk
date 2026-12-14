# Requirements: Signed approval links with "first click wins" (Module 5)

## Goal
Fill in four functions in `links.py` that create and validate signed approval links, ensuring links cannot be forged and that only the first decision on a claim is recorded, even if two clicks arrive simultaneously.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates a signature by computing HMAC-SHA256 of the payload (encoded as UTF-8) with the given key, returning 64 lowercase hexadecimal characters.

**Test:** `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` passes, verifying the signature matches the expected hex output, changes with different inputs or keys, and uses only hex characters.

### FR2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** `uv run pytest tests/test_module5.py::test_a_good_link_works` passes, creating a token that starts with the correct claim and decision, has exactly three dots, and validates successfully.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` for valid tokens, `("invalid", "", "")` for structural problems or signature mismatches, and `("expired", claim_id, decision)` for expired tokens. It validates structure before expiry: the claim ID must match `EXP-\d+`, the decision must be exactly "approve" or "reject", the expiry must be digits, and the signature must be exactly 64 hex characters. Signatures are compared with `hmac.compare_digest()` to prevent timing attacks. A token is expired when `now >= expires_at`.

**Test:** `uv run pytest tests/test_module5.py` tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` all pass.

### FR4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` executes one UPDATE statement that sets `status` to `new_status` and `decided_by` to 'manager' WHERE the claim_id matches AND `status = 'manager_review'`. It returns `True` if the UPDATE changed a row (this click was first), `False` if it changed nothing (already decided). It does not commit.

**Test:** `uv run pytest tests/test_module5.py` tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` all pass.

## Guardrails

### GR1: Signatures prevent forgery
Any change to a token's claim ID, decision, or expiry breaks the signature, causing `check_token()` to return "invalid". This is enforced by computing the signature over all three values and comparing with `hmac.compare_digest()`.

**Test:** `uv run pytest tests/test_module5.py::test_a_changed_letter_is_refused` changes each part of a valid token and confirms each is refused.

### GR2: Timing attacks are prevented
Signature comparison uses `hmac.compare_digest()`, not `==`, so the time taken does not reveal how many characters matched.

**Test:** Code review of `links.py` confirms `hmac.compare_digest()` is used.

### GR3: Race conditions cannot create duplicate decisions
`record_decision()` uses a single guarded UPDATE with `WHERE status = 'manager_review'`. Two simultaneous clicks execute two UPDATEs, but only one finds a row with that status; the other changes nothing. The row count (0 or 1) tells the caller which click won.

**Test:** `uv run pytest tests/test_module5.py::test_a_second_click_changes_nothing` calls `record_decision()` twice and confirms the second returns `False` and the status stays "approved".

## Out of Scope
- Web pages and routing (handled by `approval_pages.py`)
- Key management and link expiry storage (handled by `approvals.py`)
- Higher-level validation like checking the stored expiry matches the token's expiry (handled by `approvals.py`)
- Logging, error messages, and transaction management (handled by `approvals.py`)
