# # agent/langgraph_agent.py

# import os
# import json
# from typing import TypedDict, List, Dict, Any
# from dotenv import load_dotenv
# from langgraph.graph import StateGraph
# from openai import OpenAI
# from tools.tool_loader import load_all_tools, load_tools_from_json

# # === Load environment variables ===
# load_dotenv()
# openai_key = os.getenv("OPENAI_API_KEY")

# # === Load tools and their specs ===
# tools = load_all_tools()  # dict: {tool_name: function}
# tool_data = load_tools_from_json()  # tool metadata with name/description/params

# def convert_to_function_spec(tool):
#     return {
#         "name": tool["name"],
#         "description": tool.get("description", ""),
#         "parameters": {
#             "type": "object",
#             "properties": {
#                 param: {"type": "string", "description": f"{param} value"}
#                 for param in tool.get("parameters", [])
#             },
#             "required": tool.get("parameters", [])
#         }
#     }

# function_specs = [convert_to_function_spec(t) for t in tool_data]

# # === Define LangGraph State ===
# class AgentState(TypedDict):
#     user_input: str
#     tools_called: List[Dict[str, Any]]
#     results: Dict[str, Any]

# # === OpenAI client ===
# llm = OpenAI(
#     api_key=openai_key
# )

# # === LangGraph Nodes ===

# def get_user_input(state: AgentState) -> AgentState:
#     print("\n📝 Please enter your voice or text command:")
#     user_input = input("You: ")
#     return {"user_input": user_input, "tools_called": [], "results": {}}

# def parse_user_intents(state: AgentState) -> AgentState:
#     user_input = state["user_input"]
#     response = llm.chat.completions.create(
#         messages=[{"role": "user", "content": user_input}],
#         functions=function_specs,
#         function_call="auto",
#         model="gpt-4",
#         temperature=0
#     )

#     tools_to_run = []
#     message = response.choices[0].message
#     if hasattr(message, "tool_calls") and message.tool_calls:
#         for call in message.tool_calls:
#             tools_to_run.append({
#                 "name": call.function.name,
#                 "args": json.loads(call.function.arguments)
#             })

#     return {
#         "user_input": user_input,
#         "tools_called": tools_to_run,
#         "results": {}
#     }

# def execute_multiple_tools(state: AgentState) -> AgentState:
#     results = {}
#     for tool in state["tools_called"]:
#         fn = tools.get(tool["name"])
#         if fn:
#             try:
#                 results[tool["name"]] = fn(**tool["args"])
#             except Exception as e:
#                 results[tool["name"]] = {"error": str(e)}
#         else:
#             results[tool["name"]] = {"error": "Tool not found"}
#     return {
#         **state,
#         "results": results
#     }

# def return_results(state: AgentState) -> AgentState:
#     print("\n🧠 AI Agent Results:")
#     for tool_name, result in state["results"].items():
#         print(f"\n🔧 {tool_name} Result:")
#         print(result)
#     return state

# # === Define LangGraph ===
# graph = StateGraph(AgentState)

# graph.add_node("start", get_user_input)
# graph.add_node("parse", parse_user_intents)
# graph.add_node("tool_runner", execute_multiple_tools)
# graph.add_node("final", return_results)

# graph.set_entry_point("start")
# graph.add_edge("start", "parse")
# graph.add_edge("parse", "tool_runner")
# graph.add_edge("tool_runner", "final")

# agent = graph.compile()

# # === Run ===
# if __name__ == "__main__":
#     agent.invoke({})

import os
import json
from typing import TypedDict, List, Dict, Any
from dotenv import load_dotenv
from langgraph.graph import StateGraph
from groq import Groq  # ✅ Replacing OpenAI with Groq
from tools.tool_loader import load_all_tools, load_tools_from_json

# === Load environment variables ===
load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")  # ✅ Use GROQ_API_KEY in .env

# === Load tools and their specs ===
tools = load_all_tools()  # dict: {tool_name: function}
tool_data = load_tools_from_json()  # tool metadata with name/description/params

def convert_to_function_spec(tool):
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool.get("description", ""),
            "parameters": {
                "type": "object",
                "properties": {
                    param: {"type": "string", "description": f"{param} value"}
                    for param in tool.get("parameters", [])
                },
                "required": tool.get("parameters", [])
            }
        }
    }

function_specs = [convert_to_function_spec(t) for t in tool_data]

# === Define LangGraph State ===
class AgentState(TypedDict):
    user_input: str
    tools_called: List[Dict[str, Any]]
    results: Dict[str, Any]

# === Groq client ===
llm = Groq(api_key=groq_key)

# === LangGraph Nodes ===
def get_user_input(state: AgentState) -> AgentState:
    print("\n📝 Please enter your voice or text command:")
    user_input = input("You: ")
    return {"user_input": user_input, "tools_called": [], "results": {}}

def parse_user_intents(state: AgentState) -> AgentState:
    user_input = state["user_input"]
    response = llm.chat.completions.create(
        messages=[{"role": "user", "content": user_input}],
        tools=function_specs,
        tool_choice="auto",
        model="llama3-70b-8192",  # ✅ Replaceable with llama3 if preferred
        temperature=0
    )

    tools_to_run = []
    message = response.choices[0].message
    if hasattr(message, "tool_calls") and message.tool_calls:
        for call in message.tool_calls:
            tools_to_run.append({
                "name": call.function.name,
                "args": json.loads(call.function.arguments)
            })

    return {
        "user_input": user_input,
        "tools_called": tools_to_run,
        "results": {}
    }

def execute_multiple_tools(state: AgentState) -> AgentState:
    results = {}
    for tool in state["tools_called"]:
        fn = tools.get(tool["name"])
        if fn:
            try:
                results[tool["name"]] = fn(**tool["args"])
            except Exception as e:
                results[tool["name"]] = {"error": str(e)}
        else:
            results[tool["name"]] = {"error": "Tool not found"}
    return {
        **state,
        "results": results
    }

def return_results(state: AgentState) -> AgentState:
    print("\n🧠 AI Agent Results:")
    for tool_name, result in state["results"].items():
        print(f"\n🔧 {tool_name} Result:")
        print(result)
    return state

# === Define LangGraph ===
graph = StateGraph(AgentState)

graph.add_node("start", get_user_input)
graph.add_node("parse", parse_user_intents)
graph.add_node("tool_runner", execute_multiple_tools)
graph.add_node("final", return_results)

graph.set_entry_point("start")
graph.add_edge("start", "parse")
graph.add_edge("parse", "tool_runner")
graph.add_edge("tool_runner", "final")

agent = graph.compile()

# === Run ===
if __name__ == "__main__":
    agent.invoke({})


# agent/langgraph_agent.py