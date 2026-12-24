"""Проверка контракта программы и ограничения ФОС."""

import ast
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from lesson import Lesson

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "lessons.txt"


def run_cli(*flags, path=SAMPLE):
    return subprocess.run(
        [sys.executable, ROOT / "main.py", path, *flags],
        capture_output=True, encoding="utf-8",
    )


def rooms(*flags):
    result = run_cli(*flags)
    result.check_returncode()
    prefix = "Аудитория: "
    return [
        line.removeprefix(prefix) for line in result.stdout.splitlines()
        if line.startswith(prefix)
    ]


class LessonTests(unittest.TestCase):
    def test_sample_order(self):
        self.assertEqual(rooms(), ["А-305", "УЛК 3-17", "Б-201", "В-102"])

    def test_quoted_fields(self):
        text = r' lesson  2024.02.29  "УЛК \"А\"" "Иванов И. И." '
        self.assertEqual(Lesson.from_description(text).room, 'УЛК "А"')

    def test_invalid_descriptions(self):
        for text in (
            'lesson 2025.02.29 "А" "Б"', 'lesson 2024.2.29 "А" "Б"',
            'lesson 2024.02.29 А "Б"', 'lesson 2024.02.29 "А" " "',
            'lesson 2024.02.29 "А""Б"', 'lesson 2024.02.29 "А" "Б" х',
            'other 2024.02.29 "А" "Б"', 'lesson "2024.02.29" "А" "Б"',
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                Lesson.from_description(text)

    def test_line_number_and_no_partial_output(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "in.txt"
            path.write_text('lesson 2024.01.01 "А" "Б"\n\nx', encoding="utf-8")
            result = run_cli(path=path)
            self.assertEqual((result.returncode, result.stdout), (1, ""))
            self.assertTrue(result.stderr.startswith("Строка 3:"))

    def test_unreadable_or_empty(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "in.txt"
            for data in (None, b"\xff", b" \n"):
                if data is not None:
                    path.write_bytes(data)
                result = run_cli(path=path)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr)

    def test_function_lengths(self):
        for file in ("lesson.py", "main.py", "test_lesson.py"):
            tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    self.assertLessEqual(node.end_lineno - node.lineno + 1,
                                         10, node.name)

    def test_teacher(self):
        selected = rooms("--teacher", " иВаНоВ И. И. ")
        self.assertEqual(selected, ["А-305", "Б-201"])

    def test_multiple_teachers(self):
        selected = rooms("--teacher", "Соколова А. В.", "--teacher",
                         "Петров П. А.")
        self.assertEqual(selected, ["УЛК 3-17", "В-102"])

    def test_no_partial_matches(self):
        result = run_cli("--teacher", "Иванов")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Занятия не найдены.")

    def test_sort_stability(self):
        selected = rooms("--sort-date")
        self.assertEqual(selected, ["УЛК 3-17", "Б-201", "В-102", "А-305"])

    def test_combined(self):
        selected = rooms("--teacher", "Иванов И. И.", "--sort-date")
        self.assertEqual(selected, ["Б-201", "А-305"])
