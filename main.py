import logging
import sys
import os
from mcp_server import mcp

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    logging.info("MCP SERVER STARTED")
    logging.info(f"Working dir: {os.getcwd()}")

    try:
        mcp.run(transport="stdio")
    except Exception as e:
        logging.exception("MCP server crashed")
        raise