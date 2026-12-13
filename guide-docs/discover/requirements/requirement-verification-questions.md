# Requirement Verification Questions: Module 3b

Please answer each question by filling in the `[Answer]:` line. Choose one of the given options (A, B, C, D, or Other) and add any details if you choose "Other".

---

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs like E012 or e012 in the message text. How should it match them?

**Options:**
- A. Regular expression `\b[Ee]\d{3}\b` (word boundaries, E or e, three digits)
- B. Simple string search for "E0" or "e0"
- C. Split on spaces and check each word
- D. Other (please describe)

**Recommended:** A - A regex with word boundaries ensures we match complete IDs (E012) but not substrings in URLs or longer codes. Case-insensitive matching handles both E012 and e012.

[Answer]:

---

## Question 2: Refusal message wording
When the guard refuses a message asking about another employee's claims, what should the refusal say?

**Options:**
- A. "Access denied" / "You cannot view other employees' data"
- B. "Privacy policy" / "For privacy reasons, you can only see your own expense claims"
- C. "Not allowed" / "This request names another employee's ID and cannot be processed"
- D. Other (please describe)

**Recommended:** B - Clear, friendly wording that explains the privacy boundary without sounding harsh. It tells the employee what they *can* do (see their own claims).

[Answer]:

---

## Question 3: LangGraph state structure
The agent's StateGraph needs to track the conversation, steps, tokens, etc. What fields should the state TypedDict include?

**Options:**
- A. Only: contents (conversation), steps, ai_calls, tokens
- B. contents, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- C. Everything from option B plus session and asker_id
- D. Other (please describe)

**Recommended:** C - The state needs the conversation (contents), accumulated steps and token counts for the return value, tool_results to collect what tools returned, and session/asker_id to call tools without passing them as function arguments everywhere.

[Answer]:

---

## Question 4: Routing logic after model step
After the model step, when should the edge route to the tool step vs ending?

**Options:**
- A. If the model's response has tool_calls and ai_calls < MAX_AI_CALLS, go to tool step; otherwise end
- B. Always go to tool step (let the tool step handle empty tool_calls)
- C. If tool_calls exist, go to tool step; ignore the ai_calls limit
- D. Other (please describe)

**Recommended:** A - The edge checks both conditions: the model asked for tools AND we haven't hit the 4-call limit. If either fails, the agent ends.

[Answer]:

---

## Question 5: Tool step behavior
The tool step receives a list of tool_calls from the model. What should it do?

**Options:**
- A. Call each tool, collect results, append tool_reply() to contents, record tool_step() for each
- B. Call only the first tool (Gemini 3 usually asks for one at a time)
- C. Call each tool but skip recording steps
- D. Other (please describe)

**Recommended:** A - Call every tool the model requested, build the tool_reply() message for Gemini's next turn, and record a tool_step for each so the user sees what happened.

[Answer]:

---

## Question 6: Handling tool errors
If a tool call raises an exception (e.g., MCP server error), what should the agent do?

**Options:**
- A. Let the exception bubble up and fail the whole message
- B. Catch it, record the error in tool_reply() as {"error": str(e)}, and let the model try to recover
- C. Catch it, end the agent immediately with a system error message
- D. Other (please describe)

**Recommended:** B - The model might be able to answer despite one tool failing, or explain the error to the user. The tool_reply() format already supports {"error": ...} for this case.

[Answer]:

---

## Assumptions

Based on the task description and existing code, I'm making these assumptions unless you say otherwise:

1. **Initial conversation:** The agent starts with a single user message: `[types.Content(role="user", parts=[types.Part(text=text)])]`

2. **State updates:** Each node (model_step, tool_step) modifies the state dict in place. The routing edge only reads state; it doesn't modify it.

3. **Token accumulation:** input_tokens, output_tokens, and total_tokens are summed across all AI calls in the conversation.

4. **Tool results format:** Each entry in tool_results is `{"name": tool_name, "data": result}` where result is the parsed JSON from the tool (or an Exception if it failed).

5. **Final reply:** If the agent stops at MAX_AI_CALLS without a text reply, return an empty string "" for the reply field.

6. **Case-insensitive ID matching:** The guard treats E012, e012, E012 interchangeably when checking if the message names another employee.

Do these assumptions match your understanding? If anything needs to change, please note it in your answer.
