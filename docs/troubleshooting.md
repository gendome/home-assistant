# Troubleshooting

## Sign-in required

Follow the sign-in prompt in Home Assistant. Use the Gendome account linked to
your devices. If the prompt keeps returning, stop retrying and contact support
with the time of the error and the message shown.

## Missing permissions

Review the permissions requested when connecting your account. Make sure
the device is linked to that account and supports the requested feature.

## Too many requests

Wait before trying again. Check for automations that repeatedly change
the same setting.

## Device is unavailable

Check that the device is online in the Gendome app and linked to the same
account you used in Home Assistant.

## Command timeout or failure

Check the device state in the Gendome app before sending another command.
If the problem persists, download diagnostics from the integration page.

## State differs from the app

Allow about a minute for the next automatic update, then compare the device
state in Home Assistant with the Gendome app.
