# Requirements Verification Questions - Module 4

Before writing the full requirements, I need to clarify a few details about how `decide_claim()` should behave:

## Question 1: Duplicate check with same vendor, different capitalization
When comparing vendors for duplicates, should "Cafe Aroma", "CAFE AROMA", and "cafe aroma" all be treated as the same vendor?

**Options:**
- **A. Yes, normalize to the same case and trim extra spaces before comparison (recommended)**
- B. No, treat them as different vendors (case-sensitive match)
- C. Only trim spaces but keep case-sensitive
- D. Other (please describe)

**Recommendation:** A. The docstring says "ignoring capitals and extra spaces", which means we should normalize both case and whitespace. This prevents employees from accidentally filing a duplicate just because they typed the vendor name differently.

[Answer]: A

---

## Question 2: What to do when expense_date arrives as a string
The claim dict contains `expense_date` as a string "YYYY-MM-DD". Should we convert it to a `datetime.date` object inside `decide_claim()`, or should we expect the caller to have already converted it?

**Options:**
- **A. Convert it inside decide_claim() from string to date (recommended)**
- B. Expect it to already be a date object
- C. Work with it as a string
- D. Other (please describe)

**Recommendation:** A. The docstring says the claim contains "expense_date (YYYY-MM-DD)", which suggests it arrives as a string. We should convert it to a date object so we can use date arithmetic for the age check, as required: "dates are compared as dates, not as text".

[Answer]: A

---

## Question 3: Exactly 30 days old - pass or fail?
The docstring says "30 days passes, 31 fails". If today is 2026-12-09 and the expense_date is 2026-11-09, that's exactly 30 days. Should this pass or fail?

**Options:**
- **A. Pass - "at most 30 days" means 30 is the boundary that still passes (recommended)**
- B. Fail - "at most 30 days" means less than 30
- C. Other (please describe)

**Recommendation:** A. The docstring explicitly says "30 days passes, 31 fails", which means 30 is the last day that passes.

[Answer]: A

---

## Question 4: Order of rule checking
The docstring says "in this order: FIN-001, FIN-003, FIN-008" but also says "refused if a duplicate (FIN-008), else refused if past the deadline (FIN-003)". If a claim fails both FIN-003 and FIN-008, which decided_by should we return?

**Options:**
- **A. FIN-008 (duplicate wins over deadline) (recommended)**
- B. FIN-003 (deadline wins over duplicate)
- C. Report both failures
- D. Other (please describe)

**Recommendation:** A. The test `test_a_duplicate_wins_over_the_deadline` shows that FIN-008 should be the decided_by when both rules fail. This makes sense: a duplicate is a stronger rejection because it means the claim has already been filed.

[Answer]: A

---

## Question 5: What to record in "checked" for each rule
Each check needs `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. What level of detail should "checked" contain?

**Options:**
- **A. The actual values compared, e.g., "₹2600 against limit ₹2500 for grade 3" (recommended)**
- B. Just a description, e.g., "meal limit check"
- C. The claim values only, e.g., "₹2600"
- D. Other (please describe)

**Recommendation:** A. The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` is not empty and that it shows what was compared. Looking at `claim_decision.py`, the checks there show both values, which makes the decision transparent and auditable.

[Answer]: A

---

## Assumptions

Based on the code I've read and the tests, I'm making these assumptions:

1. **The three rules run in sequence**: We check FIN-001, then FIN-003, then FIN-008, recording all three checks even if one fails.

2. **All checks are recorded**: The returned dict will always have all three checks in the "checks" list, showing what was tested and whether each passed.

3. **Duplicate checking happens last**: Even though we build the duplicate set at the start for efficiency, we check it after the other two rules, so if a claim is both old and a duplicate, FIN-008 is the decided_by.

4. **Empty grade means no known limit**: If `claim["grade"]` is an empty string or not in the meal_limit dict, we can't determine the limit, so the claim goes to manager_review.

5. **Vendor normalization**: We'll lowercase and collapse multiple spaces into one before comparing vendors: `" ".join(vendor.lower().split())`.

6. **The function is pure**: No side effects, no external calls. All inputs arrive as arguments, all outputs in the returned dict.

Please review and answer each question, then I'll write the requirements document.
