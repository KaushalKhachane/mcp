from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("demo-mcp")

# Tool 1
@mcp.tool()
def say_hello(name: str) -> str:
    """Say hello to someone"""
    return f"Hello, {name}! 👋"

# Tool 2
@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()
def get_current_time() -> str:
    """Returns current system time"""
    from datetime import datetime
    return f"Current time is: {datetime.now()}"

@mcp.tool()
def search_docs(query: str) -> str:
    """Search in local documents"""
    with open("docs.txt", "r") as f:
        data = f.read()

    # simple keyword search
    results = []
    for line in data.split("\n"):
        if any(word in line.lower() for word in query.lower().split()):
            results.append(line)

    if not results:
        return "No relevant info found"

    return "\n".join(results)