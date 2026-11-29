"""Payload/validation tests for copy_develop_settings (no Lightroom needed)."""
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


async def test_copy_develop_settings_payload(calls):
    await server.copy_develop_settings(5, [6, 7], history_name="Copia")
    assert calls == [("develop.copy_settings", {"source_id": 5, "target_ids": [6, 7], "history_name": "Copia"})]


async def test_copy_develop_settings_omits_empty_history_name(calls):
    await server.copy_develop_settings(5, [6])
    assert calls == [("develop.copy_settings", {"source_id": 5, "target_ids": [6]})]


@pytest.mark.parametrize("source,targets,exc", [(5, [], ValueError), (0, [6], ValueError), (5, [-1], ValueError), (True, [6], TypeError)])
async def test_copy_develop_settings_rejects_bad_ids(calls, source, targets, exc):
    with pytest.raises(exc):
        await server.copy_develop_settings(source, targets)
    assert calls == []
