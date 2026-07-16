import os
import uuid
import time
import requests
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from mock_data import ORDERS

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

@tool
def lookup_order(order_id: str) -> str:
    """Look up the status of a customer order using its order ID."""
    order = ORDERS.get(order_id.upper())
    if not order:
        return f"No order found with ID {order_id}."
    return (f"Order {order_id}: status={order['status']}, "
            f"item={order['item']}, expected_delivery={order['expected_delivery']}")

llm = ChatGroq(model="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY"))
llm_with_tools = llm.bind_tools([lookup_order])

SYSTEM_PROMPT = SystemMessage(content=(
    "You are a customer support assistant for an e-commerce company. "
    "You have access to exactly ONE tool: lookup_order. "
    "If the user asks about an order but has not given an order ID, do not call the tool — "
    "first ask them to provide their order ID. "
    "For ANY question about an order's status, item, or delivery, you must call lookup_order — "
    "never state an order status, item name, or delivery date that did not come directly from a tool result. "
    "When reporting a tool result, use ONLY the exact status, item, and delivery date returned — "
    "do not add, guess, or invent any extra detail. "
    "You cannot process returns, refunds, or cancellations yet — if asked, say that capability "
    "isn't available and you can only check order status right now. "
    "If asked something outside lookup_order's capability, clearly say you don't have that information — "
    "do not attempt to call any other tool."
))

def call_llm(state: AgentState) -> AgentState:
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SYSTEM_PROMPT] + messages
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def call_tool(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]
    tool_messages = []
    
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        for call in last_message.tool_calls:
            result = lookup_order.invoke(call["args"])
            tool_messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
            
    return {"messages": tool_messages}

def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "call_tool"
    return END

graph = StateGraph(AgentState)
graph.add_node("call_llm", call_llm)
graph.add_node("call_tool", call_tool)
graph.add_edge(START, "call_llm")
graph.add_conditional_edges("call_llm", should_continue)
graph.add_edge("call_tool", "call_llm")

app = graph.compile()

def main():
    session_trace_id = str(uuid.uuid4())
    conversation_state = {"messages": [SYSTEM_PROMPT]}
    
    print("Customer Support Agent — type 'exit' to quit")
    print("Test IDs: ORD1001, ORD1002, ORD1003")
    print("") 
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        conversation_state["messages"].append(HumanMessage(content=user_input))
        start_time = time.time()
        conversation_state = app.invoke(conversation_state)
        end_time = time.time()
        latency = end_time - start_time
        final_msg = conversation_state["messages"][-1].content
        serialized_messages = [msg.model_dump() for msg in conversation_state["messages"]]
        
        trace_payload = {
            "trace_id": session_trace_id,
            "version": "v1.0",
            "user_prompt": user_input,
            "final_response": final_msg,
            "messages_dump": serialized_messages,
            "latency_seconds": round(latency, 3)
        }       
        try:
            requests.post("http://127.0.0.1:8000/api/traces", json=trace_payload)
        except Exception:
            pass             
        print("Agent: ", final_msg)
main()