
from mcp.server.fastmcp import FastMCP

# Create MCP Server

mcp = FastMCP("Company Tools")


# ---------------------------------------------------
# 1. Knowledge Base
# ---------------------------------------------------

documents = {
    "finance": "Company Revenue is 200 and Expenses are 150.",
    "langgraph": "LangGraph is used to build AI workflows."
}


# ---------------------------------------------------
# 2. Search Tool
# ---------------------------------------------------

@mcp.tool()
def search_company(topic: str) -> str:
    """
    Search company documents using a topic.
    """

    topic = topic.lower()

    if topic in documents:
        return documents[topic]

    return "No document found"


# ---------------------------------------------------
# 3. Calculator Tool
# ---------------------------------------------------

@mcp.tool()
def calculate_profit(revenue: int, expenses: int) -> str:
    """
    Calculate company profit using revenue and expenses.
    """

    profit = revenue - expenses

    return (
        f"Company Revenue: {revenue}\n"
        f"Company Expenses: {expenses}\n"
        f"Company Profit: {profit}"
    )


# ---------------------------------------------------
# 4. Run MCP Server
# ---------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")
