"""CLI học bài, luyện câu hỏi và chạy báo cáo."""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

from .production import ReportError, load_rows, summarize

ROOT = Path(__file__).resolve().parents[1]


def curriculum() -> list[dict]:
    return json.loads((ROOT / "content/curriculum.json").read_text(encoding="utf-8"))


def lesson_id(value: str) -> int:
    number = int(value)
    if not 1 <= number <= len(curriculum()):
        raise argparse.ArgumentTypeError("Mã bài ngoài phạm vi; chạy lệnh list để xem")
    return number


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Ôn Python Core bằng tiếng Việt")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="Danh sách bài học")
    lesson = commands.add_parser("lesson", help="Đọc lý thuyết và bài tập")
    lesson.add_argument("id", type=lesson_id)
    questions = commands.add_parser("questions", help="Xem câu hỏi và đáp án")
    questions.add_argument("--lesson", type=lesson_id)
    quiz = commands.add_parser("quiz", help="Tự trả lời trước khi xem đáp án, q để dừng")
    quiz.add_argument("--lesson", type=lesson_id)
    quiz.add_argument("--count", type=int, default=5)
    quiz.add_argument("--seed", type=int, default=None)
    report = commands.add_parser("report", help="Tổng hợp CSV sản xuất")
    report.add_argument("input", type=Path)
    report.add_argument("--output", type=Path)
    report.add_argument("--force", action="store_true", help="Cho phép ghi đè file báo cáo")
    args = parser.parse_args(argv)
    if args.command == "report":
        try:
            result = summarize(load_rows(args.input))
            rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
            if args.output:
                if args.output.resolve() == args.input.resolve():
                    parser.error("File output không được trùng input")
                with args.output.open("w" if args.force else "x", encoding="utf-8") as stream:
                    stream.write(rendered)
                print(f"Đã ghi {args.output}")
            else:
                print(rendered, end="")
        except (OSError, UnicodeError, csv.Error, ReportError) as exc:
            parser.exit(2, f"Lỗi báo cáo: {exc}\n")
        return 0
    lessons = curriculum()
    if args.command == "list":
        for item in lessons:
            print(f"{item['id']:02d}. [{item['level']}] {item['title']}")
    elif args.command == "lesson":
        item = lessons[args.id - 1]
        print(f"{item['id']:02d}. {item['title']}\n\n{item['concept']}")
        print(f"\nLỗi thường gặp: {item['pitfall']}\n\nVí dụ:\n{item['code']}")
        print(f"Bài tập: {item['exercise']}\n\nLời giải:\n{item['solution']}")
    else:
        selected = [item for item in lessons if args.lesson is None or item['id'] == args.lesson]
        pool = [(item['title'], qa) for item in selected for qa in item['qa']]
        if args.command == "quiz":
            if not 1 <= args.count <= len(pool):
                parser.error(f"--count phải từ 1 đến {len(pool)}")
            pool = random.Random(args.seed).sample(pool, args.count)
        for number, (topic, qa) in enumerate(pool, start=1):
            print(f"\n{number}. [{topic}] {qa['question']}")
            if args.command == "quiz":
                try:
                    response = input("Tự trả lời, Enter để xem đáp án (q: dừng): ")
                except EOFError:
                    print("\nKết thúc phiên ôn tập.")
                    break
                if response.strip().lower() == "q":
                    break
            print(f"Đáp án: {qa['answer']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
