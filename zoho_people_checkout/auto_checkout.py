#!/usr/bin/env python3
"""
Zoho People auto check-out.

Checks whether today's attendance already has a check-out recorded, and if
not, submits one. Safe by default: run with --dry-run (the default) first
and inspect the printed status before ever passing --live.

Required environment variables:
    ZOHO_CLIENT_ID
    ZOHO_CLIENT_SECRET
    ZOHO_REFRESH_TOKEN
    ZOHO_EMP_ID or ZOHO_EMAIL_ID   (at least one, to identify the employee)

Optional:
    ZOHO_DC            Zoho data center suffix, e.g. "com", "in", "eu",
                        "com.au", "jp", "sa", "ca". Defaults to "com".
    ZOHO_CHECKOUT_HOUR Hour (0-23, local time of TZ below) used for the
                        checkOut timestamp submitted to Zoho. Defaults to 20.
    TZ                 IANA timezone for computing "today" and the checkout
                        timestamp. Defaults to "Asia/Dubai" (GST).
"""
import argparse
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import zoneinfo

DEFAULT_TZ = "Asia/Dubai"


def env(name, required=True, default=None):
    val = os.environ.get(name, default)
    if required and not val:
        sys.exit(f"Missing required environment variable: {name}")
    return val


def http(method, url, params=None, headers=None):
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        return e.code, {"raw": body}


def get_access_token(dc, client_id, client_secret, refresh_token):
    status, data = http(
        "POST",
        f"https://accounts.zoho.{dc}/oauth/v2/token",
        params={
            "refresh_token": refresh_token,
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "refresh_token",
        },
    )
    token = data.get("access_token")
    if status != 200 or not token:
        sys.exit(f"Failed to refresh access token ({status}): {data}")
    return token


def get_today_entry(dc, access_token, today_str, identifier_params):
    status, data = http(
        "GET",
        f"https://people.zoho.{dc}/people/api/attendance/getAttendanceEntries",
        params={"date": today_str, "dateFormat": "dd/MM/yyyy", **identifier_params},
        headers={"Authorization": f"Zoho-oauthtoken {access_token}"},
    )
    return status, data


def already_checked_out(entry_payload):
    """
    Best-effort parse of getAttendanceEntries. Returns (checked_in, checked_out).
    Zoho's response nests entries by date and uses fields like FirstIn/LastOut.
    Always inspect the raw JSON printed by --dry-run before trusting this.
    """
    text = json.dumps(entry_payload)
    checked_in = '"FirstIn"' in text and '"FirstIn":""' not in text
    checked_out = '"LastOut"' in text and '"LastOut":""' not in text
    return checked_in, checked_out


def do_checkout(dc, access_token, checkout_time_str, identifier_params):
    status, data = http(
        "POST",
        f"https://people.zoho.{dc}/people/api/attendance",
        params={
            "dateFormat": "dd/MM/yyyy HH:mm:ss",
            "checkOut": checkout_time_str,
            **identifier_params,
        },
        headers={"Authorization": f"Zoho-oauthtoken {access_token}"},
    )
    return status, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Actually submit the check-out. Without this flag, only prints what would happen.",
    )
    args = parser.parse_args()

    dc = env("ZOHO_DC", required=False, default="com")
    client_id = env("ZOHO_CLIENT_ID")
    client_secret = env("ZOHO_CLIENT_SECRET")
    refresh_token = env("ZOHO_REFRESH_TOKEN")
    emp_id = os.environ.get("ZOHO_EMP_ID")
    email_id = os.environ.get("ZOHO_EMAIL_ID")
    if not emp_id and not email_id:
        sys.exit("Set ZOHO_EMP_ID or ZOHO_EMAIL_ID to identify the employee.")
    identifier_params = {"empId": emp_id} if emp_id else {"emailId": email_id}

    tz = zoneinfo.ZoneInfo(os.environ.get("TZ", DEFAULT_TZ))
    checkout_hour = int(os.environ.get("ZOHO_CHECKOUT_HOUR", "20"))
    now = datetime.datetime.now(tz)
    today_str = now.strftime("%d/%m/%Y")
    checkout_time = now.replace(hour=checkout_hour, minute=0, second=0, microsecond=0)
    checkout_time_str = checkout_time.strftime("%d/%m/%Y %H:%M:%S")

    print(f"[{now.isoformat()}] Checking Zoho People attendance for {today_str} (DC=.{dc})")

    access_token = get_access_token(dc, client_id, client_secret, refresh_token)

    status, entry = get_today_entry(dc, access_token, today_str, identifier_params)
    print(f"getAttendanceEntries -> HTTP {status}")
    print(json.dumps(entry, indent=2))

    checked_in, checked_out = already_checked_out(entry)
    print(f"Parsed: checked_in={checked_in} checked_out={checked_out}")

    if checked_out:
        print("Already checked out today. Nothing to do.")
        return
    if not checked_in:
        print("No check-in found for today. Not submitting a check-out.")
        return

    print(f"Would submit checkOut={checkout_time_str}")
    if not args.live:
        print("Dry run (default). Re-run with --live to actually submit the check-out.")
        return

    status, result = do_checkout(dc, access_token, checkout_time_str, identifier_params)
    print(f"checkOut submit -> HTTP {status}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
