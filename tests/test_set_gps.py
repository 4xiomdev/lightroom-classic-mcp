"""Payload/validation tests for set_gps (no Lightroom needed)."""
from __future__ import annotations

import pytest

from lightroom_mcp_custom import server


@pytest.fixture
def calls(monkeypatch):
    sent: list[tuple[str, dict]] = []

    async def fake_call(command, params=None, timeout_s=None):
        sent.append((command, params))
        return {"ok": True}

    monkeypatch.setattr(server, "_call", fake_call)
    return sent


async def test_set_gps_sends_coordinates_and_ids(calls):
    await server.set_gps(36.7050, 138.5, local_ids=[1, 2])
    assert calls == [("metadata.set_gps", {"latitude": 36.7050, "longitude": 138.5, "local_ids": [1, 2]})]


async def test_set_gps_without_ids_targets_selection(calls):
    await server.set_gps(-33.9, 151.2)
    assert calls == [("metadata.set_gps", {"latitude": -33.9, "longitude": 151.2})]


@pytest.mark.parametrize("lat,lon", [(90.1, 0), (-90.1, 0), (0, 180.1), (0, -180.1)])
async def test_set_gps_rejects_out_of_range(calls, lat, lon):
    with pytest.raises(ValueError):
        await server.set_gps(lat, lon, local_ids=[1])
    assert calls == []


async def test_set_gps_rejects_invalid_ids(calls):
    with pytest.raises(ValueError):
        await server.set_gps(10, 10, local_ids=[0])
    assert calls == []
