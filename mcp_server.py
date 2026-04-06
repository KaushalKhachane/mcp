from mcp.server.fastmcp import FastMCP
import psutil
import requests
import websocket
import json
import base64
import ssl
import os
from flask import Flask, request

app = Flask(__name__)

# =========================
# CONFIG
# =========================
TV_IP = "192.168.43.5"
APP_NAME = "mcp_remote"
TOKEN_FILE = "tv_token.json"

mcp = FastMCP("demo-mcp")

# =========================
# TOKEN MANAGEMENT
# =========================
def load_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            return json.load(f).get("token")
    return None

def save_token(token):
    with open(TOKEN_FILE, "w") as f:
        json.dump({"token": token}, f)

# =========================
# TV CONTROL CORE
# =========================
def send_key(key):
    try:
        token = load_token()
        app_name_b64 = base64.b64encode(APP_NAME.encode()).decode()

        if token:
            url = f"wss://{TV_IP}:8002/api/v2/channels/samsung.remote.control?name={app_name_b64}&token={token}"
        else:
            url = f"wss://{TV_IP}:8002/api/v2/channels/samsung.remote.control?name={app_name_b64}"

        ws = websocket.create_connection(
            url,
            sslopt={"cert_reqs": ssl.CERT_NONE}
        )

        # Receive pairing response (IMPORTANT)
        response = ws.recv()
        try:
            data = json.loads(response)
            if "data" in data and "token" in data["data"]:
                save_token(data["data"]["token"])
                print("Token saved")
        except:
            pass

        payload = {
            "method": "ms.remote.control",
            "params": {
                "Cmd": "Click",
                "DataOfCmd": key,
                "Option": "false",
                "TypeOfRemote": "SendRemoteKey"
            }
        }

        ws.send(json.dumps(payload))
        ws.close()

    except Exception as e:
        return f"Error: {str(e)}"

# =========================
# EXISTING TOOLS
# =========================
@mcp.tool()
def ask_ollama(prompt: str) -> str:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3", "prompt": prompt, "stream": False}
    )
    return response.json()["response"]

@mcp.tool()
def get_current_time() -> str:
    from datetime import datetime
    return f"Current time is: {datetime.now()}"

@mcp.tool()
def search_docs(query: str) -> str:
    with open("docs.txt", "r") as f:
        data = f.read()

    results = []
    for line in data.split("\n"):
        if any(word in line.lower() for word in query.lower().split()):
            results.append(line)

    return "\n".join(results) if results else "No relevant info found"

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

# =========================
# TV MCP TOOLS
# =========================

@mcp.tool()
def tv_volume_up():
    send_key("KEY_VOLUP")
    return "Volume increased"

@mcp.tool()
def tv_volume_down():
    send_key("KEY_VOLDOWN")
    return "Volume decreased"

@mcp.tool()
def tv_mute():
    send_key("KEY_MUTE")
    return "TV muted"

@mcp.tool()
def tv_power():
    send_key("KEY_POWER")
    return "Power toggled"

@mcp.tool()
def tv_home():
    send_key("KEY_HOME")
    return "Opened home"

@mcp.tool()
def tv_back():
    send_key("KEY_RETURN")
    return "Back pressed"

@mcp.tool()
def tv_up():
    send_key("KEY_UP")
    return "Moved up"

@mcp.tool()
def tv_down():
    send_key("KEY_DOWN")
    return "Moved down"

@mcp.tool()
def tv_left():
    send_key("KEY_LEFT")
    return "Moved left"

@mcp.tool()
def tv_right():
    send_key("KEY_RIGHT")
    return "Moved right"

@mcp.tool()
def tv_select():
    send_key("KEY_ENTER")
    return "Selected"

# =========================
# APP CONTROL (NAVIGATION BASED)
# =========================

@mcp.tool()
def tv_open_youtube():
    send_key("KEY_HOME")
    send_key("KEY_RIGHT")
    send_key("KEY_RIGHT")
    send_key("KEY_RIGHT")
    send_key("KEY_RIGHT")
    send_key("KEY_ENTER")
    return "Opened YouTube (layout dependent)"

@mcp.tool()
def tv_open_netflix():
    send_key("KEY_HOME")
    send_key("KEY_LEFT")
    send_key("KEY_LEFT")
    send_key("KEY_ENTER")
    return "Opened Netflix (layout dependent)"

@app.route("/")
def home():
    return """
    <h1>📺 AI Remote</h1>
    
    <button onclick="send('vol_up')">Volume +</button><br><br>
    <button onclick="send('vol_down')">Volume -</button><br><br>
    <button onclick="send('mute')">Mute</button><br><br>
    <button onclick="send('home')">Home</button><br><br>

    <script>
        function send(cmd) {
            fetch(`/control?cmd=${cmd}`)
                .then(res => res.text())
                .then(data => console.log(data));
        }
    </script>
    """

@app.route("/control")
def control():
    cmd = request.args.get("cmd")

    if cmd == "vol_up":
        tv_volume_up()
    elif cmd == "vol_down":
        tv_volume_down()
    elif cmd == "mute":
        tv_mute()
    elif cmd == "home":
        tv_home()

    return f"Executed: {cmd}"

app.run(host="0.0.0.0", port=5000)
