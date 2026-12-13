# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims from CSV data. The tool accepts no input from the AI model, ensuring an employee can never request another person's claims.

## Functional Requirements

### FR1: Tool declaration
The tool is registered with `@mcp.tool()` in `server.py`, following the pattern of `search_handbook`. Its name is `get_my_expense_claims`.

**Test:** `test_the_tool_exists()` confirms the tool appears in the MCP server's tool list.

### FR2: Zero inputs
The tool defines a Pydantic input model that accepts no fields, so the AI model cannot specify an employee ID in the arguments.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR3: Read asker from metadata
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises an error stating "Missing asker_id in request metadata".

**Test:** `test_a_call_with_no_asker_is_refused()` confirms calls without metadata fail with an error mentioning "asker".

### FR4: Filter by employee
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. Unknown employee IDs return an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims()` checks that E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims()` confirms E999 gets an empty list.

### FR5: Sort newest first
Claims are sorted by `expense_date` descending, so the most recent claim appears first.

**Test:** `test_claims_come_newest_first()` verifies E012's claims return as [EXP-0031, EXP-0027], with EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR6: Return all CSV fields
Each claim includes all columns from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain as YYYY-MM-DD strings. Empty fields (like `decided_by` for pending claims) become JSON `null`.

**Test:** `test_each_claim_has_the_described_fields()` checks for all eight fields and verifies `expense_date` is formatted as "2026-12-07".

### FR7: Tool description for the AI model
The docstring explains that the tool returns the calling employee's expense claims as a JSON list, describes each field (dates as YYYY-MM-DD, amounts in rupees), and states it takes no input.

**Test:** Manual review of the docstring during code review.

### FR8: Logging
The tool logs the asker's ID to stderr at INFO level, matching the pattern of `search_handbook`.

**Test:** Manual verification during test runs (pytest captures stderr).

## Guardrails

**G1: No cross-employee access**  
The tool never reads `employee_id` from its arguments. The AI model writes the tool's arguments, so giving it an `employee_id` parameter would let it request any employee's claims. Code enforces this with a Pydantic model that has no fields.

**G2: Metadata is authoritative**  
The asker's identity comes only from `ctx.request_context.meta.asker_id`, which the desk's backend sets. The model never sees or controls this value.

**G3: No output to stdout**  
All logging uses stderr (`logger.info()`). The MCP protocol uses stdout for the JSON-RPC connection, so a single `print()` statement breaks the server.

**G4: CSV path is fixed**  
The tool reads from `data/expense_claims.csv` relative to the project folder. No file path comes from the model or the metadata.

## Success Criteria
1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` lists EXP-0033 only.
3. `uv run tools_check.py --as E012` lists EXP-0031 and EXP-0027, newest first.
4. `uv run check.py` passes (no leaked keys, no code style issues).
