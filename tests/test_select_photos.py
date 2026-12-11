"""Payload/validation tests for select_photos (no Lightroom needed)."""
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


async def test_select_photos_payload(calls):
    await server.select_photos([3, 1, 2])
    assert calls == [("catalog.select_photos", {"local_ids": [3, 1, 2]})]


@pytest.mark.parametrize("ids", [[], [0]])
async def test_select_photos_rejects_bad_ids(calls, ids):
    with pytest.raises(ValueError):
        await server.select_photos(ids)
    assert calls == []
