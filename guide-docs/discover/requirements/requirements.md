# Requirements: Module 3b - Guard and Agent

## Goal
Add a guard that refuses questions about other employees' data before any AI call, and an agent (LangGraph StateGraph) that orchestrates the AI-tool loop with a 4-call limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard detects other employee IDs
`guard.refusal_for(text, asker_id)` searches the message text for staff IDs matching the pattern `\b[Ee]\d{3}\b` (E012, e012, etc.). If it finds an ID that is not the asker's own ID, it returns a refusal dict. Otherwise it returns None.

**Test:** `test_the_guard_refuses_another_employees_id()` checks that "Show me E012's claims" asked by E017 is refused, including lowercase e012. `test_the_guard_lets_through_no_id_or_the_askers_own()` confirms the asker's own ID or no ID is not refused.

### FR2: Refusal format and wording
When refusing, the guard returns `{"title": "...", "reason": "..."}` with clear, friendly wording that explains the privacy boundary. The title is short (e.g., "Privacy policy") and the reason explains what the employee can do (see their own claims).

**Test:** `test_the_guard_refuses_another_employees_id()` verifies the refusal dict has both "title" and "reason" keys.

### FR3: Refused messages make no AI or tool calls
A refused message is blocked in `handler.py` before `agent.answer()` is called, so the AI model never sees it and no tools are called.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` uses a fake model to confirm the model's call count is 0 and the steps list contains only one "refusal" step.

### FR4: Agent structure
`agent.answer(session, text, asker_id)` is implemented as a LangGraph `StateGraph` with:
- A state TypedDict tracking: contents (conversation), steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, session, asker_id
- A model step (node) that calls `call_model()` and updates state
- A tool step (node) that calls `call_tool()` for each requested tool and updates state
- A routing edge that checks if tool_calls exist and ai_calls < MAX_AI_CALLS

**Test:** The agent's behavior is verified through multiple test cases that check the reply, steps order, and token counts.

### FR5: Model step behavior
The model step calls `call_model(state["contents"], tools)` where tools come from `list_tools(session)`. It appends the model's Content to contents, increments ai_calls, adds token counts, and appends an ai_step to steps. State changes happen inside this node.

**Test:** `test_the_agent_calls_the_tool_then_answers()` verifies ai_calls == 2 (one to request tool, one to answer).

### FR6: Tool step behavior
The tool step iterates over tool_calls from the model's response. For each tool, it calls `call_tool(session, name, arguments, asker_id)`, catching any exceptions. It builds the tool_reply() message and appends it to contents. For each tool, it records a tool_step and adds `{"name": name, "data": result}` to tool_results.

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks that tool_results contains get_my_expense_claims data with the correct claim_id.

### FR7: Routing logic
After the model step, the routing edge checks:
- If the model's response has tool_calls AND ai_calls < MAX_AI_CALLS: route to tool step
- Otherwise: end the graph

After the tool step, always route back to the model step.

**Test:** `test_the_agent_stops_after_four_ai_calls()` uses a fake model that never stops asking for tools and verifies the agent stops at MAX_AI_CALLS == 4.

### FR8: Steps in order
The agent returns steps in the order they happened: AI call, tool call, AI call, tool call, etc.

**Test:** `test_the_steps_are_in_the_order_they_happened()` verifies the steps list is ["ai", "tool", "ai"].

### FR9: Token accumulation
input_tokens, output_tokens, and total_tokens are summed across all AI calls.

**Test:** `test_the_tokens_are_added_up()` with a fake model that returns fixed token counts verifies the sum is correct.

### FR10: Return format
The agent returns a dict with:
- reply: the model's final text ("" if stopped at limit without an answer)
- steps: list of step dicts in order
- ai_calls, input_tokens, output_tokens, total_tokens: accumulated counts
- tool_results: list of {"name": tool_name, "data": tool_result}

**Test:** All tests check the return format implicitly by accessing these fields.

### FR11: Integration with handler
The agent works through `mcp_runtime.run_with_mcp()` and through the chat page's route for two messages in a row (each with its own MCP connection).

**Test:** `test_two_messages_in_a_row_through_the_chat_page()` sends two requests through the FastAPI test client and verifies both succeed.

## Guardrails

**G1: Privacy enforced in code**  
The guard checks for other employee IDs with a regex and blocks them before any AI call. A prompt cannot override this because the AI never sees refused messages.

**G2: Cost control enforced in code**  
The routing edge checks ai_calls < MAX_AI_CALLS before allowing another model call. A confused model that loops on tools will stop at 4 calls, not spend money indefinitely.

**G3: State changes only in nodes**  
LangGraph ignores state modifications in edges. All state updates (appending to contents, incrementing counters, adding steps) happen inside model_step and tool_step nodes.

**G4: Use provided helper functions**  
The agent calls the model only through `call_model()`, tools only through `call_tool()`, and formats tool results with `tool_reply()`. This ensures tracing and error handling work correctly.

## Success Criteria
1. `uv run pytest tests/test_module3b.py` passes all tests including two messages through the chat route.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (uses search_handbook tool).
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (uses get_my_expense_claims tool).
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call and no tool call in steps.
5. `uv run check.py` passes (no leaked keys, no code style issues).
