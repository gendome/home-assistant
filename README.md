# Gendome for Home Assistant

Connect supported Gendome Home and Go series energy devices to Home
Assistant. Monitor device status and power, control supported functions, and
use your devices in automations. The integration connects to Gendome cloud
services.

## Supported entities

| Platform | Entities |
| --- | --- |
| Sensor | Battery SOC, one dynamically named charge/discharge remaining-time entity, input/AC/solar/output/AC output/DC output power, AC charge power setting |
| Optional sensor | Wind input power, firmware version |
| Binary sensor | Online, charging, discharging |
| Switch | AC output, DC output, scheduled charging |
| Optional switch | AC input and buzzer (created only when the API exposes the corresponding state) |
| Number | AC charge power limit, battery protection lower SOC, battery protection upper SOC |

Home Assistant checks the device state after each control command.

## Automatic synchronization

Device data syncs automatically about every **60 seconds**.
No refresh automation is needed.

If you previously used the manual refresh button in an automation, remove that action.

## User prerequisites

- Home Assistant 2024.8 or newer;
- a Gendome app account linked to at least one supported device;
- internet access from the browser and Home Assistant server to Gendome cloud
  services.

## Install Gendome

1. In the latest version of the Home Assistant app, open **Settings → Marketplace**.
2. Type **Gendome** in the search bar at the top of the page.
3. Select **⋮** next to the Gendome integration, then select **Install**.
4. Restart Home Assistant if prompted.

If you use HACS, download **Gendome** there and restart Home Assistant.

## Connect your account

1. In Home Assistant, go to **Settings → Devices & services → Add integration** and select **Gendome**.
2. Sign in with the Gendome account linked to your devices. Review the permissions and select **Allow**.
3. Return to Home Assistant to finish setup and view your devices.

Manage your connection in Home Assistant. If your session expires, follow the sign-in prompt there.

To use the **Scheduled charging** switch, first create a charging plan in the
Gendome app. The integration can read and enable or disable an existing plan,
but cannot create or edit the plan in Home Assistant.

## Safety behavior

- Offline devices are unavailable for control; the Online binary sensor remains
  available so it can report `off`.
- Battery protection requires `0 ≤ lower SOC < upper SOC ≤ 100` both in Home
  Assistant and on the backend.
- AC charging power limits vary by model. GO1000 supports 60–1000 W and
  GO2000 supports 60–1500 W, both in 1 W increments.
- On GO1000 and GO2000, the battery protection lower limit is 0–30% and the
  upper limit is 50–100%. Both can be set in steps of 1 percentage point.
- Turning off AC or DC output can immediately interrupt connected loads.

## Diagnostics and troubleshooting

Download diagnostics from the Gendome integration page. Sensitive fields such as email, IP,
serial number, MAC, and device IDs are redacted or masked. See
[`docs/troubleshooting.md`](docs/troubleshooting.md) for common failures.

## Current limitations

- Full scheduled-charging rule editing is intentionally excluded; only an
  existing plan can be read and enabled/disabled.
- Buzzer support stays hidden until the backend returns its semantic state.
- Storm, TOU, self-consumption, reserve SOC, forced discharge, factory reset,
  UPS protection changes, and OTA are not exposed.
- The remaining-time sensor shows an estimate in minutes. Its label changes
  between **Charge remaining time** and **Discharge remaining time**. On
  GO1000 and GO2000, it follows the mode reported by the device when available.
- Product capabilities are inferred from semantic state keys until the backend
  adds an explicit capability object.

## License

MIT
