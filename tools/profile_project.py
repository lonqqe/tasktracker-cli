"""Профилирование режимов Task Tracker через cProfile и timeit."""
from __future__ import annotations

import cProfile
import io
import pstats
import sys
import timeit
from contextlib import redirect_stdout, redirect_stderr
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
import main
from tasktracker.factories import create_deadline_filter, create_priority_filter, create_status_filter


def profile_modes() -> str:
    output = []
    for mode in ("process", "analyze", "stats"):
        profiler = cProfile.Profile()
        sink = io.StringIO()
        args = ["-i", str(ROOT / "data" / "input.json"), "--mode", mode,
                "--min-priority", "2", "--status", "open",
                "-o", str(ROOT / "data" / "profile-output.json")]
        with redirect_stdout(sink), redirect_stderr(sink):
            profiler.enable()
            main.main(args)
            profiler.disable()
        stats_stream = io.StringIO()
        stats = pstats.Stats(profiler, stream=stats_stream).sort_stats("cumulative")
        stats.print_stats(5)
        output.append(f"MODE: {mode}\n{stats_stream.getvalue()}")
    return "\n".join(output)


def benchmark_filters() -> str:
    tasks = [
        {"id": i, "priority": i % 5, "status": "open" if i % 2 else "done",
         "deadline": str(date.today() + timedelta(days=i % 10))}
        for i in range(1000)
    ]
    priority = create_priority_filter(3)
    status = create_status_filter("open")
    deadline = create_deadline_filter(7)
    cases = {
        "priority": lambda: priority(tasks),
        "status": lambda: status(tasks),
        "deadline": lambda: deadline(tasks),
        "combined": lambda: deadline(status(priority(tasks))),
    }
    rows = []
    for name, statement in cases.items():
        seconds = timeit.timeit(statement, number=1000)
        rows.append(f"{name}: {seconds:.6f} sec / 1000 calls ({seconds * 1000:.2f} ms total)")
    return "\n".join(rows)


if __name__ == "__main__":
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "cprofile_results.txt").write_text(profile_modes(), encoding="utf-8")
    (reports / "timeit_results.txt").write_text(benchmark_filters(), encoding="utf-8")
    print("Результаты сохранены в reports/cprofile_results.txt и reports/timeit_results.txt")
    print((reports / "timeit_results.txt").read_text(encoding="utf-8"))
