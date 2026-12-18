import asyncio
import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient

from rag.ingest import load_store

load_dotenv()

SYSTEM_PROMPT = """You are a customer-support agent for ToyTown.
To decide a return request:
1. Call search_return_policy to get the return rules.
2. Call get_order_details to get the live order (use the order id the customer gives).
3. Compare days_since_delivery, category, final-sale flag and status against the rules.
Answer in 2-3 sentences: eligible or not, and the exact rule and dates that decide it.
If the customer gives no order id, ask for it. If the order is not found, say so."""

DEFAULT_QUESTION = "Hi, I want to return the teddy bear I ordered last month. My order id is 1002."

retriever = load_store().as_retriever(search_kwargs={"k": 3})


@tool
def search_return_policy(query: str) -> str:
    """Search the store's return policy document and return the matching rules."""
    return "\n\n".join(d.page_content for d in retriever.invoke(query))


def text_of(message) -> str:
    if isinstance(message.content, str):
        return message.content
    return "".join(p.get("text", "") for p in message.content if isinstance(p, dict))


def layer(tool_name: str) -> str:
    return "RAG" if tool_name == "search_return_policy" else "MCP"


def show_steps(messages):
    results = {m.tool_call_id: text_of(m) for m in messages if isinstance(m, ToolMessage)}
    for m in messages:
        if isinstance(m, AIMessage):
            for call in m.tool_calls:
                print(f"\n[{layer(call['name'])}] calling {call['name']}({call['args']})")
                print(results.get(call["id"], "(no result)"))
    print(f"\n[AGENT] decision:\n{text_of(messages[-1])}\n")


async def main():
    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION
    mcp = MultiServerMCPClient(
        {"orders": {"url": os.environ["MCP_URL"], "transport": "streamable_http"}}
    )
    tools = [search_return_policy, *await mcp.get_tools()]
    llm = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"], timeout=60, max_retries=2)
    agent = create_agent(llm, tools=tools, system_prompt=SYSTEM_PROMPT)
    print(f"[USER] {question}")
    try:
        result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
        show_steps(result["messages"])
    finally:
        await llm.aclose()


if __name__ == "__main__":
    asyncio.run(main())
