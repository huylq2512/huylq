#!/usr/bin/env python3
"""Project launcher for the official Hermes Agent (Python 3.11+ on Linux/macOS)."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / ".runtime" / "hermes-agent"
DATA = ROOT / ".hermes"
REPOSITORY = "https://github.com/NousResearch/hermes-agent.git"
VERSION = "v0.23.5"
COMMIT = "a428f5344f777ccafe389c79d5b09384abef1437"
CONNECTION_MARKER = "HERMES_CONNECTION_OK"


def project_env() -> dict[str, str]:
    env = os.environ.copy()
    env["HERMES_HOME"] = str(DATA)
    env["HERMES_RUNTIME_DIR"] = str(ROOT / ".runtime" / "tools")
    return env


def initialize() -> None:
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    (ROOT / "workspace").mkdir(exist_ok=True)
    env_file = ROOT / ".env"
    if not env_file.exists():
        with env_file.open("x", encoding="utf-8") as output:
            os.chmod(env_file, 0o600)
            output.write((ROOT / ".env.example").read_text(encoding="utf-8"))
    # Hermes writes settings in its home; links keep the project files authoritative.
    for name in ("config.yaml", "SOUL.md", ".env"):
        link = DATA / name
        target = ROOT / name
        if link.is_symlink() and link.resolve() == target:
            continue
        if link.exists() or link.is_symlink():
            raise RuntimeError(f"{link} đã tồn tại; cần hợp nhất cấu hình trước khi chạy.")
        link.symlink_to(Path("..") / name)


def api_key() -> str:
    """Read only the key, without sourcing arbitrary shell code from .env."""
    for raw in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, separator, value = line.partition("=")
        if separator and name.strip() == "DEEPSEEK_API_KEY":
            parts = shlex.split(value, comments=True)
            saved = " ".join(parts).strip()
            if saved:
                return saved
    return os.environ.get("DEEPSEEK_API_KEY", "").strip()


def require_key() -> str:
    key = api_key()
    if not key or key in {"your-api-key", "sk-your-key", "sk-..."}:
        raise RuntimeError(f"Chưa có DEEPSEEK_API_KEY. Điền key vào {ROOT / '.env'}.")
    return key


def install() -> None:
    if not shutil.which("git"):
        raise RuntimeError("Cần cài Git trước khi chạy install.")
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    if not SOURCE.exists():
        subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", VERSION, REPOSITORY, str(SOURCE)],
            check=True,
        )
    revision = subprocess.check_output(
        ["git", "-C", str(SOURCE), "rev-parse", "HEAD"], text=True,
    ).strip()
    if revision != COMMIT:
        raise RuntimeError(f"Hermes checkout phải ở {VERSION} ({COMMIT}); hiện tại: {revision}.")
    print(f"Cài Hermes {VERSION} bằng package manager chính thức…", flush=True)
    subprocess.run(
        [sys.executable, "-m", "pm.cli", "install", "--without", "agent-browser",
         "--without", "cua-driver"], cwd=SOURCE, env=project_env(), check=True,
    )
    print("Cài xong. Điền DEEPSEEK_API_KEY trong .env rồi chạy: python3 hermes.py chat")


def runtime_command(arguments: list[str]) -> list[str]:
    if not (SOURCE / "hermes_cli" / "main.py").is_file():
        raise RuntimeError("Chưa cài Hermes. Chạy: python3 hermes.py install")
    os.environ.update(project_env())
    sys.path.insert(0, str(SOURCE))
    # Use upstream's bootstrap so PM selects the installed Python/dependency generation.
    from hermes_cli._launchers import resolve_store_python, runtime_command as command

    if resolve_store_python(SOURCE) is None:
        raise RuntimeError("Thiếu Hermes runtime. Chạy lại: python3 hermes.py install")
    return command(SOURCE, arguments, home=DATA)


def run_hermes(arguments: list[str], *, needs_key: bool = False) -> None:
    if needs_key:
        # Export only this key; Hermes still reads all other settings from its own home.
        os.environ["DEEPSEEK_API_KEY"] = require_key()
    command = runtime_command(arguments)
    os.chdir(ROOT / "workspace")
    os.execvpe(command[0], command, project_env())


def check(live: bool) -> int:
    command = runtime_command(["--help"])
    result = subprocess.run(command, env=project_env(), cwd=ROOT / "workspace",
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        # Avoid printing potentially sensitive upstream diagnostics.
        raise RuntimeError("Hermes CLI không khởi động được. Chạy lại install để sửa runtime.")
    print(f"OK: Hermes {VERSION} CLI khởi động được.")
    print(f"OK: dữ liệu riêng tại {DATA}")
    if not api_key():
        print("THIẾU: DEEPSEEK_API_KEY trong .env; chưa thể chat với model.")
        return 1
    print("OK: đã có DEEPSEEK_API_KEY (không hiển thị giá trị).")
    if live:
        env = project_env()
        env["DEEPSEEK_API_KEY"] = require_key()
        command = runtime_command([
            "chat", "-q", f"Reply with exactly {CONNECTION_MARKER} and nothing else.",
            "--oneshot", "-Q", "-t", "",
        ])
        print("Đang gửi một câu chat ngắn tới provider trong config.yaml…", flush=True)
        try:
            result = subprocess.run(
                command, env=env, cwd=ROOT / "workspace", capture_output=True,
                text=True, timeout=120,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("Provider chưa trả lời sau 120 giây; kiểm tra mạng/gateway.") from None
        if result.returncode or CONNECTION_MARKER not in result.stdout:
            # Print only status codes, never raw provider errors that may contain credentials.
            codes = re.findall(r"(?:HTTP\s+|status(?: code)?[:= ]+)([45]\d\d)",
                               result.stdout + result.stderr, flags=re.IGNORECASE)
            detail = " HTTP " + ", ".join(dict.fromkeys(codes)) + "." if codes else ""
            raise RuntimeError(
                "Không nhận được phản hồi kiểm tra từ provider đã cấu hình." + detail
                + " Kiểm tra key gateway, quyền model và Base URL."
            )
        print("OK: Hermes gọi provider/model đã cấu hình và nhận phản hồi thật thành công.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Hermes Agent dùng DeepSeek API")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("install", help="Cài phiên bản Hermes đã ghim và runtime riêng")
    check_parser = sub.add_parser("check", help="Kiểm tra CLI, cấu hình và API key")
    check_parser.add_argument("--live", action="store_true",
                              help="Gửi một câu chat ngắn qua provider đã cấu hình (có tính phí API)")
    sub.add_parser("chat", help="Chat với DeepSeek; truyền tiếp các flags của Hermes",
                   add_help=False)
    sub.add_parser("run", help="Chạy lệnh Hermes gốc, ví dụ: run --help", add_help=False)
    # Forward flags unchanged, including upstream's --help.
    if len(sys.argv) > 1 and sys.argv[1] in {"chat", "run"}:
        initialize()
        if sys.argv[1] == "chat":
            args = sys.argv[2:]
            run_hermes(["chat", *args], needs_key="--help" not in args and "-h" not in args)
        else:
            run_hermes(sys.argv[2:])
        return 0
    args = parser.parse_args()
    initialize()
    if args.action == "install":
        install()
        return 0
    return check(args.live)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        raise SystemExit(1)
    except subprocess.CalledProcessError as exc:
        print(f"Lỗi: tiến trình cài đặt thoát với mã {exc.returncode}.", file=sys.stderr)
        raise SystemExit(exc.returncode)
    except KeyboardInterrupt:
        raise SystemExit(130)
