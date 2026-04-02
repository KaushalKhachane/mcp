import logging
import sys
from mcp_server import mcp

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    print("MCP SERVER STARTED", file=sys.stderr)  # stderr is safe for logging
    print("Working dir: " + __import__('os').getcwd(), file=sys.stderr)
    mcp.run(transport="stdio")