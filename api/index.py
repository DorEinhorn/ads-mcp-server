"""
Vercel entry point — exposes the MCP server over Streamable HTTP.

The ASGI app is picked up automatically by Vercel's Python runtime
via the module-level `app` variable.
"""
import logging
import sys

logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)

from ads_mcp.server import mcp

app = mcp.streamable_http_app()
