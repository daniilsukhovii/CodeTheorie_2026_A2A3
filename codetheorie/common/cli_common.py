"""Shared CLI conventions for all Opgaven (SPEC.md §3.10, §10.3-10.4, D02).

Results go to stdout; progress, warnings and errors to stderr. Errors are one line
``Error: <message>`` and map to the exit codes of SPEC §10.3.
"""

import argparse
import os
import sys
import traceback
from collections.abc import Callable, Sequence
from pathlib import Path

from codetheorie.common.errors import CodetheorieError, InputError, UsageError
from codetheorie.common.langdata import LANGUAGES

EXIT_INTERRUPTED = 130


def parse_languages(value: str) -> tuple[str, ...]:
    """Comma-separated language codes, validated against LANGUAGES, duplicates removed."""
    codes = [c.strip().lower() for c in value.split(",") if c.strip()]
    if not codes:
        raise argparse.ArgumentTypeError("no language given")
    for code in codes:
        if code not in LANGUAGES:
            raise argparse.ArgumentTypeError(
                f"unknown language '{code}' (choose from {','.join(LANGUAGES)})")
    return tuple(dict.fromkeys(codes))


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {value!r}") from None
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1: {number}")
    return number


def default_workers() -> int:
    """``os.process_cpu_count()`` (D05), at least 1."""
    return os.process_cpu_count() or 1


def add_common_options(p: argparse.ArgumentParser, *, seed: bool = False, workers: bool = False,
                       data_dir: bool = False, languages: bool = False,
                       out: bool = False) -> None:
    """Add the shared flags; ``-v/-q/--debug`` are always added."""
    if seed:
        p.add_argument("--seed", type=int, default=None,
                       help="master seed (default: generated and printed)")
    if workers:
        p.add_argument("--workers", type=positive_int, default=None,
                       help="parallel processes (default: os.process_cpu_count())")
    if data_dir:
        p.add_argument("--data-dir", type=Path, default=Path("data"),
                       help="directory with ct2/ (default: data)")
    if languages:
        p.add_argument("--languages", type=parse_languages, default=LANGUAGES,
                       help="comma-separated language codes (default: nl,en,de,fr,es,it)")
    if out:
        p.add_argument("--out", type=Path, default=None, help="output directory")
        p.add_argument("--force", action="store_true", help="allow a non-empty --out")
    group = p.add_mutually_exclusive_group()
    group.add_argument("-v", "--verbose", action="store_true", help="more progress output")
    group.add_argument("-q", "--quiet", action="store_true", help="only warnings and errors")
    p.add_argument("--debug", action="store_true", help="print tracebacks of errors")


def read_text_file(path: Path) -> str:
    """Read a UTF-8 input file; InputError (exit 3) when missing or not UTF-8."""
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror or exc}") from None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError(f"{path} is not valid UTF-8") from None


def run_main(main: Callable[[argparse.Namespace], int], parser: argparse.ArgumentParser,
             argv: Sequence[str] | None) -> int:
    """Parse ``argv``, run ``main`` and map exceptions to exit codes (SPEC §10.3)."""
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse: --help (0) or usage error (2)
        return int(exc.code) if isinstance(exc.code, int) else 2
    debug = bool(getattr(args, "debug", False))
    try:
        return main(args)
    except KeyboardInterrupt:
        print("Error: interrupted", file=sys.stderr)
        return EXIT_INTERRUPTED
    except CodetheorieError as exc:
        if debug:
            traceback.print_exc()
        print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code
    except Exception as exc:  # noqa: BLE001 - internal error, exit 10
        if debug:
            traceback.print_exc()
        print(f"Error: internal error: {type(exc).__name__}: {exc}"
              + ("" if debug else " (run with --debug for a traceback)"), file=sys.stderr)
        return 10


__all__ = ["EXIT_INTERRUPTED", "UsageError", "add_common_options", "default_workers",
           "parse_languages", "positive_int", "read_text_file", "run_main"]
