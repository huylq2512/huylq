import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from python_core_lab.production import ReportError, load_rows, parse_row, summarize

ROOT = Path(__file__).resolve().parents[1]


def raw_row(**updates):
    return dict(order_id="MO-001", production_date="2026-12-01", sku=" sp-a ",
                produced="100", rejected="5", unit_cost="12.50") | updates


class ProductionTests(unittest.TestCase):
    def write_csv(self, text):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "input.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def test_parse_normalizes_and_preserves_decimal(self):
        result = parse_row(raw_row())
        self.assertEqual(result.sku, "SP-A")
        self.assertEqual(result.accepted, 95)
        self.assertEqual(result.unit_cost, Decimal("12.50"))
        self.assertEqual(result.production_date.isoformat(), "2026-12-01")

    def test_parse_does_not_mutate_input(self):
        original = raw_row()
        snapshot = original.copy()
        parse_row(original)
        self.assertEqual(original, snapshot)

    def test_invalid_fields(self):
        cases = [
            {"order_id": " "}, {"sku": ""}, {"production_date": "2026-02-30"},
            {"produced": "-1"}, {"rejected": "101"}, {"rejected": "-1"},
            {"produced": "1.2"}, {"produced": None}, {"unit_cost": "bad"},
            {"unit_cost": "NaN"}, {"unit_cost": "sNaN"},
            {"unit_cost": "Infinity"}, {"unit_cost": "-1"},
            {"unit_cost": "0.001"}, {"produced": "1000000001"},
            {"unit_cost": "1000000000001"},
        ]
        for update in cases:
            with self.subTest(update=update), self.assertRaises(ReportError):
                parse_row(raw_row(**update))

    def test_sample_report(self):
        result = summarize(load_rows(ROOT / "data/production.csv"))
        self.assertEqual(result["sku_count"], 3)
        self.assertEqual(result["products"][0], {
            "sku": "SP-A", "produced": 150, "rejected": 6, "accepted": 144,
            "reject_rate_percent": "4.00", "total_cost": "1875.00"
        })
        self.assertEqual(result["products"][1]["total_cost"], "1600.00")
        self.assertEqual(result["products"][2]["reject_rate_percent"], "0.00")

    def test_weighted_reject_rate(self):
        rows = [parse_row(raw_row(produced="10", rejected="1")),
                parse_row(raw_row(order_id="MO-002", produced="100", rejected="1"))]
        self.assertEqual(summarize(rows)["products"][0]["reject_rate_percent"], "1.82")

    def test_empty_iterable(self):
        self.assertEqual(summarize(iter([])), {"products": [], "sku_count": 0})

    def test_header_only(self):
        path = self.write_csv("order_id,production_date,sku,produced,rejected,unit_cost\n")
        self.assertEqual(list(load_rows(path)), [])

    def test_missing_headers(self):
        for contents in ["", "sku,produced\nA,10\n"]:
            with self.subTest(contents=contents):
                path = self.write_csv(contents)
                with self.assertRaisesRegex(ReportError, "Thiếu cột"):
                    list(load_rows(path))

    def test_duplicate_header(self):
        path = self.write_csv("sku,sku\nA,B\n")
        with self.assertRaisesRegex(ReportError, "trùng tên cột"):
            list(load_rows(path))

    def test_duplicate_id_has_context(self):
        path = self.write_csv(
            "order_id,production_date,sku,produced,rejected,unit_cost\n"
            "MO1,2026-12-01,A,10,1,2.00\nMO1,2026-12-02,B,20,0,2.00\n")
        with self.assertRaisesRegex(ReportError, "Bản ghi 2.*Trùng order_id"):
            list(load_rows(path))

    def test_invalid_row_has_line_number(self):
        path = self.write_csv(
            "order_id,production_date,sku,produced,rejected,unit_cost\n"
            "MO1,2026-12-01,A,10,11,2.00\n")
        with self.assertRaisesRegex(ReportError, "dòng CSV 2"):
            list(load_rows(path))

    def test_csv_quotes_and_utf8_bom(self):
        path = self.write_csv(
            '\ufefforder_id,production_date,sku,produced,rejected,unit_cost\n'
            'MO1,2026-12-01,"bộ phận, A",1,0,0.10\n')
        result = summarize(load_rows(path))
        self.assertEqual(result["products"][0]["sku"], "BỘ PHẬN, A")
        self.assertEqual(result["products"][0]["total_cost"], "0.10")

    def test_extra_cell_is_rejected(self):
        path = self.write_csv(
            "order_id,production_date,sku,produced,rejected,unit_cost\n"
            "MO1,2026-12-01,A,1,0,2.00,extra\n")
        with self.assertRaisesRegex(ReportError, "vượt số cột"):
            list(load_rows(path))

    def test_missing_cell_is_rejected(self):
        path = self.write_csv(
            "order_id,production_date,sku,produced,rejected,unit_cost\n"
            "MO1,2026-12-01,A,1,0\n")
        with self.assertRaisesRegex(ReportError, "unit_cost"):
            list(load_rows(path))

    def test_summarize_accepts_one_shot_generator(self):
        rows = (parse_row(raw_row(order_id=f"MO{i}")) for i in range(2))
        self.assertEqual(summarize(rows)["products"][0]["produced"], 200)


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, "-m", "python_core_lab", *map(str, args)],
                              cwd=ROOT, input=stdin, capture_output=True, text=True, timeout=10)

    def test_report_stdout(self):
        result = self.run_cli("report", ROOT / "data/production.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["sku_count"], 3)

    def test_invalid_csv_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            path.write_text("sku\nA\n", encoding="utf-8")
            result = self.run_cli("report", path)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Thiếu cột", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_output_refuses_overwrite_and_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            path.write_text("original", encoding="utf-8")
            result = self.run_cli("report", ROOT / "data/production.csv", "--output", path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_text(), "original")
            result = self.run_cli("report", ROOT / "data/production.csv", "--output", path, "--force")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(path.read_text())["sku_count"], 3)
        source = ROOT / "data/production.csv"
        before = source.read_bytes()
        result = self.run_cli("report", source, "--output", source, "--force")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(source.read_bytes(), before)

    def test_study_commands(self):
        for args in [("list",), ("lesson", "2"), ("questions", "--lesson", "2")]:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.strip())

    def test_bad_lesson_or_quiz_count(self):
        for args in [("lesson", "0"), ("lesson", "25"), ("lesson", "abc"),
                     ("quiz", "--count", "101"), ("quiz", "--count", "0")]:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)

    def test_quiz_shows_answer_after_input(self):
        result = self.run_cli("quiz", "--count", "1", "--seed", "42", stdin="my answer\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Đáp án:", result.stdout)

    def test_quiz_quit_does_not_show_answer(self):
        result = self.run_cli("quiz", "--count", "1", stdin="q\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Đáp án:", result.stdout)


if __name__ == "__main__":
    unittest.main()
