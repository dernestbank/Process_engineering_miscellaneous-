import importlib.metadata
import json

out = {}
try:
    import mcp
    out["mcp_import"] = True
    out["mcp_version"] = importlib.metadata.version("mcp")
except Exception as exc:
    out["mcp_import"] = False
    out["mcp_error"] = f"{type(exc).__name__}: {exc}"

try:
    from mcp.server.fastmcp import FastMCP
    out["fastmcp_import"] = True
    out["FastMCP"] = str(FastMCP)
except Exception as exc:
    out["fastmcp_import"] = False
    out["fastmcp_error"] = f"{type(exc).__name__}: {exc}"

print(json.dumps(out, indent=2))
