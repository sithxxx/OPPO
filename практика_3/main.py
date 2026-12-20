"""Консольная программа для ввода одного занятия."""

import sys
from typing import TextIO

from lesson import DateParser, DescriptionError, Lesson, LessonParser


def format_lesson(lesson: Lesson) -> str:
    return (
        "Тип: учебное занятие\n"
        f"Дата: {lesson.date.isoformat().replace('-', '.')}\n"
        f"Аудитория: {lesson.room}\n"
        f"Преподаватель: {lesson.teacher}"
    )


def run(source: TextIO, output: TextIO, errors: TextIO) -> int:
    line = source.readline()
    if not line:
        print("Входная строка отсутствует.", file=errors)
        return 1
    try:
        lesson = LessonParser(DateParser()).parse(line.rstrip("\r\n"))
    except DescriptionError as error:
        print(error, file=errors)
        return 1
    print(format_lesson(lesson), file=output)
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.stdin, sys.stdout, sys.stderr))
