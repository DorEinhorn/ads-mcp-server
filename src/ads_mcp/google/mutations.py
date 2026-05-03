import asyncio

from ads_mcp.google.client import get_google_client
from ads_mcp.shared.errors import handle_google_error
from ads_mcp.shared.retry import google_retry


async def google_create_campaign(
    customer_id: str,
    name: str,
    budget_micros: int,
    status: str = "PAUSED",
    advertising_channel_type: str = "SEARCH",
) -> dict:
    """Create a new Google Ads campaign with a budget.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        name: Campaign name.
        budget_micros: Daily budget in micros (e.g. 1000000 = $1.00).
        status: Initial status — PAUSED (default) or ENABLED.
        advertising_channel_type: SEARCH, DISPLAY, VIDEO, SHOPPING. Default: SEARCH

    Returns:
        Dict with the new campaign's resource_name and budget resource_name.
    """
    def _sync():
        client = get_google_client()
        campaign_budget_service = client.get_service("CampaignBudgetService")
        campaign_service = client.get_service("CampaignService")

        budget_op = client.get_type("CampaignBudgetOperation")
        budget = budget_op.create
        budget.name = f"{name} Budget"
        budget.amount_micros = budget_micros
        budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD

        @google_retry
        def _create_budget():
            return campaign_budget_service.mutate_campaign_budgets(
                customer_id=customer_id, operations=[budget_op]
            )

        budget_response = _create_budget()
        budget_resource = budget_response.results[0].resource_name

        campaign_op = client.get_type("CampaignOperation")
        campaign = campaign_op.create
        campaign.name = name
        campaign.status = client.enums.CampaignStatusEnum[status]
        campaign.advertising_channel_type = (
            client.enums.AdvertisingChannelTypeEnum[advertising_channel_type]
        )
        campaign.campaign_budget = budget_resource
        campaign.network_settings.target_google_search = True
        campaign.network_settings.target_search_network = True

        @google_retry
        def _create_campaign():
            return campaign_service.mutate_campaigns(
                customer_id=customer_id, operations=[campaign_op]
            )

        campaign_response = _create_campaign()
        return {
            "campaign_resource_name": campaign_response.results[0].resource_name,
            "budget_resource_name": budget_resource,
        }

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_update_campaign(
    customer_id: str,
    campaign_id: str,
    name: str | None = None,
    status: str | None = None,
) -> dict:
    """Update a Google Ads campaign's name or status.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Campaign ID to update.
        name: New campaign name (optional).
        status: New status — ENABLED or PAUSED (optional).

    Returns:
        Dict with the updated campaign's resource_name.
    """
    def _sync():
        client = get_google_client()
        campaign_service = client.get_service("CampaignService")

        campaign_op = client.get_type("CampaignOperation")
        campaign = campaign_op.update
        campaign.resource_name = campaign_service.campaign_path(customer_id, campaign_id)

        update_mask_fields = []
        if name is not None:
            campaign.name = name
            update_mask_fields.append("name")
        if status is not None:
            campaign.status = client.enums.CampaignStatusEnum[status]
            update_mask_fields.append("status")

        from google.protobuf import field_mask_pb2
        campaign_op.update_mask.CopyFrom(
            field_mask_pb2.FieldMask(paths=update_mask_fields)
        )

        @google_retry
        def _call():
            return campaign_service.mutate_campaigns(
                customer_id=customer_id, operations=[campaign_op]
            )

        response = _call()
        return {"resource_name": response.results[0].resource_name, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_pause_campaign(customer_id: str, campaign_id: str) -> dict:
    """Pause a Google Ads campaign.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Campaign ID to pause.

    Returns:
        Dict confirming the update.
    """
    return await google_update_campaign(customer_id, campaign_id, status="PAUSED")


async def google_resume_campaign(customer_id: str, campaign_id: str) -> dict:
    """Enable (resume) a Google Ads campaign.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Campaign ID to enable.

    Returns:
        Dict confirming the update.
    """
    return await google_update_campaign(customer_id, campaign_id, status="ENABLED")


async def google_create_adgroup(
    customer_id: str,
    campaign_id: str,
    name: str,
    cpc_bid_micros: int,
    status: str = "PAUSED",
) -> dict:
    """Create a new Google Ads ad group.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Parent campaign ID.
        name: Ad group name.
        cpc_bid_micros: Default CPC bid in micros (e.g. 500000 = $0.50).
        status: Initial status — PAUSED (default) or ENABLED.

    Returns:
        Dict with the new ad group's resource_name.
    """
    def _sync():
        client = get_google_client()
        campaign_service = client.get_service("CampaignService")
        adgroup_service = client.get_service("AdGroupService")

        adgroup_op = client.get_type("AdGroupOperation")
        adgroup = adgroup_op.create
        adgroup.name = name
        adgroup.campaign = campaign_service.campaign_path(customer_id, campaign_id)
        adgroup.status = client.enums.AdGroupStatusEnum[status]
        adgroup.cpc_bid_micros = cpc_bid_micros

        @google_retry
        def _call():
            return adgroup_service.mutate_ad_groups(
                customer_id=customer_id, operations=[adgroup_op]
            )

        response = _call()
        return {"resource_name": response.results[0].resource_name}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_update_adgroup(
    customer_id: str,
    adgroup_id: str,
    name: str | None = None,
    cpc_bid_micros: int | None = None,
    status: str | None = None,
) -> dict:
    """Update a Google Ads ad group's name, bid, or status.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Ad group ID to update.
        name: New name (optional).
        cpc_bid_micros: New CPC bid in micros (optional).
        status: New status — ENABLED or PAUSED (optional).

    Returns:
        Dict with the updated ad group's resource_name.
    """
    def _sync():
        client = get_google_client()
        adgroup_service = client.get_service("AdGroupService")

        adgroup_op = client.get_type("AdGroupOperation")
        adgroup = adgroup_op.update
        adgroup.resource_name = adgroup_service.ad_group_path(customer_id, adgroup_id)

        update_mask_fields = []
        if name is not None:
            adgroup.name = name
            update_mask_fields.append("name")
        if status is not None:
            adgroup.status = client.enums.AdGroupStatusEnum[status]
            update_mask_fields.append("status")
        if cpc_bid_micros is not None:
            adgroup.cpc_bid_micros = cpc_bid_micros
            update_mask_fields.append("cpc_bid_micros")

        from google.protobuf import field_mask_pb2
        adgroup_op.update_mask.CopyFrom(
            field_mask_pb2.FieldMask(paths=update_mask_fields)
        )

        @google_retry
        def _call():
            return adgroup_service.mutate_ad_groups(
                customer_id=customer_id, operations=[adgroup_op]
            )

        response = _call()
        return {"resource_name": response.results[0].resource_name, "updated": True}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_pause_adgroup(customer_id: str, adgroup_id: str) -> dict:
    """Pause a Google Ads ad group.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Ad group ID to pause.

    Returns:
        Dict confirming the update.
    """
    return await google_update_adgroup(customer_id, adgroup_id, status="PAUSED")


async def google_resume_adgroup(customer_id: str, adgroup_id: str) -> dict:
    """Enable (resume) a Google Ads ad group.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Ad group ID to enable.

    Returns:
        Dict confirming the update.
    """
    return await google_update_adgroup(customer_id, adgroup_id, status="ENABLED")


async def google_create_expanded_text_ad(
    customer_id: str,
    adgroup_id: str,
    headline1: str,
    headline2: str,
    description: str,
    final_url: str,
) -> dict:
    """Create an expanded text ad in a Google Ads ad group.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        adgroup_id: Parent ad group ID.
        headline1: First headline (max 30 characters).
        headline2: Second headline (max 30 characters).
        description: Ad description (max 90 characters).
        final_url: Landing page URL.

    Returns:
        Dict with the new ad's resource_name.
    """
    def _sync():
        client = get_google_client()
        adgroup_service = client.get_service("AdGroupService")
        adgroup_ad_service = client.get_service("AdGroupAdService")

        adgroup_ad_op = client.get_type("AdGroupAdOperation")
        adgroup_ad = adgroup_ad_op.create
        adgroup_ad.ad_group = adgroup_service.ad_group_path(customer_id, adgroup_id)
        adgroup_ad.status = client.enums.AdGroupAdStatusEnum.PAUSED
        adgroup_ad.ad.final_urls.append(final_url)
        adgroup_ad.ad.expanded_text_ad.headline_part1 = headline1
        adgroup_ad.ad.expanded_text_ad.headline_part2 = headline2
        adgroup_ad.ad.expanded_text_ad.description = description

        @google_retry
        def _call():
            return adgroup_ad_service.mutate_ad_group_ads(
                customer_id=customer_id, operations=[adgroup_ad_op]
            )

        response = _call()
        return {"resource_name": response.results[0].resource_name}

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)
