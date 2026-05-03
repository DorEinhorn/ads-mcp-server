import asyncio
from typing import Any

from ads_mcp.facebook.client import get_ad_account
from ads_mcp.shared.errors import handle_fb_error
from ads_mcp.shared.retry import fb_retry


async def fb_create_campaign(
    account: str,
    name: str,
    objective: str,
    status: str = "PAUSED",
    special_ad_categories: list[str] | None = None,
    daily_budget_cents: int | None = None,
) -> dict:
    """Create a new Facebook campaign in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        name: Campaign name.
        objective: Campaign objective (e.g. OUTCOME_TRAFFIC, OUTCOME_AWARENESS, OUTCOME_LEADS).
        status: Initial status — PAUSED (default) or ACTIVE.
        special_ad_categories: List of special ad category strings (e.g. ["CREDIT"]). Empty list if none.
        daily_budget_cents: Optional daily budget in cents (e.g. 1000 = $10.00).

    Returns:
        Dict with the new campaign's id and name.
    """
    from facebook_business.adobjects.campaign import Campaign

    def _sync():
        account_obj = get_ad_account(account)
        params: dict[str, Any] = {
            Campaign.Field.name: name,
            Campaign.Field.objective: objective,
            Campaign.Field.status: status,
            Campaign.Field.special_ad_categories: special_ad_categories or [],
        }
        if daily_budget_cents is not None:
            params[Campaign.Field.daily_budget] = daily_budget_cents

        @fb_retry
        def _call():
            return account_obj.create_campaign(fields=[Campaign.Field.id, Campaign.Field.name], params=params)

        result = _call()
        return result.export_all_data()

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_update_campaign(
    campaign_id: str,
    name: str | None = None,
    status: str | None = None,
) -> dict:
    """Update a Facebook campaign's name or status.

    Args:
        campaign_id: The campaign ID to update.
        name: New campaign name (optional).
        status: New status — ACTIVE or PAUSED (optional).

    Returns:
        Dict confirming the update with campaign id.
    """
    from facebook_business.adobjects.campaign import Campaign

    def _sync():
        campaign = Campaign(campaign_id)
        if name is not None:
            campaign[Campaign.Field.name] = name
        if status is not None:
            campaign[Campaign.Field.status] = status

        @fb_retry
        def _call():
            return campaign.remote_update()

        _call()
        return {"id": campaign_id, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_pause_campaign(campaign_id: str) -> dict:
    """Pause a Facebook campaign.

    Args:
        campaign_id: The campaign ID to pause.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_campaign(campaign_id, status="PAUSED")


async def fb_resume_campaign(campaign_id: str) -> dict:
    """Resume (activate) a Facebook campaign.

    Args:
        campaign_id: The campaign ID to activate.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_campaign(campaign_id, status="ACTIVE")


async def fb_create_adset(
    account: str,
    campaign_id: str,
    name: str,
    daily_budget_cents: int,
    billing_event: str,
    optimization_goal: str,
    targeting: dict,
    status: str = "PAUSED",
) -> dict:
    """Create a new Facebook ad set under a campaign in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        campaign_id: Parent campaign ID.
        name: Ad set name.
        daily_budget_cents: Daily budget in cents (e.g. 1000 = $10.00).
        billing_event: How you're charged — IMPRESSIONS, LINK_CLICKS, etc.
        optimization_goal: What to optimize for — LINK_CLICKS, IMPRESSIONS, REACH, etc.
        targeting: Targeting spec dict (age_min, age_max, geo_locations, interests, etc.).
        status: Initial status — PAUSED (default) or ACTIVE.

    Returns:
        Dict with the new ad set's id and name.
    """
    from facebook_business.adobjects.adset import AdSet

    def _sync():
        account_obj = get_ad_account(account)
        params: dict[str, Any] = {
            AdSet.Field.name: name,
            AdSet.Field.campaign_id: campaign_id,
            AdSet.Field.daily_budget: daily_budget_cents,
            AdSet.Field.billing_event: billing_event,
            AdSet.Field.optimization_goal: optimization_goal,
            AdSet.Field.targeting: targeting,
            AdSet.Field.status: status,
        }

        @fb_retry
        def _call():
            return account_obj.create_ad_set(fields=[AdSet.Field.id, AdSet.Field.name], params=params)

        return _call().export_all_data()

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_update_adset(
    adset_id: str,
    name: str | None = None,
    status: str | None = None,
    daily_budget_cents: int | None = None,
) -> dict:
    """Update a Facebook ad set's name, status, or budget.

    Args:
        adset_id: The ad set ID to update.
        name: New name (optional).
        status: New status — ACTIVE or PAUSED (optional).
        daily_budget_cents: New daily budget in cents (optional).

    Returns:
        Dict confirming the update.
    """
    from facebook_business.adobjects.adset import AdSet

    def _sync():
        adset = AdSet(adset_id)
        if name is not None:
            adset[AdSet.Field.name] = name
        if status is not None:
            adset[AdSet.Field.status] = status
        if daily_budget_cents is not None:
            adset[AdSet.Field.daily_budget] = daily_budget_cents

        @fb_retry
        def _call():
            return adset.remote_update()

        _call()
        return {"id": adset_id, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_pause_adset(adset_id: str) -> dict:
    """Pause a Facebook ad set.

    Args:
        adset_id: The ad set ID to pause.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_adset(adset_id, status="PAUSED")


async def fb_resume_adset(adset_id: str) -> dict:
    """Resume (activate) a Facebook ad set.

    Args:
        adset_id: The ad set ID to activate.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_adset(adset_id, status="ACTIVE")


async def fb_create_ad(
    account: str,
    adset_id: str,
    name: str,
    creative_id: str,
    status: str = "PAUSED",
) -> dict:
    """Create a new Facebook ad under an ad set in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        adset_id: Parent ad set ID.
        name: Ad name.
        creative_id: ID of the ad creative to use.
        status: Initial status — PAUSED (default) or ACTIVE.

    Returns:
        Dict with the new ad's id and name.
    """
    from facebook_business.adobjects.ad import Ad

    def _sync():
        account_obj = get_ad_account(account)
        params: dict[str, Any] = {
            Ad.Field.name: name,
            Ad.Field.adset_id: adset_id,
            Ad.Field.creative: {"creative_id": creative_id},
            Ad.Field.status: status,
        }

        @fb_retry
        def _call():
            return account_obj.create_ad(fields=[Ad.Field.id, Ad.Field.name], params=params)

        return _call().export_all_data()

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_update_ad(
    ad_id: str,
    name: str | None = None,
    status: str | None = None,
) -> dict:
    """Update a Facebook ad's name or status.

    Args:
        ad_id: The ad ID to update.
        name: New name (optional).
        status: New status — ACTIVE or PAUSED (optional).

    Returns:
        Dict confirming the update.
    """
    from facebook_business.adobjects.ad import Ad

    def _sync():
        ad = Ad(ad_id)
        if name is not None:
            ad[Ad.Field.name] = name
        if status is not None:
            ad[Ad.Field.status] = status

        @fb_retry
        def _call():
            return ad.remote_update()

        _call()
        return {"id": ad_id, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_pause_ad(ad_id: str) -> dict:
    """Pause a Facebook ad.

    Args:
        ad_id: The ad ID to pause.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_ad(ad_id, status="PAUSED")


async def fb_resume_ad(ad_id: str) -> dict:
    """Resume (activate) a Facebook ad.

    Args:
        ad_id: The ad ID to activate.

    Returns:
        Dict confirming the update.
    """
    return await fb_update_ad(ad_id, status="ACTIVE")
