# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes in this module.

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- The tool function `get_my_expense_claims` decorated with `@mcp.tool()`
- Logic to read the asker from `ctx.request_context.meta.asker_id`
- CSV reading code using Python's built-in `csv` module to load `data/expense_claims.csv`
- Filtering logic to select only rows where `employee_id` matches the asker
- Sorting by `expense_date` descending (newest first)
- JSON serialization with empty strings converted to `null`
- Error handling when asker_id is missing
- Logging the asker_id to stderr at INFO level

**Order of work:**
1. Define the empty input model
2. Write the tool function signature and docstring
3. Add asker validation
4. Add CSV reading and parsing
5. Add filtering and sorting
6. Add JSON formatting and return

## Tests to Write

No new test files. The module uses the locked test file `tests/test_module3a.py`, which already contains all required tests:
- Tool existence check
- Input schema validation (no fields)
- Claims filtering by employee
- Sorting order verification
- Field presence and format checks
- Error handling for missing asker
- Empty result for unknown employees

## Tests to Run

After writing the code:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - verify only EXP-0033 is returned
3. `uv run tools_check.py --as E012` - verify EXP-0031 and EXP-0027 are returned, in that order
4. `uv run check.py` - verify no code quality or security issues

## What This Plan Does NOT Include

- No changes to `mcp_runtime.py` (already handles metadata correctly)
- No changes to `handler.py` (Module 3b will integrate the tool with the agent)
- No changes to test files (using the locked test)
- No changes to CSV data files (read-only)
- No new dependencies (using built-in `csv` module and existing `mcp` 1.30.0)
- No configuration changes
- No database or caching layer (reading CSV directly on each call)

This is one unit of work: add one tool to the existing MCP server.
