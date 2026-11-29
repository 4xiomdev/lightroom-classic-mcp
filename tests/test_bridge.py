"""Bridge tests against a fake plugin (no Lightroom needed)."""
import asyncio
import json

from lightroom_mcp_custom.bridge import AsyncLightroomBridge, BridgeConfig


async def test_large_response_over_default_stream_limit(tmp_path):
    """Develop settings with many masks exceed asyncio's 64 KiB line limit."""
    big = "x" * 200_000
    send_writers: list[asyncio.StreamWriter] = []

    async def on_send(reader, writer):  # plugin -> client responses
        send_writers.append(writer)

    async def on_receive(reader, writer):  # client -> plugin requests
        request = json.loads(await reader.readline())
        response = {"id": request["id"], "success": True, "result": {"blob": big}}
        out = send_writers[0]
        out.write((json.dumps(response) + "\n").encode())
        await out.drain()
        await reader.read()  # keep the socket open like the real plugin, until the client closes

    send_srv = await asyncio.start_server(on_send, "127.0.0.1", 0)
    recv_srv = await asyncio.start_server(on_receive, "127.0.0.1", 0)
    port_file = tmp_path / "ports.json"
    port_file.write_text(
        json.dumps(
            {
                "send_port": send_srv.sockets[0].getsockname()[1],
                "receive_port": recv_srv.sockets[0].getsockname()[1],
            }
        )
    )

    bridge = AsyncLightroomBridge(
        BridgeConfig(port_file=port_file, connect_timeout_s=2, command_timeout_s=5, reconnect_attempts=0)
    )
    try:
        result = await bridge.send_command("develop.get_settings")
        assert result["blob"] == big
    finally:
        await bridge.close()
        send_srv.close()
        recv_srv.close()
