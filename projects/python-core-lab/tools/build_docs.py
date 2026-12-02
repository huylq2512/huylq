"""Dựng tài liệu Markdown và ví dụ từ curriculum.json, không cần dependency."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build() -> None:
    lessons = json.loads((ROOT / "content/curriculum.json").read_text(encoding="utf-8"))
    handbook = ["# Sổ tay Python Core: cơ bản → middle\n",
                "Mỗi bài: hiểu khái niệm → chạy ví dụ → tự làm bài tập → đọc lời giải → trả lời câu hỏi.\n",
                "Python 3.11+. Ví dụ đã được chạy trên CPython 3.12.3. Nội dung không phụ thuộc Odoo.\n",
                "[Hướng dẫn](README.md) · [100 câu hỏi và trả lời](QUESTIONS.md) · [Bài thực hành](PRACTICE.md)\n"]
    questions = ["# 100 câu hỏi và trả lời Python Core\n",
                 "Trả lời bằng lời của bạn trước khi xem đáp án. Với câu hỏi tình huống, giải thích cả lựa chọn và giới hạn.\n",
                 "[Lộ trình](README.md) · [Bài học](HANDBOOK.md) · [Luyện bằng CLI](README.md#chạy-ngay)\n"]
    handbook += [f"- [{x['id']:02d}. {x['title']}](#bai-{x['id']:02d})" for x in lessons]
    number = 0
    for lesson in lessons:
        slug = f"{lesson['id']:02d}_{lesson['slug'].replace('-', '_')}"
        handbook.append(f"\n<a id=\"bai-{lesson['id']:02d}\"></a>\n\n## {lesson['id']:02d}. {lesson['title']}\n\nMức độ: **{lesson['level']}**\n\n{lesson['concept']}\n\n### Ví dụ chạy được\n\n```bash\npython3 examples/{slug}.py\n```\n\n```python\n{lesson['code'].rstrip()}\n```\n\n### Lỗi thường gặp\n\n{lesson['pitfall']}\n\n### Tự thực hành\n\n{lesson['exercise']}\n\n<details><summary>Xem lời giải tham khảo</summary>\n\n```python\n{lesson['solution'].rstrip()}\n```\n\n</details>\n\nÔn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson {lesson['id']}`.\n")
        questions.append(f"\n## {lesson['id']:02d}. {lesson['title']}\n")
        for qa in lesson['qa']:
            number += 1
            questions.append(f"\n### {number:03d}. {qa['question']}\n\n{qa['answer']}\n")
        (ROOT / "examples" / f"{slug}.py").write_text(f'"""{lesson["title"]} — ví dụ chạy độc lập."""\n'+lesson['code'], encoding="utf-8")
    handbook.append("\n## Đọc tiếp từ tài liệu chính thức\n\nXem [SOURCES.md](SOURCES.md) để đào sâu theo từng nhóm chủ đề.\n")
    (ROOT / "HANDBOOK.md").write_text("\n".join(handbook), encoding="utf-8")
    (ROOT / "QUESTIONS.md").write_text("\n".join(questions), encoding="utf-8")
    print(f"Đã dựng {len(lessons)} bài học và {number} câu hỏi.")


if __name__ == "__main__":
    build()
