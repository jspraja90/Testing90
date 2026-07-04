# Zoho People auto check-out

Checks whether you already checked out on Zoho People for the day and, if not,
submits a check-out. Runs safe-by-default (`--dry-run` behavior unless you
pass `--live`) so you can verify it against your real account before trusting
it unattended.

## 1. Create a Self Client and get a refresh token

1. Go to https://api-console.zoho.com/ and sign in with your Zoho account.
2. Click **Add Client** -> **Self Client** -> **Create**.
3. Note the **Client ID** and **Client Secret** shown on the client's summary.
4. Open the **Generate Code** tab on that client:
   - Scope: `ZOHOPEOPLE.attendance.ALL`
   - Time Duration: 10 minutes (max allowed for self-client grant codes)
   - Description: anything, e.g. "daily checkout automation"
   - Click **Create**, then copy the generated **grant token** (starts with `1000.`).
5. Immediately exchange the grant token for a refresh + access token (grant
   tokens expire in minutes):

   ```bash
   curl -X POST 'https://accounts.zoho.com/oauth/v2/token' \
     -d 'grant_type=authorization_code' \
     -d 'client_id=YOUR_CLIENT_ID' \
     -d 'client_secret=YOUR_CLIENT_SECRET' \
     -d 'code=YOUR_GRANT_TOKEN'
   ```

   (Replace `zoho.com` with your data center domain if different, e.g.
   `accounts.zoho.in`, `accounts.zoho.eu`.)

   The response includes `access_token` (expires in 1 hour, ignore it) and
   `refresh_token` (does not expire until you revoke it — this is the one you need).

## 2. Set environment variables

Set these as environment variables on this environment (do **not** commit
them to the repo):

| Variable | Value |
|---|---|
| `ZOHO_CLIENT_ID` | from step 1 |
| `ZOHO_CLIENT_SECRET` | from step 1 |
| `ZOHO_REFRESH_TOKEN` | from step 1 |
| `ZOHO_EMP_ID` or `ZOHO_EMAIL_ID` | your Zoho People employee ID or the email on your Zoho People profile |
| `ZOHO_DC` | data center suffix, e.g. `com`, `in`, `eu` (default `com`) |
| `TZ` | `Asia/Dubai` (GST) is the default baked into the script |

## 3. Test it manually first

```bash
python3 zoho_people_checkout/auto_checkout.py
```

This prints the raw Zoho API response and what it *would* do, without
submitting anything. Confirm the `checked_in` / `checked_out` values it
prints match reality for a day you've already checked in/out, then run with
`--live` to actually submit:

```bash
python3 zoho_people_checkout/auto_checkout.py --live
```

## Notes

- The response field names used to detect "already checked out"
  (`FirstIn` / `LastOut`) are Zoho's documented field names for the
  `getAttendanceEntries` API, but Zoho's exact response shape can vary by
  organization/plan — always check the printed raw JSON once before relying
  on `--live` unattended.
- Automating attendance check-out submits real records to your employer's
  HR system. Make sure this is consistent with your company's policies
  before scheduling it unattended.
