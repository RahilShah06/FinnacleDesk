# Code Generation Plan: Module 3a

This plan adds the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. Each checkbox is ticked when that step is complete.

## Steps

### Step 1: Define the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Inherit from `BaseModel` (already imported from pydantic)
- [x] Add docstring: "The checked input of get_my_expense_claims."
- [x] Leave the class body with only `pass` (no fields)

### Step 2: Write the tool function signature and docstring
- [x] Add the `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] No parameters beyond `ctx` (the tool accepts no inputs)
- [x] Write docstring for the AI model explaining:
  - What it returns: the calling employee's expense claims as a JSON list
  - Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
  - That it takes no input

### Step 3: Validate asker and add logging
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] If `asker_id` is `None`, raise `ValueError("Missing asker_id in request metadata")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 4: Read and parse the CSV file
- [x] Import `csv` from Python standard library at the top of the file
- [x] Import `Path` from `pathlib` at the top (or confirm it's already imported)
- [x] Define `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with `open(csv_path, "r", encoding="utf-8")`
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Convert the reader to a list of dictionaries for filtering and sorting

### Step 5: Filter and sort the claims
- [x] Filter: keep only rows where `row["employee_id"] == asker_id`
- [x] Convert `amount` from string to int for each claim
- [x] Convert empty string values to `None` (will become JSON `null`)
- [x] Sort by `expense_date` descending (most recent first)

### Step 6: Return as JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` (like `search_handbook` does)
- [x] Return the JSON string

## Verification After Coding
After all checkboxes are ticked:
- Run `uv run pytest tests/test_module3a.py`
- Run `uv run tools_check.py --as E017`
- Run `uv run tools_check.py --as E012`
- Run `uv run check.py`
