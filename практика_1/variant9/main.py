"""Чтение учебных занятий из файла и вывод их свойств."""

import argparse
import sys
from pathlib import Path

from lesson import Lesson


def read_lessons(path: Path) -> list[Lesson]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    lessons = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            lessons.append(Lesson.from_description(line))
        except ValueError as error:
            msg = f"Строка {number}: некорректное описание учебного занятия."
            raise ValueError(msg) from error
    if not lessons:
        raise ValueError("Файл не содержит занятий.")
    return lessons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="файл занятий в UTF-8")
    args = parser.parse_args()
    try:
        lessons = read_lessons(args.file)
    except (OSError, UnicodeError):
        print("Не удалось прочитать файл.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    print("\n\n".join(map(str, lessons)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
