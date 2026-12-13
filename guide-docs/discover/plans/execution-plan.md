# Execution Plan - Module 4: Claim Decision Logic

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rules: FIN-001 meal limit check, FIN-003 deadline check, and FIN-008 duplicate detection. The function will:

- Convert the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate detection
- Check FIN-001: compare the claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate the claim age and verify it's at most 30 days old
- Check FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Build the checks list with all three rule checks
- Determine the decision: "refused" if duplicate or late, "approved" if all pass, "manager_review" otherwise
- Return the decision dict with decision, decided_by, and checks

This is the only application code file that changes in this module.

## Tests to Run

### 1. Module 4 tests
Run `uv run pytest tests/test_module4.py` to verify all eleven tests pass:
- Meal limit checks (at limit, over limit, different grades, no known grade)
- Deadline checks (30 days passes, 31 days fails)
- Duplicate checks (same vendor and date, same vendor different date, duplicate wins over deadline)
- Decision logic (all rules pass = approved, checks record what was compared)

### 2. Full test suite
Run `uv run pytest` to ensure all earlier modules still work (Modules 1-3).

### 3. Integration test
File a claim through the chat page:
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` (upload receipt)
2. `uv run ask.py "Yes, file it" --as E012` (confirm filing)
3. Verify the response shows "Approved automatically (AUTO-001)"

This tests that our `decide_claim()` integrates correctly with `claim_decision.decide()` and the full claim flow.

### 4. Code quality
Run `uv run check.py` to verify the code passes all quality checks.

## What We Will Not Do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and the test file `tests/test_module4.py` are given and work correctly. We won't modify them.

- **Not adding AI calls:** The decision stays in pure Python. No model calls, no embeddings, no AI-based fraud detection. The decision is based only on the facts passed in as arguments.

- **Not accessing external data:** No file reads, no database queries, no system clock inside `decide_claim()`. Everything it needs arrives as function arguments, which makes it testable and predictable.

- **Not adding extra features:** We're implementing exactly the three rules described in the docstring: meal limit, deadline, and duplicates. Any additional rules (like checking for suspicious patterns, flagging high-value claims, or analyzing vendor history) would be suggested at Finish, not built now.

## Verification

After implementing `decide_claim()`, we'll verify:
1. All module 4 tests pass
2. All earlier tests still pass
3. The integration test with RC-14 returns AUTO-001 approval
4. Code quality checks pass
5. Only `claim_rules.py` has changed

This plan delivers one complete unit of work: a working `decide_claim()` function that the desk can trust with money because it makes decisions in code, not in a model that can be fooled.
