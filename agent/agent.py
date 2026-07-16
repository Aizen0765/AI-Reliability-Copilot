import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from mock_data import ORDERS
from src.rag.rag_pipeline import RAGPipeline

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
    "You have access to exactly TWO tools: lookup_order (for order status/tracking) and "
    "search_policy (for return, refund, shipping, or FAQ questions). "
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

def call_llm(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]
    if last_message.type == "tool":
        response = llm.invoke(state["messages"])
    else:
        response = llm_with_tools.invoke(state["messages"])
    print("DEBUG - tool_calls made:", response.tool_calls)
    return {"messages": [response]}

def call_tool(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]
    tool_messages = []
    for call in last_message.tool_calls:
        print("DEBUG - tool being called:", call["name"], "with args:", call["args"])
        if call["name"] == "lookup_order":
            result = lookup_order.invoke(call["args"])
        elif call["name"] == "search_policy":
            result = search_policy.invoke(call["args"])
        else:
            result = "Unknown tool requested."
        print("DEBUG - raw tool result:", result)
        tool_messages.append({"role": "tool", "content": result, "tool_call_id": call["id"]})
    return {"messages": tool_messages}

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

if __name__ == "__main__":
    conversation_state = {"messages": [SYSTEM_PROMPT]}
    print("Customer Support Agent — type 'exit' to quit\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        conversation_state["messages"].append(HumanMessage(content=user_input))
        conversation_state = app.invoke(conversation_state)
        print("Agent:", conversation_state["messages"][-1].content)