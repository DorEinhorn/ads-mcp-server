import asyncio
from typing import Any

from ads_mcp.facebook.client import get_ad_account
from ads_mcp.shared.errors import handle_fb_error
from ads_mcp.shared.retry import fb_retry

_INSIGHT_FIELDS = [
    "impressions",
    "clicks",
    "spend",
    "purchase_roas",
    "actions",
    "cost_per_action_type",
    "ctr",
    "cpm",
]

_ACCOUNT_HINT = "Market code: PL, RO, NL, US, IL, GER, or UK."


async def fb_list_campaigns(
    account: str,
    status_filter: str = "ACTIVE",
    limit: int = 100,
) -> list[dict]:
    """List Facebook campaigns for a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        status_filter: ACTIVE, PAUSED, ARCHIVED, or ALL. Default: ACTIVE
        limit: Maximum number of campaigns to return. Default: 100

    Returns:
        List of dicts with id, name, configured_status, objective, created_time.
    """
    from facebook_business.adobjects.campaign import Campaign

    def _sync():
        acct = get_ad_account(account)
        fields = [
            Campaign.Field.id,
            Campaign.Field.name,
            Campaign.Field.configured_status,
            Campaign.Field.objective,
            Campaign.Field.created_time,
        ]
        params: dict[str, Any] = {"limit": limit}
        if status_filter != "ALL":
            params["effective_status"] = [status_filter]

        @fb_retry
        def _call():
            return acct.get_campaigns(fields=fields, params=params)

        return [c.export_all_data() for c in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_list_adsets(
    account: str,
    campaign_id: str | None = None,
    status_filter: str = "ACTIVE",
    limit: int = 100,
) -> list[dict]:
    """List Facebook ad sets for a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        campaign_id: Optional campaign ID to filter by.
        status_filter: ACTIVE, PAUSED, ARCHIVED, or ALL. Default: ACTIVE
        limit: Maximum number of ad sets to return. Default: 100

    Returns:
        List of dicts with id, name, campaign_id, configured_status, daily_budget, created_time.
    """
    from facebook_business.adobjects.adset import AdSet
    from facebook_business.adobjects.campaign import Campaign

    def _sync():
        fields = [
            AdSet.Field.id,
            AdSet.Field.name,
            AdSet.Field.campaign_id,
            AdSet.Field.configured_status,
            AdSet.Field.daily_budget,
            AdSet.Field.lifetime_budget,
            AdSet.Field.created_time,
        ]
        params: dict[str, Any] = {"limit": limit}
        if status_filter != "ALL":
            params["effective_status"] = [status_filter]

        @fb_retry
        def _call():
            if campaign_id:
                return Campaign(campaign_id).get_ad_sets(fields=fields, params=params)
            return get_ad_account(account).get_ad_sets(fields=fields, params=params)

        return [a.export_all_data() for a in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_list_ads(
    account: str,
    adset_id: str | None = None,
    status_filter: str = "ACTIVE",
    limit: int = 100,
) -> list[dict]:
    """List Facebook ads for a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        adset_id: Optional ad set ID to filter by.
        status_filter: ACTIVE, PAUSED, ARCHIVED, or ALL. Default: ACTIVE
        limit: Maximum number of ads to return. Default: 100

    Returns:
        List of dicts with id, name, adset_id, campaign_id, configured_status, creative, created_time.
    """
    from facebook_business.adobjects.ad import Ad
    from facebook_business.adobjects.adset import AdSet

    def _sync():
        fields = [
            Ad.Field.id,
            Ad.Field.name,
            Ad.Field.adset_id,
            Ad.Field.campaign_id,
            Ad.Field.configured_status,
            Ad.Field.creative,
            Ad.Field.created_time,
        ]
        params: dict[str, Any] = {"limit": limit}
        if status_filter != "ALL":
            params["effective_status"] = [status_filter]

        @fb_retry
        def _call():
            if adset_id:
                return AdSet(adset_id).get_ads(fields=fields, params=params)
            return get_ad_account(account).get_ads(fields=fields, params=params)

        return [a.export_all_data() for a in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_get_campaign_insights(
    account: str,
    campaign_id: str | None = None,
    date_preset: str = "last_30d",
    fields: list[str] | None = None,
) -> list[dict]:
    """Fetch performance metrics for Facebook campaigns in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        campaign_id: Optional campaign ID. If omitted, returns all campaigns' metrics.
        date_preset: last_7d, last_30d, last_90d, this_month, last_month, etc.
        fields: Metric fields to retrieve. Defaults to impressions, clicks, spend, purchase_roas, ctr, cpm.

    Returns:
        List of insight dicts.
    """
    from facebook_business.adobjects.campaign import Campaign

    def _sync():
        insight_fields = fields or _INSIGHT_FIELDS
        params = {"date_preset": date_preset, "level": "campaign"}

        @fb_retry
        def _call():
            if campaign_id:
                return Campaign(campaign_id).get_insights(
                    fields=insight_fields, params=params
                )
            return get_ad_account(account).get_insights(
                fields=insight_fields, params=params
            )

        return [i.export_all_data() for i in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_get_adset_insights(
    account: str,
    adset_id: str | None = None,
    date_preset: str = "last_30d",
    fields: list[str] | None = None,
) -> list[dict]:
    """Fetch performance metrics for Facebook ad sets in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        adset_id: Optional ad set ID. If omitted, returns all ad set metrics.
        date_preset: last_7d, last_30d, last_90d, this_month, last_month, etc.
        fields: Metric fields to retrieve. Defaults to standard set.

    Returns:
        List of insight dicts.
    """
    from facebook_business.adobjects.adset import AdSet

    def _sync():
        insight_fields = fields or _INSIGHT_FIELDS
        params = {"date_preset": date_preset, "level": "adset"}

        @fb_retry
        def _call():
            if adset_id:
                return AdSet(adset_id).get_insights(
                    fields=insight_fields, params=params
                )
            return get_ad_account(account).get_insights(
                fields=insight_fields, params=params
            )

        return [i.export_all_data() for i in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_get_ad_insights(
    account: str,
    ad_id: str | None = None,
    date_preset: str = "last_30d",
    fields: list[str] | None = None,
) -> list[dict]:
    """Fetch performance metrics for Facebook ads in a Mindspace market account.

    Args:
        account: Market code — PL, RO, NL, US, IL, GER, or UK.
        ad_id: Optional ad ID. If omitted, returns all ad metrics.
        date_preset: last_7d, last_30d, last_90d, this_month, last_month, etc.
        fields: Metric fields to retrieve. Defaults to standard set.

    Returns:
        List of insight dicts.
    """
    from facebook_business.adobjects.ad import Ad

    def _sync():
        insight_fields = fields or _INSIGHT_FIELDS
        params = {"date_preset": date_preset, "level": "ad"}

        @fb_retry
        def _call():
            if ad_id:
                return Ad(ad_id).get_insights(fields=insight_fields, params=params)
            return get_ad_account(account).get_insights(
                fields=insight_fields, params=params
            )

        return [i.export_all_data() for i in _call()]

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_fb_error(exc)


async def fb_list_accounts() -> list[dict]:
    """List all available Mindspace Facebook ad accounts.

    Returns:
        List of dicts with market code, account_id, and label.
    """
    from ads_mcp import config

    return [
        {"market": code, "account_id": aid, "label": f"Mindspace {code}"}
        for code, aid in config.FACEBOOK_AD_ACCOUNTS.items()
    ]
