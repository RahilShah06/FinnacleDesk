# Code Generation Plan - Module 4: Claim Decision Logic

This plan implements `decide_claim()` in `claim_rules.py` with the three rules.

## Steps

- [x] **Step 1:** Import `datetime` at the top of `claim_rules.py` (the `date` class is already imported, verify it's there)

- [x] **Step 2:** Parse the expense_date from string to `datetime.date` object using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`

- [x] **Step 3:** Build the duplicate detection set by iterating over `earlier_claims` and creating a set of `(normalized_vendor, expense_date)` tuples, where normalized_vendor is `" ".join(vendor.lower().split())`

- [x] **Step 4:** Extract claim values into local variables for readability: `employee_id`, `grade`, `vendor`, `expense_date`, `amount`

- [x] **Step 5:** Implement FIN-001 meal limit check:
  - Get the meal_limit dict from rules
  - Look up the limit for the employee's grade
  - Compare amount against the limit
  - Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing the amount and limit, and passed True/False
  - Determine if this rule passed: amount <= limit and limit was found

- [x] **Step 6:** Implement FIN-003 deadline check:
  - Calculate claim age: `(today - expense_date).days`
  - Get max_age_days from rules
  - Compare age against max_age_days
  - Build the check dict with rule_id "FIN-003", name "Claim age within deadline", checked showing the age and deadline, and passed True/False
  - Determine if this rule passed: age <= max_age_days

- [x] **Step 7:** Implement FIN-008 duplicate check:
  - Normalize the claim's vendor: `" ".join(vendor.lower().split())`
  - Check if `(normalized_vendor, expense_date)` is in the duplicate set
  - Build the check dict with rule_id "FIN-008", name "No duplicate claim", checked showing the vendor and date, and passed True/False
  - Determine if this rule passed: not a duplicate

- [x] **Step 8:** Build the checks list with all three check dicts in order: FIN-001, FIN-003, FIN-008

- [x] **Step 9:** Determine the decision and decided_by:
  - If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
  - Else if FIN-003 failed (late): decision = "refused", decided_by = "FIN-003"
  - Else if FIN-001 failed (over limit or no limit): decision = "manager_review", decided_by = ""
  - Else all three passed: decision = "approved", decided_by = "AUTO-001"

- [x] **Step 10:** Return the dict with `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 11:** Remove the `raise NotImplementedError` line from the function

## Verification After Implementation

After completing all steps, verify:
1. Run `uv run pytest tests/test_module4.py` - all tests pass
2. Run `uv run pytest` - all earlier tests still pass
3. Run integration test with RC-14 receipt
4. Run `uv run check.py` - all checks pass
