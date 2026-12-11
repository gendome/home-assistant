# Changelog

## 1.0.2 - 2026-12-11

- Prompt users to reconnect Gendome when their refresh token is invalid or
  expired, and stop retrying the rejected token.
- Keep device state polling at 60 seconds and refresh device metadata every
  five minutes, or sooner when a new device is detected.
- Keep refreshing device states when the device list is temporarily unavailable.
- After upgrading, reconnect with the same Gendome account if Home Assistant
  prompts you to reauthenticate.

## 1.0.1 - 2026-11-10

- Fully redact account identifiers and omit API request URLs and error messages
  from exported diagnostics.
- Mark entities as unavailable when a device is removed from the account.
- Use the plain Online entity name without a sorting prefix.

## 1.0.0 - 2026-10-14

- Added browser-based OAuth2 account linking with Authorization Code and S256
  PKCE, automatic token refresh, reauthentication, and authorization revocation.
- Added Gendome Home 3000 and Go series device discovery.
- Added coordinated battery, remaining-time, power, connectivity, charging, and
  firmware entities.
- Added AC input, AC output, DC output, charge-power, battery-protection, and
  scheduled-charging controls.
- Added command idempotency, final-result polling, manual refresh, error mapping,
  and privacy-safe diagnostics.
- Added HACS metadata, brand assets, translations, automated validation, user
  documentation, and troubleshooting guidance.
