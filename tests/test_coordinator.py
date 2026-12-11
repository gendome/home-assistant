"""Regression tests for independent Gendome state and device-list polling."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from custom_components.gendome import coordinator
from custom_components.gendome.api import GendomeConnectionError
from custom_components.gendome.models import (
    GendomeDevice,
    GendomeDeviceState,
    GendomeProfile,
)


@pytest.fixture
def poller(monkeypatch):
    monkeypatch.setattr(
        coordinator.DataUpdateCoordinator, "__init__", lambda *args, **kwargs: None
    )
    clock = SimpleNamespace(now=1000.0)
    monkeypatch.setattr(coordinator, "monotonic", lambda: clock.now)
    device = GendomeDevice("1", "mac-1", "Home", online=True)
    api = SimpleNamespace(
        async_get_profile=AsyncMock(
            return_value=GendomeProfile("user", None, None, "global", ())
        ),
        async_get_devices=AsyncMock(return_value=[device]),
        async_get_states=AsyncMock(return_value={"1": GendomeDeviceState(device)}),
        async_get_charging_schedule=AsyncMock(return_value={}),
    )
    return coordinator.GendomeDataUpdateCoordinator(None, None, api), api, clock, device


@pytest.mark.asyncio
async def test_reuses_setup_list_and_refreshes_it_after_five_minutes(poller):
    poll, api, clock, device = poller
    await poll._async_setup()
    await poll._async_update_data()
    clock.now += 299
    await poll._async_update_data()

    api.async_get_devices.assert_awaited_once()
    assert api.async_get_states.await_count == 2

    clock.now += 1
    renamed = replace(device, name="Renamed")
    api.async_get_devices.return_value = [renamed]
    await poll._async_update_data()

    assert api.async_get_devices.await_count == 2
    api.async_get_states.assert_awaited_with({"1": renamed})


@pytest.mark.asyncio
async def test_new_state_id_refreshes_metadata_without_a_second_state_request(poller):
    poll, api, clock, device = poller
    await poll._async_setup()
    clock.now += 60
    new_device = GendomeDevice("2", "mac-2", "New", product_key="key", zone_id="UTC")
    new_state_device = replace(new_device, product_key=None, zone_id=None, online=True)
    api.async_get_devices.return_value = [device, new_device]
    api.async_get_states.return_value = {
        "1": GendomeDeviceState(device),
        "2": GendomeDeviceState(new_state_device),
    }

    data = await poll._async_update_data()

    assert api.async_get_devices.await_count == 2
    api.async_get_states.assert_awaited_once()
    assert data.devices["2"].device == replace(new_device, online=True)


@pytest.mark.asyncio
async def test_missing_state_keeps_device_until_list_confirms_removal(poller):
    poll, api, clock, _ = poller
    await poll._async_setup()
    api.async_get_states.side_effect = [{}, {}]

    data = await poll._async_update_data()

    assert data.devices["1"].states == {"online": False}
    api.async_get_devices.assert_awaited_once()

    clock.now += 300
    api.async_get_devices.return_value = []
    data = await poll._async_update_data()
    assert data.devices == {}


@pytest.mark.asyncio
async def test_metadata_failure_does_not_hide_valid_device_states(poller):
    poll, api, clock, device = poller
    await poll._async_setup()
    clock.now += 300
    api.async_get_devices.side_effect = GendomeConnectionError("temporary failure")

    data = await poll._async_update_data()

    api.async_get_states.assert_awaited_once_with({"1": device})
    assert data.devices["1"].device.online


@pytest.mark.asyncio
async def test_inconsistent_new_state_ids_do_not_force_refresh_on_every_poll(poller):
    poll, api, clock, device = poller
    await poll._async_setup()
    new_device = GendomeDevice("2", "mac-2", "New")
    api.async_get_states.return_value = {
        "1": GendomeDeviceState(device),
        "2": GendomeDeviceState(new_device),
    }
    clock.now += 60
    await poll._async_update_data()
    clock.now += 60
    await poll._async_update_data()

    assert api.async_get_devices.await_count == 2
    assert api.async_get_states.await_count == 2
