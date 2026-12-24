"""Чтение расписания и вывод выбранных занятий."""

import argparse
import sys
from pathlib import Path

from lesson import Lesson


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Список занятий")
    parser.add_argument("file", type=Path, help="файл занятий UTF-8")
    return parser.parse_args()


def parse_line(line: str, number: int) -> Lesson:
    try:
        return Lesson.from_description(line)
    except ValueError as error:
        message = "некорректное описание учебного занятия."
        raise ValueError(f"Строка {number}: {message}") from error


def read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as error:
        raise ValueError("Не удалось прочитать файл.") from error


def load_lessons(path: Path) -> list[Lesson]:
    lessons = [
        parse_line(line, number)
        for number, line in enumerate(read_lines(path), 1)
        if line.strip()
    ]
    if not lessons:
        raise ValueError("Файл не содержит занятий.")
    return lessons


def main() -> int:
    try:
        lessons = load_lessons(arguments().file)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    print("\n\n".join(map(str, lessons)) or "Занятия не найдены.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
