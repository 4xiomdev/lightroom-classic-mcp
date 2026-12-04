from __future__ import annotations

import asyncio
import sys
import unittest
from pathlib import Path
from unittest import mock

from lightroom_mcp_custom import server
from lightroom_mcp_custom.bridge import PORT_FILE_NAME, BridgeConfig, default_port_file


class PortFileLocationTests(unittest.TestCase):
    def test_macos_keeps_tmp(self) -> None:
        with mock.patch.object(sys, "platform", "darwin"):
            self.assertEqual(default_port_file(), Path("/tmp") / PORT_FILE_NAME)

    def test_windows_uses_os_temp_folder(self) -> None:
        with mock.patch.object(sys, "platform", "win32"), mock.patch(
            "tempfile.gettempdir", return_value=r"C:\Users\me\AppData\Local\Temp"
        ):
            self.assertEqual(
                default_port_file(), Path(r"C:\Users\me\AppData\Local\Temp") / PORT_FILE_NAME
            )

    def test_bridge_config_uses_platform_default(self) -> None:
        self.assertEqual(BridgeConfig().port_file, default_port_file())


class ApplySettingsErrorTests(unittest.TestCase):
    def _run(self, plugin_response: dict) -> dict:
        async def fake_call(command, params=None, timeout_s=None):
            return dict(plugin_response)

        with mock.patch.object(server, "_call", fake_call):
            return asyncio.run(server._apply_validated_settings({"Exposure2012": 0.5}))

    def test_raises_when_lightroom_applied_nothing(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "unless Lightroom is licensed"):
            self._run({
                "requested": 1,
                "updated": 0,
                "failures": [{"local_id": 1, "error": "Cannot apply develop settings unless Lightroom is licensed"}],
            })

    def test_partial_success_still_returns_failures(self) -> None:
        result = self._run({
            "requested": 2,
            "updated": 1,
            "failures": [{"local_id": 2, "error": "boom"}],
        })
        self.assertEqual(result["updated"], 1)
        self.assertEqual(len(result["failures"]), 1)

    def test_full_success_unchanged(self) -> None:
        result = self._run({"requested": 1, "updated": 1, "failures": []})
        self.assertEqual(result["applied_settings"], {"Exposure2012": 0.5})


if __name__ == "__main__":
    unittest.main()
