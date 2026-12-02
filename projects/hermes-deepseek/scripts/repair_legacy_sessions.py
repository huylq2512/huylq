#!/usr/bin/env python3
"""Move this project's legacy direct-DeepSeek session routes to its GWAI provider."""

from datetime import datetime, timezone
import json
from pathlib import Path
import os
import sqlite3
import subprocess
import sys
from urllib.parse import urlparse
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"deepseek-v4-pro", "deepseek-v4.1-flash", "deepseek-v4.1-flash-1017"}


def needs_repair(model: str, raw_config: str) -> bool:
    if model not in MODELS:
        return False
    try:
        config = json.loads(raw_config or "{}")
    except (TypeError, ValueError):
        return False
    if not isinstance(config, dict):
        return False
    route = config.get("gateway_runtime") or config
    if not isinstance(route, dict):
        return False
    return (route.get("provider") == "deepseek"
            and urlparse(str(route.get("base_url") or "")).hostname == "api.deepseek.com")


def repair() -> None:
    # Executed inside Hermes's installed runtime; use its persistence API for all writes.
    from persistence_assembly import open_persistence, profile_scope

    home = Path(os.environ["HERMES_HOME"])
    database = home / "state.db"
    if not database.exists():
        print("Không có dữ liệu phiên cần sửa.")
        return
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as source:
        planned = [(sid, model) for sid, model, raw in source.execute(
            "SELECT id, model, model_config FROM sessions") if needs_repair(model, raw)]
        if not planned:
            print("OK: không có phiên cũ trỏ tới DeepSeek trực tiếp.")
            return
        backups = home / "backups"
        backups.mkdir(mode=0o700, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = backups / f"state-before-gwai-repair-{stamp}-{uuid4().hex[:8]}.db"
        # Create privately before sqlite writes any session data.
        fd = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with sqlite3.connect(backup) as destination:
            source.backup(destination)
    with open_persistence(profile_scope(home=home)) as persistence:
        for session_id, model in planned:
            persistence.sessions.update_model(
                session_id, model, provider="custom:gwai",
                base_url="https://1gw.gwai.cloud", api_mode="anthropic_messages",
            )
    print(f"Đã sửa route cho {len(planned)} phiên; giữ nguyên lịch sử hội thoại.")
    print(f"Đã sao lưu SQLite tại {backup}")
    print("Thoát phiên Hermes đang mở và chạy lại launcher trước khi /resume.")


def main() -> int:
    sys.path.insert(0, str(ROOT))
    import hermes

    hermes.initialize()
    hermes.runtime_command(["--help"])  # Resolve and validate the installed runtime.
    from hermes_cli._launchers import runtime_command

    code = (f"import runpy; runpy.run_path({str(Path(__file__).resolve())!r}, "
            "run_name='hermes_session_repair')['repair']()")
    command = runtime_command(hermes.SOURCE, code=code, home=hermes.DATA)
    return subprocess.run(command, env=hermes.project_env(), cwd=ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
