"""Download the CT2 language statistics into ``data/ct2/`` (SPEC.md §6.5).

Source: https://github.com/CrypToolProject/CrypTool-2, folder ``LanguageStatistics``
(docs/LANGUAGE_DATA.md §1). Only ``{lang}-{n}gram-nocs.gz`` files are copied, never the
``-sp`` variants.
"""

import hashlib
import json
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from codetheorie.common.errors import LanguageDataError
from codetheorie.common.langdata import LANGUAGES, read_ct2

CT2_URL: Final[str] = "https://github.com/CrypToolProject/CrypTool-2.git"
SPARSE_DIR: Final[str] = "LanguageStatistics"

type Runner = Callable[[Sequence[str]], str]
"""Runs a command and returns its stdout; raises on failure."""


@dataclass
class FetchReport:
    commit: str
    files: list[Path] = field(default_factory=list)
    skipped: bool = False


def default_runner(cmd: Sequence[str]) -> str:
    """Run ``cmd`` with subprocess; LanguageDataError if git is missing or fails."""
    if shutil.which(cmd[0]) is None:
        raise LanguageDataError(f"{cmd[0]} not found on PATH; it is needed to fetch the CT2 data")
    proc = subprocess.run(list(cmd), capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise LanguageDataError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr.strip()}"
        )
    return proc.stdout


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_names(languages: Sequence[str], ns: Sequence[int]) -> list[str]:
    return [f"{lang}-{n}gram-nocs.gz" for lang in languages for n in ns]


def _up_to_date(ct2_dir: Path, names: Sequence[str]) -> str | None:
    """The recorded commit if every requested file exists and matches SOURCE.json."""
    source = ct2_dir / "SOURCE.json"
    try:
        meta = json.loads(source.read_text(encoding="utf-8"))
        recorded: dict[str, str] = meta["files"]
        commit: str = meta["commit"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    for name in names:
        path = ct2_dir / name
        if name not in recorded or not path.is_file() or sha256_file(path) != recorded[name]:
            return None
    return commit


def fetch_ct2(
    data_dir: Path,
    languages: Sequence[str] = LANGUAGES,
    ns: Sequence[int] = (1, 2, 3, 4, 5),
    *,
    force: bool = False,
    runner: Runner = default_runner,
    log: Callable[[str], None] = print,
) -> FetchReport:
    """Fetch the requested CT2 files; idempotent unless ``force`` (SPEC §6.5)."""
    ct2_dir = data_dir / "ct2"
    names = file_names(languages, ns)
    if not force:
        commit = _up_to_date(ct2_dir, names)
        if commit is not None:
            log(f"language data up to date (commit {commit})")
            return FetchReport(commit, [ct2_dir / n for n in names], skipped=True)

    runner(["git", "--version"])
    ct2_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ct2-") as tmp:
        clone = Path(tmp) / "CrypTool-2"
        log(f"cloning {CT2_URL} (sparse, {SPARSE_DIR} only) ...")
        runner(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                CT2_URL, str(clone)])
        runner(["git", "-C", str(clone), "sparse-checkout", "set", SPARSE_DIR])
        commit = runner(["git", "-C", str(clone), "rev-parse", "HEAD"]).strip()
        found = {p.name: p for p in (clone / SPARSE_DIR).rglob("*-nocs.gz")}
        copied: list[Path] = []
        for name in names:
            if name not in found:
                raise LanguageDataError(f"{name} not found in {SPARSE_DIR}/ at commit {commit}")
            target = ct2_dir / name
            shutil.copyfile(found[name], target)
            copied.append(target)

    for path in copied:
        read_ct2(path)  # validate (LD1-LD11)
    meta = {
        "url": CT2_URL.removesuffix(".git"),
        "commit": commit,
        "fetched_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": {p.name: sha256_file(p) for p in copied},
    }
    (ct2_dir / "SOURCE.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"fetched {len(copied)} files into {ct2_dir}")
    log(f"CT2 commit {commit}")
    return FetchReport(commit, copied, skipped=False)
