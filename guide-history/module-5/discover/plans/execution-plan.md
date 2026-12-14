# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Use `hmac.new()` with `hashlib.sha256` to compute the signature, return as hexadecimal string
2. **`make_token(claim_id, decision, expires_at, key)`** - Build the token string from the four parts, calling `sign()` for the signature
3. **`check_token(token, key, now)`** - Parse and validate the token format using regex, verify the signature with `hmac.compare_digest()`, check expiry, return appropriate outcome tuple
4. **`record_decision(conn, claim_id, new_status)`** - Execute one UPDATE statement with WHERE clause checking `status = 'manager_review'`, return True if rowcount is 1

The imports needed are already at the top (`sqlite3` is there; we'll add `hmac`, `hashlib`, and `re`).

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - The locked test file with 8 tests covering all four functions
2. **`uv run pytest`** - All tests including earlier modules to ensure nothing broke
3. **`uv run approvals.py list`** - Integration test showing approval links for waiting claims
4. **`uv run approvals.py decide "<link>"`** - End-to-end test of the decision recording
5. **`uv run check.py`** - Verify no keys are exposed

## What We Will NOT Do

- Not modifying `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- Not creating any new test files (the existing tests are sufficient)
- Not changing the token format or signature algorithm (HMAC-SHA256 is the requirement)
- Not adding commit logic to `record_decision()` (the caller manages transactions)
- Not adding logging or print statements (would risk exposing the key)
- Not modifying the database schema (the claims table already has the needed columns)

## Order of Implementation

1. Import the needed modules (`hmac`, `hashlib`, `re`)
2. Implement `sign()` first (simplest, needed by `make_token()`)
3. Implement `make_token()` (uses `sign()`)
4. Implement `check_token()` (uses `sign()` to verify)
5. Implement `record_decision()` (independent of the others)
6. Run tests and verify

This order lets us test `sign()` and `make_token()` before building the more complex `check_token()` function.
