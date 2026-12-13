"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state tracked through the LangGraph."""
    contents: list  # The conversation: list of types.Content
    steps: list  # "What I did" steps shown to the user
    ai_calls: int  # Number of AI calls made
    input_tokens: int  # Total input tokens across all calls
    output_tokens: int  # Total output tokens across all calls
    total_tokens: int  # Total tokens across all calls
    tool_results: list  # List of {"name": tool_name, "data": result}
    session: ClientSession  # MCP session for calling tools
    asker_id: str  # Who is asking
    last_tool_calls: list  # Tool calls from the last model response
    last_reply: str  # Text reply from the last model response


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and available tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["contents"], tools)
    
    # Append the model's response to the conversation
    state["contents"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Record the step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool calls and reply for routing and final return
    state["last_tool_calls"] = result["tool_calls"]
    state["last_reply"] = result["text"]
    
    return state


async def tools_node(state: State) -> State:
    """Execute the tools the model requested."""
    tool_calls = state["last_tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        calls_and_results.append((call, result))
        
        # Record the step
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Store the result
        state["tool_results"].append({"name": call.name, "data": result})
    
    # Append the tool results to the conversation for the model's next turn
    state["contents"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: State) -> str:
    """Decide whether to continue with tools or end."""
    if state["last_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue)
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Initialize state
    initial_state: State = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "last_tool_calls": [],
        "last_reply": "",
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract and return result
    return {
        "reply": final_state["last_reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
