
import asyncio
import sys
import re

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_ollama import ChatOllama


# ---------------------------------------------------
# 1. Connect to Llama 3
# ---------------------------------------------------

llm = ChatOllama(
    model="llama3",
    temperature=0
)


# ---------------------------------------------------
# 2. Connect to MCP Server
# ---------------------------------------------------

server_params = StdioServerParameters(
    command=sys.executable,
    args=["mcp_server.py"]
)


# ---------------------------------------------------
# 3. Read MCP Tool Result
# ---------------------------------------------------

def get_text(result):

    for item in result.content:
        if item.type == "text":
            return item.text

    return ""


# ---------------------------------------------------
# 4. LLM Planner
# ---------------------------------------------------

def planner_node(question):

    prompt = f"""
You are an AI tool selection assistant.

User Question:
{question}

Available tools:

1. finance_search
   Use for questions about company revenue or expenses.

2. langgraph_search
   Use for questions about LangGraph.

3. calculate_profit
   Use when the user asks to calculate company profit.

4. unknown
   Use when the question is unrelated to the available knowledge.

Rules:
- Return only one option.
- Do not explain your decision.

Options:
finance_search
langgraph_search
calculate_profit
unknown
"""

    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    print("\nLlama 3 Decision:", decision)

    # Python validation
    allowed_actions = [
        "finance_search",
        "langgraph_search",
        "calculate_profit",
        "unknown"
    ]

    if decision not in allowed_actions:
        decision = "unknown"

    return decision


# ---------------------------------------------------
# 5. Main Application
# ---------------------------------------------------

async def main():

    question = input("\nAsk a question: ")

    # Llama 3 selects the tool
    action = planner_node(question)

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nConnected to MCP Server!")

            # -------------------------------------------
            # Discover tools
            # -------------------------------------------

            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print("-", tool.name)

            observation = ""

            # -------------------------------------------
            # Tool 1: Finance Search
            # -------------------------------------------

            if action == "finance_search":

                result = await session.call_tool(
                    "search_company",
                    {"topic": "finance"}
                )

                observation = get_text(result)

            # -------------------------------------------
            # Tool 2: LangGraph Search
            # -------------------------------------------

            elif action == "langgraph_search":

                result = await session.call_tool(
                    "search_company",
                    {"topic": "langgraph"}
                )

                observation = get_text(result)

            # -------------------------------------------
            # Tool 3: Calculate Profit
            # -------------------------------------------

            elif action == "calculate_profit":

                # First retrieve financial information
                result = await session.call_tool(
                    "search_company",
                    {"topic": "finance"}
                )

                observation = get_text(result)

                # Extract revenue and expenses
                revenue_match = re.search(
                    r"revenue is (\d+)",
                    observation,
                    re.IGNORECASE
                )

                expenses_match = re.search(
                    r"expenses are (\d+)",
                    observation,
                    re.IGNORECASE
                )

                if revenue_match and expenses_match:

                    revenue = int(revenue_match.group(1))
                    expenses = int(expenses_match.group(1))

                    # Call MCP calculator
                    result = await session.call_tool(
                        "calculate_profit",
                        {
                            "revenue": revenue,
                            "expenses": expenses
                        }
                    )

                    observation = get_text(result)

                else:
                    observation = "Financial data is unavailable."

            # -------------------------------------------
            # Unknown Question
            # -------------------------------------------

            else:

                print("\nI can currently answer questions about:")
                print("- Company revenue")
                print("- Company expenses")
                print("- Company profit")
                print("- LangGraph")

                return

            # -------------------------------------------
            # 6. Llama 3 Generates Final Answer
            # -------------------------------------------

            prompt = f"""
You are a helpful assistant.

User Question:
{question}

Information retrieved from the MCP tools:
{observation}

Answer the user's question using only the retrieved information.
Do not invent additional facts.
Give a simple and clear answer.
"""

            response = llm.invoke(prompt)

            print("\nFinal Answer:")
            print(response.content)


# ---------------------------------------------------
# 7. Run Application
# ---------------------------------------------------

if __name__ == "__main__":
    asyncio.run(main())
