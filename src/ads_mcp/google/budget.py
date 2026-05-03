import asyncio

from ads_mcp.google.client import get_google_client
from ads_mcp.shared.errors import handle_google_error
from ads_mcp.shared.retry import google_retry


async def google_get_campaign_budget(
    customer_id: str,
    campaign_id: str,
) -> dict:
    """Retrieve the current budget for a Google Ads campaign.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_id: Campaign ID to look up.

    Returns:
        Dict with budget resource_name, name, amount_micros, and amount_usd.
    """
    def _sync():
        client = get_google_client()
        ga_service = client.get_service("GoogleAdsService")
        query = f"""
            SELECT
                campaign.id,
                campaign.name,
                campaign_budget.resource_name,
                campaign_budget.name,
                campaign_budget.amount_micros,
                campaign_budget.delivery_method
            FROM campaign
            WHERE campaign.id = {campaign_id}
        """

        @google_retry
        def _call():
            return ga_service.search(customer_id=customer_id, query=query)

        results = list(_call())
        if not results:
            from mcp.server.fastmcp.exceptions import ToolError
            raise ToolError(f"Campaign {campaign_id} not found for customer {customer_id}.")

        row = results[0]
        b = row.campaign_budget
        return {
            "campaign_id": campaign_id,
            "campaign_name": row.campaign.name,
            "budget_resource_name": b.resource_name,
            "budget_name": b.name,
            "amount_micros": b.amount_micros,
            "amount_usd": round(b.amount_micros / 1_000_000, 2),
            "delivery_method": b.delivery_method.name,
        }

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)


async def google_update_campaign_budget(
    customer_id: str,
    campaign_budget_id: str,
    amount_micros: int,
) -> dict:
    """Update a Google Ads campaign budget amount.

    Args:
        customer_id: Google Ads customer ID (without dashes).
        campaign_budget_id: The campaign budget resource ID (not the campaign ID).
            Use google_get_campaign_budget to look this up first.
        amount_micros: New budget amount in micros (e.g. 5000000 = $5.00).

    Returns:
        Dict with the updated budget's resource_name.
    """
    def _sync():
        client = get_google_client()
        budget_service = client.get_service("CampaignBudgetService")

        budget_op = client.get_type("CampaignBudgetOperation")
        budget = budget_op.update
        budget.resource_name = budget_service.campaign_budget_path(
            customer_id, campaign_budget_id
        )
        budget.amount_micros = amount_micros

        from google.protobuf import field_mask_pb2
        budget_op.update_mask.CopyFrom(
            field_mask_pb2.FieldMask(paths=["amount_micros"])
        )

        @google_retry
        def _call():
            return budget_service.mutate_campaign_budgets(
                customer_id=customer_id, operations=[budget_op]
            )

        response = _call()
        return {
            "resource_name": response.results[0].resource_name,
            "amount_micros": amount_micros,
            "amount_usd": round(amount_micros / 1_000_000, 2),
            "updated": True,
        }

    try:
        return await asyncio.to_thread(_sync)
    except Exception as exc:
        handle_google_error(exc)
