# Module 5: Requirement Verification Questions

Based on reading the given files (`links.py`, `approvals.py`, `approval_pages.py`, and `tests/test_module5.py`), I have a clear understanding of what needs to be built. Here are my questions and assumptions:

## Questions

### Q1: Token validation strictness
When checking a token's format, should we validate that the claim ID matches the pattern `EXP-\d+` exactly?

A) Yes, enforce the exact pattern EXP- followed by digits (as shown in approvals.py's TOKEN_PATTERN)
B) No, accept any non-empty claim_id as long as the other parts are valid
C) Accept EXP-\d+ but also allow other formats for future flexibility
D) Other (please describe)

**Recommended: A** - The tests and approvals.py clearly expect the EXP-\d+ pattern, and enforcing it provides better security.

[Answer]: A

### Q2: Signature comparison timing
The requirement states to use `hmac.compare_digest` to prevent timing attacks. Should this be the only place we use constant-time comparison?

A) Yes, only for signature comparison
B) Also use it for other sensitive string comparisons in check_token
C) Use it everywhere including claim_id and decision comparisons
D) Other (please describe)

**Recommended: A** - Timing attacks matter for the cryptographic signature. The claim_id and decision are not secret values, so constant-time comparison isn't needed there.

[Answer]: A

### Q3: Empty or None token handling
How should we handle edge cases like empty strings, None, or tokens with extra whitespace?

A) Return ("invalid", "", "") immediately for empty/None tokens
B) Strip whitespace first, then validate
C) Let the regex validation catch these naturally
D) Other (please describe)

**Recommended: A** - The tests include empty string cases, and approvals.py strips whitespace before calling check_token, so we should handle empty strings explicitly.

[Answer]: A

### Q4: Database transaction behavior in record_decision
Since record_decision doesn't commit (approvals.py manages transactions), should the function raise exceptions on database errors or handle them?

A) Let database exceptions propagate - approvals.py handles rollback
B) Catch and return False for any database error
C) Catch specific errors only (like constraint violations)
D) Other (please describe)

**Recommended: A** - The calling code in approvals.py has proper transaction management with try/except, so we should let exceptions propagate naturally.

[Answer]: A

## Assumptions

1. **Token format is strict**: The token must be exactly `claim_id.decision.expiry.signature` where:
   - claim_id matches `EXP-\d+`
   - decision is either "approve" or "reject"
   - expiry is 1-12 digits
   - signature is exactly 64 lowercase hexadecimal characters

2. **Signature payload**: The signature is computed over the string `"{claim_id}.{decision}.{expiry}"` (the first three parts joined with dots), encoded as UTF-8.

3. **Expiry check**: A token is expired if `now >= expires_at` (at or after the expiry time).

4. **Database atomicity**: The UPDATE statement in record_decision uses the WHERE clause `claim_id = ? AND status = 'manager_review'` to ensure only waiting claims can be decided.

5. **Return values**: 
   - For check_token with invalid tokens, we return `("invalid", "", "")` (empty strings for claim_id and decision)
   - For expired tokens, we return `("expired", claim_id, decision)` (preserving the values so the caller can log them)

6. **No validation of claim existence**: check_token only validates the token's format, signature, and expiry. It doesn't check if the claim exists in the database (that's approvals.py's job).

Please fill in your answers above, or let me know if you're happy with my recommendations and I'll proceed with the requirements document.
