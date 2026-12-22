# 12. MCP Connection

MCP (Model Context Protocol) lets an AI assistant use tools from your project.

## Tools offered
- `check_message(text)`: distress or safe
- `get_helplines()`: emergency numbers

Sending SOS is **not** offered, so an AI cannot send a false alert.

## `mcp_server.py`
```python
from mcp.server.fastmcp import FastMCP
from ml.predict import predict

mcp = FastMCP("shaktishield")

@mcp.tool()
def check_message(text: str) -> dict:
    """Check whether a message sounds like distress."""
    return predict(text[:500])

@mcp.tool()
def get_helplines() -> dict:
    """Return Indian emergency helpline numbers."""
    return {"emergency": "112", "women_helpline": "181"}

if __name__ == "__main__":
    mcp.run()
```

## Connect
Add to your MCP client's settings, using full paths:
```json
{"mcpServers": {"shaktishield": {
  "command": "C:/path/shaktishield/backend/venv/Scripts/python.exe",
  "args": ["C:/path/shaktishield/backend/mcp_server.py"]
}}}
```
Train the model first, then restart the client.
