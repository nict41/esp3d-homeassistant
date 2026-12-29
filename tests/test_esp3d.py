"""Runs the integration against a pretend Marlin printer behind a telnet port."""

import asyncio

import pytest
import pytest_socket
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp3d.const import DOMAIN

HOSTS = ("127.0.0.1", "127.0.0.2")


@pytest.fixture(autouse=True)
def _integration(enable_custom_integrations, socket_enabled):
    pytest_socket.socket_allow_hosts(list(HOSTS))
    yield


class Marlin:
    """Answers every command with "reply <command>" and "ok"."""

    async def start(self, host):
        self.writer = None
        self.server = await asyncio.start_server(self._serve, host, 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def _serve(self, reader, writer):
        self.writer = writer
        while True:
            try:
                command = await reader.readuntil(b"\r")
            except (asyncio.IncompleteReadError, ConnectionError):
                break
            writer.write(b"reply " + command.strip() + b"\nok\n")
        writer.close()

    async def say(self, *lines):
        for line in lines:
            self.writer.write((line + "\n").encode())
        await asyncio.sleep(0.2)

    async def stop(self):
        self.server.close()
        if self.writer is not None:
            self.writer.close()


async def add_printer(hass, name, host):
    marlin = await Marlin().start(host)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=name,
        data={"name": name, "host": host, "port": marlin.port},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await asyncio.sleep(0.5)
    return marlin, entry


def state(hass, suffix):
    found = [s for s in hass.states.async_all() if s.entity_id.endswith(suffix)]
    assert len(found) == 1, [s.entity_id for s in hass.states.async_all()]
    return found[0].state


async def send(hass, device_ids):
    return await hass.services.async_call(
        DOMAIN,
        "send_gcode",
        {"device_id": device_ids, "gcode": "M31"},
        blocking=True,
        return_response=True,
    )


async def test_new_sd_print_clears_the_last_m73_progress(hass):
    marlin, entry = await add_printer(hass, "alpha", HOSTS[0])
    try:
        await marlin.say("echo: M73 Progress: 60%; Time left: 30m;")
        assert float(state(hass, "_print_progress")) == 60
        assert float(state(hass, "_remaining")) == 30

        await marlin.say("File opened: B.GCO Size: 1000", "File selected")
        assert state(hass, "_print_progress") == "unknown"
        assert state(hass, "_remaining") == "unknown"

        await marlin.say("SD printing byte 250/1000")
        assert float(state(hass, "_print_progress")) == 25

        # M73 in the new file takes over again.
        await marlin.say("echo: M73 Progress: 27%; Time left: 9m;")
        await marlin.say("SD printing byte 300/1000")
        assert float(state(hass, "_print_progress")) == 27
    finally:
        await hass.config_entries.async_unload(entry.entry_id)
        await marlin.stop()


async def test_pause_and_notification(hass):
    marlin, entry = await add_printer(hass, "alpha", HOSTS[0])
    try:
        await marlin.say(
            "echo:busy: paused for user", "//action:prompt begin FilamentRunout"
        )
        assert state(hass, "_print_paused") == "on"
        assert state(hass, "_pause_reason") == "FilamentRunout"

        await marlin.say("echo:busy: processing")
        assert state(hass, "_print_paused") == "off"
        assert state(hass, "_pause_reason") == ""

        await marlin.say("//action:notification Heating")
        assert state(hass, "_notification") == "Heating"
    finally:
        await hass.config_entries.async_unload(entry.entry_id)
        await marlin.stop()


async def test_send_gcode_survives_removing_another_printer(hass):
    first, first_entry = await add_printer(hass, "alpha", HOSTS[0])
    second, second_entry = await add_printer(hass, "beta", HOSTS[1])
    try:
        registry = dr.async_get(hass)
        ids = [
            dr.async_entries_for_config_entry(registry, entry.entry_id)[0].id
            for entry in (first_entry, second_entry)
        ]
        assert "reply M31" in (await send(hass, [ids[0]]))["response"]

        await hass.config_entries.async_unload(first_entry.entry_id)
        assert "reply M31" in (await send(hass, [ids[1]]))["response"]
        with pytest.raises(HomeAssistantError):
            await send(hass, [ids[0]])
    finally:
        await hass.config_entries.async_unload(second_entry.entry_id)
        await first.stop()
        await second.stop()


async def test_send_gcode_reaches_every_printer(hass):
    first, first_entry = await add_printer(hass, "alpha", HOSTS[0])
    second, second_entry = await add_printer(hass, "beta", HOSTS[1])
    try:
        registry = dr.async_get(hass)
        ids = [
            dr.async_entries_for_config_entry(registry, entry.entry_id)[0].id
            for entry in (first_entry, second_entry)
        ]
        responses = (await send(hass, ids))["responses"]
        assert set(responses) == set(ids)
    finally:
        await hass.config_entries.async_unload(first_entry.entry_id)
        await hass.config_entries.async_unload(second_entry.entry_id)
        await first.stop()
        await second.stop()
