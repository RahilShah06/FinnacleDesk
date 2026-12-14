# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py`

### Step 2: Implement sign()
- [x] Replace the `raise NotImplementedError` in `sign()`
- [x] Create HMAC using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest as lowercase hex string

### Step 3: Implement make_token()
- [x] Replace the `raise NotImplementedError` in `make_token()`
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token as `f"{payload}.{signature}"`

### Step 4: Implement check_token()
- [x] Replace the `raise NotImplementedError` in `check_token()`
- [x] Handle empty or None token - return `("invalid", "", "")`
- [x] Use regex to parse and validate token format: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] If regex doesn't match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from regex groups
- [x] Convert expiry_str to int
- [x] Check if expired: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If everything is valid, return `("ok", claim_id, decision)`

### Step 5: Implement record_decision()
- [x] Replace the `raise NotImplementedError` in `record_decision()`
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to the execute
- [x] Get the cursor result
- [x] Return `True` if `cursor.rowcount == 1`, else return `False`

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` - all 8 tests should pass
- [x] Run `uv run pytest` - all tests including earlier modules should pass
- [x] Run `uv run check.py` - all checks should pass
