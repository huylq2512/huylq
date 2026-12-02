"""File, pathlib, CSV, JSON và context manager — ví dụ chạy độc lập."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "rows.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["sku", "qty"])
        writer.writeheader()
        writer.writerow({"sku": "A, B", "qty": 2})
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    print(json.dumps(rows, ensure_ascii=False))
    # [{"sku": "A, B", "qty": "2"}]
