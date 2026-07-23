import sys
import os
import time
import uuid
import requests
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from mock_data import ORDERS

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.rag.rag_pipeline import RAGPipeline

load_dotenv()
AGENT_VERSION = os.getenv("AGENT_VERSION", "v1.1") #UPDATE version each time when making a change to the agent 

BACKEND_URL = "http://127.0.0.1:8000/api/traces"

# --- AGENT STATE ARCHITECTURE ---
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    tool_steps: list 

@tool
def lookup_order(order_id: str) -> str:
    """Look up the status of a customer order using its order ID."""
    order = ORDERS.get(order_id.upper())
    if not order:
        return f"No order found with ID {order_id}."
    return (f"Order {order_id}: status={order['status']}, "
            f"item={order['item']}, expected_delivery={order['expected_delivery']}")

rag_pipeline = RAGPipeline()

@tool
def search_policy(query: str) -> str:
    """Search company policies (return, refund, shipping, FAQ) to answer policy-related questions."""
    result = rag_pipeline.ask(query)
    return result["answer"]

llm = ChatGroq(model="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY"))
llm_with_tools = llm.bind_tools([lookup_order, search_policy])

SYSTEM_PROMPT = SystemMessage(content=(
    "You are a customer support assistant for an e-commerce company. "
    "You have access to exactly TWO tools: lookup_order (for order status/tracking) and search_policy (for return, refund, shipping, or FAQ questions). "
    "Always call the correct tool based on what the user is asking — "
    "never answer a policy question from your own knowledge, always use search_policy. "
    "If the user asks about an order but has not given an order ID, do not call the tool — "
    "first ask them to provide their order ID. "
    "For ANY question about an order's status, item, or delivery, you must call lookup_order — "
    "never state an order status, item name, or delivery date that did not come directly from a tool result. "
    "When reporting a tool result, use ONLY the exact status, item, and delivery date returned — "
    "do not add, guess, or invent any extra detail. "
    "You cannot process returns, refunds, or cancellations yet — if asked, say that capability "
    "isn't available and you can only check order status right now. "
    "If asked something outside lookup_order's or search_policy's capability, clearly say you "
    "don't have that information — do not attempt to call any other tool."
    "Always respond in plain, natural conversational sentences. "
    "Never output code, code blocks, JSON, or programming syntax in your response, "
    "even if the tool result mentions functions or technical terms — just explain "
    "the information in simple human language."
))

def call_llm(state: AgentState) -> dict:
    if state["messages"] and isinstance(state["messages"][-1], ToolMessage):
        tool_result = state["messages"][-1].content
        user_query = next((msg.content for msg in reversed(state["messages"]) if isinstance(msg, HumanMessage)), "")
        
        summary_prompt = [
            SystemMessage(content=(
                "You are a helpful customer support assistant. Answer the user's query directly using "
                "the provided tool execution output. Speak in a natural, polite conversational sentence. "
                "Do not mention function names or technical terms—just state the clear facts to the user."
            )),
            HumanMessage(content=f"User asked: {user_query}\nTool result data: {tool_result}\nProvide the final answer:")
        ]
        try:
            response = llm.invoke(summary_prompt)
        except Exception as e:
            print(f"(LLM hiccup on summary, retrying once: {e})")
            try:
                response = llm.invoke(summary_prompt)
            except Exception as e2:
                response = AIMessage(content="Sorry, I had trouble putting that into words — could you ask again?")
    else:
        try:
            response = llm_with_tools.invoke(state["messages"])
        except Exception as e:
            print(f"(LLM hiccup on tool call, retrying once: {e})")
            try:
                response = llm_with_tools.invoke(state["messages"])
            except Exception as e2:
                response = AIMessage(content="Sorry, I had trouble processing that — could you rephrase your question?")
        
    return {"messages": [response]}

def call_tool(state: AgentState) -> dict:
    last_message = state["messages"][-1]
    tool_messages = []
    new_steps = state.get("tool_steps", [])
    
    for call in last_message.tool_calls:
        t_start = time.time() - state.get("turn_start_time", time.time())
        
        if call["name"] == "lookup_order":
            result = lookup_order.invoke(call["args"])
        elif call["name"] == "search_policy":
            result = search_policy.invoke(call["args"])
        else:
            result = "Unknown tool requested."
            
        t_end = time.time() - state.get("turn_start_time", time.time())
        
        new_steps.append({
            "tool": call["name"],
            "args": call["args"],
            "output": str(result),
            "status": "success" if "Unknown" not in result else "failed",
            "timestamp_start": round(t_start, 2),
            "timestamp_end": round(t_end, 2)
        })
        
        tool_messages.append(ToolMessage(content=str(result), tool_call_id=call["id"], name=call["name"]))
        
    return {"messages": tool_messages, "tool_steps": new_steps}

def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "call_tool"
    return END

graph = StateGraph(AgentState)
graph.add_node("call_llm", call_llm)
graph.add_node("call_tool", call_tool)
graph.add_edge(START, "call_llm")
graph.add_conditional_edges("call_llm", should_continue)
graph.add_edge("call_tool", "call_llm")

app = graph.compile()

# --- EXECUTION LOOP ---
if __name__ == "__main__":
    conversation_state = {
        "messages": [SYSTEM_PROMPT],
        "tool_steps": []
    }
    print("Customer Support Agent — type 'exit' to quit\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
            
        conversation_state["messages"].append(HumanMessage(content=user_input))
        
        conversation_state["tool_steps"] = []
        start_realtime = time.time()
        conversation_state["turn_start_time"] = start_realtime
        
        conversation_state = app.invoke(conversation_state)
        
        end_realtime = time.time()
        total_latency = end_realtime - start_realtime
        
        agent_response = conversation_state["messages"][-1].content
        print("Agent:", agent_response)
        
        trace_payload = {
            "run_id": f"run_{uuid.uuid4().hex[:6]}",
            "agent_version": AGENT_VERSION,  # <--- Dynamic version reference
            "steps": conversation_state.get("tool_steps", []),
            "task_completed": True,
            "total_latency": round(total_latency, 2)
        }
        
        try:
            response = requests.post(BACKEND_URL, json=trace_payload)
            if response.status_code == 200:
                print("Trace logged successfully")
            else:
                print(f"Warning - Backend error {response.status_code}: {response.text}")
        except requests.exceptions.ConnectionError:
            print("Warning - Could not connect to backend database server.")