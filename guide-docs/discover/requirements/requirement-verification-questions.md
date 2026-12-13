# Requirement Verification Questions: Module 3a

Please answer each question by filling in the `[Answer]:` line. Choose one of the given options (A, B, C, D, or Other) and add any details if you choose "Other".

---

## Question 1: CSV parsing approach
The tool needs to read `data/expense_claims.csv`. Which library should it use?

**Options:**
- A. Python's built-in `csv` module (simple, no dependencies)
- B. `pandas` (powerful but adds a large dependency)
- C. Read the file manually line by line
- D. Other (please describe)

**Recommended:** A - The built-in `csv` module is sufficient for reading a simple CSV file, matches the project's minimalist approach, and adds no dependency.

[A]:

---

## Question 2: Error message when asker is missing
If `ctx.request_context.meta` has no `asker_id`, what should the error say?

**Options:**
- A. "Missing asker_id in request metadata"
- B. "Unauthorized: no employee context"
- C. "This tool requires an authenticated employee"
- D. Other (please describe)

**Recommended:** A - Clear and direct, states exactly what's missing for debugging.

[A]:

---

## Question 3: Return format for dates
The CSV has dates like `2026-12-07`. Should the tool return them as:

**Options:**
- A. Strings in YYYY-MM-DD format (as they are in the CSV)
- B. Convert to ISO 8601 with time (2026-12-07T00:00:00Z)
- C. Convert to Python date objects (let JSON serializer handle format)
- D. Other (please describe)

**Recommended:** A - Keep the existing format, simple and clear, matches what's in the CSV and what the tests expect.

[A]:

---

## Question 4: Handling of decided_by field
The `decided_by` column in the CSV is empty for pending claims. Should the tool:

**Options:**
- A. Return `null` for empty fields
- B. Return an empty string `""`
- C. Omit the field entirely from pending claims
- D. Other (please describe)

**Recommended:** A - JSON `null` clearly indicates "no value yet" vs an empty string which could be ambiguous.

[A]:

---

## Question 5: Response when employee has no claims
If an employee exists but has no claims (or is unknown like E999), should the tool:

**Options:**
- A. Return an empty list `[]`
- B. Return an error "No claims found"
- C. Return `null`
- D. Other (please describe)

**Recommended:** A - An empty list is the natural result for "zero claims", consistent with how search results work. The test expects this.

[A]:

---

## Question 6: Logging level for the tool call
When the tool is called, what should be logged to stderr?

**Options:**
- A. Log the asker_id at INFO level, like `search_handbook` does
- B. Log the asker_id and number of claims returned
- C. No logging (keep it silent)
- D. Other (please describe)

**Recommended:** A - Consistent with the existing `search_handbook` pattern, helps with debugging without cluttering logs.

[A]:

---

## Assumptions

Based on the task description and existing code, I'm making these assumptions unless you say otherwise:

1. **Sort order:** "Newest first" means sort by `expense_date` descending, then by `claim_id` descending if dates match.

2. **Field inclusion:** All CSV columns except the header row will be included in each claim's JSON.

3. **Data types:** Amounts stay as integers (rupees), dates as strings (YYYY-MM-DD format), all other fields as strings.

4. **Case sensitivity:** Employee IDs like "E017" are case-sensitive matches against the CSV's `employee_id` column.

5. **Input validation:** Since the tool accepts no inputs, the only validation needed is checking that `asker_id` exists in the metadata.

Do these assumptions match your understanding? If anything needs to change, please note it in your answer.
