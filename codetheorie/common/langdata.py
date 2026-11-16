"""CT2 language statistics: parser, validation, projection onto A-Z, cache.

Format and rules: SPEC.md §6.1-6.4, docs/LANGUAGE_DATA.md §1.1-1.2. Every validation
failure raises :class:`LanguageDataError` with one of the messages LD1-LD11 of SPEC §6.2.
"""

import array
import functools
import gzip
import json
import math
import re
import struct
import sys
import zlib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from codetheorie.common.alphabet import AZ, AZ_INDEX
from codetheorie.common.errors import LanguageDataError

LANGUAGES: Final[tuple[str, ...]] = ("nl", "en", "de", "fr", "es", "it")
"""The six possible plaintext languages (assignment/instructions.txt)."""

MAGIC: Final[bytes] = b"CTLS"
MASS_TOLERANCE: Final[dict[int, tuple[float, float]]] = {
    1: (0.99, 1.01), 2: (0.99, 1.01), 3: (0.99, 1.01), 4: (0.99, 1.01),
    5: (0.99, 1.15),  # the CT2 5-gram files have a mass of 1.0006-1.1053 (D03)
}
"""Accepted range of the total probability per n (DECISIONS.md D03)."""
_NAME_RE: Final = re.compile(r"^([a-z]+)-([0-9]+)gram-nocs\.gz$")
_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]


@dataclass(frozen=True, slots=True)
class CT2Header:
    magic: bytes
    language: str
    n: int
    alphabet: str
    header_bytes: int


@dataclass(frozen=True, slots=True)
class RawTable:
    header: CT2Header
    values: array.array  # typecode "f", len(alphabet) ** n natural-log probabilities
    path: Path


@dataclass(frozen=True, slots=True)
class NGramTable:
    """A table projected onto A-Z and renormalised (SPEC §6.3).

    ``logp[i]`` is the natural-log probability of the n-gram whose base-26 index is
    ``i`` (A = 0 ... Z = 25, first letter most significant); see :func:`ngram_index`.
    """

    language: str
    n: int
    logp: array.array  # typecode "d", length 26 ** n
    floor: float
    mass_az: float
    total_mass: float
    source_alphabet: str
    path: Path
    ct2_commit: str | None


def display_path(path: Path) -> str:
    """``path`` relative to the repository root when possible (for messages)."""
    try:
        return str(path.resolve().relative_to(_REPO_ROOT))
    except ValueError:
        return str(path)


def ct2_path(data_dir: Path, language: str, n: int) -> Path:
    """``data_dir/ct2/{language}-{n}gram-nocs.gz``."""
    return data_dir / "ct2" / f"{language}-{n}gram-nocs.gz"


def ngram_index(gram: str) -> int:
    """Base-26 index of an A-Z n-gram: ``((a1*26 + a2)*26 + ...)*26 + an``."""
    index = 0
    for c in gram:
        index = index * 26 + AZ_INDEX[c]
    return index


class _Reader:
    def __init__(self, data: bytes, where: str) -> None:
        self.data = data
        self.pos = 0
        self.where = where

    def fail(self, detail: str) -> LanguageDataError:
        return LanguageDataError(f"invalid CT2 file {self.where}: {detail}")

    def string(self) -> str:
        start = self.pos
        length = 0
        for i in range(5):
            if self.pos >= len(self.data):
                raise self.fail(f"malformed string length at byte {start}")
            b = self.data[self.pos]
            self.pos += 1
            length |= (b & 0x7F) << (7 * i)
            if not b & 0x80:
                break
        else:
            raise self.fail(f"malformed string length at byte {start}")
        if self.pos + length > len(self.data):
            raise self.fail(f"malformed string length at byte {start}")
        raw = self.data[self.pos : self.pos + length]
        self.pos += length
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            raise self.fail(f"string at byte {start} is not valid UTF-8") from None


def read_ct2(path: Path) -> RawTable:
    """Parse and validate one CT2 file (SPEC §6.1-6.2)."""
    where = display_path(path)
    if not path.is_file():
        raise LanguageDataError(
            f"language data not found: {where}; run 'python scripts/fetch_language_data.py'"
        )
    try:
        data = gzip.decompress(path.read_bytes())
    except (gzip.BadGzipFile, EOFError, zlib.error, OSError) as exc:
        raise LanguageDataError(
            f"invalid CT2 file {where}: not a valid gzip stream ({exc})"
        ) from None

    reader = _Reader(data, where)
    magic = data[:4]
    if magic != MAGIC:
        raise reader.fail(f"magic is {magic!r}, expected {MAGIC!r}")
    reader.pos = 4

    m = _NAME_RE.match(path.name)
    name_lang = m.group(1) if m else None
    name_n = int(m.group(2)) if m else None

    language = reader.string()
    if name_lang is not None and language != name_lang:
        raise reader.fail(f"language '{language}' does not match file name '{name_lang}'")

    if reader.pos + 4 > len(data):
        raise reader.fail(f"n = <missing>, expected {name_n if name_n is not None else '1..5'}")
    (n,) = struct.unpack_from("<i", data, reader.pos)
    reader.pos += 4
    if not 1 <= n <= 5 or (name_n is not None and n != name_n):
        raise reader.fail(f"n = {n}, expected {name_n if name_n is not None else '1..5'}")

    alphabet = reader.string()
    seen: set[str] = set()
    for c in alphabet:
        if c in seen:
            raise reader.fail(f"alphabet '{alphabet}' has duplicate '{c}'")
        seen.add(c)
    for c in AZ:
        if c not in seen:
            raise reader.fail(f"alphabet '{alphabet}' lacks '{c}'")

    header_bytes = reader.pos
    expected = 4 * len(alphabet) ** n
    table_bytes = len(data) - header_bytes
    if table_bytes != expected:
        raise reader.fail(f"table has {table_bytes} bytes, expected {expected}")

    values = array.array("f")
    values.frombytes(data[header_bytes:])
    if sys.byteorder == "big":
        values.byteswap()
    for i, v in enumerate(values):
        if not v <= 0.0 or v == -math.inf:  # catches NaN, +inf, -inf and positive values
            raise reader.fail(f"value {v} at index {i} is not a log-probability")
    total = math.fsum(map(math.exp, values))
    low, high = MASS_TOLERANCE[n]
    if not low <= total <= high:
        raise reader.fail(f"total probability {total:.4f} outside [{low}, {high}]")

    header = CT2Header(MAGIC, language, n, alphabet, header_bytes)
    return RawTable(header, values, path)


def _total_mass(raw: RawTable) -> float:
    return math.fsum(map(math.exp, raw.values))


def project_az(raw: RawTable, ct2_commit: str | None = None) -> NGramTable:
    """Project onto A-Z^n and renormalise (SPEC §6.3)."""
    alphabet = raw.header.alphabet
    size = len(alphabet)
    positions = [alphabet.index(c) for c in AZ]
    indices = [0]
    for _ in range(raw.header.n):
        indices = [i * size + p for i in indices for p in positions]
    values = raw.values
    selected = [float(values[i]) for i in indices]
    mass_az = math.fsum(map(math.exp, selected))
    shift = math.log(mass_az)
    logp = array.array("d", (v - shift for v in selected))
    return NGramTable(
        language=raw.header.language,
        n=raw.header.n,
        logp=logp,
        floor=min(logp),
        mass_az=mass_az,
        total_mass=_total_mass(raw),
        source_alphabet=alphabet,
        path=raw.path,
        ct2_commit=ct2_commit,
    )


def read_source_commit(data_dir: Path) -> str | None:
    """The CT2 commit hash recorded by the fetch script, if any."""
    source = data_dir / "ct2" / "SOURCE.json"
    try:
        commit = json.loads(source.read_text(encoding="utf-8")).get("commit")
    except (OSError, ValueError, AttributeError):
        return None
    return commit if isinstance(commit, str) else None


@functools.cache
def _load_cached(path: Path, n: int, commit: str | None) -> NGramTable:
    table = project_az(read_ct2(path), commit)
    if table.n != n:  # pragma: no cover - read_ct2 already checks the file name
        raise LanguageDataError(
            f"invalid CT2 file {display_path(path)}: n = {table.n}, expected {n}")
    return table


def load_table(data_dir: Path, language: str, n: int = 4) -> NGramTable:
    """Load, validate and project one table; cached per process (SPEC §6.4)."""
    path = ct2_path(data_dir, language, n).resolve()
    return _load_cached(path, n, read_source_commit(data_dir))


def load_tables(data_dir: Path, languages: Sequence[str], n: int = 4) -> dict[str, NGramTable]:
    """``{language: load_table(...)}`` in the given order."""
    return {lang: load_table(data_dir, lang, n) for lang in languages}
