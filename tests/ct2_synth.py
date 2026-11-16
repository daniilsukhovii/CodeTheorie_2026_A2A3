"""Write small synthetic CT2 files for loader tests (agent-generated, uniform tables).

Format: SPEC.md §6.1. These are test data, not language statistics.
"""

import gzip
import math
import struct
from collections.abc import Sequence
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def dotnet_string(s: str | bytes) -> bytes:
    raw = s.encode("utf-8") if isinstance(s, str) else s
    n = len(raw)
    prefix = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            prefix.append(b | 0x80)
        else:
            prefix.append(b)
            break
    return bytes(prefix) + raw


def uniform_values(alphabet: str, n: int, mass: float = 1.0) -> list[float]:
    size = len(alphabet) ** n
    return [math.log(mass / size)] * size


def ct2_bytes(language: str | bytes, n: int, alphabet: str | bytes,
              values: Sequence[float] | None = None, *, magic: bytes = b"CTLS") -> bytes:
    if values is None:
        values = uniform_values(alphabet if isinstance(alphabet, str) else AZ, n)
    table = struct.pack(f"<{len(values)}f", *values)
    return magic + dotnet_string(language) + struct.pack("<i", n) + dotnet_string(alphabet) + table


def write_ct2(path: Path, payload: bytes, *, compress: bool = True) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(payload) if compress else payload)
    return path


def write_uniform_tables(data_dir: Path, languages: Sequence[str], n: int = 4) -> None:
    """Uniform A-Z tables (every n-gram equally likely) for orchestration tests."""
    for lang in languages:
        write_ct2(data_dir / "ct2" / f"{lang}-{n}gram-nocs.gz", ct2_bytes(lang, n, AZ))
