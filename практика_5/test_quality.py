"""Дополнительные проверки контракта программы для обеих версий."""

import unittest
from io import BytesIO, StringIO, TextIOWrapper

from hypothesis import given, settings
from hypothesis import strategies as st

from lesson import DateParser, Lesson, LessonParser
from main import run


class QualityTests(unittest.TestCase):
    @settings(max_examples=150, derandomize=True, database=None)
    @given(st.dates(), st.text(alphabet='АБВ "🌟\\', min_size=1).filter(str.strip))
    def test_round_trip(self, day, room):
        encoded = room.replace("\\", "\\\\").replace('"', '\\"')
        line = f'lesson {day.isoformat().replace("-", ".")} "{encoded}" "Ким"'
        actual = LessonParser(DateParser()).parse(line)
        self.assertEqual(actual, Lesson(day, room, "Ким"))

    @given(
        st.sampled_from("\v\f\x1c\x1d\x1e\x85\u2028\u2029"),
        st.sampled_from(["room", "teacher"]),
    )
    @settings(derandomize=True, database=None)
    def test_line_boundaries(self, separator, field):
        room = "А" + separator + "Б" if field == "room" else "101"
        name = "Ким" + separator + "А." if field == "teacher" else "Ким"
        source = StringIO(f'lesson 2026.01.01 "{room}" "{name}"')
        output, errors = StringIO(), StringIO()
        self.assertEqual(run(source, output, errors), 1)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Формат", errors.getvalue())

    def test_invalid_encoding(self):
        with TextIOWrapper(BytesIO(b"\xff\n"), encoding="utf-8") as source:
            output, errors = StringIO(), StringIO()
            self.assertEqual(run(source, output, errors), 1)
            self.assertEqual(output.getvalue(), "")
            self.assertIn("чтения", errors.getvalue())

    def test_read_failure(self):
        class BrokenInput(StringIO):
            def readline(self, size=-1):
                raise OSError("read failed")

        errors = StringIO()
        self.assertEqual(run(BrokenInput(), StringIO(), errors), 1)
        self.assertIn("чтения", errors.getvalue())
