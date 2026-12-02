#!/usr/bin/env python3
"""Run the installed Hermes against a local DeepSeek-compatible HTTP stub."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hermes

MARKER = "HERMES_DEEPSEEK_SMOKE_OK"
requests: list[dict] = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"data": [{"id": "deepseek-v4-pro"}]}).encode())

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        anthropic = self.path.endswith("/v1/messages")
        if not anthropic and not self.path.endswith("/chat/completions"):
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"Not implemented by smoke stub"}}')
            return
        requests.append({"body": body, "path": self.path,
                         "auth_ok": (self.headers.get("x-api-key") == "smoke-test" if anthropic
                                     else self.headers.get("Authorization") == "Bearer smoke-test")})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if body.get("stream") else "application/json")
        self.end_headers()
        if anthropic:
            message = {"id": "msg-smoke", "type": "message", "role": "assistant",
                       "content": [], "model": body["model"], "stop_reason": None,
                       "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 0}}
            if body.get("stream"):
                events = [
                    ("message_start", {"message": message}),
                    ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
                    ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": MARKER}}),
                    ("content_block_stop", {"index": 0}),
                    ("message_delta", {"delta": {"stop_reason": "end_turn", "stop_sequence": None},
                                       "usage": {"output_tokens": 5}}),
                    ("message_stop", {}),
                ]
                for kind, data in events:
                    self.wfile.write((f"event: {kind}\ndata: " + json.dumps({"type": kind, **data}) + "\n\n").encode())
            else:
                message.update(content=[{"type": "text", "text": MARKER}], stop_reason="end_turn")
                self.wfile.write(json.dumps(message).encode())
            return
        common = {"id": "chatcmpl-smoke", "created": 1, "model": body["model"]}
        if body.get("stream"):
            for delta, finish in [({"role": "assistant", "content": MARKER}, None), ({}, "stop")]:
                chunk = {**common, "object": "chat.completion.chunk", "choices": [
                    {"index": 0, "delta": delta, "finish_reason": finish}]}
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self.wfile.write(json.dumps({**common, "object": "chat.completion", "choices": [
                {"index": 0, "message": {"role": "assistant", "content": MARKER}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}).encode())


def main() -> int:
    hermes.initialize()
    command = hermes.runtime_command([
        "chat", "-q", "Reply briefly to this integration test.", "-Q", "-t", "",
    ])
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(prefix="hermes-smoke-") as directory:
            home = Path(directory)
            # Borrow installed dependency generations while keeping chat state temporary.
            (home / "installs").symlink_to(hermes.DATA / "installs", target_is_directory=True)
            env = hermes.project_env()
            env.update({"HERMES_HOME": str(home), "DEEPSEEK_API_KEY": "smoke-test",
                        "DEEPSEEK_BASE_URL": f"http://127.0.0.1:{server.server_port}/v1",
                        "NO_PROXY": "127.0.0.1,localhost"})
            for transport in ("chat_completions", "anthropic_messages"):
                requests.clear()
                (home / "config.yaml").write_text(
                    "model:\n  provider: custom:gwai\n  default: deepseek-v4-pro\n"
                    "providers:\n  gwai:\n"
                    f"    api: http://127.0.0.1:{server.server_port}\n"
                    "    key_env: DEEPSEEK_API_KEY\n"
                    f"    transport: {transport}\n"
                    "auxiliary:\n  title_generation:\n    enabled: false\n"
                    "  background_review:\n    enabled: false\n"
                    "update:\n  check_on_startup: false\n", encoding="utf-8",
                )
                result = subprocess.run(command, env=env, cwd=home, capture_output=True,
                                        text=True, timeout=120)
                if result.returncode or MARKER not in result.stdout:
                    print(result.stdout[-5000:])
                    print(result.stderr[-5000:], file=sys.stderr)
                    raise AssertionError(f"Hermes {transport} failed: exit {result.returncode}")
                assert requests, "Hermes did not call the HTTP endpoint"
                assert all(r["auth_ok"] for r in requests), "Wrong API authentication"
                assert all(r["body"]["model"] == "deepseek-v4-pro" for r in requests), "Wrong model"
                expected = "/v1/messages" if transport == "anthropic_messages" else "/chat/completions"
                assert any(r["path"].endswith(expected) for r in requests), "Wrong API path"
                print(f"PASS: Hermes → {transport} → final response.")
            print("Dùng API giả lập cục bộ; không gọi DeepSeek thật, không phát sinh phí.")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
