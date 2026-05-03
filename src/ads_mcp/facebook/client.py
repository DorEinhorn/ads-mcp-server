from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from ads_mcp import config


def get_fb_api() -> FacebookAdsApi:
    return FacebookAdsApi.init(access_token=config.FACEBOOK_ACCESS_TOKEN)


def get_ad_account(account: str) -> AdAccount:
    """Return an AdAccount for the given market code (e.g. 'PL', 'US').

    Valid codes: PL, RO, NL, US, IL, GER, UK
    """
    accounts = config.FACEBOOK_AD_ACCOUNTS
    if account not in accounts:
        from mcp.server.fastmcp.exceptions import ToolError
        valid = ", ".join(sorted(accounts.keys()))
        raise ToolError(
            f"Unknown account '{account}'. Valid market codes: {valid}"
        )
    account_id = accounts[account]
    get_fb_api()
    if not account_id.startswith("act_"):
        account_id = f"act_{account_id}"
    return AdAccount(account_id)
