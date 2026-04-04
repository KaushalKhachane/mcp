from mcp.server.fastmcp import FastMCP
import psutil
import requests

# Create MCP server
mcp = FastMCP("demo-mcp")

@mcp.tool()
def ask_ollama(prompt: str) -> str:
    """Send prompt to local Ollama model"""
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"]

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

@mcp.tool()
def get_system_stats():
    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "available_memory": psutil.virtual_memory().available,
        "disk_usage": psutil.disk_usage('/').percent
    }

@mcp.tool()
def close_app(process_name: str):
    killed = []

    for proc in psutil.process_iter(['pid', 'name']):
        if process_name.lower() in proc.info['name'].lower():
            proc.kill()
            killed.append(proc.info)

    return {"closed": killed}