# Module 5: Requirements - Signed Approval Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable secure, single-use approval links for manager decisions. Each link carries a cryptographic signature that proves it came from the desk, and the database ensures only the first click records a decision.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
The `sign(payload, key)` function computes an HMAC-SHA256 signature of the payload string (UTF-8 encoded) using the provided key, returning 64 lowercase hexadecimal characters.

**Test**: `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches the expected hash, that different inputs produce different signatures, and that the output contains only hex characters.

### FR2: Build signed tokens
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test**: `test_a_good_link_works` verifies the token has the correct format and can be validated successfully.

### FR3: Validate token format, signature, and expiry
The `check_token(token, key, now)` function returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". A token is invalid if its format is wrong (not matching `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`) or if its signature doesn't match. A token is expired if `now >= expires_at`. Signatures are compared using `hmac.compare_digest` to prevent timing attacks.

**Test**: `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` verify all validation paths.

### FR4: Record decisions exactly once
The `record_decision(conn, claim_id, new_status)` function updates the claim's status to `new_status` and sets `decided_by` to 'manager' only if `status = 'manager_review'`. It uses one SQL UPDATE with a WHERE clause that includes both conditions, so the row count reveals whether this was the first click. It returns True if the decision was recorded (first click), False otherwise (already decided or not waiting).

**Test**: `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify the first-click-wins behavior.

## Guardrails

### G1: Signatures cannot be forged
The HMAC-SHA256 signature is computed with a 32-byte secret key stored in `data/approval.key`. Changing any character in the token (claim ID, decision, expiry, or signature itself) makes the signature invalid. This prevents an attacker from creating valid links without the key or modifying existing links.

**Enforcement**: `sign()` uses Python's `hmac.new()` with SHA256. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, preventing timing attacks where an attacker measures comparison time to guess the signature byte by byte.

### G2: Only the first decision counts
If the manager clicks Approve twice, or clicks Approve and then Reject, only the first click changes the database. Even if two clicks arrive at exactly the same moment (within the same millisecond), only one succeeds.

**Enforcement**: `record_decision()` uses a single UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks `status = 'manager_review'`, so only waiting claims can be changed. The first click changes the status, making the WHERE clause false for all subsequent clicks. The function returns True if `cursor.rowcount == 1` (one row changed), False otherwise (zero rows changed). No separate read is performed, so there's no race condition between reading and writing.

### G3: The secret key never leaves the server
The key in `data/approval.key` is never logged, printed, or committed to version control. It's already in `.gitignore`. The functions in `links.py` receive the key as a parameter but never store or expose it.

**Enforcement**: None of the four functions print or log the key. The key is passed as bytes and used only for cryptographic operations. `approvals.py` loads the key from disk and passes it to these functions, but never exposes it in HTTP responses or logs.

## Testing Strategy

- Unit tests in `tests/test_module5.py` test each function in isolation with known inputs and outputs
- Integration test with `uv run approvals.py list` shows real approval links for a waiting claim
- End-to-end test with `uv run approvals.py decide "<link>"` verifies the first click records the decision and the second click reports it's already recorded
- `uv run check.py` verifies no keys are accidentally committed
