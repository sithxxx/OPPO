"""Одинаковая нагрузка на парсер, без консольного ввода-вывода."""

import cProfile
import pstats
import sys
import timeit
from statistics import median

from lesson import DateParser, LessonParser

PARSER = LessonParser(DateParser())
LINES = (
    'lesson 2026.09.03 "А-305" "Иванов Иван Иванович"',
    'lesson   2028.02.29  "УЛК 3"    "Ким  Анна"',
    'lesson 2000.01.01 "101" "Петров П. А."',
    r'lesson 2026.09.03 "Лаб. \"Сеть\"" "Ким"',
)


def batch():
    for _ in range(10_000):
        for line in LINES:
            PARSER.parse(line)


if __name__ == "__main__":
    batch()
    if sys.argv[1] == "time":
        times = timeit.repeat(batch, repeat=7, number=1)
        print("40000 records per run, seconds:", *(round(x, 6) for x in times))
        print("median (s):", round(median(times), 6))
    elif sys.argv[1] == "cpu":
        prof = cProfile.Profile()
        prof.runcall(batch)
        pstats.Stats(prof).strip_dirs().sort_stats("cumulative").print_stats(20)
    elif sys.argv[1] == "sample":
        from pyinstrument import Profiler

        profiler = Profiler()
        with profiler:
            for _ in range(5):
                batch()
        print(profiler.output_text(unicode=True, color=False))
