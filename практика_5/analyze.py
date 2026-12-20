"""Повторить измерения в двух независимых временных каталогах."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def study(name, source):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for file in ("lesson.py", "main.py", "test_lesson.py"):
            shutil.copy(source / file, work)
        for file in ("test_quality.py", "bench.py"):
            shutil.copy(ROOT / file, work)

        def run(label, args, expected=0):
            proc = subprocess.run(
                [sys.executable, "-m", *args.split()],
                check=False,
                cwd=work,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            text = (
                proc.stdout.replace(str(work.resolve()), ".")
                .replace(str(work), ".")
                .replace(sys.prefix, "<env>")
            )
            if label:
                (OUT / f"{name}-{label}.txt").write_text(
                    text.rstrip() + "\n", encoding="utf-8"
                )
            if proc.returncode != expected:
                raise RuntimeError(f"{args}\n{text}")
            return text

        old = name == "before"
        run(
            "ruff",
            "ruff check --select E,F,B,UP,D101,D102,D103 "
            "--output-format concise lesson.py main.py",
            int(old),
        )
        run("mypy", "mypy --strict lesson.py main.py")
        run("tests", "coverage run --branch -m unittest -v test_lesson")
        run("coverage", "coverage report -m lesson.py main.py")
        log = run(
            "quality", "coverage run --branch -a -m unittest -v test_quality", int(old)
        )
        if old and "FAILED (failures=1, errors=2)" not in log:
            raise RuntimeError(log)
        run("extended", "coverage report -m lesson.py main.py")
        run("time", "bench time")
        run("cpu", "bench cpu")
        run("sample", "bench sample")
        if not old:
            run(None, "pdoc -o docs lesson.py main.py")
            shutil.copytree(work / "docs", ROOT / "docs", dirs_exist_ok=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    study("before", ROOT.parent / "практика_3")
    study("after", ROOT)
