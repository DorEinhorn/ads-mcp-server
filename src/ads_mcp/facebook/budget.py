import asyncio

from ads_mcp.shared.errors import handle_fb_error
from ads_mcp.shared.retry import fb_retry


async def fb_update_campaign_budget(
    campaign_id: str,
    daily_budget_cents: int | None = None,
    lifetime_budget_cents: int | None = None,
) -> dict:
    """Update a Facebook campaign's daily or lifetime budget.

    Args:
        campaign_id: The campaign ID to update.
        daily_budget_cents: New daily budget in cents (e.g. 1000 = $10.00). Cannot be set alongside lifetime_budget_cents.
        lifetime_budget_cents: New lifetime budget in cents. Cannot be set alongside daily_budget_cents.

    Returns:
        Dict confirming the update.
    """
    from facebook_business.adobjects.campaign import Campaign

    if daily_budget_cents is None and lifetime_budget_cents is None:
        from mcp.server.fastmcp.exceptions import ToolError
        raise ToolError("Provide either daily_budget_cents or lifetime_budget_cents.")

    def _sync():
        campaign = Campaign(campaign_id)
        if daily_budget_cents is not None:
            campaign[Campaign.Field.daily_budget] = daily_budget_cents
        if lifetime_budget_cents is not None:
            campaign[Campaign.Field.lifetime_budget] = lifetime_budget_cents

        @fb_retry
        def _call():
            return campaign.remote_update()

        _call()
        return {"id": campaign_id, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_update_adset_budget(
    adset_id: str,
    daily_budget_cents: int | None = None,
    lifetime_budget_cents: int | None = None,
) -> dict:
    """Update a Facebook ad set's daily or lifetime budget.

    Args:
        adset_id: The ad set ID to update.
        daily_budget_cents: New daily budget in cents (e.g. 1000 = $10.00). Cannot be set alongside lifetime_budget_cents.
        lifetime_budget_cents: New lifetime budget in cents. Cannot be set alongside daily_budget_cents.

    Returns:
        Dict confirming the update.
    """
    from facebook_business.adobjects.adset import AdSet

    if daily_budget_cents is None and lifetime_budget_cents is None:
        from mcp.server.fastmcp.exceptions import ToolError
        raise ToolError("Provide either daily_budget_cents or lifetime_budget_cents.")

    def _sync():
        adset = AdSet(adset_id)
        if daily_budget_cents is not None:
            adset[AdSet.Field.daily_budget] = daily_budget_cents
        if lifetime_budget_cents is not None:
            adset[AdSet.Field.lifetime_budget] = lifetime_budget_cents

        @fb_retry
        def _call():
            return adset.remote_update()

        _call()
        return {"id": adset_id, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)
