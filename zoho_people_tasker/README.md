# Zoho People auto check-out via the mobile app (Tasker)

This drives the actual Zoho People Android app you're already logged into,
instead of calling the Zoho API. It requires two apps installed on your
Android phone — this can't run from the cloud, only on-device.

This is separate from `zoho_people_checkout/` (the API-based script on the
`claude/zoho-people-daily-check-805nob` branch), which is untouched and
still available if you'd rather use that approach instead.

## Prerequisites (on your phone)

1. **[Tasker](https://play.google.com/store/apps/details?id=net.dinglisch.android.taskerm)** — paid app, does the scheduling/scripting.
2. **[AutoInput](https://play.google.com/store/apps/details?id=com.joaomgcd.autoinput)** — paid Tasker plugin by the same developer, lets Tasker find and tap UI elements by their text label (so it survives different screen sizes, unlike fixed-coordinate taps).
3. Enable **Accessibility Service** for both Tasker and AutoInput: Android Settings -> Accessibility -> enable "Tasker" and "AutoInput".
4. Zoho People app installed and you stay logged in (as you already do).
5. Your phone should be unlocked (or have no secure lock) around the run time — Tasker can turn the screen on, but it can't bypass a PIN/biometric lock, and this guide won't suggest disabling your lock screen security.

## Before building the task: confirm the exact button text

Open the Zoho People app yourself, go to the attendance/check-in screen, and
note the **exact label** on the check-out button (e.g. "Check Out",
"Check-Out", "Punch Out" — this varies by org configuration). You'll use
that exact string in step 3 below.

## Build the Tasker profile

### Profile
- **Context**: Time -> Daily, at the time you want it to run (e.g. 20:00).

### Task: "ZohoAutoCheckout"

1. **App -> Launch App** -> Zoho People (`com.zoho.people`)
2. **Task -> Wait** -> 3 seconds (let the app finish loading)
3. **Plugin -> AutoInput -> Query UI**
   - Text: the exact check-out button label you noted above
   - Package: `com.zoho.people`
   - Store result in variable, e.g. `%aiResult`
4. **Task -> If** -> `%aiResult1` Set (AutoInput found a match)
   - **Plugin -> AutoInput -> Action** -> Click, using the same query result
   - **Task -> Wait** -> 2 seconds
   - **Alert -> Flash** -> "Checked out via Tasker"
5. **Task -> Else**
   - **Alert -> Flash** -> "No check-out button found (already checked out, or label mismatch)"
6. **Task -> End If**
7. **App -> Go Home** (or Back) to close out cleanly

### Notes / troubleshooting

- If AutoInput never finds the button, the label text is the most common cause — re-check the exact wording and capitalization in the live app.
- If the phone's screen is off or locked at run time, add a **Display -> Turn Screen On** action at the start of the task; this only wakes the screen, it does not bypass your lock.
- Because this taps the same UI you'd tap yourself, there's no separate "already checked out" API check — the app's own button state (present vs. absent, or disabled) is the signal, which is why step 3-6 check for the button rather than assuming it's always there.
- This approach is more fragile than the API script: it breaks if Zoho changes the app's UI text/layout, or if the phone is off/locked at the scheduled time.
