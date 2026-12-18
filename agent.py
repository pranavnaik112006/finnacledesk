"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The state passed between steps in the LangGraph."""
    conversation: list  # list of types.Content
    ai_calls: int
    reply: str
    steps: list  # list of step dicts
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # list of {"name": str, "data": any}
    session: ClientSession
    asker_id: str


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tools."""
    # Get the available tools from the MCP server
    tools = await list_tools(state["session"])
    
    # Call the model with the conversation history
    result = await call_model(state["conversation"], tools)
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # If the model gave a text reply, store it
    if result["text"]:
        state["reply"] = result["text"]
    
    # Record this AI call step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update token counts
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    return state


async def tools_step(state: State) -> State:
    """Call the tools the model requested."""
    # Get the last message (the model's reply with tool calls)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message parts
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Track results for tool_reply()
    calls_and_results = []
    
    # Call each tool
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool through MCP
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            elapsed = time.time() - start
            
            # Record the successful tool call
            state["steps"].append(make_tool_step(call.name, result, elapsed))
            
            # Store the result for handler.py to use (for citations)
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Track for tool_reply()
            calls_and_results.append((call, result))
            
        except Exception as e:
            elapsed = time.time() - start
            
            # Record the failed tool call
            state["steps"].append(make_tool_step(call.name, e, elapsed))
            
            # Track the error for tool_reply()
            calls_and_results.append((call, e))
    
    # Build the tool reply message for the model's next turn
    reply_message = tool_reply(calls_and_results)
    state["conversation"].append(reply_message)
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model step: tools, or end?"""
    # Check if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model requested tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if part.function_call)
    
    if has_tool_calls:
        return "tools"
    else:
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
    
    # Add the two steps (nodes)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "reply": "",
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
