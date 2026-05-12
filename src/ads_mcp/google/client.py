from google.ads.googleads.client import GoogleAdsClient

from ads_mcp import config


def get_google_client() -> GoogleAdsClient:
    credentials = {
        "developer_token": config.GOOGLE_ADS_DEVELOPER_TOKEN,
        "client_id": config.GOOGLE_ADS_CLIENT_ID,
        "client_secret": config.GOOGLE_ADS_CLIENT_SECRET,
        "refresh_token": config.GOOGLE_ADS_REFRESH_TOKEN,
        "login_customer_id": config.GOOGLE_ADS_LOGIN_CUSTOMER_ID,
        "use_proto_plus": True,
    }
    return GoogleAdsClient.load_from_dict(
        credentials,
        version=config.GOOGLE_ADS_API_VERSION,
    )
