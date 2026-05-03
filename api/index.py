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

from ads_mcp.facebook.reporting import (
    fb_list_accounts,
    fb_list_campaigns,
    fb_list_adsets,
    fb_list_ads,
    fb_get_campaign_insights,
    fb_get_adset_insights,
    fb_get_ad_insights,
)
from ads_mcp.facebook.mutations import (
    fb_create_campaign,
    fb_update_campaign,
    fb_pause_campaign,
    fb_resume_campaign,
    fb_create_adset,
    fb_update_adset,
    fb_pause_adset,
    fb_resume_adset,
    fb_create_ad,
    fb_update_ad,
    fb_pause_ad,
    fb_resume_ad,
)
from ads_mcp.facebook.budget import (
    fb_update_campaign_budget,
    fb_update_adset_budget,
)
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

# Facebook — accounts + reporting
mcp.tool()(fb_list_accounts)
mcp.tool()(fb_list_campaigns)
mcp.tool()(fb_list_adsets)
mcp.tool()(fb_list_ads)
mcp.tool()(fb_get_campaign_insights)
mcp.tool()(fb_get_adset_insights)
mcp.tool()(fb_get_ad_insights)

# Facebook — create/edit
mcp.tool()(fb_create_campaign)
mcp.tool()(fb_update_campaign)
mcp.tool()(fb_create_adset)
mcp.tool()(fb_update_adset)
mcp.tool()(fb_create_ad)
mcp.tool()(fb_update_ad)

# Facebook — pause/resume
mcp.tool()(fb_pause_campaign)
mcp.tool()(fb_resume_campaign)
mcp.tool()(fb_pause_adset)
mcp.tool()(fb_resume_adset)
mcp.tool()(fb_pause_ad)
mcp.tool()(fb_resume_ad)

# Facebook — budget
mcp.tool()(fb_update_campaign_budget)
mcp.tool()(fb_update_adset_budget)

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

app = mcp.streamable_http_app()
