"""
Vercel entry point — exposes the MCP server over Streamable HTTP.

DNS rebinding protection is disabled because Vercel's proxy sends
the deployment hostname as the Host header, which differs from 127.0.0.1.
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

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from ads_mcp.google.reporting import (
    google_list_campaigns,
    google_list_adgroups,
    google_list_ads,
    google_get_campaign_metrics,
    google_get_adgroup_metrics,
    google_get_ad_metrics,
)
from ads_mcp.google.mutations import (
    google_create_campaign,
    google_update_campaign,
    google_pause_campaign,
    google_resume_campaign,
    google_create_adgroup,
    google_update_adgroup,
    google_pause_adgroup,
    google_resume_adgroup,
    google_create_expanded_text_ad,
)
from ads_mcp.google.budget import (
    google_get_campaign_budget,
    google_update_campaign_budget,
)

mcp = FastMCP(
    name="ads-mcp",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False,
    ),
)

# Google — reporting
mcp.tool()(google_list_campaigns)
mcp.tool()(google_list_adgroups)
mcp.tool()(google_list_ads)
mcp.tool()(google_get_campaign_metrics)
mcp.tool()(google_get_adgroup_metrics)
mcp.tool()(google_get_ad_metrics)

# Google — create/edit
mcp.tool()(google_create_campaign)
mcp.tool()(google_update_campaign)
mcp.tool()(google_create_adgroup)
mcp.tool()(google_update_adgroup)
mcp.tool()(google_create_expanded_text_ad)

# Google — pause/resume
mcp.tool()(google_pause_campaign)
mcp.tool()(google_resume_campaign)
mcp.tool()(google_pause_adgroup)
mcp.tool()(google_resume_adgroup)

# Google — budget
mcp.tool()(google_get_campaign_budget)
mcp.tool()(google_update_campaign_budget)


class BrowserMCPHelpMiddleware(BaseHTTPMiddleware):
    """Return a helpful response for browser GETs to the MCP endpoint.

    Streamable HTTP MCP clients open `/mcp` with `Accept: text/event-stream`.
    A normal browser navigation usually sends `Accept: text/html`, which the
    MCP transport correctly rejects as Not Acceptable. Intercept only those
    browser-style GET requests so the public URL explains how to connect while
    preserving the MCP transport for real clients.
    """

    async def dispatch(self, request, call_next):
        accepts_event_stream = "text/event-stream" in request.headers.get(
            "accept", ""
        ).lower()
        if request.method == "GET" and request.url.path.rstrip("/") == "/mcp":
            if not accepts_event_stream:
                return JSONResponse(
                    {
                        "status": "ok",
                        "service": "ads-mcp",
                        "message": (
                            "This is a Streamable HTTP MCP endpoint. "
                            "Configure an MCP client to use this URL; "
                            "browser navigation does not open an MCP session."
                        ),
                        "mcp_endpoint": str(request.url.replace(path="/mcp")),
                        "required_get_accept_header": "text/event-stream",
                    }
                )
        return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(BrowserMCPHelpMiddleware)
