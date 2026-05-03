#!/usr/bin/env python3
"""
Refresh the Facebook long-lived access token stored in .env.

Checks the current token's expiry via the Graph API debug_token endpoint.
If it expires within 15 days (or is already expired), exchanges it for a
new 60-day token and updates the FACEBOOK_ACCESS_TOKEN line in .env.

Usage:
    python scripts/refresh_fb_token.py           # check + refresh if needed
    python scripts/refresh_fb_token.py --force   # always refresh
"""

import argparse
import os
import re
import ssl
import sys
import urllib.request
import urllib.parse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    import certifi
    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL_CONTEXT = ssl.create_default_context()

ENV_FILE = Path(__file__).parent.parent / ".env"
GRAPH_URL = "https://graph.facebook.com/v21.0"
REFRESH_THRESHOLD_DAYS = 15


def load_env() -> dict[str, str]:
    env = {}
    if not ENV_FILE.exists():
        print(f"ERROR: .env not found at {ENV_FILE}", file=sys.stderr)
        sys.exit(1)
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip()
    return env


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, context=_SSL_CONTEXT) as resp:
        return json.loads(resp.read())


def debug_token(token: str, app_id: str, app_secret: str) -> dict:
    app_token = f"{app_id}|{app_secret}"
    params = urllib.parse.urlencode({"input_token": token, "access_token": app_token})
    data = fetch(f"{GRAPH_URL}/debug_token?{params}")
    if "error" in data:
        raise RuntimeError(f"debug_token error: {data['error']}")
    return data["data"]


def exchange_token(token: str, app_id: str, app_secret: str) -> str:
    params = urllib.parse.urlencode({
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": token,
    })
    data = fetch(f"{GRAPH_URL}/oauth/access_token?{params}")
    if "error" in data:
        raise RuntimeError(f"Token exchange error: {data['error']}")
    return data["access_token"]


def update_env_token(new_token: str) -> None:
    content = ENV_FILE.read_text()
    updated = re.sub(
        r"^(FACEBOOK_ACCESS_TOKEN=).*$",
        rf"\g<1>{new_token}",
        content,
        flags=re.MULTILINE,
    )
    if updated == content:
        raise RuntimeError("Could not find FACEBOOK_ACCESS_TOKEN line in .env")
    ENV_FILE.write_text(updated)


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh Facebook access token")
    parser.add_argument("--force", action="store_true", help="Refresh even if not near expiry")
    args = parser.parse_args()

    env = load_env()
    token = env.get("FACEBOOK_ACCESS_TOKEN", "")
    app_id = env.get("FACEBOOK_APP_ID", "")
    app_secret = env.get("FACEBOOK_APP_SECRET", "")

    if not token:
        print("ERROR: FACEBOOK_ACCESS_TOKEN is empty in .env", file=sys.stderr)
        sys.exit(1)
    if not app_id or not app_secret:
        print("ERROR: FACEBOOK_APP_ID or FACEBOOK_APP_SECRET missing in .env", file=sys.stderr)
        sys.exit(1)

    print(f"Checking token expiry...")
    info = debug_token(token, app_id, app_secret)

    is_valid = info.get("is_valid", False)
    expires_at = info.get("expires_at", 0)

    if not is_valid:
        print("Token is INVALID — forcing refresh.")
        args.force = True
    elif expires_at == 0:
        print("Token has no expiry (permanent token). No refresh needed.")
        sys.exit(0)
    else:
        expiry_dt = datetime.fromtimestamp(expires_at, tz=timezone.utc)
        now = datetime.now(tz=timezone.utc)
        days_left = (expiry_dt - now).days
        print(f"Token expires: {expiry_dt.strftime('%Y-%m-%d')}  ({days_left} days remaining)")

        if days_left > REFRESH_THRESHOLD_DAYS and not args.force:
            print(f"No refresh needed (threshold is {REFRESH_THRESHOLD_DAYS} days).")
            sys.exit(0)

        if days_left <= REFRESH_THRESHOLD_DAYS:
            print(f"Within {REFRESH_THRESHOLD_DAYS}-day threshold — refreshing.")

    print("Exchanging for new long-lived token...")
    new_token = exchange_token(token, app_id, app_secret)

    # Verify new token
    new_info = debug_token(new_token, app_id, app_secret)
    new_expiry = datetime.fromtimestamp(new_info["expires_at"], tz=timezone.utc)
    print(f"New token expires: {new_expiry.strftime('%Y-%m-%d')}")

    update_env_token(new_token)
    print(f".env updated successfully.")


if __name__ == "__main__":
    main()
