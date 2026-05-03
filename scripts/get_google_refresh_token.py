#!/usr/bin/env python3
"""
One-time script to generate a Google Ads OAuth2 refresh token.
Run this once, paste the refresh token into .env, then delete this script.

Usage:
    python scripts/get_google_refresh_token.py
"""

import os
import sys
import webbrowser
from pathlib import Path

try:
    from google_auth_oauthlib.flow import InstalledAppFlow
except ImportError:
    print("ERROR: google-auth-oauthlib not installed.")
    print("Run: pip install google-auth-oauthlib")
    sys.exit(1)

CLIENT_SECRETS_FILE = str(
    Path.home() / "Downloads" /
    "client_secret_677650098583-7j8rr56gj31mnh6qp7hv76027oh9349j.apps.googleusercontent.com.json"
)

SCOPES = ["https://www.googleapis.com/auth/adwords"]

def main():
    print("=" * 60)
    print("Google Ads OAuth2 Refresh Token Generator")
    print("=" * 60)

    secrets_path = Path(CLIENT_SECRETS_FILE)
    if not secrets_path.exists():
        print(f"\nClient secrets file not found at:\n  {CLIENT_SECRETS_FILE}")
        path = input("\nEnter the path to your client_secret_*.json file: ").strip()
        secrets_path = Path(path)

    print(f"\nUsing credentials: {secrets_path.name}")
    print("\nA browser window will open for you to authorise access.")
    print("Sign in with the Google account that manages your Google Ads.")
    input("\nPress Enter to open the browser...")

    flow = InstalledAppFlow.from_client_secrets_file(
        str(secrets_path),
        scopes=SCOPES,
    )
    credentials = flow.run_local_server(port=8080, open_browser=True)

    print("\n" + "=" * 60)
    print("SUCCESS — copy this refresh token into your .env file:")
    print("=" * 60)
    print(f"\nGOOGLE_ADS_REFRESH_TOKEN={credentials.refresh_token}\n")
    print("=" * 60)
    print("You can now delete this script.")

if __name__ == "__main__":
    main()
