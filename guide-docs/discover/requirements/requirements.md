# Requirements - Module 4: Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved automatically, refused, or sent to a manager. The decision must be made in plain Python code, not by an AI, because code that works from facts can't be fooled by manipulated text on a receipt.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the rules dict: grade 1 allows ₹1,500, grade 2 allows ₹2,000, and grade 3 allows ₹2,500 per meal. A claim exactly at the limit passes. If the grade is empty or has no known limit, the claim goes to manager review (not to approval).

**Test:** Claims at the limit pass; claims one rupee over go to manager review. Claims for a grade with no limit go to manager review.

### FR-2: Check the 30-day deadline (FIN-003)
An expense must be at most 30 days old. We calculate the age as `today - expense_date`. If the age is 30 days or less, the claim passes. If it's 31 days or more, the claim is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as text.

**Test:** A claim 30 days old passes. A claim 31 days old is refused by FIN-003.

### FR-3: Detect duplicates (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and the same expense_date. Vendors match ignoring capitals and extra spaces: "Cafe Aroma", "CAFE  AROMA", and "cafe aroma" are all the same. We build a set of normalized (vendor, date) pairs once from earlier_claims, so each duplicate check is a single lookup. A duplicate is refused with decided_by "FIN-008".

**Test:** A claim with the same vendor (normalized) and date as an earlier claim is refused by FIN-008. The same vendor on a different day is not a duplicate.

### FR-4: Decide the outcome
The function returns a dict with `decision`, `decided_by`, and `checks`. The three outcomes are:

- **"refused"** with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline (FIN-008 wins when both fail).
- **"approved"** with decided_by "AUTO-001" only if all three rules pass.
- **"manager_review"** with decided_by "" for anything not clearly fine: over the limit, no known limit, or any other edge case. Anything uncertain goes to a person, never to automatic approval.

The checks list records all three rules in order: FIN-001, FIN-003, FIN-008. Each check is a dict with `rule_id`, `name`, `checked` (what was compared, with actual values), and `passed` (True or False).

**Test:** All three checks are always present. The checked field shows the values compared, such as "₹2,600 against limit ₹2,500 for grade 3".

## Guardrails

**G-1: The function is pure.** No AI call, no file read, no database query, no system clock inside `decide_claim()`. Everything it needs arrives as arguments. This makes the function easy to test and impossible to manipulate with crafted input.

**Enforced by:** The function signature accepts only claim, rules, earlier_claims, and today. Any external data must be passed in by the caller.

**G-2: Anything not clearly approved goes to manager review, never to automatic approval.** If we can't determine the meal limit, or the amount is over the limit, or any other unexpected condition, the claim goes to "manager_review". This prevents incorrect automatic approvals.

**Enforced by:** The logic returns "approved" only when all three rules pass and the meal limit check succeeds. All other paths lead to "refused" or "manager_review".

**G-3: Duplicate detection is efficient.** Building the duplicate set once and checking with a single lookup means the function scales: checking 1,000 claims against 10,000 earlier claims takes the same time per claim as checking against 10.

**Enforced by:** We build a set of (vendor, date) tuples from earlier_claims before the loop, then check membership with `(vendor, date) in duplicate_set`.

## How Each Requirement Will Be Tested

- **FR-1:** Run `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, and `test_no_known_limit_for_the_grade_goes_to_the_manager`.
- **FR-2:** Run `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003`.
- **FR-3:** Run `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, and `test_a_duplicate_wins_over_the_deadline`.
- **FR-4:** Run `test_a_claim_that_passes_all_three_rules_is_approved` and `test_each_check_says_what_was_compared`.
- **All requirements:** Run `uv run pytest tests/test_module4.py` to verify all tests pass, then run the full suite with `uv run pytest` to ensure earlier modules still work.
- **Integration:** File a claim through the chat page with `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, which should return "Approved automatically (AUTO-001)".
