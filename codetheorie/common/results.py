"""Result files and output directories (SPEC.md §3.10, §10.2)."""

import csv
import json
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path

from codetheorie.common.errors import UsageError


def prepare_out_dir(path: Path | None, *, prefix: str, force: bool,
                    root: Path = Path("results")) -> Path:
    """Create the output directory.

    ``None`` -> ``root/<prefix>-YYYYMMDD-HHMMSS`` (D08; a suffix is added if it exists).
    An existing non-empty ``path`` is a UsageError (exit 2) unless ``force``.
    """
    if path is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        path = root / f"{prefix}-{stamp}"
        suffix = 1
        while path.exists():
            path = root / f"{prefix}-{stamp}-{suffix}"
            suffix += 1
    elif path.exists():
        if not path.is_dir():
            raise UsageError(f"--out {path} exists and is not a directory")
        if any(path.iterdir()) and not force:
            raise UsageError(f"output directory {path} is not empty; use --force to overwrite")
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, obj: Mapping[str, object]) -> None:
    """UTF-8, indent 2, keys in insertion order, trailing newline."""
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def format_cell(value: object) -> str:
    """CSV cell: floats with 6 decimals, booleans true/false, None empty."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return f"{value:.6f}"
    if value is None:
        return ""
    return str(value)


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        for row in rows:
            writer.writerow([format_cell(v) for v in row])
