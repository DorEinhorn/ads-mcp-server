import logging
import sys

logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)

from mcp.server.fastmcp import FastMCP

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

mcp = FastMCP(name="ads-mcp")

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


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
