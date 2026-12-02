"""Ngày giờ, regex và chuẩn hóa dữ liệu — ví dụ chạy độc lập."""
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

print(bool(re.fullmatch(r"[A-Z]{2}-\d{3}", "AB-012")))  # True
moment = datetime(2026, 12, 2, 0, 0, tzinfo=timezone.utc)
print(moment.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat())
# 2026-12-02T07:00:00+07:00
