import asyncio

from ads_mcp.google.client import get_google_client
from ads_mcp.shared.errors import handle_google_error
from ads_mcp.shared.retry import google_retry


async def google_list_campaigns(
    customer_id: str,
    status_filter: str = "ENABLED",
    limit: int = 100,
) -> list[dict]:
    """List Google Ads campaigns for a customer account.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        status_filter: ENABLED, PAUSED, REMOVED, or ALL. Default: ENABLED
        limit: Maximum number of campaigns to return. Default: 100

    Returns:
        List of dicts with id, name, status, advertising_channel_type, budget_id.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        where = "" if status_filter == "ALL" else f"WHERE campaign.status = '{status_filter}'"
        query = f"""
            SELECT
                campaign.id,
                campaign.name,
                campaign.status,
                campaign.advertising_channel_type,
                campaign.campaign_budget
            FROM campaign
            {where}
            LIMIT {limit}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            c = row.campaign
            results.append({
                "id": str(c.id),
                "name": c.name,
                "status": c.status.name,
                "advertising_channel_type": c.advertising_channel_type.name,
                "campaign_budget": c.campaign_budget,
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_list_adgroups(
    customer_id: str,
    campaign_id: str | None = None,
    status_filter: str = "ENABLED",
    limit: int = 100,
) -> list[dict]:
    """List Google Ads ad groups, optionally filtered by campaign.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Optional campaign ID to filter by.
        status_filter: ENABLED, PAUSED, REMOVED, or ALL. Default: ENABLED
        limit: Maximum number of ad groups to return. Default: 100

    Returns:
        List of dicts with id, name, campaign_id, status, cpc_bid_micros.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        conditions = []
        if status_filter != "ALL":
            conditions.append(f"ad_group.status = '{status_filter}'")
        if campaign_id:
            conditions.append(f"campaign.id = {campaign_id}")
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"""
            SELECT
                ad_group.id,
                ad_group.name,
                ad_group.campaign,
                ad_group.status,
                ad_group.cpc_bid_micros
            FROM ad_group
            {where}
            LIMIT {limit}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            ag = row.ad_group
            results.append({
                "id": str(ag.id),
                "name": ag.name,
                "campaign": ag.campaign,
                "status": ag.status.name,
                "cpc_bid_micros": ag.cpc_bid_micros,
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_list_ads(
    customer_id: str,
    adgroup_id: str | None = None,
    status_filter: str = "ENABLED",
    limit: int = 100,
) -> list[dict]:
    """List Google Ads ads, optionally filtered by ad group.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Optional ad group ID to filter by.
        status_filter: ENABLED, PAUSED, REMOVED, or ALL. Default: ENABLED
        limit: Maximum number of ads to return. Default: 100

    Returns:
        List of dicts with id, ad_group_id, status, type, final_urls.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        conditions = []
        if status_filter != "ALL":
            conditions.append(f"ad_group_ad.status = '{status_filter}'")
        if adgroup_id:
            conditions.append(f"ad_group.id = {adgroup_id}")
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"""
            SELECT
                ad_group_ad.ad.id,
                ad_group_ad.ad_group,
                ad_group_ad.status,
                ad_group_ad.ad.type,
                ad_group_ad.ad.final_urls
            FROM ad_group_ad
            {where}
            LIMIT {limit}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            aga = row.ad_group_ad
            results.append({
                "id": str(aga.ad.id),
                "ad_group": aga.ad_group,
                "status": aga.status.name,
                "type": aga.ad.type_.name,
                "final_urls": list(aga.ad.final_urls),
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_get_campaign_metrics(
    customer_id: str,
    campaign_id: str | None = None,
    date_range: str = "LAST_30_DAYS",
) -> list[dict]:
    """Fetch performance metrics for Google Ads campaigns.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Optional campaign ID to filter by.
        date_range: LAST_7_DAYS, LAST_30_DAYS, LAST_90_DAYS, THIS_MONTH, LAST_MONTH, etc.

    Returns:
        List of dicts with campaign id/name and metrics: impressions, clicks, cost_micros, conversions, conversions_value.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        conditions = [f"segments.date DURING {date_range}"]
        if campaign_id:
            conditions.append(f"campaign.id = {campaign_id}")
        where = "WHERE " + " AND ".join(conditions)
        query = f"""
            SELECT
                campaign.id,
                campaign.name,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.all_conversions_value
            FROM campaign
            {where}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            m = row.metrics
            cost = m.cost_micros
            roas = round(m.conversions_value / (cost / 1_000_000), 2) if cost > 0 else 0
            results.append({
                "campaign_id": str(row.campaign.id),
                "campaign_name": row.campaign.name,
                "impressions": m.impressions,
                "clicks": m.clicks,
                "cost_micros": cost,
                "cost_usd": round(cost / 1_000_000, 2),
                "conversions": m.conversions,
                "conversions_value": m.conversions_value,
                "roas": roas,
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_get_adgroup_metrics(
    customer_id: str,
    adgroup_id: str | None = None,
    date_range: str = "LAST_30_DAYS",
) -> list[dict]:
    """Fetch performance metrics for Google Ads ad groups.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Optional ad group ID to filter by.
        date_range: LAST_7_DAYS, LAST_30_DAYS, LAST_90_DAYS, THIS_MONTH, etc.

    Returns:
        List of dicts with ad group id/name and metrics.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        conditions = [f"segments.date DURING {date_range}"]
        if adgroup_id:
            conditions.append(f"ad_group.id = {adgroup_id}")
        where = "WHERE " + " AND ".join(conditions)
        query = f"""
            SELECT
                ad_group.id,
                ad_group.name,
                campaign.id,
                campaign.name,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value
            FROM ad_group
            {where}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            m = row.metrics
            cost = m.cost_micros
            roas = round(m.conversions_value / (cost / 1_000_000), 2) if cost > 0 else 0
            results.append({
                "adgroup_id": str(row.ad_group.id),
                "adgroup_name": row.ad_group.name,
                "campaign_id": str(row.campaign.id),
                "campaign_name": row.campaign.name,
                "impressions": m.impressions,
                "clicks": m.clicks,
                "cost_micros": cost,
                "cost_usd": round(cost / 1_000_000, 2),
                "conversions": m.conversions,
                "conversions_value": m.conversions_value,
                "roas": roas,
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_get_ad_metrics(
    customer_id: str,
    adgroup_id: str | None = None,
    date_range: str = "LAST_30_DAYS",
) -> list[dict]:
    """Fetch performance metrics for Google Ads ads.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Optional ad group ID to scope results.
        date_range: LAST_7_DAYS, LAST_30_DAYS, LAST_90_DAYS, THIS_MONTH, etc.

    Returns:
        List of dicts with ad id and metrics.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        conditions = [f"segments.date DURING {date_range}"]
        if adgroup_id:
            conditions.append(f"ad_group.id = {adgroup_id}")
        where = "WHERE " + " AND ".join(conditions)
        query = f"""
            SELECT
                ad_group_ad.ad.id,
                ad_group.id,
                ad_group.name,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value
            FROM ad_group_ad
            {where}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = []
        for row in _call():
            m = row.metrics
            cost = m.cost_micros
            roas = round(m.conversions_value / (cost / 1_000_000), 2) if cost > 0 else 0
            results.append({
                "ad_id": str(row.ad_group_ad.ad.id),
                "adgroup_id": str(row.ad_group.id),
                "adgroup_name": row.ad_group.name,
                "impressions": m.impressions,
                "clicks": m.clicks,
                "cost_micros": cost,
                "cost_usd": round(cost / 1_000_000, 2),
                "conversions": m.conversions,
                "conversions_value": m.conversions_value,
                "roas": roas,
            })
        return results

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)
