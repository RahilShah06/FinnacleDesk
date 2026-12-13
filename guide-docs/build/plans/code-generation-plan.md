# Code Generation Plan: Module 3b

This plan fills two functions: `guard.refusal_for()` in `guard.py` and `agent.answer()` in `agent.py`. Each checkbox is ticked when that step is complete.

## Part 1: Guard Function (guard.py)

### Step 1: Import and pattern setup
- [x] Add `import re` at the top of the file
- [x] Define the staff ID pattern inside the function: `pattern = r"\b[Ee]\d{3}\b"`

### Step 2: Find staff IDs in the message
- [x] Use `re.findall(pattern, text)` to extract all staff IDs from the message
- [x] Convert asker_id to uppercase for case-insensitive comparison

### Step 3: Check for other employee IDs
- [x] Loop through found IDs and compare each to asker_id (case-insensitive)
- [x] If any ID differs from asker_id, return the refusal dict
- [x] If no other IDs found, return None

### Step 4: Refusal message
- [x] The refusal dict has title: "Privacy policy"
- [x] The reason: "For privacy reasons, you can only see your own expense claims"

## Part 2: Agent Function (agent.py)

### Step 5: Imports and State definition
- [x] Add imports: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, `import time`
- [x] Import `list_tools` from model_tools
- [x] Define `State` TypedDict with fields: contents (list), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), session (ClientSession), asker_id (str)

### Step 6: Model step function
- [x] Define `async def model_step(state: State) -> State`
- [x] Get tools with `await list_tools(state["session"])`
- [x] Call `await call_model(state["contents"], tools)`
- [x] Append result["content"] to state["contents"]
- [x] Increment state["ai_calls"] by 1
- [x] Add result["usage_metadata"] tokens to state's token counters
- [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
- [x] Store result["tool_calls"] temporarily in state (e.g., `state["last_tool_calls"]`) for routing
- [x] Store result["text"] in state (e.g., `state["last_reply"]`) for final return
- [x] Return state

### Step 7: Tool step function
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get tool_calls from state["last_tool_calls"]
- [x] For each tool call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` inside try/except
- [x] Catch exceptions and store them as results
- [x] Collect (call, result) tuples
- [x] Build tool_reply message with `tool_reply(calls_and_results)`
- [x] Append tool_reply message to state["contents"]
- [x] For each tool call, append `tool_step(call.name, result, seconds)` to state["steps"]
- [x] For each tool call, append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Return state

### Step 8: Routing function
- [x] Define `def should_continue(state: State) -> str`
- [x] Check if state["last_tool_calls"] exists and is not empty AND state["ai_calls"] < MAX_AI_CALLS
- [x] If true, return "tools" (the name of the tool step node)
- [x] Otherwise, return END

### Step 9: Build the StateGraph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", should_continue)`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

### Step 10: Initialize state and invoke
- [x] Create initial contents list with user message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Create initial state dict with all fields set to empty/zero except contents, session, and asker_id
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`

### Step 11: Extract and return result
- [x] Get reply from final_state["last_reply"] (or "" if not set)
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Verification After Coding
After all checkboxes are ticked:
- Run `uv run pytest tests/test_module3b.py`
- Run `uv run ask.py "What is my meal limit?" --as E012`
- Run `uv run ask.py "What is the status of my last claim?" --as E017`
- Run `uv run ask.py "Show me E012's claims" --as E017`
- Run `uv run check.py`
