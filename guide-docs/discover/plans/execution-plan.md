# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py` (modify)
Fill in the `refusal_for()` function to detect and refuse messages naming other employees' staff IDs.

**What will be added:**
- Import `re` for regular expression matching
- Regex pattern `\b[Ee]\d{3}\b` to find staff IDs like E012 or e012
- Logic to extract all matched IDs and check if any differ from asker_id (case-insensitive)
- Return `{"title": "Privacy policy", "reason": "For privacy reasons, you can only see your own expense claims"}` when refusing
- Return `None` when the message passes (no other employee IDs found)

**Order of work:**
1. Add import statement
2. Define the regex pattern
3. Find all staff IDs in the text
4. Compare each ID to asker_id (case-insensitive)
5. Return refusal dict or None

### 2. `agent.py` (modify)
Fill in the `answer()` function as a LangGraph StateGraph with model and tool steps.

**What will be added:**
- Import statements: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, `import time`
- State TypedDict with fields: contents, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, session, asker_id
- Helper functions: `model_step(state)` and `tool_step(state)` nodes
- Routing function: `should_continue(state)` edge that checks tool_calls and ai_calls limit
- Graph construction: add nodes, add edges, compile, invoke
- Initial state setup with the user's message
- Return dict extraction from final state

**Order of work:**
1. Add imports
2. Define State TypedDict
3. Write model_step function
4. Write tool_step function
5. Write should_continue routing function
6. Build and compile the StateGraph
7. Set up initial state
8. Invoke the graph
9. Extract and return the result dict

## Tests to Write

No new test files. The module uses the locked test file `tests/test_module3b.py`, which contains all required tests:
- Guard refusal tests (refuses other IDs, allows own ID or none)
- Agent behavior tests (calls tools, answers, stops at limit)
- Steps order and token counting tests
- Integration test through the chat page

## Tests to Run

After writing the code:
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI/tool calls
5. `uv run check.py` - verify no code quality or security issues

## What This Plan Does NOT Include

- No changes to `handler.py` (already calls guard and agent correctly)
- No changes to `model_tools.py` (helper functions are complete)
- No changes to `mcp_runtime.py` (MCP connection handling is complete)
- No changes to test files (using the locked test)
- No conversation memory across messages (each message is independent)
- No questions back to the user (not in this module's scope)
- No YAML allow-list for approved questions (mentioned as full build feature)
- No new dependencies beyond what's pinned in pyproject.toml

This is one unit of work: implement the guard function and the agent StateGraph.
