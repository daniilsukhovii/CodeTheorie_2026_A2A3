"""Progress lines and timers (SPEC.md §3.10, §8.6). Everything goes to stderr."""

import sys
import time
from types import TracebackType
from typing import Self, TextIO


class Progress:
    """Writes progress to ``stream`` (stderr); ``info`` is silent with --quiet."""

    def __init__(self, *, quiet: bool = False, verbose: bool = False,
                 stream: TextIO | None = None) -> None:
        self.quiet = quiet
        self.verbose = verbose
        self.stream = stream if stream is not None else sys.stderr

    def _write(self, msg: str) -> None:
        print(msg, file=self.stream, flush=True)

    def info(self, msg: str) -> None:
        if not self.quiet:
            self._write(msg)

    def debug(self, msg: str) -> None:
        if self.verbose and not self.quiet:
            self._write(msg)

    def warn(self, msg: str) -> None:
        """``Warning: <msg>``; printed even with --quiet."""
        self._write(f"Warning: {msg}")

    def run_done(self, line: str) -> None:
        self.info(line)


class Stopwatch:
    """Wall time (perf_counter) and CPU time of this process (process_time)."""

    def __init__(self) -> None:
        self.wall = 0.0
        self.cpu = 0.0
        self._wall0 = 0.0
        self._cpu0 = 0.0

    def __enter__(self) -> Self:
        self._wall0 = time.perf_counter()
        self._cpu0 = time.process_time()
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 tb: TracebackType | None) -> None:
        self.stop()

    def stop(self) -> None:
        self.wall = time.perf_counter() - self._wall0
        self.cpu = time.process_time() - self._cpu0

    def elapsed(self) -> float:
        return time.perf_counter() - self._wall0
