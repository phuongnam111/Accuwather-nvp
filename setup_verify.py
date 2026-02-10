"""
Verify Google Sheets setup – check credentials and connection.

Usage:
    python setup_verify.py
"""
from __future__ import annotations

from pathlib import Path

from config.settings import (
    GOOGLE_CREDENTIALS_FILE,
    SPREADSHEET_NAME,
    WORKSHEET_NAME,
)
from utils.google_sheets import GoogleSheetsClient
from utils.logger import get_logger

log = get_logger("setup_verify")


def main() -> None:
    """Verify Google Sheets configuration and connection."""
    print("=" * 60)
    print("🔍 Verifying Google Sheets Setup")
    print("=" * 60)

    # Check credentials file
    creds_path = Path(GOOGLE_CREDENTIALS_FILE)
    if not creds_path.exists():
        print(f"❌ Credentials file not found: {creds_path}")
        print("\n📝 Setup instructions:")
        print("1. Go to Google Cloud Console")
        print("2. Create a Service Account")
        print("3. Download JSON key")
        print(f"4. Save as: {creds_path}")
        return

    if creds_path.stat().st_size < 10:
        print(f"❌ Credentials file is empty: {creds_path}")
        return

    print(f"✓ Credentials file found: {creds_path}")

    # Try to connect
    try:
        print("\n🔌 Connecting to Google Sheets...")
        client = GoogleSheetsClient()

        if not client.is_connected:
            print("❌ Failed to connect to Google Sheets")
            print("   Check your credentials and API permissions")
            return

        url = client.get_sheet_url()
        if url:
            print(f"✓ Connected successfully!")
            print(f"📊 Spreadsheet: {SPREADSHEET_NAME}")
            print(f"📄 Worksheet: {WORKSHEET_NAME}")
            print(f"🔗 URL: {url}")
        else:
            print("⚠️  Connected but could not get spreadsheet URL")

        # Try to get records (verify read access)
        try:
            records = client.get_all_records()
            print(f"✓ Read access verified ({len(records)} existing records)")
        except Exception as exc:
            print(f"⚠️  Read test failed: {exc}")

        print("\n" + "=" * 60)
        print("✅ Google Sheets setup verified successfully!")
        print("=" * 60)

    except ImportError as exc:
        print(f"❌ Missing dependencies: {exc}")
        print("   Install: pip install gspread google-auth")
    except Exception as exc:
        print(f"❌ Verification failed: {exc}")
        print("\n💡 Troubleshooting:")
        print("1. Ensure Google Sheets API is enabled")
        print("2. Ensure Google Drive API is enabled")
        print(f"3. Share spreadsheet '{SPREADSHEET_NAME}' with service account email")
        print("4. Check service account permissions")


if __name__ == "__main__":
    main()

