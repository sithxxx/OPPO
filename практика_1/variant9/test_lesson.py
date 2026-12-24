"""Проверка модели занятия и запуска программы с файлом."""

import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from lesson import Lesson

MAIN = Path(__file__).with_name("main.py")
VALID = 'lesson 2026.09.03 "А-305" "Иванов"'
INVALID = [
    'event 2026.09.03 "А-305" "Иванов"',
    'lesson',
    'lesson 2026.9.03 "А-305" "Иванов"',
    'lesson 2026.02.29 "А-305" "Иванов"',
    'lesson 2026.09.03 А-305 "Иванов"',
    'lesson 2026.09.03 "А-305""Иванов"',
    'lesson 2026.09.03 "А-305" "Иванов',
    'lesson 2026.09.03 "А-305" "Иванов" "лишнее"',
    'lesson 2026.09.03 "" "Иванов"',
    'lesson 2026.09.03 "А-305" "  "',
]


def run_file(data):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "Учебные занятия.txt"
        if data is not None:
            path.write_bytes(data)
        return subprocess.run(
            [sys.executable, MAIN, path], capture_output=True, encoding="utf-8"
        )


class LessonTests(unittest.TestCase):
    def test_description(self):
        text = r'  lesson   2024.02.29  "Лаб. \"Сеть\"" "Ким  А."  '
        expected = Lesson(date(2024, 2, 29), 'Лаб. "Сеть"', "Ким  А.")
        self.assertEqual(Lesson.from_description(text), expected)

    def test_file(self):
        text = VALID + '\r\n\r\nlesson 2024.02.29 "УЛК 3-17" "Ким"'
        result = run_file(text.encode("utf-8-sig"))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout,
            "Тип: учебное занятие\nДата: 2026.09.03\n"
            "Аудитория: А-305\nПреподаватель: Иванов\n\n"
            "Тип: учебное занятие\nДата: 2024.02.29\n"
            "Аудитория: УЛК 3-17\nПреподаватель: Ким\n",
        )

    def check_error(self, data, message):
        result = run_file(data)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, message + "\n")

    def test_bad_line(self):
        for line in INVALID:
            with self.subTest(line=line):
                self.check_error(
                    (VALID + "\n\n" + line).encode("utf-8"),
                    "Строка 3: некорректное описание учебного занятия.",
                )

    def test_empty(self):
        for data in (b"", b"  \n\n"):
            with self.subTest(data=data):
                self.check_error(data, "Файл не содержит занятий.")

    def test_unreadable(self):
        for data in (None, b"\xff"):
            with self.subTest(data=data):
                self.check_error(data, "Не удалось прочитать файл.")


if __name__ == "__main__":
    unittest.main()
