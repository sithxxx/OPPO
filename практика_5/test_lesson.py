import runpy
import sys
import unittest
from datetime import date
from io import StringIO
from unittest.mock import patch

from lesson import DateParser, DescriptionError, Lesson, LessonParser
from main import run


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = LessonParser(DateParser())

    def test_calendar(self):
        self.assertEqual(DateParser.parse("2000.02.29"), date(2000, 2, 29))
        self.assertEqual(DateParser.parse("0001.01.01"), date.min)
        self.assertEqual(DateParser.parse("9999.12.31"), date.max)

    def test_invalid_calendar(self):
        for value in ("1900.02.29", "2026.04.31", "0000.01.01", "2026.13.01"):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(DescriptionError, "календаре"),
            ):
                DateParser.parse(value)

    def test_date_format(self):
        for value in ("2026-09-03", "2026.9.03", "дата", '"2026.09.03"'):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(DescriptionError, "гггг"),
            ):
                DateParser.parse(value)

    def test_spaces(self):
        line = '  lesson   2028.02.29  "УЛК 3"    "Ким  Анна"  '
        expected = Lesson(date(2028, 2, 29), "УЛК 3", "Ким  Анна")
        self.assertEqual(self.parser.parse(line), expected)

    def test_escapes(self):
        line = r'lesson 2026.09.03 "Лаб. \"Сеть\"" "А\\Б"'
        self.assertEqual(self.parser.parse(line).room, 'Лаб. "Сеть"')
        self.assertEqual(self.parser.parse(line).teacher, r"А\Б")

    def test_wrong_type(self):
        with self.assertRaisesRegex(DescriptionError, "тип объекта"):
            self.parser.parse('exam 2026.09.03 "101" "Ким"')

    def test_empty_fields(self):
        for fields in ('"" "Ким"', '"101" "  "'):
            with (
                self.subTest(fields=fields),
                self.assertRaisesRegex(DescriptionError, "Укажите"),
            ):
                self.parser.parse("lesson 2026.09.03 " + fields)

    def test_structure(self):
        cases = (
            "",
            "101 Ким",
            '"101"',
            '"101""Ким"',
            '"101" "Ким',
            '"101" "Ким" 1',
            '"101"\t"Ким"',
            r'"А\q" "Ким"',
        )
        for fields in cases:
            with (
                self.subTest(fields=fields),
                self.assertRaisesRegex(DescriptionError, "Формат"),
            ):
                self.parser.parse("lesson 2026.09.03 " + fields)


class ConsoleTests(unittest.TestCase):
    def test_success(self):
        source = StringIO('lesson 0001.01.01 "101" "Ким"\r\n')
        output, errors = StringIO(), StringIO()
        self.assertEqual(run(source, output, errors), 0)
        self.assertEqual(errors.getvalue(), "")
        self.assertEqual(
            output.getvalue(),
            "Тип: учебное занятие\nДата: 0001.01.01\n"
            "Аудитория: 101\nПреподаватель: Ким\n",
        )

    def test_failure(self):
        for line, message in (("", "отсутствует"), ("\n", "Формат")):
            with self.subTest(line=line):
                output, errors = StringIO(), StringIO()
                self.assertEqual(run(StringIO(line), output, errors), 1)
                self.assertEqual(output.getvalue(), "")
                self.assertIn(message, errors.getvalue())

    def test_entry_point(self):
        source = StringIO('lesson 2026.02.29 "101" "Ким"')
        errors = StringIO()
        with (
            patch.object(sys, "stdin", source),
            patch.object(sys, "stderr", errors),
            self.assertRaises(SystemExit) as result,
        ):
            runpy.run_module("main", run_name="__main__")
        self.assertEqual(result.exception.code, 1)
        self.assertIn("календаре", errors.getvalue())
