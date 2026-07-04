# Zoho People auto check-out via the mobile app (free, using Automate)

Free alternative to the `zoho_people_tasker/` guide (Tasker + AutoInput are
both paid). This uses **Automate** by LlamaLab, which is free with no
feature paywall, and drives the actual Zoho People Android app the same way
you would by hand.

## Prerequisites (on your phone)

1. Install **[Automate](https://play.google.com/store/apps/details?id=com.llamalab.automate)** (free) from the Play Store.
2. When prompted, enable Automate's **Accessibility Service**: Android Settings -> Accessibility -> enable "Automate".
3. Zoho People app installed and you stay logged in (as you already do).
4. Phone should be unlocked (or have no secure lock) around the run time. Automate can wake the screen but can't bypass a PIN/biometric lock — this guide won't suggest disabling your lock screen security.

## Before building the flow: confirm the exact button text

Open the Zoho People app, go to the attendance/check-in screen, and note
the **exact label** on the check-out button (e.g. "Check Out", "Check-Out",
"Punch Out" — this varies by org configuration). You'll use that exact
string below.

## Build the flow in Automate

Open Automate -> tap **+** -> **New Flow**. Add these blocks in order (tap
the canvas to add a block, connect them by dragging from the small circle
on each block):

1. **Time** (trigger block, top of flow)
   - Set the daily time you want it to run (e.g. 20:00).
2. **Application -> Start**
   - App: Zoho People (`com.zoho.people`)
3. **Flow -> Wait**
   - Seconds: 3 (let the app finish loading)
4. **Interact** (under "UI Interaction" category)
   - Action: Click
   - Selector (XPath): `//*[contains(@text,'Check Out')]` — replace `Check Out` with the exact label you noted above
   - This block has two outputs: one fires if the element was found and clicked, the other (usually labeled "else"/timeout) fires if it wasn't found.
5. On the **found/clicked** output -> **Alert -> Notify**
   - Message: "Checked out via Automate"
6. On the **not found** output -> **Alert -> Notify**
   - Message: "No check-out button found (already checked out, or label mismatch)"
7. **Application -> Start** (both branches can rejoin here)
   - App: Home screen / launcher, to close out cleanly (or use a **Key event -> Home** block)

Save the flow and give it a name, e.g. "ZohoAutoCheckout". Make sure the
flow is enabled (toggle in the flow list) so the Time trigger is active.

## Notes / troubleshooting

- If the Interact block never finds the button, the label text is the most common cause — re-check exact wording/capitalization in the live app, and try `contains(@text,'...')` with a shorter substring if the full label doesn't match.
- If the phone's screen is off or locked at run time, add a **Screen -> Wake up** block before step 2; this only wakes the screen, it does not bypass your lock.
- Same fragility trade-off as any UI-automation approach: it breaks if Zoho changes the app's UI text/layout, or if the phone is off/locked at the scheduled time.
- Automate flows can be exported/shared as `.flo` files from within the app once built, if you want to back it up or move it to another device.
