import os
from dotenv import load_dotenv

load_dotenv()

FACEBOOK_ACCESS_TOKEN: str = os.getenv("FACEBOOK_ACCESS_TOKEN", "")

# Mindspace Facebook Ad Account IDs, keyed by market code.
# Use the market code as the `account` parameter in all fb_* tools.
FACEBOOK_AD_ACCOUNTS: dict[str, str] = {
    "PL":  "351454709369493",   # Mindspace PL
    "RO":  "275269323258497",   # Mindspace RO
    "NL":  "205720753574756",   # Mindspace NL
    "US":  "2048545522096941",  # Mindspace US
    "IL":  "1676030342681796",  # Mindspace IL
    "GER": "1676031682681662",  # Mindspace GER
    "UK":  "1953055561645938",  # Mindspace UK
}

GOOGLE_ADS_DEVELOPER_TOKEN: str = os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", "")
GOOGLE_ADS_CLIENT_ID: str = os.getenv("GOOGLE_ADS_CLIENT_ID", "")
GOOGLE_ADS_CLIENT_SECRET: str = os.getenv("GOOGLE_ADS_CLIENT_SECRET", "")
GOOGLE_ADS_REFRESH_TOKEN: str = os.getenv("GOOGLE_ADS_REFRESH_TOKEN", "")
GOOGLE_ADS_LOGIN_CUSTOMER_ID: str = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")

_REQUIRED = [
    "FACEBOOK_ACCESS_TOKEN",
    "GOOGLE_ADS_DEVELOPER_TOKEN",
    "GOOGLE_ADS_CLIENT_ID",
    "GOOGLE_ADS_CLIENT_SECRET",
    "GOOGLE_ADS_REFRESH_TOKEN",
    "GOOGLE_ADS_LOGIN_CUSTOMER_ID",
]

missing = [v for v in _REQUIRED if not os.getenv(v)]
if missing:
    raise EnvironmentError(
        f"Missing required environment variables: {', '.join(missing)}. "
        "Copy .env.example to .env and fill in your credentials."
    )
