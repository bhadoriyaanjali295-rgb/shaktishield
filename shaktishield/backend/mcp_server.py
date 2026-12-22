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
