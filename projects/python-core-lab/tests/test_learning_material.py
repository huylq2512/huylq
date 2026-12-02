import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LearningMaterialTests(unittest.TestCase):
    def test_curriculum_and_documentation_agree(self):
        lessons = json.loads((ROOT / "content/curriculum.json").read_text())
        self.assertEqual([x['id'] for x in lessons], list(range(1, 25)))
        self.assertEqual(sum(len(x['qa']) for x in lessons), 100)
        questions = (ROOT / "QUESTIONS.md").read_text()
        self.assertEqual(len(re.findall(r'^### \d{3}\.', questions, re.M)), 100)
        for lesson in lessons:
            with self.subTest(lesson=lesson['id']):
                self.assertTrue(lesson['concept'].strip())
                self.assertTrue(lesson['exercise'].strip())
                self.assertTrue(lesson['solution'].strip())
                compile(lesson['solution'], f"solution-{lesson['id']}", "exec")
                for qa in lesson['qa']:
                    self.assertIn(qa['question'], questions)
                    self.assertIn(qa['answer'], questions)

    def test_all_examples_run_without_network(self):
        examples = sorted((ROOT / "examples").glob("*.py"))
        self.assertEqual(len(examples), 24)
        for path in examples:
            with self.subTest(example=path.name):
                result = subprocess.run([sys.executable, str(path)], cwd=ROOT,
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_markdown_local_links_exist(self):
        for path in ROOT.glob("*.md"):
            for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                if '://' in target or target.startswith('#'):
                    continue
                with self.subTest(file=path.name, target=target):
                    self.assertTrue((path.parent / target.split('#')[0]).exists())


if __name__ == "__main__":
    unittest.main()
